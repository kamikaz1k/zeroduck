"""A second real key distribution, with every MovieLens 32M rating.

No source or row payload leaves local storage. Remap the existing local
columns to the three integer field names of the Census test schema. Verify
every selected group and each SQL result using the retained source arrays.
"""
from contextlib import ExitStack
from pathlib import Path
import argparse,secrets
import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq

from common import live,manifest,now,write
from guest import server
from ice_catalog import OneTable,SCHEMA,validate_snapshot
from ice_guest import guest,page_session
from ice_limits import DEFAULT
from ice_lists import attach,build
from ice_parts import DirectoryCache,PartitionReader,Writer
from ice_sql import selective
from ice_store import clock,connect,digest
from live_roles import stats,total
from native_reader import native
from native_pipe import relay
from native_study import statement,expected

ROWS=32_000_204
GROUP=65_536
PER_FILE=6


def source():
    arrays=[np.load(live.WORK/(k+'.npy'),mmap_mode='r') for k in ('user_id','movie_id','rating_x2')]
    if any(len(a)!=ROWS or a.dtype!=np.int32 for a in arrays):raise ValueError('wrong sample')
    _,movies,ratings=arrays
    counts=np.bincount(movies)
    keys=np.flatnonzero(counts)
    ranked=keys[np.argsort(counts[keys],kind='stable')]
    cases=[]
    for rank in [0,50,95,100,None]:
        k=int(ranked[(len(ranked)-1)*rank//100]) if rank is not None else len(counts)
        hits=np.flatnonzero(movies==k)
        cases.append(dict(key=k,name='rank-'+str(rank) if rank is not None else 'absent',
                          count=len(hits),total=int(ratings[hits].sum()),groups=np.unique(hits//GROUP).tolist()))
    return arrays,cases,len(keys)


def run(w,path,*,regional=False):
    arrays,cases,unique=source()
    out=dict(at=now(),scope='MovieLens 32M, local binding only, source arrays in user order',
             rows=ROWS,movies=unique,group=GROUP,per_file=PER_FILE,cases=[],partitions=4)
    if regional:
        out.update(layout='regional',partitions=32)
    original=[]
    start=clock()
    for a in range(0,ROWS,GROUP*PER_FILE):
        t=pa.Table.from_arrays([pa.array(x[a:a+GROUP*PER_FILE]) for x in arrays],schema=SCHEMA)
        buf=pa.BufferOutputStream()
        pq.write_table(t,buf,row_group_size=GROUP,use_dictionary=True,compression='snappy',
                       dictionary_pagesize_limit=1<<20)
        data=buf.getvalue().to_pybytes()
        assert pq.read_table(pa.BufferReader(data)).equals(t)
        filename=w.root+'/data/'+digest(data)+'.parquet'
        w.put(filename,data,'local_output')
        original.append(filename)
    t=OneTable(w).register(original)
    snap=t.current_snapshot()
    inv=validate_snapshot(t)
    assert set(original)==set(inv)
    out.update(files=len(inv),bytes=sum(f.file_size_in_bytes for f in inv.values()),
               groups=sum(len(f.split_offsets) for f in inv.values()),setup_ns=clock()-start)
    print(now(),out['files'],'files verified',flush=True)
    with ExitStack() as stack:
        worker=stack.enter_context(guest('build'))
        fold=stack.enter_context(guest('post'))
        proc=stack.enter_context(page_session())
        db=stack.enter_context(server(manifest()))
        cache=DirectoryCache.for_guest(proc)
        stack.callback(cache.pages.close)
        pipe=stack.enter_context(relay())
        wr=Writer(w,worker,fold,packed=True,n=out['partitions'])
        w.data.clear()
        base=wr(t,snap)
        out['base']=dict(metrics=base,io=total(stats(w)))
        w.data.clear()
        ref,m=build(w,t,snap,wr.n,wr.prior,fold,regional=regional)
        assert 'dictionary' not in w.stats()
        out['repack']=dict(metrics=m,io=total(stats(w)))
        print(now(),'repacked',m,flush=True)
        for c in cases:
            masks={}
            for j in c['groups']:
                p=original[j//PER_FILE]
                masks[p]=masks.get(p,0)|(1<<(j%PER_FILE))
            cache.clear()
            v=PartitionReader.open(w,t,snap,cache,n=wr.n,packed=True)
            classic=v.lookup(c['key'])
            assert classic.masks==masks
            cache.clear()
            attach(v,wr.prior,ref,force=True)
            w.data.clear()
            hit=v.lookup(c['key'])
            assert hit.masks==masks
            charges=total(stats(w))
            assert hit.reads==charges['GET']<=DEFAULT.index_reads
            assert hit.size==charges['rx']<=DEFAULT.index_bytes
            assert not v.lookup(c['key']).reads
            w.data.clear()
            selected=hit.query(w,db,snap,c)
            w.data.clear()
            scan=selective(w,db,snap,inv,c,{},'scan')
            w.data.clear()
            result,query=native(v,t,snap,statement(c['key']),pipe=pipe)
            assert result['answer']==expected(c) and query.masks==masks
            assert result['data_bytes']==selected['volume']<=scan['volume']
            assert result['data_gets']==selected['gets']
            w.data.clear()
            again,repeat=native(v,t,snap,statement(c['key']),pipe=pipe)
            assert again['answer']==result['answer'] and repeat.masks==masks
            assert not again['index_gets'] and not again['index_bytes']
            assert not set(w.stats())-{'file_head','header','footer','query'}
            assert again['data_bytes']==result['data_bytes']
            def summary(row):return {k:row[k] for k in ('sql','volume','gets','groups','files')}
            out['cases'].append(dict(case=c['name'],hits=c['count'],groups=len(c['groups']),files=len(masks),
                repeated_reads=0,matching_slots=sum(m.bit_count() for m in hit.masks.values()),
                index=charges,lists=v.lists.metrics,selected=summary(selected),scan=summary(scan),native=result,
                native_repeat=again))
            print(now(),c['name'],len(c['groups']),'groups and all SQL answers agree',flush=True)
            write(path,out)
    out['finished']=now()
    write(path,out)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--save',type=Path,required=True)
    p.add_argument('--regional',action='store_true')
    a=p.parse_args()
    if a.save.exists():raise FileExistsError(a.save)
    with connect(secrets.token_hex(8),local=True) as (w,_):run(w,a.save,regional=a.regional)
