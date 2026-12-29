"""Simulate a writer handing its unsorted dictionary to the ZeroLang ingester.

The original files have already been encoded. Construct the input fixture
from their physical dictionaries and report that cost outside the tests.
No reference membership list supplies key values to this channel.
"""
from struct import pack
from statistics import median
from time import perf_counter
import os
import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
from common import RESULT,SHARED,manifest,record,report,now,step
from dictionary import page,spans
from fetch import digest
from remote_data import Part

def prepare():
    if (RESULT/'producer.json').exists():raise FileExistsError('producer')
    l=manifest()
    rows=[]
    counts=[]
    source_cursor=0
    codec=pa.Codec('snappy')
    name=SHARED/'dict-frames'
    temp=name.with_suffix('.tmp')
    start=perf_counter()
    with temp.open('wb') as out,(SHARED/'frames').open('rb') as original:
        for i,f in enumerate(l['files']):
            path=SHARED/'data'/f['name']
            assert digest(path)==f['sha']
            meta=pq.ParquetFile(path).metadata
            groups=l['groups'][f['first']:f['first']+f['groups']]
            full=[Part(i,g['lo'],g['lo']+g['feature_bytes'],b'') for g in groups]
            with path.open('rb') as fp:
                fp.seek(-meta.serialized_size-8,os.SEEK_END)
                intervals=spans(fp.read(),full,f['bytes'])
                for j,g in enumerate(groups):
                    ordered=False
                    encoded=0
                    if intervals:
                        lo,hi=intervals[j]
                        fp.seek(lo)
                        encoded=hi-lo
                        n,raw=page(fp.read(encoded))
                        body=codec.decompress(raw,4*n,asbytes=True)
                        a=np.frombuffer(body,dtype='<i4')
                        assert len(a)==n and 0<=a.min() and a.max()<l['input']['features']
                        ordered=bool((a[1:]>a[:-1]).all())
                        # Do not sort, deduplicate or look up reference keys.
                        out.write(pack('<II',n,0));out.write(body)
                    else:
                        n=g['rows']
                        frame=os.pread(original.fileno(),8+4*n,source_cursor)
                        assert len(frame)==8+4*n and frame[:8]==pack('<II',n,0)
                        out.write(frame)
                    counts.append(n)
                    rows.append(dict(n=n,span=encoded,sorted=ordered))
                    source_cursor+=8+4*g['rows']
            if i%10==0:step(f'Checking original writer dictionaries · {i+1}/{len(l["files"])}')
    os.replace(temp,name)
    sizes=SHARED/'dict-sizes'
    sizes.write_text(f"{len(rows)} {len(l['files'])}\n"+''.join(f"{n} {g['index_bytes']-4}\n"
                     for n,g in zip(counts,l['groups'],strict=True)))
    result=dict(rows=rows,sha=digest(name),meta=digest(sizes),bytes=name.stat().st_size,
                full_bytes=source_cursor,seconds=round(perf_counter()-start,4),finished=now())
    result['summary']=audit(l,result)
    record('producer',result)
    report('producer',result['summary'])
    print(result['summary'],flush=True)
    step('')

def audit(l,d):
    groups=l['groups']
    start=l['jobs']['bulk']['first_group']
    assert len(bytes.fromhex(d['sha']))==len(bytes.fromhex(d['meta']))==32
    assert sum(8+4*g['rows'] for g in groups)==d['full_bytes']
    assert sum(8+4*r['n'] for r in d['rows'])==d['bytes']
    for g,row in zip(groups,d['rows'],strict=True):
        assert 0<row['n']<=1048576
        if row['span']:assert row['span']<g['feature_bytes'] and row['n']<=131072
        else:assert row['n']==g['rows']
    changed=d['rows'][start:]
    return dict(groups=len(changed),eligible=sum(int(r['span']>0) for r in changed),
                unsorted=sum(int(r['span']>0 and not r['sorted']) for r in changed),
                keys=sum(r['n'] for r in changed),bytes=sum(8+4*r['n'] for r in changed),
                rows=sum(8+4*g['rows'] for g in groups[start:]),seconds=d['seconds'])

def pair(l,regular):
    from paired import order
    from pipeline import check_vectors
    from guest import server
    from time import perf_counter_ns as clock
    if (RESULT/'producer-paired.json').exists():raise FileExistsError('producer-paired')
    rows=[]
    step('Matched producer inputs · checking the original unsorted dictionaries')
    with server(l,cache=True,encoder=True) as other:
        other.begin_stream()
        for j,(i,reverse) in enumerate(order(l)):
            f=l['files'][i]
            result=[]
            for method in (reverse,1-reverse):
                reader=other if method else regular
                reader.pin(0)
                begin=clock()
                raw,guest=reader.create(i)
                check_vectors(raw,i,f,l)
                elapsed=clock()-begin
                result.append(dict(id=i,encoder=bool(method),elapsed=elapsed,guest=guest,bytes=len(raw)))
            rows.append(result)
            step(f'Matched producer inputs · {j+1} of 16 pairs')
    data=dict(rows=rows,finished=now())
    data['summary']=check_pair(l,data)
    record('producer-paired',data)
    report('producerPair',data['summary'])
    print(data['summary'],flush=True)

def check_pair(l,d):
    from paired import order
    wall=[];inside=[]
    for (index,reverse),pair in zip(order(l),d['rows'],strict=True):
        for (which,row) in zip((reverse,1-reverse),pair,strict=True):
            assert row['id']==index and row['encoder']==bool(which)
            assert row['bytes']==l['files'][index]['index_bytes'] and row['elapsed']>0 and row['guest']>0
        wall.append(pair[reverse]['elapsed']/pair[1-reverse]['elapsed'])
        inside.append(pair[reverse]['guest']/pair[1-reverse]['guest'])
    return dict(pairs=len(wall),wins=sum(t>1 for t in wall),ratio=round(median(wall),3),
                guest=round(median(inside),3),low=round(min(wall),3),high=round(max(wall),3))

if __name__=='__main__':prepare()
