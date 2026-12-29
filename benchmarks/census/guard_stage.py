"""Replay both compactor variants on the original byte-identical files.

No live data or catalog writes. Both arms perform the entire local Parquet
rewrite and validation. The staged arm really uploads postings and then a
snapshot-specific directory on private R2. The real, previously committed
Iceberg snapshots serve as the release events for this replay.
"""
import shutil,tempfile
from pathlib import Path
from pyiceberg.io.pyarrow import schema_to_pyarrow
from guard_baseline import HOME,clock,inputs
from guard_private import oracle,short_masks,channel,snapshots
from ice_audit import counts
from ice_cache import PageCache,reader
from ice_catalog import OneTable
from ice_guest import guest,page_session
from ice_index import sha
from ice_pages import open_root
from ice_rewrite import compact,affected,bounds
from ice_stage import Capture,finish
from ice_study import init
from ice_store import Object,connect,digest
from common import SHARED,read,write,now,step,manifest

class Local:
    """Symmetric local data transport. Only the stage receives closed files."""
    def __init__(self,root,source,dest,stage):
        self.root=root
        self.source=source
        self.dest=dest
        self.stage=stage
    def head(self,p):
        h=sha(p)
        return Object(p,self.source[h].stat().st_size,h,h)
    def whole(self,obj):
        body=self.source[obj.sha].read_bytes()
        assert len(body)==obj.size and digest(body)==obj.sha
        return body
    def put(self,p,body,kind,identical):
        assert kind=='rewrite_write' and identical and sha(p)==digest(body)
        path=self.dest/sha(p)
        with path.open('xb') as fp:assert fp.write(body)==len(body)
        if self.stage is not None:self.stage.add(p,body)

def run():
    dest=HOME/'stage.json'
    if dest.exists():raise FileExistsError(dest)
    partial=HOME/'stage.partial.json'
    rows=read(partial,[])
    table=manifest()
    source={f['sha']:SHARED/'data'/f['name'] for f in table['files']}
    plans,layouts=inputs()
    keys=[v['key'] for v in table['cases']]
    key=next(c['key'] for c in table['cases'] if c['name']=='low')
    step('Compactor replay · verify the four original Iceberg changes and warm a reader on snapshot 1')
    with connect(init()) as (w,_),guest('build') as build,guest('post') as post,page_session() as probe, \
            tempfile.TemporaryDirectory(prefix='zeroduck-rewrite-') as work:
        chain=list(snapshots(w))
        schema=schema_to_pyarrow(chain[0][0].schema())
        prior=open_root(w,*chain[0],namespace='pages')
        cache=PageCache(probe)
        last=reader(w,*chain[0],cache=cache,namespace='pages')
        assert short_masks(last.lookup(key))==oracle(layouts[0],[key])[key]
        outputs=Path(work)
        for job in range(1,5):
            t,base,before=chain[job-1]
            _,target,live=chain[job]
            removed,goal=affected(sorted(before.values(),key=bounds),job)
            retire={f.file_path for f in removed}
            added=live.keys()-before.keys()
            assert retire==before.keys()-live.keys()
            size=sum(live[p].file_size_in_bytes for p in added)
            if shutil.disk_usage(work).free<2*size+(1<<30):raise RuntimeError('insufficient local rewrite space')
            def rewrite(where,cap):
                local=Local(w.root,source,where,cap)
                def progress(i,n):
                    if i==1 or i%12==0:
                        kind='staging the index' if cap else 'unchanged compactor'
                        step(f'Replaying compaction {job} · {kind} · verified {i} files')
                a=clock()
                out=compact(local,removed,schema,goal,progress)
                elapsed=clock()-a
                assert {o['path'] for o in out}==added and len(out)==len(added)
                assert sum(o['size'] for o in out)==size
                return out,elapsed
            def control():
                with tempfile.TemporaryDirectory(dir=work) as scratch:
                    out,elapsed=rewrite(Path(scratch),None)
                    return out,elapsed
            # On resume regenerate only the local inputs for compaction 4.
            if job<=len(rows):
                rewrite(outputs,None)
                source.update({sha(p):outputs/sha(p) for p in added})
                prior=open_root(w,t,target,live,namespace='staged')
                last=reader(w,t,target,live,cache=cache,namespace='staged')
                last.lookup(key)
                continue
            expected=oracle(layouts[job],keys)
            if job%2:normal,unchanged=control()
            with Capture(build) as cap:
                uploads=channel(w)
                started=clock()
                out,rewritten=rewrite(outputs,cap)
                order=[f['path'] for f in out]
                a=clock()
                draft,stats=cap.prepare(uploads,t,base,before,retire,order,prior,post)
                folded=clock()-a
                staged=clock()-started
                # Replay the notification only after completion of all puts.
                # Discover the actual committed descriptors again from R2.
                delivery=channel(w)
                receive=channel(w)
                at=clock()
                catalog=OneTable(delivery).load_table()
                pinned=catalog.snapshot_by_id(target.snapshot_id)
                files,proof=finish(delivery,catalog,base,before,pinned,prior,draft,build,post)
                published=clock()-at
                view=reader(receive,catalog,pinned,files,cache=cache,namespace='staged')
                actual=view.lookup(key)
                visible=clock()-at
                assert proof['staged'] and not proof['rebuilt'] and files.keys()==live.keys()
                assert short_masks(actual)==expected[key]
                assert not any(k in delivery.stats() for k in ('file_head','footer','dictionary'))
                # Independent checks are outside the timer. Compare every key
                # list to the previous stand-alone reconstruction, in order.
                verify=channel(w)
                view.w=verify
                for k in keys:assert short_masks(view.lookup(k))==expected[k]
                checked=0
                for p in order:
                    prior_body=(plans/(sha(p)+'.lists')).read_bytes()
                    captured=b''.join(f.read_bytes() for f,_,_,h in cap.segments[p])
                    assert prior_body==captured
                    checked+=len(cap.files[p].split_offsets)
                assert checked==cap.groups==stats['rebuilt']
                if job%2==0:normal,unchanged=control()
                assert normal==out
                source.update({sha(p):outputs/sha(p) for p in added})
                row=dict(job=job,at=now(),bytes=size,checked=checked,files=len(added),
                         baseline=unchanged,rewrite=rewritten,capture=cap.ns,scratch=cap.bytes,
                         local_dictionary=cap.input,pre=staged,fold=folded,post=published,visible=visible,
                         order='AB' if job%2 else 'BA',upload=counts(uploads.stats()),
                         bind=counts(delivery.stats()),read=counts(receive.stats()),verify=counts(verify.stats()),
                         prepare=stats,proof=proof)
                print(job,'control, staged pre, post, visible s',
                      [round(v/1e9,3) for v in (unchanged,staged,published,visible)],row['upload'],row['bind'])
                rows.append(row)
                write(partial,rows)
                prior=view.doc
        write(dest,dict(rows=rows,setup=counts(w.stats()),cache=cache.metrics()))
    step('Compactor handoff verified · exact original files, complete memberships and data-free publication')

if __name__=='__main__':run()
