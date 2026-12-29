"""Local change-size study. See README for the three timing boundaries.

Construct a group-preserving compaction fixture from the pinned output
files. The two smaller inputs per output have their own Parquet footers.
Keep only the compactor's receipts on disk, outside the public results.
No Iceberg catalog, object store writes or reader deployment.
"""
from hashlib import sha256
from statistics import median
from time import perf_counter_ns as clock
import argparse,json,secrets
from itertools import permutations
import pyarrow as pa
import pyarrow.parquet as pq
from common import RESULT,WORK,SHARED,manifest,read,write,record,now
from fetch import digest
from pipeline import check_vectors,check_masks,refresh
from guest import server
from packs import offsets,cuts,packet,unpack,make_root,parse_root,ROOT,LINK
from storage import encode

SIZES=(1,6,12,24,46,81)
PARTS=WORK/'compaction-parts.json'
MODES=('stream','encoder','repack')
ORDERS=list(permutations(MODES))
GENERATION=32

def compact_pair(source,f,groups,raw):
    """Reconstruct two independent inputs with the original writer settings.

    Check every compressed column span as well as the complete body. This
    certifies this fixture alone. Layout and row counts by themselves would
    be insufficient to authorize reuse in a production index.
    """
    assert sha256(source).hexdigest()==f['sha'] and len(source)==f['bytes']
    par=pq.ParquetFile(pa.BufferReader(source))
    n=par.num_row_groups
    assert n==len(groups)==f['groups'] and n>=2
    dest=4
    pos=0
    pieces=[]
    for start,stop in ((0,n//2),(n//2,n)):
        out=pa.BufferOutputStream()
        with pq.ParquetWriter(out,par.schema_arrow,compression='snappy',use_dictionary=True,
                              data_page_size=262144,data_page_version='1.0',write_statistics=True) as w:
            for j in range(start,stop):
                rows=par.read_row_group(j,use_threads=False)
                w.write_table(rows,row_group_size=len(rows))
        small=out.getvalue()
        pf=pq.ParquetFile(small)
        assert pf.schema_arrow==par.schema_arrow and pf.num_row_groups==stop-start
        body=memoryview(small)[4:len(small)-pf.metadata.serialized_size-8].cast('B')
        assert len(body) and body==memoryview(source)[dest:dest+len(body)]
        for j in range(start,stop):
            before=pf.metadata.row_group(j-start)
            after=par.metadata.row_group(j)
            assert before.num_rows==after.num_rows==groups[j]['rows']
            assert before.num_columns==after.num_columns==3
            for k in range(3):
                a,b=before.column(k),after.column(k)
                assert a.total_compressed_size==b.total_compressed_size
                assert a.data_page_offset+dest-4==b.data_page_offset
                assert a.dictionary_page_offset+dest-4==b.dictionary_page_offset
        length=sum(g['index_bytes'] for g in groups[start:stop])
        index=raw[pos:pos+length]
        pieces.append(dict(old=sha256(small).hexdigest(),groups=stop-start,bytes=len(small),
                           offset=dest,index=sha256(index).hexdigest(),length=length))
        dest+=len(body)
        pos+=length
    assert pos==len(raw) and dest==len(source)-par.metadata.serialized_size-8
    assert pieces[0]['old']!=pieces[1]['old']
    return dict(output=f['sha'],parts=pieces)

def prepare():
    l=manifest()
    assert pa.__version__==l['input']['encoder']
    files=l['files']
    off=offsets(files)
    assert digest(WORK/'vectors.bin')==l['input']['reference']
    receipts=[]
    t0=clock()
    with (WORK/'vectors.bin').open('rb') as fp:
        for i in range(len(files)-max(SIZES),len(files)):
            f=files[i]
            source=(SHARED/'data'/f['name']).read_bytes()
            fp.seek(off[i])
            raw=fp.read(f['index_bytes'])
            check_vectors(raw,i,f,l)
            groups=l['groups'][f['first']:f['first']+f['groups']]
            receipts.append(compact_pair(source,f,groups,raw))
            if len(receipts)%10==1:
                print('Confirmed both source files for',len(receipts),'of',max(SIZES),'outputs',flush=True)
    write(PARTS,dict(rows=receipts,encoder=pa.__version__,prep_ns=clock()-t0))
    print('Confirmed',len(receipts),'pairs in',round((clock()-t0)/1e9,2),'s. Fixture cost only.',flush=True)

def old_cache(l,receipts,reference):
    # Reconstruct an already resident cache from the verified, matching
    # ZDK1 frames. The split and every page-offset check are outside time.
    cache={}
    off=offsets(l['files'])
    first=len(off)-1-len(receipts)
    for i,r in enumerate(receipts,first):
        assert r['output']==l['files'][i]['sha']
        pos=off[i]
        for p in r['parts']:
            block=reference[pos:pos+p['length']]
            assert sha256(block).hexdigest()==p['index'] and p['old'] not in cache
            cache[p['old']]=(p['index'],p['groups'],block)
            pos+=len(block)
        assert pos==off[i+1]
    return cache

def pointers(files,receipts,cache):
    """Illustrative alternative layout. A receipt is trusted compactor
    output. An Iceberg file diff alone cannot authorize this redirect.
    Each source contributes ALL its groups in the stated order.
    """
    used=set()
    entries=[]
    for f,r in zip(files,receipts,strict=True):
        assert r['output']==f['sha']
        n=0
        parts=[]
        for p in r['parts']:
            origin=p['old']
            assert origin not in used and origin in cache
            used.add(origin)
            key,count,_=cache[origin]
            assert key==p['index'] and count==p['groups']>0
            parts.append([key,n,count,p['offset']])
            n+=count
        assert n==f['groups']
        entries.append([r['output'],parts])
    raw=json.dumps(entries,separators=(',',':')).encode()
    return raw,sha256(raw).hexdigest()

def resolve(files,raw,cache):
    # Validate against the *new* group digests below. No old physical
    # offset is ever used to open a replacement file.
    blobs={key:(n,v) for key,n,v in cache.values()}
    for f,(dest,parts) in zip(files,json.loads(raw),strict=True):
        assert dest==f['sha']
        pos=0
        previous=0
        blocks=[]
        for key,start,count,offset in parts:
            n,block=blobs[key]
            assert count==n and start==pos and previous<offset<f['bytes']
            previous=offset
            blocks.append(block)
            pos+=count
        assert f['groups']==pos
        yield b''.join(blocks)

def check_locations(layout,files,raw):
    # This fixture has contiguous groups, starting immediately after PAR1.
    # For other layouts read the new footer instead of assuming contiguity.
    for f,(dest,spans) in zip(files,json.loads(raw),strict=True):
        assert f['sha']==dest
        for _,start,_,offset in spans:
            assert 0<=start<f['groups']
            expected=4 if start==0 else layout['groups'][f['first']+start-1]['hi']
            assert offset==expected

def route_only(l,receipts,cache):
    files=l['files'][-len(receipts):]
    samples=[]
    for i in range(51):
        start=clock()
        raw,h=pointers(files,receipts,cache)
        samples.append(clock()-start)
    check_locations(l,files,raw)
    for i,block in enumerate(resolve(files,raw,cache),len(l['files'])-len(files)):
        check_vectors(block,i,l['files'][i],l)
    return dict(bytes=len(raw),digest=h,ns=median(samples),checks=len(files))

def ref(lo,hi,body):
    return lo,hi,len(body),sha256(body).hexdigest()

def pack_range(files,lo,hi,read_file,generation):
    return packet(lo,hi,[encode(i,files[i],read_file(i),True) for i in range(lo,hi)],generation)

def once(l,receipts,cache,reader,base,mode,reference,off):
    files=l['files']
    first=len(files)-len(receipts)
    chunks=[]
    def collect(lo,hi,body):
        chunks.append((ref(lo,hi,body),body))
    def reuse(i):
        # Rebind old, resident lists to the new file identity and write the
        # normal packed format. This path has no guest installation.
        row=receipts[i-first]
        assert row['output']==files[i]['sha']
        body=b''.join(cache[p['old']][2] for p in row['parts'])
        check_vectors(body,i,files[i],l)
        return body
    if reader:
        reader.pin((1<<files[first]['first'])-1)
    attempt=secrets.randbelow(2**32-1)+1
    folder=SHARED/'project'/f'q{attempt}'
    folder.mkdir(exist_ok=False)
    try:
        begin=clock()
        if mode=='repack':
            for lo,hi in cuts(first,len(files)):
                collect(lo,hi,pack_range(files,lo,hi,reuse,GENERATION))
        else:
            result=refresh(mode,l,None,None,None,reader,base,folder,attempt,first,
                           generation=GENERATION,origin=begin,collect=collect)
        refs=base+[p for p,_ in chunks]
        root=make_root(len(files),refs)
        signed=sha256(root).hexdigest()
        elapsed=clock()-begin
    finally:
        for f in files[first:]:(folder/f['name']).unlink(missing_ok=True)
        folder.rmdir()
    assert parse_root(root,len(files))==refs
    for (lo,hi,_,_),raw in chunks:
        assert unpack(lo,hi,files,raw)==reference[off[lo]:off[hi]]
    if reader:
        assert reader.known==reader.full and len(result['rows'])==len(receipts)
        check_masks(reader,l)
        if mode=='stream':
            for i,row in enumerate(result['rows'],first):
                assert row['transfer']['dict_pages']==files[i]['groups']
    return dict(mode=mode,ns=elapsed,root=signed,manifest=len(root),
                bytes=len(root)+sum(len(body) for _,body in chunks))

def series(l,smoke):
    fixture=read(PARTS,{})
    assert len(fixture['rows'])==max(SIZES)
    reference=(WORK/'vectors.bin').read_bytes()
    assert sha256(reference).hexdigest()==l['input']['reference']
    cache=old_cache(l,fixture['rows'],reference)
    sizes=SIZES[:1] if smoke else SIZES
    files=l['files']
    off=offsets(files)
    def vector(i):return reference[off[i]:off[i+1]]
    base={}
    data=dict(reused={},runs=[],prep=fixture['prep_ns'],reference=l['input']['reference'])
    for n in sizes:
        data['reused'][str(n)]=route_only(l,fixture['rows'][-n:],cache)
        base[n]=[ref(lo,hi,pack_range(files,lo,hi,vector,0)) for lo,hi in cuts(0,len(files)-n)]
    with server(l) as a,server(l,cache=True,encoder=True) as b:
        a.begin_stream(compressed=True)
        b.begin_stream()
        workers={'stream':a,'encoder':b,'repack':None}
        for k in range(1 if smoke else len(ORDERS)):
            for u in range(len(sizes)):
                n=sizes[(k+u)%len(sizes)]
                sample=[]
                order=ORDERS[(k+sizes.index(n))%len(ORDERS)]
                for mode in order:
                    sample.append(once(l,fixture['rows'][-n:],cache,workers[mode],base[n],mode,reference,off))
                assert len({r['root'] for r in sample})==1
                data['runs'].append(dict(round=k,n=n,trials=sample))
                print('round',k+1,'files',n,*(r['mode']+' '+str(round(r['ns']/1e9,3))+'s' for r in sample),flush=True)
                if not smoke:write(WORK/'scale-local.partial.json',data)
    return data

def audit(l,d):
    files=l['files']
    assert d['reference']==l['input']['reference'] and d['prep']>0
    assert len(d['runs'])==len(ORDERS)*len(SIZES)
    for t,s in enumerate(d['runs']):
        k,j=divmod(t,len(SIZES))
        n=SIZES[(k+j)%len(SIZES)]
        assert (s['round'],s['n'])==(k,n)
        trials=s['trials']
        assert tuple(r['mode'] for r in trials)==ORDERS[(k+SIZES.index(n))%len(ORDERS)]
    result=[]
    for n in SIZES:
        f=files[-n:]
        moved=d['reused'][str(n)]
        assert moved['checks']==n and moved['ns']>0 and len(bytes.fromhex(moved['digest']))==32
        times=[r for s in d['runs'] if s['n']==n for r in s['trials']]
        assert len(set((r['root'],r['bytes'],r['manifest']) for r in times))==1
        assert len(bytes.fromhex(times[0]['root']))==32
        total=sum(x['bytes'] for x in f)
        raw=sum(x['index_bytes'] for x in f)
        groups=sum(x['groups'] for x in f)
        prefix=len(files)-n
        count=len(cuts(0,prefix))+len(cuts(prefix,len(files)))
        assert times[0]['manifest']==ROOT.size+count*LINK.size
        assert 0<moved['bytes']<times[0]['bytes']<raw<total
        item=dict(files=n,groups=groups,bytes=total,lists=raw,output=times[0]['bytes'],
                  map_bytes=moved['bytes'],map_us=round(moved['ns']/1e3,3))
        for method in MODES:
            sample=[r['ns'] for r in times if r['mode']==method]
            assert len(sample)==len(ORDERS) and min(sample)>0
            item[method]=dict(ms=round(median(sample)/1e6,3),min=round(min(sample)/1e6,3),
                              max=round(max(sample)/1e6,3),rate=round(total*1e3/median(sample),2))
        result.append(item)
    return dict(rows=result,rounds=len(ORDERS),map_trials=51,prep_seconds=round(d['prep']/1e9,2))

def check_fixture(l,d):
    receipts=read(PARTS,{})['rows']
    ref_body=(WORK/'vectors.bin').read_bytes()
    cache=old_cache(l,receipts,ref_body)
    assert len(cache)==2*max(SIZES)
    for n in SIZES:
        files=l['files'][-n:]
        raw,h=pointers(files,receipts[-n:],cache)
        assert h==d['reused'][str(n)]['digest'] and len(raw)==d['reused'][str(n)]['bytes']
        check_locations(l,files,raw)
        for i,block in enumerate(resolve(files,raw,cache),len(l['files'])-n):
            check_vectors(block,i,l['files'][i],l)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('command',choices=['prepare','smoke','run'])
    option=p.parse_args().command
    if option=='prepare':prepare()
    else:
        if option=='run' and (RESULT/'scale-local.json').exists():raise FileExistsError('scale-local')
        layout=manifest()
        measured=series(layout,option=='smoke')
        if option=='run':
            measured['finished']=now()
            measured['summary']=audit(layout,measured)
            check_fixture(layout,measured)
            record('scale-local',measured)
            print(measured['summary'])
