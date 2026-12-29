"""Offline physical cost model for our pinned writer. Refuse unexpected headers."""
from collections import Counter
import csv
import numpy as np
import pyarrow.parquet as pq
from prepare import TARGET,COLS
from live import RESULTS,write
from workload import LABELS

def header(f):
    # Compact Thrift with delta-coded field ids. The generated page headers
    # use integers, string statistics, booleans and nested structs only.
    def byte():
        return f.read(1)[0]
    def natural():
        n=0
        for shift in range(0,70,7):
            b=byte()
            n|=(b&127)<<shift
            if b<128:return n
        raise ValueError('long varint')
    def integer():
        n=natural()
        return (n>>1)^-(n&1)
    i=0;fields={}
    while code:=byte():
        i=i+(code>>4) if code>>4 else integer()
        kind=code&15
        if kind==12:v=header(f)
        elif kind in (4,5,6):v=integer()
        elif kind in (1,2):v=kind==1
        elif kind==8:v=f.read(natural())
        else:raise ValueError(kind)
        fields[i]=v
    return fields
def inspect(path):
    p=pq.ParquetFile(path)
    with path.open('rb') as f:
        for j in range(p.num_row_groups):
            row=p.metadata.row_group(j)
            data=[]
            for c in range(len(COLS)):
                chunk=row.column(c)
                assert chunk.compression=='SNAPPY'
                offset=chunk.dictionary_page_offset or chunk.data_page_offset
                end=offset+chunk.total_compressed_size
                f.seek(offset)
                rows,pages,dictionaries=0,0,0
                while f.tell()<end:
                    h=header(f)
                    assert h[3]>0
                    if h[1]==0:rows+=h[5][1];pages+=1
                    elif h[1]==3:rows+=h[8][1];pages+=1
                    else:assert h[1]==2;dictionaries+=1
                    f.seek(h[3],1)
                assert f.tell()==end and rows==row.num_rows
                data.append((chunk.total_compressed_size,pages,dictionaries))
            movies=np.unique(p.read_row_group(j,columns=['movie_id'])['movie_id'].to_numpy())
            yield movies,data

def run(layout):
    parts=list(sorted((TARGET/layout).glob('*.parquet')))
    observed=[r for part in parts for r in inspect(part)]
    assert len(observed)==256
    profile=np.array([r for _,r in observed])
    keys=[k for k,_ in observed]
    dist={col:dict(data=dict(Counter(map(int,profile[:,c,1]))),dictionaries=int(profile[:,c,2].sum()),
                    bytes=int(profile[:,c,0].sum())) for c,col in enumerate(COLS)}
    out=dict(columns=dist,files=len(parts),groups=256)
    print(layout,[(c,row['data']) for c,row in dist.items()],flush=True)
    for split in ['dev','hold']:
        sample={f:[] for f in LABELS}
        with (TARGET/(split+'.tsv')).open() as fp:
            for q,f,frm,p in csv.reader(fp,delimiter='\t'):
                movies=list(map(int,frm.split(','))) if frm!='-' else []
                match=np.array([any(k in v for k in movies) for v in keys])
                # Misses, no supported term and empty lists all fall back.
                if not match.any():match[:]=True
                file=np.repeat(match.reshape(len(parts),-1).any(axis=1),256//len(parts))
                cols=[i for i,c in enumerate(COLS) if c in p or c=='rating_x2']
                # Compressed candidate chunks before any per-engine skipping.
                b=profile[:,cols,0].sum(axis=1)
                sample[f].append([b.sum(),b[file].sum(),b[match].sum(),file.sum(),match.sum()])
        out[split]={f:dict(zip(['all_bytes','file_bytes','group_bytes','file_groups','match_groups'],np.mean(v,axis=0).tolist())) for f,v in sample.items()}
    return out
if __name__=='__main__':write(RESULTS/'storage.json',{k:run(k) for k in ['u32','u1','u128','m32']})
