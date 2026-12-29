"""Prepare private immutable files, independent key digests and CSV read oracles."""
from hashlib import sha256
import csv, re
import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
from analyze import requests
from prepare import COLS, GROUP, N, TARGET, digest
from workload import CUT
from live import WORK, RESULTS, write

OUT=TARGET/'stream'
Q=requests('dev',4)
BASE, PIECES, BLOCKS, WINDOW=28,16,32,8
STEP=PIECES+1
CYCLE=STEP*BLOCKS

def prepare():
    assert __debug__
    OUT.mkdir(exist_ok=True)
    data={c:np.load(WORK/(c+'.npy'),mmap_mode='r') for c in COLS}
    u,m,x,t=data.values()
    assert np.all((u[1:]>u[:-1])|((u[1:]==u[:-1]) & (m[1:]>m[:-1])))
    assert len(u)==N and (x>0).all()
    parts=[];spans=[];movies=[];manifest=[];verify=[]
    def add(start,end,slot,base=False):
        idx=len(parts)
        if base:
            path=f'u32/{slot:03}.parquet'
        else:
            path=f'stream/{idx-BASE:03}.parquet'
        p=TARGET/path
        a=pa.table({k:v[start:end] for k,v in data.items()})
        if not base:
            pq.write_table(a,p,compression='snappy',use_dictionary=True,
                           write_statistics=True,data_page_version='1.0',row_group_size=GROUP)
        parquet=pq.ParquetFile(p)
        assert parquet.read().equals(a)
        meta=parquet.metadata
        columns=[sum(meta.row_group(i).column(j).total_compressed_size for i in range(meta.num_row_groups)) for j in range(4)]
        keys=np.unique(m[start:end])
        assert len(keys)<=131072
        movies.append(keys)
        packed=b'ZDK1'+keys.astype('<i4',copy=False).tobytes()
        parts.append(dict(slot=slot,rows=end-start,bytes=p.stat().st_size,nkeys=len(keys),columns=columns,
                          footer=meta.serialized_size+8,
                          canary=int(x[start]),key=int(m[start]),sha=sha256(packed).hexdigest()))
        spans.append((start,end))
        manifest.append(f'{slot} {path} {end-start} {u[start]} {m[start]}\n')
        verify.append(f'{digest(p)}  {path}\n')
    for i in range(BASE):add(i*8*GROUP,(i+1)*8*GROUP,i,True)
    for group in range(BLOCKS):
        lo=(BASE*8+group)*GROUP;hi=min(N,lo+GROUP)
        points=[lo+j*(hi-lo)//PIECES for j in range(PIECES+1)]
        for j in range(PIECES):add(points[j],points[j+1],40+j)
        add(lo,hi,32+group%WINDOW)
    assert len(parts)==BASE+CYCLE and hi==N
    # Disjoint base + small files partition the CSV. Each compacted file
    # represents exactly its sixteen constituent files.
    keep=[k for k in range(len(parts)) if k<BASE or (k-BASE)%STEP<PIECES]
    bounds=np.array([spans[k][1] for k in keep])
    assert np.array_equal(np.r_[0,bounds[:-1]], [spans[k][0] for k in keep])
    (OUT/'manifest').write_text(''.join(manifest))
    # Uncompressed column values supplied to the sidecar during a simulated
    # write. No prior deduplication or sort. Include compaction output too.
    with (OUT/'columns').open('wb') as col:
        for begin,end in spans:col.write(m[begin:end].astype('<i4',copy=False).tobytes())
    (OUT/'columns.sha256').write_text(digest(OUT/'columns')+'  stream/columns\n')
    # Same 32M values once, without replay duplication. Boundaries come
    # directly from actual Parquet footer lengths.
    m.astype('<i4',copy=False).tofile(OUT/'column')
    for layout in ('u32','u128','g256'):
        lengths=[]
        for p in sorted((TARGET/('u32' if layout=='g256' else layout)).glob('*.parquet')):
            meta=pq.ParquetFile(p).metadata
            if layout=='g256':lengths.extend(meta.row_group(j).num_rows for j in range(meta.num_row_groups))
            else:lengths.append(meta.num_rows)
        assert sum(lengths)==N and max(lengths)<=1048576 and len(lengths)==int(layout[1:])
        (OUT/(layout+'.sizes')).write_text(''.join(str(l)+'\n' for l in lengths))
    (OUT/'column.sha256').write_text(digest(OUT/'column')+'  stream/column\n')
    (OUT/'check').write_text(''.join(verify))
    stream=''.join('\t'.join((k,*v))+'\n' for k,v in Q.items())
    (OUT/'requests').write_text(stream)
    # Hash the concatenated, self delimited results of one extraction per
    # file. No expected answers or keys are sent to the measured driver.
    ordered=sha256()
    for v in movies:ordered.update(b'ZDK1'+v.astype('<i4',copy=False).tobytes())
    (OUT/'segments.sha256').write_text(ordered.hexdigest()+'  -\n')
    (OUT/'canary.sha256').write_text(sha256((OUT/'manifest').read_bytes()+stream.encode()).hexdigest())
    ans={i:(int(n),0 if s=='NULL' else int(s)) for i,n,s in csv.reader((TARGET/'dev.answers').open(),delimiter='\t')}
    oracle={};membership={}
    def postings(k):
        # Per-key file membership includes compacted versions.
        if k not in membership:
            membership[k]=[int(z) for z,v in enumerate(movies) if k in v]
        return membership[k]
    for d in parts:postings(d['key'])
    for q,(family,keys,pred) in Q.items():
        frame=list(map(int,keys.split(','))) if keys!='-' else []
        user=re.search(r'user_id = (\d+)',pred)
        by_movie=re.search(r'movie_id = (\d+)',pred)
        if family=='total':
            sums=np.add.reduceat(x,np.r_[0,bounds[:-1]],dtype=np.int64)
            count=np.diff(np.r_[0,bounds])
        else:
            if frame:
                mask=(m==frame[0]) if len(frame)==1 else np.isin(m,frame)
            elif family=='either':mask=m==int(by_movie[1])
            else:assert family=='user'
            if family=='since':mask&=t>=CUT
            if user:
                uid=int(user[1])
                if family=='user':mask=u==uid
                elif family=='either':mask|=u==uid
                else:mask&=u==uid
            where=np.flatnonzero(mask)
            bins=np.searchsorted(bounds,where,side='right')
            count=np.bincount(bins,minlength=len(bounds))
            sums=np.bincount(bins,weights=x[where],minlength=len(bounds)).astype('int64')
        assert (count.sum(),sums.sum())==ans[q]
        result=np.zeros((len(parts),2),np.int64)
        result[keep,0]=count
        result[keep,1]=sums
        for i in range(BASE+PIECES,len(parts),STEP):
            result[i]=result[i-PIECES:i].sum(axis=0)
        for k in frame:postings(k)
        oracle[q]=dict(frame=frame,family=family,totals=result.tolist())
    write(WORK/'stream-gold.json',dict(parts=parts,oracle=oracle,membership=membership))
    # Only aggregate, non-identifying metrics leave private storage.
    summary=dict(base_files=BASE,window=WINDOW,files=len(parts),append_files=PIECES*BLOCKS,
                 compactions=BLOCKS,append_rows=int(N-BASE*8*GROUP),queries=len(oracle),
                 base_rows=BASE*8*GROUP,live_min=BASE+WINDOW,live_max=BASE+WINDOW+PIECES,
                 bytes=sum(d['bytes'] for d in parts),segments_sha256=ordered.hexdigest(),
                 manifest_sha256=digest(OUT/'manifest'),requests_sha256=digest(OUT/'requests'),
                 check_sha256=digest(OUT/'check'),decoded_sha256=digest(OUT/'columns'),
                 column_sha256=digest(OUT/'column'))
    print(summary,flush=True)
    write(RESULTS/'stream-input.json',summary)
if __name__=='__main__':prepare()
