"""Snapshot replay fixtures. All real expected totals derive from source CSV arrays."""
from collections import OrderedDict
import hashlib
import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
from prepare import TARGET, GROUP, N, COLS, digest
from live import WORK,write

def inputs():
    dest=TARGET/'replay';dest.mkdir(exist_ok=True)
    src=[f'u32/{i:03}.parquet' for i in range(32)]
    joined='replay/compacted.parquet'
    pq.write_table(pa.concat_tables([pq.read_table(TARGET/src[i]) for i in [0,31]]),TARGET/joined,
                   row_group_size=GROUP,compression="snappy")
    u,m,x,t=(np.load(WORK/(c+".npy"),mmap_mode="r") for c in COLS)
    boundaries=[slice(i*GROUP*8,min((i+1)*GROUP*8,N)) for i in range(32)]
    n=int(m.max())+1
    by=[np.bincount(m[b],minlength=n) for b in boundaries]
    all_k=np.bincount(m)
    def only(i):
        a=np.flatnonzero((by[i]>0)&(by[i]==all_k))
        return next(int(k) for k in a if int(hashlib.sha256(f"42/movie/{k}".encode()).hexdigest(),16)%5!=0)
    a,b,c,d=(only(i) for i in (0,1,12,31))
    shared=int(np.flatnonzero((by[0]>0)&(by[12]>0)&(by[31]>0))[0])
    specs=[("rare",v) for v in [a,b,c,d,shared,n+1]]+[("union",v) for v in [(a,b),(d,c),(d,shared)]]
    # Expected results for each immutable component, kept outside the timed program.
    totals={}
    for i,sl in enumerate(boundaries):
        part={}
        for j,(f,k) in enumerate(specs):
            key=f+f'{j:03}'
            mask=np.isin(m[sl],k)
            part[key]=(int(mask.sum()),int(x[sl][mask].sum()))
        part['either000']=(int(((m[sl]==d)|(u[sl]==1)).sum()),int(x[sl][(m[sl]==d)|(u[sl]==1)].sum()))
        part['total000']=(len(x[sl]),int(x[sl].sum()))
        totals[src[i]]=part
    totals[joined]={q:tuple(map(sum,zip(totals[src[0]][q],totals[src[31]][q]))) for q in totals[src[0]]}
    def write_tsv(name,frames):
        (dest/f'{name}.tsv').write_text(''.join('\t'.join(frame)+'\n' for frame in frames))
    queries=[]
    for j,(f,key) in enumerate(specs):
        keys=','.join(map(str,key)) if f=='union' else str(key)
        pred=f"movie_id IN ({keys})" if f=='union' else f"movie_id = {keys}"
        queries.append([f+f'{j:03}',f,keys,pred])
    write_tsv('daily',queries+[["either000","either","-",f"movie_id = {d} OR user_id = 1"],["total000","total","-","-"]])
    snapshots=dict(initial=src[:31],append=src,compact=src[1:31]+[joined],drop=src[2:31]+[joined],
                   reorder=[joined,*reversed(src[2:31]),joined])
    for name,vals in [('a',[1,None,-8,0]),('b',[None,None,8]),('c',[8,-8,None,7]),('d',[None,None])]:
        table=pa.table({'movie_id':pa.array(vals,pa.int32()),'rating_x2':pa.array([None if i==0 else 2*i for i in range(len(vals))],pa.int32())})
        path=f"replay/{name}.parquet"
        pq.write_table(table,TARGET/path,row_group_size=2,compression="snappy")
        part={}
        for j,k in enumerate([1,-8,0,7,8,9,None]):
            matching=[i for i,v in enumerate(vals) if v==k]
            part[f"user{j:03}"]=(len(matching),sum(i*2 for i in matching),sum(i>0 for i in matching))
        totals[path]=part
    write_tsv('nulls',[[f"user{j:03}",'user',str(k) if k is not None else '-',
         f"movie_id = {k}" if k is not None else "movie_id IS NULL"] for j,k in enumerate([1,-8,0,7,8,9,None])])
    snapshots.update(first=['replay/a.parquet','replay/b.parquet','replay/d.parquet'],
        second=['replay/c.parquet','replay/b.parquet','replay/d.parquet','replay/c.parquet'])
    hashes={p:digest(TARGET/p) for p in totals}
    expected={}
    for tag,live in snapshots.items():
        (dest/(tag+'.list')).write_text(''.join(f"{hashes[p]}  {p}\n" for p in live))
        (dest/(tag+'.list.spans')).write_text(''.join(f"{pq.ParquetFile(TARGET/p).num_row_groups}\n" for p in live))
        expected[tag]={}
        for q in totals[live[0]]:
            count,s,*defined=map(sum,zip(*(totals[p][q] for p in live)))
            expected[tag][q]=f"{count},{s}" if count and (not defined or defined[0]) else f"{count},NULL"
    write(WORK/'replay-answers.json',expected)
    write(WORK/'replay-members.json',dict(files=snapshots,
          nonempty={p:[q for q,value in part.items() if value[0]>0] for p,part in totals.items()}))
if __name__=='__main__':inputs()
