"""Compare full inventory reads with and without historical retirement lists.

No production writes. The remote mode requires an existing 45-file study
version and uses a read-only transport, even for the independent oracle.
"""
from pathlib import Path
import argparse
import secrets
from pyiceberg.manifest import ManifestEntryStatus

from common import now,progress_message,write
from ice_catalog import OneTable,check_table,parent_of,past_retirements
from ice_handoff import inventory_hash
from ice_inflight import ReadWire
from ice_parts import delta,scan_inventory,totals
from ice_store import clock,connect
from live_roles import stats,total


def check_omissions(t,s):
    """Inspect the entries, independently of the count predicate."""
    manifests=s.manifests(t.io)
    retired=entries=0
    for m in manifests:
        if not past_retirements(m,s.snapshot_id):continue
        ledger=m.fetch_manifest_entry(t.io,discard_deleted=False)
        if (not ledger or len(ledger)!=m.deleted_files_count or
                any(e.status!=ManifestEntryStatus.DELETED for e in ledger)):
            raise ValueError('would omit live or unaccounted entries')
        retired+=1
        entries+=len(ledger)
    if not retired:raise ValueError('no historical retirements to test')
    return dict(all=len(manifests),skipped=retired,checked_entries=entries)


def exercise(source,*,output=None,progress=False):
    w=ReadWire(source.ep,source.run,source.base.split('/')[2])
    local=w.ep.mode=='local-test'
    t=OneTable(w).load_table()
    check_table(t)
    s=t.current_snapshot()
    table_id=t.metadata.table_uuid
    doc=dict(at=now(),storage=w.ep.mode,sequence=s.sequence_number,pairs=[],
             scope='Fresh table pointer, table metadata, manifest list and active inventory. No Parquet or index pages.')
    def say(message):
        print(now(),message,flush=True)
        if progress:progress_message(message)
    say('Checking the contents of every old manifest proposed for omission')
    doc['history']=check_omissions(t,s)
    tasks=list(t.scan().plan_files())
    files={r.file.file_path:r.file for r in tasks}
    if len(files)!=len(tasks) or any(r.delete_files for r in tasks):
        raise ValueError('invalid scan oracle')
    reference=inventory_hash(files)
    expected=totals(files)
    if not local and (expected!=[45,1439,1_347_714_137,3_603_055_378] or s.sequence_number<100):
        raise ValueError('expected the repeated large rewrite')
    doc.update(inventory=reference,counts=expected,oracle=total(stats(w)))

    def trial(skip):
        w.data.clear()
        start=clock()
        opened=OneTable(w).load_table()
        snap=opened.current_snapshot()
        if opened.metadata.table_uuid!=table_id or snap!=s:raise ValueError('head changed')
        found,groups=scan_inventory(opened,snap,skip_retired=skip)
        elapsed=clock()-start
        key=inventory_hash(found)
        if key!=reference or totals(found)!=expected or groups!=expected[1]:
            raise ValueError('different selected files')
        counters=stats(w)
        if set(counters)!={'catalog','metadata'}:raise ValueError('unexpected inventory request')
        return dict(ns=elapsed,io=total(counters),inventory=key)

    for i in range(4):
        order=['all','pruned'] if i%2==0 else ['pruned','all']
        pair=dict(order=order)
        for label in order:
            say(f"Cold inventory · pair {i+1} of 4 · "+
                ('read every manifest' if label=='all' else 'skip old retirements'))
            pair[label]=trial(label=='pruned')
        doc['pairs'].append(pair)
        if output:write(output,doc)

    w.data.clear()
    parent=parent_of(t,s)
    prev,_=scan_inventory(t,parent,skip_retired=True)
    plus,minus,hops=delta(t,parent,s)
    if not plus or not minus or hops!=1:raise ValueError('expected a compaction')
    if not minus.keys()<=prev.keys() or not plus.keys().isdisjoint(prev):
        raise ValueError('incorrect compaction membership')
    if inventory_hash(minus)!=inventory_hash({p:prev[p] for p in minus}):
        raise ValueError('incorrect retired file identity')
    current={p:f for p,f in prev.items() if p not in minus}
    current.update(plus)
    if inventory_hash(current)!=reference:raise ValueError('parent delta lost a file')
    doc['delta']=dict(added=len(plus),removed=len(minus),hops=hops,inventory=reference,io=total(stats(w)))
    doc['finished']=now()
    if output:write(output,doc)
    return doc


def run(area=None,**kw):
    if area is not None:
        with connect((area/'run').read_text().strip()) as (w,_):
            return exercise(w,**kw)
    from manifest_study import History
    with connect(secrets.token_hex(8),local=True) as (w,_):
        history=History(w,False)
        for i in range(1,7):history.trial(i)
        return exercise(w,**kw)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--area',type=Path)
    p.add_argument('--r2',action='store_true')
    p.add_argument('--progress',action='store_true')
    p.add_argument('--save',type=Path,required=True)
    args=p.parse_args()
    if args.save.exists():raise FileExistsError(args.save)
    if args.r2!=(args.area is not None):p.error('supply both --area and --r2 for an existing table')
    result=run(args.area,output=args.save,progress=args.progress)
    print('Verified inventory',result['counts'],'and history',result['history'])
