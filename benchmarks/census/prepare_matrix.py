"""Stream the pinned public CSR counts into cell-aligned Parquet groups.

Only the host uses HDF5 and Arrow. The group count/sum matrix and hashes
are independent references. No query reads these references to get its answer.
"""
from hashlib import sha256
from time import perf_counter
import struct,os
import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
import h5py

from fetch import RELEASE,DATASET,SIZE,DIGEST,SOURCE,WORK,digest
from common import G,PER_FILE,SHARED,RESULT,ranges,record,step,report,now

SCHEMA=pa.schema([('cell_id',pa.int32()),('feature_id',pa.int32()),('value_count',pa.int32())])
BANDS={'rare':.01,'low':.1,'middle':.5,'broad':.9}

def borders(ptr):
    # Avoid splitting a cell across groups or commit boundaries.
    start=0
    while start<len(ptr)-1:
        end=int(ptr.searchsorted(ptr[start]+G,side='right'))-1
        assert start<end and 0<int(ptr[end]-ptr[start])<=G
        yield start,end
        start=end

def reference(group,features,counts,nkeys,out,keys,refs):
    freq=np.bincount(features,minlength=nkeys)
    value=np.bincount(features,weights=counts,minlength=nkeys)
    assert value.max()<2**32 and (value==np.floor(value)).all()
    out[group,0]=freq
    out[group,1]=value
    assert int(value.sum())==int(counts.sum(dtype=np.int64))
    unique=np.flatnonzero(freq).astype('<i4')
    assert 0<len(unique)<=131072
    raw=b'ZDK1'+unique.tobytes()
    wire=struct.pack('<I',len(raw))+raw
    refs.write(wire)
    keys.write(struct.pack('<II',len(features),0))
    keys.write(features.tobytes())
    return len(wire),sha256(raw).hexdigest()

def positive(g,a,b,ptr,nkeys):
    i,j=int(ptr[a]),int(ptr[b])
    feature=g['indices'][i:j]
    raw=g['data'][i:j]
    assert 0<=feature.min()<=feature.max()<nkeys
    assert np.isfinite(raw).all() and raw.min()>=0 and raw.max()<2**31
    count=raw.astype('<i4',copy=False)
    assert np.array_equal(raw,count)
    cells=np.repeat(np.arange(a,b,dtype='<i4'),np.diff(ptr[a:b+1]))
    if count.min()==0:
        keep=count>0
        cells,feature,count=cells[keep],feature[keep],count[keep]
    feature=feature.astype('<i4',copy=False)
    dif=(feature[1:]<=feature[:-1]) & (cells[1:]==cells[:-1])
    if dif.any():
        # Unsorted CSR rows are fine. Duplicate entries would need a rule.
        edges=np.r_[0,np.where(cells[1:]!=cells[:-1])[0]+1,len(cells)]
        for lo,hi in zip(edges[:-1],edges[1:]):assert len(np.unique(feature[lo:hi]))==hi-lo
    assert len(cells) and len(count)==len(feature)==len(cells)
    return cells,feature,count

def choose(table,jobs):
    presence=table[:,0,:]>0
    hits=presence.sum(axis=0)
    valid=np.flatnonzero(hits>0)
    cut=jobs['bulk']['first_group']
    before=presence[:cut].any(axis=0)
    assert valid.size>10
    def pick(keys,name):
        return min(map(int,keys),key=lambda k:sha256(f'motor/42/{name}/{k}'.encode()).digest())
    selected={}
    for band,quantile in BANDS.items():
        target=np.quantile(hits[valid],quantile,method='nearest')
        pool=valid[hits[valid]==target]
        selected[band]=pick([k for k in pool if k not in selected.values()] or pool,band)
    added=np.flatnonzero(~before & (hits>0))
    if len(added):
        fresh=[k for k in added if k not in selected.values()]
        selected['new']=pick(fresh or added,'new')
    selected['miss']=len(hits)
    totals=table.sum(axis=0,dtype=np.int64)
    cases=[]
    for name,k in selected.items():
        if k==len(hits):cases.append(dict(name=name,key=k,groups=0,files=0,count=0,total=0,first=None));continue
        idx=np.flatnonzero(presence[:,k])
        cases.append(dict(name=name,key=k,groups=int(hits[k]),files=len(np.unique(idx//PER_FILE)),
                          count=int(totals[0,k]),total=int(totals[1,k]),first=int(idx[0])))
    return cases,dict(present=int(len(valid)),new_features=int(len(added)),
        percentiles=[int(x) for x in np.percentile(hits[valid],[0,1,10,25,50,75,90,99,100],method='nearest')])

def prepare():
    if (RESULT/'layout.json').exists():raise RuntimeError('already prepared')
    if not DIGEST or SOURCE.stat().st_size!=SIZE or digest(SOURCE)!=DIGEST:raise ValueError('source hash')
    SHARED.mkdir(parents=True,exist_ok=True)
    data=SHARED/'data'
    data.mkdir(exist_ok=True)
    start=perf_counter()
    step('CELLxGENE · checking row boundaries and raw counts')
    rows=[];files=[];total=0
    with h5py.File(SOURCE,'r',rdcc_nbytes=16<<20) as file:
        layer='raw/X' if 'raw/X' in file else 'X'
        g=file[layer]
        ncells,nkeys=map(int,g.attrs['shape'])
        assert ncells==406187 and 0<nkeys<=131072 and g.attrs['encoding-type']=='csr_matrix'
        ptr=g['indptr'][:].astype('int64')
        assert len(ptr)==ncells+1 and ptr[0]==0 and (np.diff(ptr)>=0).all()
        nstored=int(ptr[-1])
        assert len(g['indices'])==len(g['data'])==nstored
        groups=list(borders(ptr))
        table=np.lib.format.open_memmap(WORK/'totals.npy',mode='w+',shape=(len(groups),2,nkeys),dtype='<u4')
        print('matrix',layer,ncells,nkeys,nstored,'groups',len(groups),flush=True)
        with (SHARED/'frames').open('wb') as keys,(WORK/'vectors.ref').open('wb') as refs:
            for at in range(0,len(groups),PER_FILE):
                name=f'{len(files):04d}.parquet'
                path=data/name
                temp=path.with_suffix('.tmp')
                check=[]
                with pq.ParquetWriter(temp,SCHEMA,compression='snappy',use_dictionary=True,
                        data_page_size=262144,data_page_version='1.0',write_statistics=True) as dest:
                    for j,(a,b) in enumerate(groups[at:at+PER_FILE],at):
                        arrays=positive(g,a,b,ptr,nkeys)
                        cells,features,counts=arrays
                        nv,sha=reference(j,features,counts,nkeys,table,keys,refs)
                        total+=int(counts.sum(dtype=np.int64))
                        block=pa.Table.from_arrays([pa.array(x) for x in arrays],schema=SCHEMA)
                        dest.write_table(block,row_group_size=len(cells))
                        check.append(block)
                        rows.append(dict(rows=len(cells),index_bytes=nv,sha=sha))
                reader=pq.ParquetFile(temp)
                assert len(check)==reader.num_row_groups
                for i,block in enumerate(check):
                    assert reader.read_row_group(i,use_threads=False).equals(block)
                    meta=reader.metadata.row_group(i)
                    def bounds(k):
                        col=meta.column(k)
                        lo=col.dictionary_page_offset if col.has_dictionary_page else col.data_page_offset
                        return lo,lo+col.total_compressed_size
                    lo,middle=bounds(1)
                    start_count,end=bounds(2)
                    assert start_count==middle and end>middle>lo>=4
                    rows[at+i].update(lo=lo,hi=end,feature_bytes=middle-lo)
                size=temp.stat().st_size
                assert size<90_000_000
                os.replace(temp,path)
                files.append(dict(name=name,first=at,groups=len(check),rows=reader.metadata.num_rows,bytes=size,
                    index_bytes=sum(r['index_bytes'] for r in rows[at:]),sha=digest(path)))
                if len(files)%4==1 or len(groups)==len(rows):
                    step(f'CELLxGENE · checked {len(rows):,} of {len(groups):,} groups · {sum(f["bytes"] for f in files)/1e9:.2f} GB')
    table.flush()
    assert int(table[:,0,:].sum())==sum(r['rows'] for r in rows)==sum(f['rows'] for f in files)
    assert int(table[:,1,:].sum())==total
    assert sum(f['index_bytes'] for f in files)==(WORK/'vectors.ref').stat().st_size
    layout=dict(files=files,groups=rows)
    jobs=ranges(layout)
    cases,bands=choose(table,jobs)
    # A sorted group presence array is an independent oracle for all cases.
    arr=table[:,0,:].T
    cart={}
    for c in cases:
        k=c['key']
        bits=np.packbits(arr[k]>0,bitorder='little') if k<len(arr) else bytes((len(rows)+7)//8)
        cart[c['name']]=bytes(bits).hex()
    n=sum(f['rows'] for f in files)
    info=dict(source=DATASET,release=RELEASE,source_sha256=DIGEST,source_bytes=SIZE,layer=layer,
        cells=ncells,features=nkeys,stored=nstored,entries=n,positive_sum=total,
        density=n/(ncells*nkeys),files=len(files),groups=len(rows),groups_per_file=PER_FILE,target=G,
        parquet=sum(f['bytes'] for f in files),projected=sum(r['hi']-r['lo'] for r in rows),
        index_bytes=sum(f['index_bytes'] for f in files),encoder=pa.__version__,numpy=np.__version__,h5py=h5py.__version__,
        distributions=bands,reference=digest(WORK/'vectors.ref'),frames=digest(SHARED/'frames'),
        reference_totals=digest(WORK/'totals.npy'),prepare_s=round(perf_counter()-start,3),prepared=now())
    layout.update(input=info,cases=cases,expected=cart,jobs=jobs)
    (SHARED/'sizes').write_text(f'{len(rows)} {len(files)}\n'+''.join(
        f"{r['rows']} {r['index_bytes']-4}\n" for r in rows))
    (SHARED/'data.list').write_text(''.join(f"{f['sha']}  data/{f['name']}\n" for f in files))
    (SHARED/'vector.sha').write_text(info['reference']+'\n')
    record('layout',layout)
    report('input',dict(info=info,cases=cases,jobs=jobs))
    print(info,jobs,cases,flush=True)
    step('')
if __name__=='__main__':prepare()
