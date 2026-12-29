"""Exercise one to four missed notifications on R2, without a full listing.

The reference uses separate, frozen inventories, never the Iceberg delta.
These are measured index reads and independently calculated Parquet plans.
Only part_sql.py issues Parquet data requests or reports SQL time.
"""
from common import step,manifest,write,now
from guard_baseline import inputs
from guard_private import channel,oracle,short_masks
from ice_audit import counts
from ice_cache import PageCache
from ice_guest import page_session
from ice_parts import PartitionReader,DirectoryCache
from ice_store import clock,connect
from ice_study import init
from ice_sql import mask
from planning import payload
from part_build import HOME,table_at

def run(n=32):
    dest=HOME/f'pending{n}.json'
    if dest.exists():raise FileExistsError(dest)
    _,layouts=inputs()
    cases=manifest()['cases']
    keys=[c['key'] for c in cases]
    truth=[oracle(l,keys) for l in layouts]
    rows=[]
    with connect(init()) as (w,_),page_session() as proc:
        cache=DirectoryCache(PageCache(proc))
        for base in range(1,5):
            prev={f['path'] for f in layouts[base-1]['files']}
            for target in range(base+1,6):
                step(f'R2 · independent reader catching up from snapshot {base} to {target}')
                layout=layouts[target-1]
                added={f['path'] for f in layout['files']}-prev
                dropped=prev-{f['path'] for f in layout['files']}
                cache.clear()
                q=channel(w)
                begin=clock()
                t,s=table_at(q,target)
                original=next(snap for snap in t.metadata.snapshots if snap.sequence_number==base)
                v=PartitionReader.open(q,t,original,cache,n=n,packed=True)
                opened=clock()
                waiting=v.follow(t,s)
                ready=clock()
                assert waiting.hops==target-base
                assert set(short_masks(waiting.added))==added
                assert set(short_masks(waiting.removed))==dropped
                r=dict(base=base,target=target,hops=waiting.hops,added=len(added),dropped=len(dropped),
                       open=opened-begin,discovery=ready-opened,setup=counts(q.stats()),cases={})
                for case in cases:
                    key=case['key']
                    v.w=channel(w)
                    start=clock()
                    item=waiting.lookup(key)
                    elapsed=clock()-start
                    assert item.snapshot==s.snapshot_id and item.coverage=='waiting'
                    current=truth[target-1][key]
                    wanted={f['path']:(1<<f['groups'])-1 if f['path'] in added else current[f['path']]
                            for f in layout['files']}
                    assert short_masks(item.masks)=={p:m for p,m in wanted.items() if m}
                    assert item.files.keys()==item.masks.keys()
                    assert all((current[p]&m)==current[p] for p,m in wanted.items())
                    def plan(m):
                        return payload(layout,mask(layout,m,allow_empty=True)) if any(m.values()) else dict(
                            gets=0,bytes=0,groups=0,files=0)
                    r['cases'][case['name']]=dict(ns=elapsed,index=counts(v.w.stats()),
                                                 current=plan(current),waiting=plan(wanted))
                rows.append(r)
                print(base,'to',target,'files',len(added),'changed, low bytes',
                      r['cases']['low']['waiting']['bytes'],flush=True)
        write(dest,dict(rows=rows,n=n,at=now()))
    step('All 60 fallback plans matched the pinned live-file reference')

if __name__=='__main__':run()
