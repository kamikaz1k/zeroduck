"""Key-range pages of inverted group masks. The encoder and lookup are ZeroLang.

A stripe is a ZDI1 directory over up to 256 groups. Split at record
boundaries, compress independently and pack pages into immutable objects.
A snapshot maps each stripe's physical mask bits to its live file ranges.
Removing a file never changes the positions of its surviving neighbors.
"""
from collections import deque
from concurrent.futures import ThreadPoolExecutor
from struct import Struct,pack
import json,re
import numpy as np
import pyarrow as pa
from ice_index import identity,lists,file_spans,read_frames,validate,publish,checked_build,NeedsScan,runs
from ice_limits import DEFAULT,CapacityError,directory,windowed,FRAME
from ice_store import clock,digest,dump
from ice_read import retrieve

HEADER=Struct('<4sIII')
MAX_PAIRS=1<<22
WIDTH=2048
PAGE_MAX=16+WIDTH*36
FORMAT='ZDI1-ranges-v1'
HEX=re.compile('[a-f0-9]{64}')

def root(w,s,namespace):
    if namespace not in ('index','pages','staged','queue'):raise ValueError('unknown namespace')
    return w.prefix+namespace+'/'+str(s.snapshot_id)+'.json'

def file_id(f):
    return [f.file_size_in_bytes,f.record_count,len(f.split_offsets),digest(dump(list(f.split_offsets)))]

def page_id(t,s):return dict(identity(t,s),format=FORMAT)

def check_bytes(b,n):
    if len(b)!=n or len(b)<16:raise ValueError('truncated posting list')
    magic,groups,width,count=HEADER.unpack_from(b)
    if (magic!=b'ZDI1' or not 1<=groups<=256 or width!=4+4*((groups+31)//32)
            or count>MAX_PAIRS or len(b)!=16+width*count):
        raise ValueError('invalid posting list')
    keys=np.ndarray((count,),dtype='<i4',buffer=b,offset=16,strides=(width,)) if count else np.empty(0,dtype='<i4')
    if np.any(keys[1:]<=keys[:-1]):raise ValueError('unordered postings')
    return groups,width,keys

def validate_pages(doc,t,s,files,budget=DEFAULT):
    directory(files,budget)
    if doc['identity']!=page_id(t,s) or doc['files']!={k:file_id(f) for k,f in files.items()}:
        raise ValueError('wrong table, snapshot or files')
    cursor={k:0 for k in files}
    # Exactly one of a posting slot or an explicit scan covers each group.
    # Match scan runs by offset so duplicate or overlapping runs cannot hide gaps.
    scan={}
    for path,first,length in doc.get('scan',()):
        if (path not in files or type(first)!=int or type(length)!=int or first<0 or length<1
                or first+length>len(files[path].split_offsets) or (path,first) in scan):
            raise ValueError('invalid scan coverage')
        scan[path,first]=length
    def advance(path):
        while (path,cursor[path]) in scan:cursor[path]+=scan.pop((path,cursor[path]))
    if scan:
        for path in files:advance(path)
    for stripe in doc['stripes']:
        n=stripe['n']
        if not 1<=n<=256 or not stripe['parts'] or not stripe['objects']:raise ValueError('invalid stripe')
        end=0
        for path,first,offset,count in stripe['parts']:
            if (path not in cursor or cursor[path]!=first or count<=0 or
                    offset<end or offset+count>n):raise ValueError('invalid live mapping')
            end=offset+count
            cursor[path]+=count
            if scan:advance(path)
    routed=set()
    for node in doc.get('routes',()):
        if not 1<=node['n']<=256 or not node['members'] or not node['objects']:
            raise ValueError('invalid routing page')
        last=-1
        for i,slot,h in node['members']:
            if (not 0<=i<len(doc['stripes']) or i in routed or not last<slot<node['n']
                    or stripe_digest(doc['stripes'][i])!=h):
                raise ValueError('invalid routing member')
            last=slot
            routed.add(i)
    if scan or any(cursor[k]!=len(f.split_offsets) for k,f in files.items()):
        raise ValueError('incomplete coverage')
    from itertools import chain
    for stripe in chain(doc['stripes'],doc.get('routes',())):
        validate_objects(stripe)

def validate_objects(stripe):
    n=stripe['n']
    if not 1<=n<=256 or not stripe['objects']:raise ValueError('empty posting block')
    bound=-(1<<31)
    for obj in stripe['objects']:
        if (not HEX.fullmatch(obj['sha']) or not 0<obj['size']<=FRAME
                or not obj['pages'] or not isinstance(obj['tag'],str)):raise ValueError('invalid page object')
        pos=0
        for lo,hi,start,size,raw,check in obj['pages']:
            width=4+4*((n+31)//32)
            if not (bound<=lo<=hi<1<<31 and start==pos and 0<size<=PAGE_MAX+1024
                    and 16<raw<=16+width*WIDTH and (raw-16)%width==0 and HEX.fullmatch(check)):
                raise ValueError('invalid page bounds')
            pos+=size
            bound=hi+1
        if pos!=obj['size']:raise ValueError('invalid object length')

def open_root(w,t,s,files,*,namespace='index',budget=DEFAULT):
    directory(files,budget)
    _,body=w.read(root(w,s,namespace),'root')
    if len(body)>budget.manifest:raise CapacityError('manifest budget exceeded')
    data=json.loads(body)
    if data['identity']==identity(t,s):validate(data['entries'],files,budget)
    else:validate_pages(data,t,s,files,budget)
    return data

def source_batches(w,files,paths,engine,*,budget,fan):
    """Stream at most 30 groups to fit even maximum-size dictionary replies."""
    if not 1<=fan<=32:raise CapacityError('invalid dictionary concurrency')
    slices=((k,first,min(30,len(files[k].split_offsets)-first)) for k in paths
            for first in range(0,len(files[k].split_offsets),30))
    with ThreadPoolExecutor(max_workers=fan) as requests,ThreadPoolExecutor(max_workers=3) as pool:
        # Resolve one footer per file even when it spans several batches.
        def tasks():
            active=None
            for k,i,n in slices:
                if k!=active:
                    active=k
                    future=pool.submit(file_spans,w,files[k],budget.per_file,partial=True)
                yield k,i,n,future
        def get(task):
            k,i,n,future=task
            obj,rows,parts=future.result()
            spans=parts[i:i+n]
            batch=[]
            for a,b in runs(spans):
                body=None if spans[a] is None else read_frames(w,obj,spans[a:b],requests)[0]
                batch.append((k,i+a,rows[i+a:i+b],body))
            return batch
        for batch in windowed(pool,get,tasks(),3):
            for k,i,rows,body in batch:
                yield k,i,rows,None if body is None else checked_build(engine,len(rows),body)

def old_batches(w,old,paths):
    with ThreadPoolExecutor(max_workers=4) as pool:
        for k,raw in zip(paths,windowed(pool,lambda p:retrieve(w,old[p]),paths,4),strict=True):
            yield k,0,old[k]['rows'],raw

def checked_fold(engine,n,frames):
    """Verify the signed key -> group relation before packing any new block.

    Every distinct input pair must have its bit. Counting all bits, including
    padding, then rules out extras. This also checks both routing levels.
    Work on bounded slices instead of expanding a keys x groups bit matrix.
    """
    block=engine.fold(n,frames)
    groups,width,keys=check_bytes(block,len(block))
    if groups!=n:raise ValueError('wrong posting group count')
    data=np.frombuffer(block,offset=16,dtype='<u4').reshape(len(keys),width//4)
    words=data[:,1:]
    population=0
    for first in range(0,len(keys),32768):
        chunk=words[first:first+32768]
        if not np.all(chunk.any(axis=1)):raise ValueError('posting with no members')
        population+=int(np.bitwise_count(chunk).sum())
    ordered=np.ascontiguousarray(keys)
    pairs=0
    for slot,frame in enumerate(lists(memoryview(frames),range(n))):
        wanted=np.frombuffer(frame,offset=4,dtype='<i4')
        if np.any(wanted[1:]<=wanted[:-1]):raise ValueError('unordered input key list')
        pairs+=len(wanted)
        rows=np.searchsorted(ordered,wanted)
        if (np.any(rows==len(keys)) or not np.array_equal(ordered[rows],wanted)
                or not np.all(words[rows,slot//32] & (1<<(slot%32)))):
            raise ValueError(f'missing posting for group {slot}')
    if population!=pairs:raise ValueError('unexpected posting bits')
    return block

def fold_batches(batches,engine):
    frames=bytearray()
    parts=[]
    pairs=n=0
    for path,first,rows,raw in batches:
        for j,keys in enumerate(lists(raw,rows)):
            count=len(keys)//4-1
            if n==256 or pairs+count>MAX_PAIRS:
                yield n,parts,checked_fold(engine,n,frames)
                frames=bytearray()
                parts=[]
                pairs=n=0
            if parts and parts[-1][0]==path and parts[-1][1]+parts[-1][3]==first+j:parts[-1][3]+=1
            else:parts.append([path,first+j,n,1])
            frames.extend(pack('<I',len(keys)))
            frames.extend(keys)
            pairs+=count
            n+=1
    if n:yield n,parts,checked_fold(engine,n,frames)

def pack_pages(block,n):
    groups,width,keys=check_bytes(block,len(block))
    if n!=groups:raise ValueError('unexpected fold width')
    codec=pa.Codec('zstd',compression_level=1)
    obj=bytearray()
    pages=[]
    for i in range(0,len(keys),WIDTH):
        end=min(i+WIDTH,len(keys))
        raw=HEADER.pack(b'ZDI1',n,width,end-i)+block[16+width*i:16+width*end]
        part=codec.compress(raw,asbytes=True)
        if len(part)+len(obj)>FRAME:
            yield bytes(obj),pages
            obj=bytearray()
            pages=[]
        pages.append([int(keys[i]),int(keys[end-1]),len(obj),len(part),len(raw),digest(part)])
        obj.extend(part)
    if obj:yield bytes(obj),pages

def stripe_digest(stripe):
    return digest(dump([stripe['n'],[obj['sha'] for obj in stripe['objects']]]))

def retained(previous,files):
    result=[]
    directories=[]
    index={}
    if previous:
        for i,stripe in enumerate(previous['stripes']):
            live=[part for part in stripe['parts'] if part[0] in files]
            if live:
                index[i]=len(result)
                result.append(dict(stripe,parts=live))
        for layer in previous.get('routes',()):
            keep=[[index[i],slot,h] for i,slot,h in layer['members'] if i in index]
            if keep:directories.append(dict(layer,members=keep))
    return result,directories

class Routing:
    """Fold the complete keys of overlapping leaves into another ZDI1.

    The second-level mask selects up to 256 leaf stripes. A physically
    retired position cannot select a different child. Leaves too wide for
    one dictionary stay direct and must be probed as before.
    """
    def __init__(self,folder,store,output):
        self.folder=folder
        self.store=store
        self.output=output
        self.reset()

    def reset(self):
        self.bounds=[]
        self.frames=bytearray()
        self.ordinals=[]
        self.pairs=0

    def add(self,i,block):
        _,_,keys=check_bytes(block,len(block))
        if not 1<=len(keys)<=131072:return
        if len(self.ordinals)>=256 or self.pairs+len(keys)>MAX_PAIRS:self.flush()
        self.pairs+=len(keys)
        self.ordinals.append(i)
        self.bounds.append((int(keys[0]),int(keys[-1])))
        self.frames.extend(pack('<I4s',4+len(keys)*4,b'ZDK1'))
        self.frames.extend(keys.tobytes())

    def flush(self):
        if not self.bounds:return
        ranges=sorted(self.bounds)
        # A single lookup can already rule out all but one disjoint leaf.
        if any(a[1]>=b[0] for a,b in zip(ranges,ranges[1:])):
            n=len(ranges)
            folded=checked_fold(self.folder,n,self.frames)
            node=dict(n=n,members=[[i,j] for j,i in enumerate(self.ordinals)],objects=[])
            self.output.append(node)
            self.store(node,folded)
        self.reset()

def put_blob(w,data,pages):
    h=digest(data)
    obj=w.put(w.prefix+'index/'+h+'.idx',data,'postings',identical=True)
    return dict(sha=h,tag=obj.tag,size=len(data),pages=pages)

def build_pages(w,t,s,files,previous,folder,*,engine=None,source=None,budget=DEFAULT,
                fan=10,progress=None,routing=True,on_stripe=None,packing=None,route_after=256,
                merge=None):
    """Build an unpublished snapshot, optionally from the compactor's own verified lists."""
    start=clock()
    directory(files,budget)
    fid={k:file_id(f) for k,f in files.items()}
    if previous and (previous['identity']['uuid']!=str(t.metadata.table_uuid)
                     or previous['identity']['field']!=2):
        raise ValueError('wrong source table')
    compact=previous and previous['identity']['format']==FORMAT
    keep=previous['files'] if compact else {}
    for path in files.keys()&keep.keys():
        if keep[path]!=fid[path]:raise ValueError('immutable descriptor changed')
    stripes,routes=retained(previous if compact else None,files)
    paths=sorted(files.keys()-keep.keys())
    tail=merge.tail(stripes,routes) if merge and paths else []
    reused=len(stripes)
    doc=dict(identity=page_id(t,s),files=fid,stripes=stripes)
    scan=[r for r in previous.get('scan',()) if r[0] in files] if compact else []
    old_count=len(routes)
    if routes:doc['routes']=routes
    start_size=len(dump(doc))
    if start_size>budget.manifest:raise CapacityError('manifest budget exceeded')
    def batches():
        if source is not None:
            yield from source(paths)
            return
        legacy=previous['entries'] if previous and not compact else {}
        eligible=[]
        for k in paths:
            if k in legacy:
                validate({k:legacy[k]},{k:files[k]})
                eligible.append(k)
        if eligible:yield from old_batches(w,legacy,eligible)
        reads=[k for k in paths if k not in legacy]
        if reads:
            if engine is None:raise ValueError('no input for changed files')
            yield from source_batches(w,files,reads,engine,budget=budget,fan=fan)
    def covered():
        if tail:yield from merge.recover(tail)
        for path,first,rows,raw in batches():
            if raw is None:scan.append([path,first,len(rows)])
            else:yield path,first,rows,raw
    pending=deque()
    total=written=peak=0
    def release():
        target,fut=pending.popleft()
        target.append(fut.result())
    size=start_size
    with ThreadPoolExecutor(max_workers=3) as uploads:
        def store(stripe,block):
            nonlocal size,peak,written
            size+=len(dump(stripe))
            for data,pages in pack_pages(block,stripe['n']):
                if len(pending)>=3:release()
                size+=len(dump(pages))
                if size>budget.manifest:raise CapacityError('manifest budget exceeded')
                written+=len(data)
                if packing is not None:
                    stripe['objects'].append(packing.capture(data,pages))
                    continue
                pending.append((stripe['objects'],uploads.submit(put_blob,w,data,pages)))
                peak=max(peak,len(pending))
        # A full fan of 256 directly addressable leaves is one routing
        # block. Keep the original layout byte-for-byte on smaller builds.
        minimum=reused+(sum(len(files[k].split_offsets) for k in paths)+255)//256
        upper=Routing(folder,store,routes) if routing and (routes or minimum>min(route_after,budget.index_reads)) else None
        for n,parts,block in fold_batches(covered(),folder):
            stripe=dict(n=n,parts=parts,objects=[])
            if on_stripe:on_stripe(stripe,block)
            stripes.append(stripe)
            total+=n
            store(stripe,block)
            if upper:upper.add(len(stripes)-1,block)
            if progress:progress(total)
        if upper:upper.flush()
        while pending:release()
    if routes:
        doc['routes']=routes
        for node in routes[old_count:]:
            for entry in node['members']:entry.append(stripe_digest(stripes[entry[0]]))
    if scan:doc['scan']=scan
    validate_pages(doc,t,s,files,budget)
    root_size=len(dump(doc))
    if root_size>budget.manifest:raise CapacityError('manifest budget exceeded')
    stats=dict(added=len(paths),unchanged=len(files)-len(paths),rebuilt=total,
               stripes=len(stripes),reused=reused,packed=written,root=root_size,
               peak_uploads=peak,build=clock()-start)
    if routes:stats.update(routes=len(routes),reused_routes=old_count)
    if scan:stats['scan_groups']=sum(row[2] for row in scan)
    return doc,stats

def publish_pages(w,t,s,files,doc,*,namespace='index',budget=DEFAULT):
    validate_pages(doc,t,s,files,budget)
    data=dump(doc)
    if len(data)>budget.manifest:raise CapacityError('manifest budget exceeded')
    w.put(root(w,s,namespace),data,'root',identical=True)

def update(w,t,s,files,previous,engine,folder,*,budget=DEFAULT,fan=10,progress=None,force=False,namespace='index',source=None,routing=True):
    """One root per snapshot. Use the small format directly when it fits."""
    if not force and source is None and namespace=='index' and (not previous or previous['identity']['format']!=FORMAT):
        try:
            directory(files,budget,resident=True)
            old=previous['entries'] if previous else {}
            if previous and (previous['identity']['uuid']!=str(t.metadata.table_uuid)
                             or previous['identity']['field']!=2):
                raise ValueError('wrong table')
            result=publish(w,t,s,files,old,engine,fan=fan,budget=budget)
            return dict(kind='resident',result=result)
        except (CapacityError,NeedsScan):
            # Newly discovered density may exceed the advertised resident
            # budget. Its immutable fragments can remain orphaned, no root.
            pass
    doc,result=build_pages(w,t,s,files,previous,folder,engine=engine,budget=budget,fan=fan,progress=progress,source=source,routing=routing)
    publish_pages(w,t,s,files,doc,namespace=namespace,budget=budget)
    return dict(kind='paged',result=result)
