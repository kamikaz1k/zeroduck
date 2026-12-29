"""Pinned inputs and independent answers for the two R2 routes.

Transport can project the two requested compressed columns. It never
evaluates a predicate on the downloaded rows or rewrites the data pages.
"""
from bisect import bisect_right
from dataclasses import dataclass
from hashlib import sha256
import io
from pathlib import Path
import struct
import numpy as np
import pyarrow.parquet as pq
from live import WORK, RESULTS, read
from prepare import TARGET, digest
from stream_check import snapshots
from workload import STRATA

HERE=WORK/'remote'
if not __debug__:raise RuntimeError('checks required, disable optimized Python')
ORDERS_URL='https://blobs.duckdb.org/datalake/tpch-sf1/main/orders/ducklake-019d872d-e3dc-7eef-ae95-1f154c48147f.parquet'
ORDERS_SHA='308e03cb8a9b2e2de6d2aac40f4ea97cca10f508ffdd183dae4edcd946688402'
ORDERS_ETAG='"6d2600f92cd71c973aa10e65f4714632-7"'

def natural(n):
    assert n>=0
    return bytes([(n&127)|128])+natural(n>>7) if n>=128 else bytes([n])

class Groups:
    """Select whole row-group records from this pinned compact Thrift footer.

    Keep the original chunk offsets, types and metadata. Patch the total
    row count and the list of groups. All unprojected bytes are holes in
    a disposable sparse file. Only use for the fixed two-column SQL below.
    """
    def __init__(self,footer,counts):
        self.counts=counts
        self.raw=raw=footer[:-8]
        assert footer[-4:]==b'PAR1' and len(raw)==int.from_bytes(footer[-8:-4],'little')
        stream=io.BytesIO(raw)
        def byte():return stream.read(1)[0]
        def number():
            n=0
            for i in range(0,70,7):
                b=byte();n|=(b&127)<<i
                if b<128:return n
            raise ValueError('invalid integer')
        def skip(kind):
            if kind in (1,2):return
            if kind==3:byte()
            elif kind in (4,5,6):number()
            elif kind==7:stream.seek(8,1)
            elif kind==8:stream.seek(number(),1)
            elif kind in (9,10):
                head=byte();n=head>>4
                if n==15:n=number()
                for _ in range(n):skip(head&15)
            elif kind==12:
                while code:=byte():
                    if code<16:number()
                    skip(code&15)
            else:raise ValueError('unsupported footer value')
        field=0
        while code:=byte():
            field=field+(code>>4) if code>15 else number()>>1
            if field==3:
                self.start=stream.tell()
                assert code&15==6 and number()==2*sum(counts)
                self.stop=stream.tell()
            elif field==4:
                assert code&15==9
                self.lists=stream.tell()
                header=byte()
                assert header&15==12
                n=header>>4
                if n==15:n=number()
                assert n==len(counts)
                self.records=[]
                for _ in counts:
                    at=stream.tell()
                    skip(12)
                    self.records.append(raw[at:stream.tell()])
                self.end=stream.tell()
            else:skip(code&15)
        assert stream.tell()==len(raw)
        assert self.choose(range(len(counts)))==footer

    def choose(self,indices):
        n=len(indices)
        assert n and list(indices)==sorted(set(indices))
        tag=bytes([(min(n,15)<<4)|12])+(natural(n) if n>=15 else b'')
        rows=sum(self.counts[i] for i in indices)
        out=(self.raw[:self.start]+natural(rows*2)+self.raw[self.stop:self.lists]+tag+
             b''.join(self.records[i] for i in indices)+self.raw[self.end:])
        return out+struct.pack('<I',len(out))+b'PAR1'

@dataclass(frozen=True)
class Part:
    object: int
    lo: int
    hi: int
    sha: bytes

@dataclass
class Source:
    path: Path
    key: str
    size: int
    sha: str
    footer: bytes
    spans: list

def source(path,object_id,sha,columns):
    assert digest(path)==sha
    meta=pq.ParquetFile(path).metadata
    size=path.stat().st_size
    start=size-meta.serialized_size-8
    spans=[]
    with path.open('rb') as f:
        assert f.read(4)==b'PAR1'
        f.seek(start);footer=f.read()
        for i in range(meta.num_row_groups):
            lo=hi=None
            for j in columns:
                c=meta.row_group(i).column(j)
                pos=c.dictionary_page_offset if c.has_dictionary_page else c.data_page_offset
                if lo is None:lo=pos
                else:assert pos==hi
                hi=pos+c.total_compressed_size
            assert 4<=lo<hi<=start
            f.seek(lo)
            spans.append(Part(object_id,lo,hi,sha256(f.read(hi-lo)).digest()))
    key='objects/'+sha+'.parquet'
    return Source(path,key,size,sha,footer,spans)

@dataclass
class Case:
    family: str
    key: int
    answer: str
    active: tuple
    hit: int
    known: dict
    clock: dict | None=None

def add_frame(out,values):
    assert values.ndim==1 and len(values)<=1048576 and -2**31<=values.min()<=values.max()<2**31
    out.write(struct.pack('<II',len(values),0))
    out.write(values.astype('<i4',copy=False).tobytes())

def order_cases(folder):
    path=HERE/'orders.parquet'
    obj=source(path,0,ORDERS_SHA,(0,1))
    pf=pq.ParquetFile(path)
    assert pf.num_row_groups==16 and pf.metadata.num_rows==1500000
    counts=[pf.metadata.row_group(i).num_rows for i in range(16)]
    footer=Groups(obj.footer,counts)
    expected=[]
    mask=np.zeros(150001,np.uint16)
    with (folder/'frames').open('wb') as f:
        for i in range(16):
            key=pf.read_row_group(i,columns=['o_custkey'])[0].to_numpy()
            assert key.dtype==np.int64 and 0<key.min()<=key.max()<len(mask)
            add_frame(f,key)
            keys=np.unique(key)
            mask[keys]|=1<<i
            expected.append(sha256(b'ZDK1'+keys.astype('<i4').tobytes()).hexdigest())
    values=pf.read(columns=['o_custkey','o_orderkey'])
    cust=values['o_custkey'].to_numpy();orders=values['o_orderkey'].to_numpy()
    # Scope by coverage, then fixed hash order. One positive control must
    # depend exclusively on the last group during every delayed lookup.
    pop=np.asarray([int(v).bit_count() for v in mask])
    cases=[]
    for name,take,eligible in [('one',1,(pop==1)&(mask!=32768)),('latest',1,mask==32768),
                                ('typical',2,(pop>=8)&(pop<=10)),('broad',2,(pop>=13)&(pop<=15))]:
        ranked=sorted(map(int,np.flatnonzero(eligible)),key=lambda k:sha256(f'orders/42/{k}'.encode()).digest())
        assert len(ranked)>=take
        for k in ranked[:take]:
            match=cust==k
            answer=f'{int(match.sum())},{int(orders[match].sum())}'
            cases.append(Case(name,k,answer,tuple(range(16)),int(mask[k]),
                              {str(delay):(1<<(16-delay))-1 for delay in (0,1,4,8)}))
    return [obj],footer,cases,expected

def movie_clocks(rate,observed):
    if not observed:return {}
    from batch_cost import schedule
    base,stream=schedule('long'+str(rate))
    repeat,other=schedule('repeat-base'+str(rate))
    assert stream==other and len(stream)==120*rate
    assert all(v[:2]==(i+1,i*10**9//rate) for i,v in enumerate(stream))
    return {'observed':base,'repeat':repeat}

def movie_pin(i,rate,clocks):
    # One deterministic point inside each of twenty six-second intervals.
    # The coprime permutation distributes the five bands across the replay.
    # The timestamp never depends on how fast either system indexed a file.
    stamp=((i*7+3)%20)*6_000_000_000+int.from_bytes(
        sha256(f'pin-42/{i}'.encode()).digest()[:8],'little')%6_000_000_000
    revision=1+stamp*rate//10**9
    prefix={str(ms):max(0,1+(stamp-ms*10**6)*rate//10**9) for ms in (0,10,100,1000)}
    prefix.update((k,bisect_right(stops,stamp)) for k,stops in clocks.items())
    assert all(0<=v<=revision for v in prefix.values())
    return dict(at_ns=stamp,revision=revision,covered=prefix)

def movie_cases(folder,rate,limit=2,observed=False):
    assert rate in (100,500) and 0<limit<=4
    gold=read(WORK/'stream-gold.json',{})
    stream=TARGET/'stream'
    assert digest(stream/'check')==read(RESULTS/'stream-input.json',{})['check_sha256']
    listed=[s.split() for s in (stream/'check').read_text().splitlines()]
    parts=gold['parts']
    assert len(listed)==len(parts)==572
    sources=[];expected=[]
    with (stream/'columns').open('rb') as col,(folder/'frames').open('wb') as frames:
        for i,((sha,name),part) in enumerate(zip(listed,parts,strict=True)):
            sources.append(source(TARGET/name,i,sha,(1,2)))
            values=np.frombuffer(col.read(part['rows']*4),dtype='<i4')
            assert len(values)==part['rows']
            add_frame(frames,values)
            expected.append(part['sha'])
        assert not col.read(1)
    # A fixed clock, independent of either query or update speed. A pin at
    # revision v includes that file and every earlier still-live version.
    queries=[q for band in STRATA for q in sorted(gold['oracle'])
             if gold['oracle'][q]['family']==band and len(gold['oracle'][q]['frame'])==1]
    assert len(queries)==20
    # Keep each smaller sample a subset of the full four-per-band sample.
    tests=[(i,q) for i,q in enumerate(queries) if i%4<limit]
    clocks=movie_clocks(rate,observed)
    pins={i:movie_pin(i,rate,clocks) for i,_ in tests}
    times=snapshots({p['revision'] for p in pins.values()},parts)
    cases=[]
    for i,q in tests:
        pin=pins[i]
        v=pin['revision']
        live=times[v][0]
        active=tuple(k for _,k in live)
        req=gold['oracle'][q]
        key=req['frame'][0]
        hits=set(gold['membership'][str(key)])
        hit=sum(1<<j for j,k in enumerate(active) if k in hits)
        count,total=map(sum,zip(*(req['totals'][k] for k in active)))
        assert bool(count)==bool(hit)
        known={label:sum(1<<j for j,(version,_) in enumerate(live) if version<=end)
               for label,end in pin['covered'].items()}
        cases.append(Case(req['family'],key,f'{count},{total if count else "NULL"}',active,hit,known,pin))
    return sources,None,cases,expected
