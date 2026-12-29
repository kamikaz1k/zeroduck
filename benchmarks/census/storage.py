"""Private, immutable R2 transport for numeric Census Parquet and membership files."""
from concurrent.futures import ThreadPoolExecutor,as_completed
from contextlib import contextmanager
from hashlib import sha256
from http.client import HTTPException
from struct import Struct
from time import perf_counter_ns,sleep
import argparse,os,subprocess
from common import SHARED,WORK,RESULT,manifest,step,report,write,read,record,now
from fetch import digest
from guest import COMMAND
from r2_private import bridge,request

PREFIX='census-v1/'
SEG=Struct('<4sII32s')
ROOT=Struct('<4sII')
ITEM=Struct('<32s32s')
LIMIT=90000000
FAN=4
def name(h,kind='parquet'):
    assert len(h)==64 and kind in ('parquet','idx')
    return PREFIX+h+'.'+kind

@contextmanager
def remote(local=False):
    bucket='zeroduck-local-test' if local else os.environ['ZERODUCK_R2_BUCKET']
    with bridge(bucket,local=local,census=True) as client:
        yield client

def check_head(ep,key,sha,n):
    status,headers,_=request(ep,'HEAD',key)
    if status==404:return None
    if (status!=200 or headers.get('x-source')!=sha or headers.get('x-storage')!=ep.mode
            or int(headers['x-size'])!=n):raise ValueError(f'wrong object or HEAD status {status}')
    return headers['etag']

def retrieve(ep,key,sha,n,tag=None):
    tag=tag or check_head(ep,key,sha,n)
    assert tag and n<=16000000
    status,h,body=request(ep,'GET',key,extra={'Range':f'bytes=0-{n-1}','If-Match':tag})
    assert status==206 and h['content-range']==f'bytes 0-{n-1}/{n}'
    assert h['etag']==tag and h['x-storage']==ep.mode and h['x-source']==sha
    if len(body)!=n or sha256(body).hexdigest()!=sha:raise ValueError('wrong remote response')
    return body

def send(ep,payload,kind,sha,check=True):
    start=perf_counter_ns()
    key=name(sha,kind)
    assert 0<len(payload)<=LIMIT and sha256(payload).hexdigest()==sha
    status=[];body_bytes=0;heads=0
    for attempt in range(4):
        try:
            if check or attempt:
                heads+=1
                tag=check_head(ep,key,sha,len(payload))
                if tag:
                    return dict(puts=len(status),head=heads,attempted_bytes=body_bytes,bytes=len(payload),
                                ns=perf_counter_ns()-start,reused=not status,attempts=status)
            body_bytes+=len(payload)
            status.append(0)
            code,h,_=request(ep,'PUT',key,payload)
            status[-1]=code
            if code==201:
                assert h['x-source']==sha and h['x-storage']==ep.mode and h['etag']
                return dict(puts=len(status),head=heads,attempted_bytes=body_bytes,bytes=len(payload),
                            ns=perf_counter_ns()-start,reused=False,attempts=status)
            if code not in (429,500,502,503,504,412):raise ValueError(f'PUT status {code}')
        except (OSError,HTTPException):
            if attempt==3:raise
        sleep(2**attempt)
    raise RuntimeError('upload failed after four attempts')

def independently_check(client,object_key,sha):
    ep,wr,env,folder=client
    assert ep.mode=='R2'
    path=folder/'reference'
    subprocess.run([*wr,'r2','object','get',env['ZERODUCK_R2_BUCKET']+'/'+object_key,
        '--remote','--file',str(path)],env=env,cwd=folder,check=True,timeout=240,
        stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    if digest(path)!=sha:raise ValueError('separate Wrangler download failed')
    return path.stat().st_size

def timed_map(label,items,func,count=FAN,progress_file=None):
    results=[None]*len(items)
    origin=perf_counter_ns()
    def run(i):
        begin=perf_counter_ns()-origin
        data=func(i,items[i])
        data.update(id=i,start=begin,done=perf_counter_ns()-origin)
        return data
    with ThreadPoolExecutor(max_workers=count) as pool:
        pending=[pool.submit(run,i) for i in range(len(items))]
        for n,f in enumerate(as_completed(pending),1):
            r=f.result()
            results[r['id']]=r
            if n==1 or n%4==0 or n==len(items):
                size=sum(a['bytes'] for a in results if a)
                step(f'{label} · {n} of {len(items)} · {size/1e9:.2f} GB')
                if progress_file:write(progress_file,results)
    return results

def upload_files():
    data=manifest()
    files=data['files']
    out=RESULT/'admission.json'
    if out.exists():raise FileExistsError(out)
    step('Private R2 · checking existing objects')
    partial=WORK/'upload.partial.json'
    with remote() as client:
        def transfer(i,obj):
            block=(SHARED/'data'/obj['name']).read_bytes()
            assert len(block)==obj['bytes']
            return send(client[0],block,'parquet',obj['sha'])
        rows=timed_map('Private R2 · data',files,transfer,progress_file=partial)
        ref=min(files,key=lambda f:f['bytes'])
        size=independently_check(client,name(ref['sha']),ref['sha'])
        assert size==ref['bytes']
    result=dict(workers=FAN,route='r2',rows=rows,verified_separately=size,finished=now())
    result['summary']=audit_files(data,result)
    record('admission',result)
    report('dataR2',result['summary'])
    partial.unlink(missing_ok=True)
    print(result['summary'])
    step('')

def audit_files(data,result):
    rows=result['rows']
    assert result['route']=='r2' and result['workers']==4
    assert result['verified_separately']==min(f['bytes'] for f in data['files'])
    for i,(row,f) in enumerate(zip(rows,data['files'],strict=True)):
        assert row['id']==i and row['bytes']==f['bytes'] and row['head']>=1
        assert row['puts']==len(row['attempts']) and row['ns']>0 and row['done']-row['start']>=row['ns']
        assert row['attempted_bytes']==row['bytes']*row['puts']
    return dict(files=len(rows),seconds=round(max(r['done'] for r in rows)/1e9,3),
                reused=sum(r['reused'] for r in rows),
                **{k:sum(r[k] for r in rows) for k in ('puts','head','bytes','attempted_bytes')})

# Each logical range contains the original ZeroLang ZDK1 frames. Compression
# is solely a reversible transport option. The same reader gets the same bytes.
def encode(index,meta,raw,compressed):
    assert len(raw)==meta['index_bytes']
    if compressed:
        import pyarrow as pa
        body=pa.Codec('zstd',compression_level=1).compress(raw,asbytes=True)
    else:body=raw
    return SEG.pack(b'ZCZ1' if compressed else b'ZCS1',index,len(raw),bytes.fromhex(meta['sha']))+body

def decode(index,meta,blob,compressed):
    magic,j,n,origin=SEG.unpack_from(blob)
    assert j==index and origin.hex()==meta['sha'] and n==meta['index_bytes']
    assert magic==(b'ZCZ1' if compressed else b'ZCS1')
    assert 0<n<16000000
    if compressed:
        import pyarrow as pa
        raw=pa.Codec('zstd').decompress(blob[SEG.size:],n,asbytes=True)
    else:raw=blob[SEG.size:]
    assert len(raw)==n
    return raw

def root_payload(files,ids,compressed):
    return ROOT.pack(b'ZCR1',int(compressed),len(files))+b''.join(
        ITEM.pack(bytes.fromhex(f['sha']),bytes.fromhex(h)) for f,h in zip(files,ids,strict=True))

def root_ids(files,raw,compressed):
    assert ROOT.unpack_from(raw)==(b'ZCR1',int(compressed),len(files))
    assert len(raw)==ROOT.size+ITEM.size*len(files)
    result=[]
    for j,f in enumerate(files):
        origin,seg=ITEM.unpack_from(raw,ROOT.size+ITEM.size*j)
        assert origin.hex()==f['sha']
        result.append(seg.hex())
    return result

def store_index(layout,compressed):
    mode='zstd' if compressed else 'raw'
    dest=RESULT/f'put-{mode}.json'
    if dest.exists():raise FileExistsError(dest)
    files=layout['files']
    vectors=WORK/'vectors.bin'
    if not vectors.is_file():
        with vectors.with_suffix('.tmp').open('wb') as out:
            subprocess.run(COMMAND+['vectors'],check=True,stdout=out,stdin=subprocess.DEVNULL)
        os.replace(vectors.with_suffix('.tmp'),vectors)
    assert digest(vectors)==layout['input']['reference']
    step(f'Index publication · allocating {mode} transfer')
    with vectors.open('rb') as fp,remote() as (ep,*_):
        offsets=[0]
        for f in files:offsets.append(offsets[-1]+f['index_bytes'])
        ids=[None]*len(files)
        def transfer(i,obj):
            begin=perf_counter_ns()
            raw=os.pread(fp.fileno(),obj['index_bytes'],offsets[i])
            blob=encode(i,obj,raw,compressed)
            ids[i]=sha256(blob).hexdigest()
            made=perf_counter_ns()-begin
            info=send(ep,blob,'idx',ids[i],check=False)
            return dict(info,encode_ns=made)
        start=perf_counter_ns()
        rows=timed_map('Index publication · '+mode,files,transfer)
        root=root_payload(files,ids,compressed)
        tag=sha256(root).hexdigest()
        manifest_row=send(ep,root,'idx',tag,check=False)
        total=perf_counter_ns()-start
        receipt=dict(sha=tag,bytes=len(root),sizes=[r['bytes'] for r in rows])
        write(WORK/f'receipt-{mode}.json',receipt)
    result=dict(route='r2',finished=now(),mode=mode,rows=rows,root=manifest_row,elapsed=total)
    result['summary']=audit_index(layout,result,False)
    record('put-'+mode,result)
    report('put_'+mode,result['summary'])
    print(result['summary'],flush=True)
    step('')

def restore(layout,compressed):
    mode='zstd' if compressed else 'raw'
    dest=RESULT/f'get-{mode}.json'
    if dest.exists():raise FileExistsError(dest)
    files=layout['files']
    receipt=read(WORK/f'receipt-{mode}.json',{})
    step(f'Cold recovery · {mode} · validating root and file versions')
    with remote() as (ep,*_):
        start=perf_counter_ns()
        tag=receipt['sha']
        root=retrieve(ep,name(tag,'idx'),tag,receipt['bytes'])
        ids=root_ids(files,root,compressed)
        root_elapsed=perf_counter_ns()-start
        offsets=[0]
        for f in files:offsets.append(offsets[-1]+f['index_bytes'])
        with (SHARED/'recover.tmp').open('wb') as fp:
            def transfer(i,f):
                n=receipt['sizes'][i]
                blob=retrieve(ep,name(ids[i],'idx'),ids[i],n)
                t=perf_counter_ns()
                raw=decode(i,f,blob,compressed)
                assert os.pwrite(fp.fileno(),raw,offsets[i])==len(raw)
                return dict(bytes=len(blob),decode_ns=perf_counter_ns()-t)
            rows=timed_map('Cold recovery · '+mode,files,transfer)
        if digest(SHARED/'recover.tmp')!=layout['input']['reference']:raise ValueError('restored index failed validation')
        os.replace(SHARED/'recover.tmp',SHARED/'restored')
        total=perf_counter_ns()-start
    result=dict(route='r2',finished=now(),mode=mode,rows=rows,root=dict(bytes=len(root),ns=root_elapsed),
                elapsed=total,restored_sha=layout['input']['reference'])
    result['summary']=audit_index(layout,result,True)
    record('get-'+mode,result)
    report('get_'+mode,result['summary'])
    print(result['summary'],flush=True)
    step('')

def audit_index(layout,result,recovery):
    rows=result['rows'];files=layout['files'];root=result['root']
    assert result['route']=='r2' and result['mode'] in ('raw','zstd')
    assert len(rows)==len(files) and root['bytes']==ROOT.size+ITEM.size*len(files)
    assert result['elapsed']>=root['ns']+max(r['done'] for r in rows)
    for i,(r,f) in enumerate(zip(rows,files,strict=True)):
        assert i==r['id'] and 0<=r['start']<r['done']
        if result['mode']=='raw':assert r['bytes']==f['index_bytes']+SEG.size
        else:assert SEG.size<r['bytes']<16000000
    if recovery:
        assert result['restored_sha']==layout['input']['reference']
        puts=0;heads=gets=len(rows)+1
    else:
        assert all(r['attempts']==[201] and not r['reused'] for r in [*rows,root])
        puts=len(rows)+1;heads=gets=0
    return dict(seconds=round(result['elapsed']/1e9,4),bytes=sum(r['bytes'] for r in rows)+root['bytes'],
                puts=puts,heads=heads,gets=gets,groups_per_s=round(len(layout['groups'])*1e9/result['elapsed'],1),
                codec_ms=round(sum(r['decode_ns' if recovery else 'encode_ns'] for r in rows)/1e6,2))

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('mode',choices=['data','put-raw','put-zstd','get-raw','get-zstd'])
    mode=p.parse_args().mode
    if mode=='data':upload_files()
    else:(restore if mode.startswith('get') else store_index)(manifest(),mode.endswith('zstd'))
