"""Publish 16-file batches while preserving the individual file identities."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from struct import Struct
from time import perf_counter_ns as clock
from common import WORK,SHARED,RESULT,write,manifest,report,record,step,now
from fetch import digest
from storage import name,send,retrieve,encode,decode,remote,FAN
import os

WIDTH=16
# Independent job generations are measured on cold immutable objects. The
# generation is authenticated along with every byte by the manifest digest.
BLOCK=Struct('<4sIIQ')
LEN=Struct('<I')
LINK=Struct('<III32s')
ROOT=Struct('<4sII')

def cuts(first,last):
    return [(j,min(last,j+WIDTH)) for j in range(first,last,WIDTH)]

def packet(lo,hi,segments,generation=0):
    assert 0<=lo<hi<=lo+WIDTH and len(segments)==hi-lo
    body=BLOCK.pack(b'ZCP1',lo,hi,generation)+b''.join(LEN.pack(len(b))+b for b in segments)
    assert 0<len(body)<=16_000_000
    return body

def unpack(lo,hi,files,body):
    assert BLOCK.unpack_from(body)[:3]==(b'ZCP1',lo,hi) and 0<=lo<hi<=min(lo+WIDTH,len(files))
    at=BLOCK.size
    items=[]
    for i in range(lo,hi):
        n,=LEN.unpack_from(body,at)
        at+=LEN.size
        assert 0<n<=len(body)-at
        items.append(decode(i,files[i],body[at:at+n],True))
        at+=n
    assert at==len(body)
    return b''.join(items)

def make_root(n,refs):
    return ROOT.pack(b'ZCT1',n,len(refs))+b''.join(LINK.pack(lo,hi,size,bytes.fromhex(h)) for lo,hi,size,h in refs)

def parse_root(body,want):
    magic,n,k=ROOT.unpack_from(body)
    assert magic==b'ZCT1' and n==want and 0<k<=n and len(body)==ROOT.size+LINK.size*k
    end=0
    refs=[]
    for i in range(k):
        lo,hi,size,h=LINK.unpack_from(body,ROOT.size+i*LINK.size)
        assert lo==end and lo<hi<=min(lo+WIDTH,n) and 0<size<=16_000_000
        refs.append((lo,hi,size,h.hex()))
        end=hi
    assert end==n
    return refs

def offsets(files):
    off=[0]
    for f in files:off.append(off[-1]+f['index_bytes'])
    return off

def send_block(ep,lo,hi,body,origin):
    start=clock()-origin
    h=sha256(body).hexdigest()
    send_info=send(ep,body,'idx',h,check=False)
    return (lo,hi,len(body),h),dict(send_info,lo=lo,hi=hi,start=start,done=clock()-origin)

def finish(ep,last,refs,origin):
    manifest=make_root(last,refs)
    assert parse_root(manifest,last)==refs
    tag=sha256(manifest).hexdigest()
    info=send(ep,manifest,'idx',tag,check=False)
    return (tag,len(manifest)),dict(info,done=clock()-origin)

def upload(ep,fp,files,first,last,old):
    off=offsets(files)
    step(f'Batched Zstd · publishing {last-first} file indexes')
    origin=clock()
    def put(span):
        lo,hi=span
        t=clock()
        blocks=[encode(i,files[i],os.pread(fp.fileno(),off[i+1]-off[i],off[i]),True) for i in range(lo,hi)]
        body=packet(lo,hi,blocks)
        ref,info=send_block(ep,lo,hi,body,origin)
        info['begin']=t-origin
        return ref,info
    with ThreadPoolExecutor(max_workers=FAN) as pool:
        refs,rows=zip(*pool.map(put,cuts(first,last)))
    refs=old+list(refs)
    proof,root=finish(ep,last,refs,origin)
    return proof,refs,dict(first=first,last=last,rows=list(rows),root=root,elapsed=clock()-origin)

def restore(ep,files,proof,path,expected):
    clock0=clock()
    tag,n=proof
    root=retrieve(ep,name(tag,'idx'),tag,n)
    refs=parse_root(root,len(files))
    ready=clock()
    off=offsets(files)
    with path.open('wb') as fp,ThreadPoolExecutor(max_workers=FAN) as pool:
        def get(ref):
            lo,hi,size,h=ref
            start=clock()
            packet=retrieve(ep,name(h,'idx'),h,size)
            body=unpack(lo,hi,files,packet)
            assert len(body)==off[hi]-off[lo]
            assert os.pwrite(fp.fileno(),body,off[lo])==len(body)
            return dict(lo=lo,hi=hi,start=start-clock0,done=clock()-clock0,bytes=size)
        rows=list(pool.map(get,refs))
    if digest(path)!=expected:raise ValueError('incorrect packed generation')
    return dict(root_bytes=n,root_ns=ready-clock0,rows=rows,elapsed=clock()-clock0,reference=expected)

def audit(layout,data):
    assert data['mode']=='r2' and data['width']==WIDTH
    b=data['base'];d=data['delta'];g=data['get']
    split=layout['jobs']['bulk']['first']
    last=len(layout['files'])
    assert (b['first'],b['last'],d['first'],d['last'])==(0,split,split,last)
    assert g['reference']==layout['input']['reference'] and g['root_bytes']==d['root']['bytes']
    assert data['prefix_verified'] and data['incomplete_rejected']
    sent=[*b['rows'],*d['rows']]
    count=0
    for part in (b,d):
        spans=cuts(part['first'],part['last'])
        assert [(r['lo'],r['hi']) for r in part['rows']]==spans
        count+=len(spans)
        assert part['root']['bytes']==ROOT.size+LINK.size*count
        assert max(r['done'] for r in part['rows'])<part['root']['done']<=part['elapsed']
        assert all(0<=r['begin']<=r['start']<r['done'] for r in part['rows'])
        for row in [*part['rows'],part['root']]:
            assert row['attempts']==[201] and row['bytes']==row['attempted_bytes'] and not row['reused']
    for up,down in zip(sent,g['rows'],strict=True):
        assert all(up[t]==down[t] for t in ('lo','hi','bytes'))
        assert 0<g['root_ns']<=down['start']<down['done']<=g['elapsed']
    def info(items):
        return dict(puts=sum(len(i['rows'])+1 for i in items),
                    bytes=sum(sum(r['bytes'] for r in i['rows'])+i['root']['bytes'] for i in items),
                    seconds=round(sum(i['elapsed'] for i in items)/1e9,4))
    return dict(put=info([b,d]),base=info([b]),delta=info([d]),get=dict(
        bytes=sum(r['bytes'] for r in g['rows'])+g['root_bytes'],heads=count+1,
        gets=count+1,seconds=round(g['elapsed']/1e9,4)))

def run():
    if (RESULT/'packs.json').exists():raise FileExistsError('already measured')
    layout=manifest()
    files=layout['files']
    split=layout['jobs']['bulk']['first']
    start=layout['input']['reference']
    vectors=WORK/'vectors.bin'
    assert digest(vectors)==start
    with vectors.open('rb') as fp,remote() as (ep,*_):
        base,brefs,bstat=upload(ep,fp,files,0,split,[])
        write(WORK/'packs-base.json',dict(root=base,refs=brefs,base=bstat))
        # A reader with the last published reference must reject using an
        # older, shorter coverage directory as a complete new snapshot.
        h,n=base
        response=retrieve(ep,name(h,'idx'),h,n)
        assert parse_root(response,split)==brefs
        try:parse_root(response,len(files))
        except AssertionError:pass
        else:raise AssertionError('accepted partial coverage')
        prefix=WORK/'prefix.verify'
        prefix_bytes=offsets(files)[split]
        expect=sha256(os.pread(fp.fileno(),prefix_bytes,0)).hexdigest()
        prev=restore(ep,files[:split],base,prefix,expect)
        prefix.unlink()
        root,refs,dstat=upload(ep,fp,files,split,len(files),brefs)
        write(WORK/'packs-final.json',dict(root=root,refs=refs,delta=dstat))
        step('Batched Zstd · restoring every segment from a new manifest')
        gstat=restore(ep,files,root,SHARED/'packs.tmp',start)
        os.replace(SHARED/'packs.tmp',SHARED/'restored')
    outcome=dict(mode='r2',width=WIDTH,base=bstat,delta=dstat,get=gstat,
        prefix_verified=True,prefix_restore=prev,incomplete_rejected=True,finished=now())
    outcome['summary']=audit(layout,outcome)
    record('packs',outcome)
    report('packs',outcome['summary'])
    print(outcome['summary'],flush=True)
    step('')

if __name__=='__main__':run()
