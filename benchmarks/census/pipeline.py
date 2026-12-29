"""End-to-end 3.65 GB commit through verified private R2 publication.

The producer side has already decoded its keys. The asynchronous side
requires a remote Parquet re-read. Both use four guest workers, return the
same ZeroLang vectors, and replace the same-size versioned index region.
"""
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack
from hashlib import sha256
from time import perf_counter_ns as clock
import os,argparse,secrets
import closed,dictionary
from common import SHARED,WORK,RESULT,read,write,step,manifest,report,record,now
from guest import server
from fetch import digest
from planning import selected
from storage import remote,check_head,name,encode,FAN
from packs import cuts,offsets,packet,unpack,send_block,finish,make_root,restore,ROOT,LINK
from remote import sources,spool,Transport

GENERATION={'capture':1,'backfill':2,'dictionary':3,'smoke':4,'dict-smoke':5,'encoder':6,
            'closed':7,'stream':8}
ON_DISK=('closed','stream')

def admit(store,first,end):
    ep=store.private
    start=clock()
    if ep:
        def check(o):
            tag=check_head(ep,o.key,o.sha,o.size)
            if not tag:raise ValueError('missing immutable input')
            return o.key,tag
        ep.etags=dict(store.pool.map(check,store.sources[first:end]))
        assert len(ep.etags)==end-first
    t=clock()
    meta=store.admit(range(first,end),None)
    return dict(meta,heads=end-first if ep else 0,head_ns=t-start,total_ns=clock()-start)

def stage(store,lookup,i,target,origin,dict_pages,stream=False):
    h,t=store.meta[i]
    meter=dict(start=clock()-origin,wait_ns=0,stage_ns=0,bytes=0,failed_bytes=0,gets=0,retry=0)
    parts=lookup[i]
    ranges=dictionary.spans(t,parts,store.sources[i].size) if dict_pages else None
    if ranges:
        # Only the verified remote footer authorizes the shorter intervals.
        needed=[store.dictionaries[i,lo,hi] for lo,hi in ranges]
        blocks={}
        spool(store,needed,None,'Fetching dictionaries',meter,blocks)
        body=[blocks[lo] for lo,_ in ranges]
        blob=closed.frames(body) if stream else dictionary.as_column(body)
        with target.open('xb') as f:
            assert f.write(blob)==len(blob)
        return dict(meter,end=clock()-origin,dict_pages=len(ranges))
    with target.open('xb',buffering=0) as output:
        fd=output.fileno()
        assert os.pwrite(fd,h,0)==len(h) and os.pwrite(fd,t,store.sources[i].size-len(t))==len(t)
        spool(store,parts,{i:fd},f'Fetching file {i}',meter)
    return dict(meter,end=clock()-origin)

def check_vectors(raw,j,f,layout):
    pos=0
    for g in layout['groups'][f['first']:f['first']+f['groups']]:
        n=g['index_bytes']-4
        assert int.from_bytes(raw[pos:pos+4],'little')==n
        block=raw[pos+4:pos+4+n]
        if len(block)!=n or sha256(block).hexdigest()!=g['sha']:
            raise ValueError(f'wrong membership in file {j} at offset {pos}')
        pos+=n+4
    assert pos==len(raw)==f['index_bytes']

def check_masks(reader,layout):
    for c in layout['cases']:
        assert reader.probe(c)[0]==selected(layout,c['name'],reader.known)

def refresh(mode,layout,store,lookup,ep,reader,base,folder,attempt,first,*,
            generation=None,installed=None,origin=None,collect=None):
    assert collect is None or ep is None
    files=layout['files']
    end=len(files)
    version=GENERATION[mode] if generation is None else generation
    batches=cuts(first,end)
    staged=store is not None or mode in ON_DISK
    t0=clock() if origin is None else origin
    meta=admit(store,first,end) if store else None
    new=[]
    uploads=[]
    def path(i):return folder/files[i]['name']
    with ThreadPoolExecutor(max_workers=1) as loader,ThreadPoolExecutor(max_workers=FAN) as puts:
        def prepare(i):
            if mode in ON_DISK:
                return loader.submit(closed.stage,layout,i,path(i),t0,mode=='stream')
            return loader.submit(stage,store,lookup,i,path(i),t0,mode in ('dictionary','dict-smoke'))
        # A single prefetched file overlaps the four-way R2 transport with
        # the ZeroLang build. No table-sized in-memory queue.
        if staged:ready=prepare(first)
        for lo,hi in batches:
            segments=[]
            for i in range(lo,hi):
                f=files[i]
                row=dict(id=i)
                if staged:
                    row['transfer']=ready.result()
                    if i+1<end:ready=prepare(i+1)
                sent=clock()
                raw,ns=reader.create(i,attempt if staged else 0,stream=row.get('transfer',{}).get('stream',False))
                received=clock()
                check_vectors(raw,i,f,layout)
                verified=clock()
                if installed:installed(i)
                if staged:path(i).unlink()
                segments.append(encode(i,f,raw,True))
                row.update(sent=sent-t0,guest_ns=ns,received=received-t0,verified=verified-t0,
                           done=clock()-t0,encoded=len(segments[-1]))
                new.append(row)
                if generation is None and (len(new)%4==1 or i+1==end):
                    step(f'{mode} · indexed {len(new)} of {end-first} files · {(verified-t0)/1e9:.1f} s')
            body=packet(lo,hi,segments,version)
            if ep:
                uploads.append(puts.submit(send_block,ep,lo,hi,body,t0))
            elif collect is not None:
                collect(lo,hi,body)
            else:
                out=unpack(lo,hi,files,body)
                off=offsets(files)
                with (WORK/'vectors.bin').open('rb') as f:
                    assert out==os.pread(f.fileno(),off[hi]-off[lo],off[lo])
    if not ep:
        return dict(meta=meta,rows=new)
    refs,up=zip(*(p.result() for p in uploads))
    directory=base+list(refs)
    data=make_root(end,directory)
    before=clock()
    # All new packs are durable at this point. There must still be no
    # complete reference for this version until the root is acknowledged.
    if check_head(ep,name(sha256(data).hexdigest(),'idx'),sha256(data).hexdigest(),len(data)):
        raise ValueError('unexpected existing version')
    after=clock()
    token,root=finish(ep,end,directory,t0)
    elapsed=clock()-t0
    if generation is None:write(WORK/f'pipeline-{mode}.json',dict(root=token,refs=directory))
    return dict(token=token,meta=meta,rows=new,uploads=list(up),root=root,elapsed=elapsed,
                absent_before_publish=True,absence_check=after-before)

def run(mode):
    producer_input=mode in ('capture','encoder')
    local=mode in ('smoke','dict-smoke')
    dict_pages=mode in ('dictionary','dict-smoke')
    if not local and (RESULT/(mode+'.json')).exists():raise FileExistsError(mode)
    layout=manifest()
    files=layout['files']
    first=layout['jobs']['one' if local else 'bulk']['first']
    start=files[first]['first']
    step(f'{mode} · preparing source integrity checks')
    if not producer_input and mode not in ON_DISK:
        sources_in,parts=sources(layout,[],first,dict_pages)
        lookup={j:[] for j in range(first,len(files))}
        for j in lookup:
            f=files[j]
            for g in layout['groups'][f['first']:f['first']+f['groups']]:
                lookup[j].append(parts[j,g['lo'],g['lo']+g['feature_bytes']])
        assert sum(len(v) for v in lookup.values())==len(layout['groups'])-start
    else:lookup=None
    base=[] if local else [tuple(ref) for ref in read(WORK/'packs-base.json',{})['refs']]
    if not local:
        assert digest(SHARED/'restored')==layout['input']['reference']
        assert [(lo,hi) for lo,hi,*_ in base]==cuts(0,first)
    attempt=secrets.randbelow(2**32-1)+1
    folder=SHARED/'project'/f'q{attempt}'
    step(f'{mode} · loading the previous index and staging writer input')
    warm=clock()
    with ExitStack() as group:
        folder.mkdir(parents=True,exist_ok=False)
        def clear():
            for f in files[first:]:
                (folder/f['name']).unlink(missing_ok=True)
            folder.rmdir()
        group.callback(clear)
        reader=group.enter_context(server(layout,'local' if local else 'restored',cache=producer_input,encoder=mode=='encoder'))
        reader.pin((1<<start)-1)
        reader.begin_stream(compressed=mode=='stream')
        check_masks(reader,layout)
        loaded=clock()-warm
        ep=group.enter_context(remote())[0] if not local else None
        if producer_input or mode in ON_DISK:store=None
        else:store=group.enter_context(Transport(sources_in,'local' if local else 'r2',FAN,ep))
        if dict_pages:store.dictionaries=parts
        step(f'{mode} · starting a committed burst')
        outcome=refresh(mode,layout,store,lookup,ep,reader,base,folder,attempt,first)
        assert reader.known==reader.full
        check_masks(reader,layout)
        if local:
            if dict_pages:assert outcome['rows'][0]['transfer']['dict_pages']==files[first]['groups']
            reader.pin((1<<start)-1)
            raw,_=reader.create(first)
            check_vectors(raw,first,files[first],layout)
            check_masks(reader,layout)
            print('Local parity verified for both extraction paths',len(raw),flush=True)
            step('')
            return
        step(f'{mode} · verifying the newly published remote root')
        outcome['recovery']=restore(ep,files,outcome.pop('token'),SHARED/'check.tmp',layout['input']['reference'])
        os.replace(SHARED/'check.tmp',SHARED/'restored')
    outcome.update(mode=mode,route='r2',warmup_ns=loaded,mask_checks=2*len(layout['cases']),finished=now())
    outcome['summary']=audit(layout,outcome)
    record(mode,outcome)
    report(mode,outcome['summary'])
    print(outcome['summary'],flush=True)
    step('')

def audit(layout,data,checks=None):
    mode=data['mode']
    assert mode in ('capture','backfill','dictionary','encoder',*ON_DISK) and data['route']=='r2'
    capture=mode in ('capture','encoder')
    change=layout['jobs']['bulk']
    first=change['first']
    files=layout['files']
    end=len(files)
    assert data['mask_checks']==(len(layout['cases'])*2 if checks is None else checks)
    assert data['absent_before_publish'] and data['absence_check']>0
    reads=0;retries=0;body=0;last=0;stage_ns=0
    if capture or mode in ON_DISK:assert data['meta'] is None
    else:
        m=data['meta']
        assert m['heads']==end-first and m['gets']-m['retry']==2*(end-first)
        assert m['responses']=={'R2':2*(end-first)} and m['total_ns']>=m['head_ns']+m['wait_ns']
        last=m['total_ns']
    for i,row in zip(range(first,end),data['rows'],strict=True):
        f=files[i]
        if mode in ON_DISK:
            u=row['transfer']
            closed.check(f,u,mode=='stream')
            assert u['end']<=row['sent']
            stage_ns+=u['end']-u['start']
        elif not capture:
            u=row['transfer']
            reads+=u['gets'];retries+=u['retry'];body+=u['bytes']
            assert u['gets']-u['retry']==f['groups']
            cap=sum(g['feature_bytes'] for g in layout['groups'][f['first']:f['first']+f['groups']])
            if u.get('dict_pages'):
                assert mode=='dictionary' and u['dict_pages']==f['groups'] and 0<u['bytes']-u['failed_bytes']<cap
            else:assert u['bytes']-u['failed_bytes']==cap
            assert 0<u['start']<u['end']<=row['sent']
            stage_ns+=u['end']-u['start']
        assert row['id']==i and last<=row['sent']<row['received']<=row['verified']<=row['done']
        assert ('transfer' in row)==(not capture)
        assert row['guest_ns']>0 and row['encoded']>0
        last=row['done']
    upload=data['uploads']
    assert [(u['lo'],u['hi']) for u in upload]==cuts(first,end)
    r=data['root']
    assert r['bytes']==ROOT.size+LINK.size*(len(upload)+len(cuts(0,first)))
    for u in upload:assert data['rows'][u['hi']-1-first]['done']<=u['start']<u['done']<r['done']
    for u in upload+[r]:
        assert u['attempts']==[201] and u['attempted_bytes']==u['bytes'] and not u['reused']
    assert last<r['done']<=data['elapsed']
    get=data['recovery']
    assert get['reference']==layout['input']['reference'] and get['root_bytes']==r['bytes']
    assert [(u['lo'],u['hi']) for u in get['rows']]==cuts(0,first)+cuts(first,end)
    for u,v in zip(upload,get['rows'][-len(upload):],strict=True):assert u['bytes']==v['bytes']
    assert max(row['done'] for row in get['rows'])<=get['elapsed']
    def sec(ns):return round(ns/1e9,4)
    seen=data['rows'][-1]['verified']
    get_meta=data['meta'] or {}
    extras={}
    if mode in ON_DISK:
        extras=closed.stats([row['transfer'] for row in data['rows']])
        assert extras['local_bytes']==change['bytes'] and extras['dict_pages']==change['groups']
        assert extras['dict_bytes']==153418439
    if mode=='dictionary':
        extras['dict_pages']=sum(row['transfer'].get('dict_pages',0) for row in data['rows'])
        assert extras['dict_pages']==change['groups']
        assert sum(row['transfer']['bytes']-row['transfer']['failed_bytes'] for row in data['rows'])==153418439
    return dict(**extras,metadata_s=sec(get_meta.get('total_ns',0)),metadata_bytes=get_meta.get('bytes',0),
        heads=get_meta.get('heads',0),meta_gets=get_meta.get('gets',0),tries=reads,retries=retries,
        read_bytes=body,warmup_s=sec(data['warmup_ns']),puts=len(upload)+1,
        written=sum(u['bytes'] for u in upload)+r['bytes'],stage_s=sec(stage_ns),
        first_visible=sec(data['rows'][0]['verified']),visible=sec(seen),
        build_s=sec(sum(row['guest_ns'] for row in data['rows'])),
        roundtrip_s=sec(sum(row['received']-row['sent'] for row in data['rows'])),
        seconds=sec(data['elapsed']),publish_tail=sec(data['elapsed']-seen),
        guard=sec(data['absence_check']),restore_s=sec(get['elapsed']),
        coverage=[dict(files=i+1,ms=round(row['verified']/1e6,2)) for i,row in enumerate(data['rows']) if (i+1)%16==0 or i+1==end-first])

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('mode',choices=list(GENERATION))
    run(p.parse_args().mode)
