"""Crash and recovery pilot using live Iceberg commits. No replayed metadata."""
import argparse,secrets
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack
from pathlib import Path
import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq

from common import SHARED,now,write
from ice_catalog import OneTable,SCHEMA,replace,validate_snapshot
from ice_rewrite import encode_and_check
from ice_store import connect,digest,clock
from live_roles import Actor,both,event,stats


def subset():
    p=pq.ParquetFile(SHARED/'data/0000.parquet')
    schema=pa.schema([f.with_metadata({'PARQUET:field_id':str(i)}) for i,f in enumerate(SCHEMA,1)])
    sample=[pa.Table.from_arrays(p.read_row_group(j).slice(0,32768).columns,schema=schema)
            for j in range(4)]
    arrays=[x.column(1).to_numpy() for x in sample]
    new=int(np.setdiff1d(arrays[2],np.concatenate([arrays[j] for j in (0,1,3)]))[0])
    old=int(np.setdiff1d(arrays[0],np.concatenate(arrays[1:]))[0])
    merged=pa.concat_tables([sample[1],sample[2]]).combine_chunks()
    groups=[[g] for g in sample]+[[merged.slice(0,50000),merged.slice(50000)]]
    data=[encode_and_check(block,schema) for block in groups]
    return new,old,dict(zip(map(digest,data),groups,strict=True)),data


def oracle(inventory,groups,key):
    masks={}
    count=total=0
    for path in inventory:
        h=path.split('/')[-1][:-8]
        mask=0
        for i,table in enumerate(groups[h]):
            keep=table.column(1).to_numpy()==key
            n=int(keep.sum())
            count+=n
            if n:mask|=1<<i
            total+=int(table.column(2).to_numpy()[keep].sum())
        if mask:masks[h]=mask
    case=dict(name='pilot',key=key,count=count,total=total)
    return case,masks


def trial(w,*,isolated=True,save=None):
    new,old,groups,data=subset()
    out=dict(at=now(),storage=w.ep.mode,network='one shared host link via local Wrangler',
             files=[len(v) for v in data],samples=4,sample_rows=32768,
             timeline=[],writer=[],readers=[],source='Census subset with an append-only key and a retained key')
    def savepoint(label):
        print(label,flush=True)
        out['timeline'].append(label)
        if save:write(save,out)
    def put(i):
        raw=data[i]
        path=w.root+'/data/'+digest(raw)+'.parquet'
        w.put(path,raw,'rewrite_write')
        return path
    def actor(name):
        return Actor(w,name,isolated=isolated)
    with ExitStack() as stack:
        readers=[stack.enter_context(actor(name)) for name in ('reader-a','reader-b')]
        def publish(pub,i,status,**args):
            result=pub.call(events[i],**args)
            assert result['status']==status,result
            out['writer'].append(dict(event=i,**result))
            savepoint(f'event {i} {status}')
            return result
        def query(seq,key,*,lag=False,full=True,sql=True,roles=None,note=''):
            case,expected=oracle(inv[seq],groups,key)
            request=roles or readers
            replies=both(request,events[seq],case=case,allow_lag=lag,sql=sql,full=full)
            for role,r in zip(request,replies,strict=True):
                seen={h:int(m,16) for h,m in r.pop('matched').items()}
                if lag:
                    assert r['status'] in ('waiting','scan')
                    assert all(actual&seen.get(h,0)==actual for h,actual in expected.items())
                    assert set(seen)<={p.split('/')[-1][:-8] for p in inv[seq]}
                else:
                    assert r['status']=='current' and seen==expected
                r.pop('observed')
                out['readers'].append(dict(role=role.role,key=key,expected=case['count'],note=note,**r))
            savepoint(f's{seq} {note} {case["count"]} matches, {len(replies)} readers')
            return replies
        events,inv={},{}
        def pin(t):
            i=t.current_snapshot().sequence_number
            events[i]=event(t)
            inv[i]=validate_snapshot(t)
            return i
        a,b=put(0),put(1)
        t=OneTable(w).register([a,b])
        assert pin(t)==1
        with actor('publisher') as pub:
            out['kernels']=len({rd.kernel for rd in [*readers,pub]})
            if isolated:assert out['kernels']==3
            publish(pub,1,'published')
            repeated=publish(pub,1,'duplicate')
            assert not any(x.get('PUT') for x in repeated['traffic'].values())
            query(1,new,note='absent before append')
            query(1,old,note='old hit')
            c=put(2)
            t.add_files([c])
            assert pin(t)==2
            # Simulate loss of the notification for s2. Hold an s1 view.
            query(2,new,lag=True,note='missed event')
            d=put(3)
            t.add_files([d])
            assert pin(t)==3
            publish(pub,3,'interrupted-before',fault='before')
        # A real publisher process restart. Abandoned fragments are invisible.
        query(3,new,lag=True,note='interrupted upload, writer offline')
        with actor('publisher') as pub:
            recovered=publish(pub,3,'published')
            assert recovered['recovered']==1 and recovered['build']['hops']==2
            publish(pub,2,'stale')
            publish(pub,3,'duplicate')
            query(3,new,note='recovered from manifests')
            merged=put(4)
            replace(t,[inv[3][b],inv[3][c]],[merged])
            assert pin(t)==4
            query(4,new,lag=True,note='compaction pending')
            with ThreadPoolExecutor(max_workers=1) as pool:
                building=pool.submit(pub.call,events[4],fault='after')
                before=clock()
                query(1,old,note='old pin during publish')
                lost=building.result()
                assert lost['status']=='interrupted-after'
                out['writer'].append(dict(event=4,**lost))
                out['old_pin_run_ns']=clock()-before
        query(4,new,note='lost acknowledgement, publisher offline')
        with actor('publisher') as pub:
            adopted=publish(pub,4,'restored')
            assert not any(x.get('PUT') for x in adopted['traffic'].values())
        readers[1].close()
        readers[1]=stack.enter_context(actor('reader-b'))
        cold=query(4,new,note='reader B restarted, publisher offline')
        assert cold[1]['index'] and not cold[0]['index']
        warm=query(4,new,sql=False,full=False,note='warm repeat')
        assert all(not r['index'] for r in warm)
        query(3,new,note='pre-compaction pin with publisher offline')
        query(4,old,note='retained file with publisher offline')
    out.update(producer=stats(w),finished=now())
    savepoint('passed all checkpoints')
    return out


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--r2',action='store_true')
    p.add_argument('--one-vm',action='store_true')
    p.add_argument('--save',type=Path,required=True)
    args=p.parse_args()
    if args.save.exists():raise FileExistsError(args.save)
    with connect(secrets.token_hex(8),local=not args.r2) as (w,_):
        trial(w,isolated=not args.one_vm,save=args.save)


if __name__=='__main__':main()
