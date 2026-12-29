"""Optimistic page-skipping bounds using true row ranges on the primary layout.

All numbers are candidate encoded bytes. No statement about physical reads.
The model charges the whole dictionary of each selected chunk and assumes
the exact matching row coordinates are available without I/O.
"""
import csv,hashlib,struct
import numpy as np
import pyarrow.parquet as pq
from live import WORK,RESULTS,write
from prepare import TARGET,COLS,GROUP
from pages import header
from workload import LABELS

def run():
    movies=np.load(WORK/'movie_id.npy',mmap_mode='r')
    keys=np.unique(movies)
    part=np.empty((len(keys),256),dtype='u1')
    buckets=np.zeros_like(part)
    sizes=[];fixed=[];n=0
    for path in sorted((TARGET/'u32').glob('*.parquet')):
        meta=pq.ParquetFile(path).metadata
        with path.open('rb') as fp:
            for j in range(meta.num_row_groups):
                row=meta.row_group(j)
                lengths=[];record=[];dicts=[]
                for c in range(4):
                    meta_c=row.column(c)
                    offset=meta_c.dictionary_page_offset
                    end=offset+meta_c.total_compressed_size
                    fp.seek(offset)
                    h=header(fp);assert h[1]==2
                    fp.seek(h[3],1)
                    dicts.append(fp.tell()-offset)
                    spans=[];counts=[]
                    while fp.tell()<end:
                        start=fp.tell()
                        h=header(fp);assert h[1]==0
                        counts.append(h[5][1])
                        fp.seek(h[3],1);spans.append(fp.tell()-start)
                    assert fp.tell()==end and len(counts)<=8
                    if lengths:assert lengths==counts
                    lengths=counts
                    record.append(spans)
                sizes.append(record);fixed.append(dicts)
                pos=n*GROUP
                part[:,n]=0
                remaining=sum(lengths)
                for i,r in enumerate(lengths):
                    slots=np.searchsorted(keys,np.unique(movies[pos:pos+r]))
                    bucket=8*(remaining-1)//sum(lengths)
                    buckets[slots,n]|=1<<bucket
                    remaining-=r
                    part[slots,n]|=1<<i;pos+=r
                assert pos==min(len(movies),GROUP*(n+1))
                n+=1
    sizes=np.asarray(sizes,dtype=np.int64)
    fixed=np.asarray(fixed,dtype=np.int64)
    width=sizes.shape[-1];assert n==256
    levels=1<<np.arange(width)
    distinct=int(np.count_nonzero(part))
    assert np.array_equal(part!=0,buckets!=0)
    # Independently derive every expected posting from input coordinates.
    # File boundaries differ, page layouts must be checked before reuse.
    counts=np.count_nonzero(buckets,axis=1)
    records=np.zeros(len(keys),dtype=[('key','<i4'),('offset','<u4'),('groups','u1',32)])
    records['key']=keys
    records['offset']=np.cumsum(counts)-counts
    records['groups']=np.packbits(buckets>0,axis=1,bitorder='little')
    packed=struct.pack('<4sIII',b'ZDP1',n,records.itemsize,len(keys))+records.tobytes()+buckets[buckets!=0].tobytes()
    source=hashlib.sha256(packed).hexdigest()
    file=packed+struct.pack('<H',8)*32
    digest=hashlib.sha256(file).hexdigest()
    path=TARGET/'audit'/'g256'
    (path/'postings.sha256').write_text(source+'  postings.zdp\n')
    (path/'u32.page.sha256').write_text(digest+'  u32.zdi.zdp\n')
    out=dict(group_hits=distinct,per_group=width,groups=n,dense_bytes=16+len(keys)*(4+32*width),
        # Group table plus 4-byte offsets and one mask per present group.
        sparse_estimate=16+len(keys)*(4+32+4)+distinct,budget=0.05*sum(p.stat().st_size for p in (TARGET/'u32').glob('*.parquet')))
    out.update(page_bytes=len(file),sha256=digest,posting_sha256=source,
               keys_in_buckets=int(np.unpackbits(buckets).sum()))
    print(out)
    for split in ('dev','hold'):
        data={f:[] for f in LABELS}
        with (TARGET/f'{split}.tsv').open() as f:
            for q,fam,frame,pred in csv.reader(f,delimiter='\t'):
                if frame=='-':continue
                selected=np.zeros(n,dtype='u1')
                for k in map(int,frame.split(',')):
                    t=np.searchsorted(keys,k)
                    if t<len(keys) and keys[t]==k:selected|=part[t]
                mask=selected[:,None]&levels>0
                if not mask.any():continue
                cols=[i for i,c in enumerate(COLS) if c=='rating_x2' or c in pred]
                needed=mask.any(axis=1)
                have=fixed[needed][:,cols].sum()
                all_g=have+sizes[needed][:,cols,:].sum()
                pages=have+(sizes[:,cols,:]*mask[:,None,:]).sum()
                data[fam].append([needed.sum(),mask.sum(),all_g,pages,have])
        out[split]={k:dict(zip(['selected_groups','selected_pages','group_bytes','page_bytes','dictionary_bytes'],np.mean(v,axis=0).tolist()))
                    for k,v in data.items() if v}
    for k,v in out['dev'].items():
        print(k, round(v['group_bytes']/v['page_bytes'],3),'encoded ratio',round(v['selected_pages']/(v['selected_groups']*width),3),'page fraction')
    write(RESULTS/'page-cost.json',out)
if __name__=='__main__':run()
