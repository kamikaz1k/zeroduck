"""Local scale test. Real ZeroLang fold/probe, synthetic keys, no Parquet scans.

Clustered and interleaved have the same exact answer cardinality (one group).
The only change is the ordering of key values among 256-group blocks.
"""
from struct import pack
from types import SimpleNamespace as S
from threading import Lock
import gc
from common import write,read,now,manifest,step
from guard_baseline import HOME,inputs,clock
from guard_private import oracle
from ice_store import Object,digest
from ice_guest import guest,page_session
from ice_limits import Budget,CapacityError,DEFAULT
from ice_pages import update
from ice_cache import PageCache,reader

T=S(metadata=S(table_uuid='local-bounded-study'))
SNAP=S(sequence_number=1,snapshot_id=10001)
START=-(1<<22)
SERIES=[(128,16,False),(1024,16,False),(8192,16,False),(32768,16,False),
        (8192,128,False),(512,16,True),(8208,16,True)]

class Store:
    prefix='local/'
    def __init__(self):
        self.lock=Lock()
        self.blobs={}
        self.gets=self.rx=0
    def put(self,path,body,kind,identical):
        h=digest(body)
        obj=Object(path,len(body),h,h)
        with self.lock:
            if path in self.blobs:assert identical and self.blobs[path]==(obj,body)
            self.blobs[path]=(obj,body)
        return obj
    def span(self,obj,a,b,kind):
        check,raw=self.blobs[obj.key]
        assert 0<=a<b<=obj.size and obj==check
        with self.lock:
            self.gets+=1
            self.rx+=b-a
        return raw[a:b]
    def read(self,path,kind):return self.blobs[path]

def name(i):return f'{i:064x}.parquet'

def synthetic(n,g,interleaved,build,read_proc,*,routing=False):
    total=n*g
    assert total%256==0
    blocks=total//256
    kind='interleaved' if interleaved else 'clustered'
    step(f'Synthetic {kind} · {n:,} files · {total:,} groups · 8 unique keys each')
    file=S(file_size_in_bytes=g*400,record_count=g*8,split_offsets=tuple(range(4,g*400,400)))
    files={name(i):file for i in range(n)}
    def key(j,k):
        if interleaved:return START+((j%256)*8+k)*blocks+(j//256)
        return START+j*8+k
    def source(paths):
        for i,p in enumerate(paths):
            assert p==name(i)
            body=bytearray()
            for j in range(i*g,(i+1)*g):
                body.extend(pack('<I4s8i',36,b'ZDK1',*(key(j,k) for k in range(8))))
            yield p,0,[8]*g,body
    w=Store()
    cache=PageCache(read_proc)
    def log(count):
        if count%65536==0:step(f'Synthetic {kind} · folded {count:,} of {total:,} groups')
    start=clock()
    r=update(w,T,SNAP,files,None,None,build,source=source,progress=log,routing=routing)['result']
    elapsed=clock()-start
    assert r['rebuilt']==total and r['stripes']==blocks
    start=clock()
    view=reader(w,T,SNAP,files,cache=cache)
    opened=clock()-start
    hits=[]
    for j,k in [(total//2+1,4),(0,0),(total-1,7)]:
        target=key(j,k)
        begin=clock()
        before=w.gets
        bytes0=w.rx
        try:out=view.lookup(target)
        except CapacityError:
            if routing or not (interleaved and blocks>DEFAULT.index_reads and j==total//2+1):raise
            assert w.gets==before
            hits.append(dict(rejected=True,first=clock()-begin,gets=0,volume=0))
            break
        first=clock()-begin
        assert len(out)==n
        assert [(p,m) for p,m in out.items() if m]==[(name(j//g),1<<(j%g))]
        last=w.gets
        hot=[]
        for _ in range(24):
            begin=clock()
            again=view.lookup(target)
            hot.append(clock()-begin)
            assert again==out
        assert w.gets==last
        hits.append(dict(rejected=False,first=first,warm=hot,gets=last-before,volume=w.rx-bytes0))
    before=w.gets
    assert not any(view.lookup(START-1).values()) and before==w.gets
    row=dict(files=n,groups=total,kind=kind,build=elapsed,open=opened,blocks=blocks,root=r['root'],routes=r.get('routes',0),
             packed=r['packed'],checks=hits,usage=cache.metrics())
    cache.close()
    print(n,total,kind,round(elapsed/1e9,3),'s',r['root'],'B root',hits[0]['gets'],'GETs',
          'rejected' if hits[0]['rejected'] else 'verified',flush=True)
    return row

def eviction(build,read_proc):
    folder,layouts=inputs()
    l=layouts[0]
    cases=manifest()['cases']
    files={}
    rows={}
    for f in l['files']:
        key=f['path']
        groups=l['groups'][f['first']:f['first']+f['groups']]
        rows[key]=[g['rows'] for g in groups]
        files[key]=S(file_size_in_bytes=f['bytes'],record_count=sum(rows[key]),split_offsets=[g['lo'] for g in groups])
    keys=[c['key'] for c in cases]
    expected=oracle(l,keys)
    store=Store()
    def source(paths):
        for p in paths:yield p,0,rows[p],(folder/(p+'.lists')).read_bytes()
    update(store,T,SNAP,files,None,None,build,source=source)
    result=[]
    for size in (100000,1<<20,4<<20):
        step(f'Cache test · 3,416 real groups · {size:,} decoded bytes allowed')
        b=Budget(cache=size)
        cache=PageCache(read_proc,b)
        view=reader(store,T,SNAP,files,cache=cache,budget=b)
        laps=[]
        for trial in range(3):
            start=clock()
            before=store.gets
            amount=store.rx
            for k in keys:assert view.lookup(k)==expected[k]
            laps.append(dict(ns=clock()-start,gets=store.gets-before,volume=store.rx-amount,usage=cache.metrics()))
        cache.close()
        print('Cache',size,[v['gets'] for v in laps],flush=True)
        result.append(dict(size=size,laps=laps))
    return result

def run():
    dest=HOME/'scale.json'
    if dest.exists():raise FileExistsError(dest)
    partial=HOME/'scale.partial.json'
    rows=read(partial,[])
    with guest('post') as build,page_session() as proc:
        for i,args in enumerate(SERIES):
            if len(rows)>i:continue
            rows.append(synthetic(*args,build,proc))
            write(partial,rows)
            gc.collect()
        cache=eviction(build,proc)
    write(dest,dict(rows=rows,cache=cache,at=now()))
    step('Scale tests verified · all accepted answers match and over-budget probes stop before reading')

if __name__=='__main__':run()
