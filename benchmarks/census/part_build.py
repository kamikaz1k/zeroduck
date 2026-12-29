"""Replay pinned Iceberg notifications. Only new immutable index objects change."""
from common import WORK,manifest,read,write,now,step
from guard_baseline import inputs
from guard_private import channel,oracle,short_masks
from ice_store import connect,clock
from ice_study import init
from ice_guest import guest,page_session
from ice_catalog import OneTable
from ice_cache import PageCache
from ice_parts import DirectoryCache,PartitionReader,delta,reconcile,open_directory
from ice_sql import mask
from planning import payload
from ice_audit import counts
import argparse

HOME=WORK/'partitions'

def table_at(w,seq):
    t=OneTable(w).load_table()
    chain={s.sequence_number:s for s in t.metadata.snapshots}
    if sorted(chain)!=[1,2,3,4,5]:raise ValueError('expected retained Iceberg history')
    return t,chain[seq]

def check(answer,layout,truth):
    actual=short_masks(answer.masks)
    if actual!={k:v for k,v in truth.items() if v}:
        raise ValueError('routed masks do not match independent list oracle')
    assert set(answer.files)==set(answer.masks)
    bits=mask(layout,truth,allow_empty=True)
    p=payload(layout,bits) if bits else dict(files=0,bytes=0,groups=0,gets=0)
    assert p['files']==len(actual)
    return p

def run(n=32,packed=False):
    path=HOME/(('pack' if packed else 'build')+str(n)+'.json')
    if path.exists():raise FileExistsError(path)
    partial=path.with_suffix('.partial.json')
    rows=read(partial,[])
    _,layouts=inputs()
    case=next(x for x in manifest()['cases'] if x['name']=='low')
    key=case['key']
    step('Preparing independent mask checks from the five original layouts')
    truth=[oracle(l,[key])[key] for l in layouts]
    with connect(init()) as (w,_),guest('build') as engine,guest('post') as post,page_session() as proc:
        base=prior=None
        cache=DirectoryCache(PageCache(proc))
        for seq,layout in enumerate(layouts,1):
            step(f'Partitioned R2 index · snapshot {seq} of 5 · discover changed files and publish directories')
            if seq<=len(rows):
                # Recreate the same pinned warm reader for a resumed trial.
                t,base=table_at(w,seq)
                prior=open_directory(w,t,base,n,packed=packed)
                check(PartitionReader.open(w,t,base,cache,n=n,packed=packed).lookup(key),layout,truth[seq-1])
                continue
            ch=channel(w)
            start=clock()
            t,s=table_at(ch,seq)
            plus,minus,hops=delta(t,base,s)
            found=clock()
            amount=sum(f.file_size_in_bytes for f in plus.values())
            total=sum(len(f.split_offsets) for f in plus.values())
            last=0
            def progress(done):
                nonlocal last
                if done>=last+384 or (done==total and done>last):
                    step(f'Partitioned R2 index · snapshot {seq} · {done:,} of {total:,} replacement groups')
                    last=done
            doc,report=reconcile(ch,t,s,n,plus,minus,prior,post,engine=engine,progress=progress,
                                 packed_layout=packed)
            put=clock()
            assert total==report['rebuilt'] and report['added']==len(plus)
            # Another client on the same host receives the snapshot ID and
            # uses its prior cache. It does not see the writer's dictionary.
            q=channel(w)
            view=PartitionReader.open(q,t,s,cache,n=n,packed=packed)
            opened=clock()
            match=view.lookup(key)
            ready=clock()
            p=check(match,layout,truth[seq-1])
            confirm=channel(w)
            prior=open_directory(confirm,t,s,n,packed=packed)
            assert doc==prior
            base=s
            stats=ch.stats()
            item=dict(seq=seq,amount=amount,hops=hops,discovery=found-start,publication=put-found,
                      open=opened-put,lookup=ready-opened,visible=ready-start,
                      stats=stats,io=counts(stats),reader=q.stats(),read_io=counts(q.stats()),
                      check_io=counts(confirm.stats()),candidates=len(match.candidates),
                      target=p,at=now(),**report)
            rows.append(item)
            write(partial,rows)
            print('S',seq,'visible',round(item['visible']/1e9,3),'writer',item['io'],'reader',item['read_io'],
                  'dirs',report['changed'],'changed,',report['unchanged'],'stable',flush=True)
        write(path,dict(n=n,rows=rows,resume=counts(w.stats()),directories=cache.metrics(),pages=cache.pages.metrics()))
        step('Verified all five partition roots on R2 with an independent reader')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--parts',type=int,default=32)
    p.add_argument('--packed',action='store_true')
    args=p.parse_args()
    run(args.parts,args.packed)
