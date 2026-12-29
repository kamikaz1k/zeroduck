"""Does an older replacement force later commits to fetch its manifest again?

Two isolated, explicitly small Iceberg v2 tables. Every version has a
different replacement file with the same rows, plus a retained file. The
clock covers a metadata-only commit using prevalidated file descriptors.
"""
from contextlib import ExitStack
from pathlib import Path
from statistics import median
import argparse
import secrets

import pyarrow as pa
import pyarrow.parquet as pq
from pyiceberg.io.pyarrow import parquet_file_to_data_file, schema_to_pyarrow
from pyiceberg.manifest import ManifestEntryStatus

from common import now, progress_message, write
from ice_catalog import OneTable, SCHEMA, descriptors, past_retirements, validate_snapshot
from ice_handoff import inventory_hash
from ice_parts import delta
from ice_store import clock, connect, digest
from live_roles import stats, total
from stage_trials import build_control


def put(w, rows, schema):
    tab = pa.table([list(c) for c in zip(*rows)], schema=schema)
    buf = pa.BufferOutputStream()
    pq.write_table(tab, buf, compression='snappy', row_group_size=8)
    body = buf.getvalue().to_pybytes()
    if not pq.ParquetFile(pa.BufferReader(body)).read().equals(tab):
        raise ValueError('bad fixture')
    path = w.root+'/data/'+digest(body)+'.parquet'
    w.put(path, body, 'fixture')
    return path


RECORDS = [(i, (i*17) % 13, (i+1)*3) for i in range(64)]


class History:
    def __init__(self, w, trim):
        self.w, self.trim = w, trim
        keep = put(w, [(100, 7, 11)], SCHEMA)
        original = put(w, RECORDS, SCHEMA)
        self.t = OneTable(w).register([keep, original])
        self.files = validate_snapshot(self.t)
        self.keep = keep
        self.versions = [(self.t.current_snapshot(), self.files)]
        self.setup = total(stats(w))

    def trial(self, i):
        w, t = self.w, self.t
        prev = t.current_snapshot()
        w.data.clear()
        rows = RECORDS[i:] + RECORDS[:i]
        if sorted(rows) != RECORDS:
            raise ValueError('rewrite changed rows')
        path = put(w, rows, schema_to_pyarrow(t.schema()))
        new = {path: parquet_file_to_data_file(t.io, t.metadata, path)}
        old = {p:f for p,f in self.files.items() if p != self.keep}
        expected = {self.keep:self.files[self.keep], **new}
        fixture = total(stats(w))
        w.data.clear()
        start = clock()
        s = build_control(t, old, new, None, live_manifests=self.trim)
        elapsed = t.catalog.commit_ns - start
        wire = stats(w)
        if elapsed <= 0 or s.parent_snapshot_id != prev.snapshot_id:
            raise ValueError('missing pointer acknowledgement')
        w.data.clear()
        plus, minus, hops = delta(t, prev, s)
        incremental = total(stats(w))
        if hops != 1 or inventory_hash(plus) != inventory_hash(new) or inventory_hash(minus) != inventory_hash(old):
            raise ValueError('incorrect committed delta')
        w.data.clear()
        current = validate_snapshot(t)
        if inventory_hash(current) != inventory_hash(expected):
            raise ValueError('wrong row or file inventory')
        manifests = s.manifests(t.io)
        historical = 0
        for m in manifests:
            if past_retirements(m, s.snapshot_id):
                historical += 1
                entries = m.fetch_manifest_entry(t.io, discard_deleted=False)
                if not entries or any(e.status != ManifestEntryStatus.DELETED for e in entries):
                    raise ValueError('live entry would be lost')
        if historical != (0 if self.trim else i-1):
            raise ValueError('unexpected number of retirement manifests')
        self.files = current
        self.versions.append((s, current))
        return dict(iteration=i, sequence=s.sequence_number, retained=len(current), manifests=len(manifests),
                    historical=historical, ns=elapsed, commit=wire, delta=incremental, fixture=fixture,
                    audit=total(stats(w)), output=digest(path.split('/')[-1].encode()))

    def check_pins(self):
        # Reload the catalog from storage, then revisit every original pin.
        w = self.w
        w.data.clear()
        t = OneTable(w).load_table()
        last = t.current_snapshot()
        for i,(version, files) in enumerate(self.versions):
            old = t.snapshot_by_id(version.snapshot_id)
            if old != version or inventory_hash(descriptors(t, old)[0]) != inventory_hash(files):
                raise ValueError('historical inventory lost')
            if old == last:
                continue
            plus, minus, hops = delta(t, old, last)
            want = {p:f for p,f in self.files.items() if p not in files}
            gone = {p:f for p,f in files.items() if p not in self.files}
            if (hops != len(self.versions)-1-i or inventory_hash(plus) != inventory_hash(want)
                    or inventory_hash(minus) != inventory_hash(gone)):
                raise ValueError('lost multi-commit delta')
        return dict(versions=len(self.versions), to_latest=len(self.versions)-1, checks=total(stats(w)))


def verify_readers(history):
    """Revisit the initial pin, catch up once and independently build the head.

    Commit timings are already captured. All writes here are separate test
    indexes, confined to the same isolated fixture as the measured table.
    """
    from common import manifest
    from guest import server
    from ice_guest import guest
    from ice_parts import PartitionReader, Writer
    from native_pipe import relay
    from native_study import Comparison, Observed, caches

    w=history.w
    w.data.clear()
    source=Observed(w)
    t=OneTable(w).load_table()
    first,before=history.versions[0]
    last,current=history.versions[-1]
    hops=len(history.versions)-1
    if last!=t.current_snapshot() or t.snapshot_by_id(first.snapshot_id)!=first:
        raise ValueError('fixture pins unavailable')
    result=dict(queries=[],locations={})
    with ExitStack() as stack:
        enter=stack.enter_context
        builder,folder=enter(guest('build')),enter(guest('post'))
        index=Writer(w,builder,folder,packed=True,with_lists=True)
        index(t,first)
        compare=Comparison(source,t,enter(server(manifest())),enter(relay()))
        def open_pair(pin,n):
            return [PartitionReader.open(source,t,pin,c,n=n,packed=True) for c in caches(stack)]
        def check(views,phase,old=False):
            pin,files=(first,before) if old else (last,current)
            shift=0 if old else hops
            rotated=RECORDS[shift:]+RECORDS[:shift]
            path,=[p for p in files if p!=history.keep]
            for key in (7,99):
                matches=[(i,value) for i,(_,k,value) in enumerate(rotated) if k==key]
                mask=sum(1<<group for group in {i//8 for i,_ in matches})
                expected={history.keep:1} if key==7 else {}
                if phase=='lag' or mask:expected[path]=255 if phase=='lag' else mask
                case=dict(name='rotated',key=key,count=len(matches)+int(key==7),
                          total=sum(v for _,v in matches)+(11 if key==7 else 0))
                query=compare.compare(views,pin,files,case,'rotated',phase,'sin',expected_masks=expected)
                result['queries'].append(query)
                if key==7:result['locations'][phase]=expected[path]
        old=open_pair(first,32)
        check(old,'lag')
        advance=index(t,last)
        if advance['hops']!=hops:raise ValueError('skipped a rewrite')
        ready=open_pair(last,32)
        check(ready,'published')
        check(ready,'warm')
        check(old,'old',old=True)
        independent=Writer(w,builder,folder,n=64,packed=True,with_lists=True)
        independent.bootstrap(t,last)
        check(open_pair(last,64),'bootstrap')
    result.update(hops=hops,writer=total(stats(w)),reader=total({'all':source.all}))
    return result


def compare(wires, n, *, save=None, progress=False, sql=False):
    histories = {name:History(w, name=='trim') for name,w in wires.items()}
    out = dict(at=now(), storage=wires['usual'].ep.mode, count=n, pairs=[],
               method='Alternating metadata-only commits on two isolated tables. '
                      'Each rewrites 64 rows with a new path and keeps one unmodified file.',
               setup={k:h.setup for k,h in histories.items()})
    for i in range(1,n+1):
        order = ['usual','trim'] if i%2 else ['trim','usual']
        record = {k:histories[k].trial(i) for k in order}
        if record['usual']['output'] != record['trim']['output']:
            raise ValueError('different inputs across modes')
        out['pairs'].append(dict(order=order, **record))
        if save:
            write(save,out)
            message = (f"Manifest comparison {i} of {n} · "
                       f"{record['usual']['commit']['metadata']['GET']} vs "
                       f"{record['trim']['commit']['metadata']['GET']} metadata reads")
            print(now(), message, flush=True)
            if progress:
                progress_message(message)
    out['pins'] = {k:h.check_pins() for k,h in histories.items()}
    out['paired_reduction_pct'] = median(100*(1-r['trim']['ns']/r['usual']['ns']) for r in out['pairs'])
    if sql:
        out['readers']={}
        for k,h in histories.items():
            message=f"Following {n} rewrites with SQL · "+('original lists' if k=='usual' else 'shorter lists')
            print(now(),message,flush=True)
            if progress:progress_message(message)
            out['readers'][k]=verify_readers(h)
    out['finished'] = now()
    if save:
        write(save, out)
    return out


def study(n, *, remote=False, **kw):
    with ExitStack() as stack:
        wires = {k:stack.enter_context(connect(secrets.token_hex(8), local=not remote))[0]
                 for k in ('usual','trim')}
        return compare(wires, n, **kw)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--r2', action='store_true')
    p.add_argument('--progress', action='store_true')
    p.add_argument('--sql', action='store_true',help='test query plans after all metadata clocks stop')
    p.add_argument('--count', type=int, default=12)
    p.add_argument('--save', type=Path, required=True)
    args = p.parse_args()
    if args.save.exists():
        raise FileExistsError(args.save)
    if not 2 <= args.count <= 12:
        p.error('choose 2 to 12 pairs')
    study(args.count, remote=args.r2, save=args.save, progress=args.progress, sql=args.sql)
