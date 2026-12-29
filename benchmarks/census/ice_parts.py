"""Partition directories for the optional Iceberg reader.

File content digests choose stable buckets. A tiny snapshot root routes a
signed feature key to candidate buckets via the same ZeroLang posting format
as the leaves. A reader never enumerates the table. New files get new
routing masks. Retired files are removed from the live leaf mapping first.
A stale upper hit can cost an extra directory read but cannot add a row.
"""
from collections import OrderedDict,defaultdict
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass,replace
from itertools import groupby
from struct import pack
from threading import Lock
from types import SimpleNamespace
import json
import numpy as np
import pyarrow as pa
from ice_cache import PageCache,PagedReader,PageProbe,compile_node
from ice_catalog import descriptors,check_table,check_snapshot,parent_of
from ice_index import identity,sha
from ice_limits import DEFAULT,CapacityError,directory,windowed
from ice_merge import History,MERGE_AT
from ice_pages import (HEX,PAGE_MAX,build_pages,check_bytes,checked_fold,file_id,pack_pages,put_blob,
                       source_batches,validate_objects,validate_pages)
from ice_store import dump,digest
from ice_ranges import Pack,object_at,fetch,ranges,validate_location

FORMAT='ZDI1-partitions-v1'
MAX_PARTS=4096
BAND=32
MAX_LAYERS=8

def width(n):
    if type(n)!=int or not 2<=n<=MAX_PARTS or n&(n-1):
        raise ValueError('expected power-of-two bucket count between 2 and 4096')
    return n

def list_layout(requested,prior):
    """A regional checkpoint remains regional, also after a restart."""
    if type(requested) is not bool and requested!='regional':
        raise ValueError('unknown file list layout')
    ref=prior and prior.get('lists')
    if requested=='regional' or ref and len(ref)==4:return 'regional'
    return requested or bool(ref)


def bucket(path,n):
    h=sha(path)
    if not path.endswith('.parquet') or not HEX.fullmatch(h):
        raise ValueError('immutable file digest required')
    return (int(h[:8],16)*n)>>32

def key_for(w,s,n,packed=False):
    namespace='bundles' if packed else 'parts'
    return w.prefix+f'{namespace}/{width(n)}/{int(s.snapshot_id)}.json'

def root_id(t,s,n):
    # A reader needs the pinned catalog entry, never the inventory itself.
    check_snapshot(t,s)
    return dict(identity(t,s),format=FORMAT,buckets=width(n),
                manifest=digest(s.manifest_list.encode()))

def totals(files):
    return [len(files),sum(len(f.split_offsets) for f in files.values()),
            sum(f.record_count for f in files.values()),
            sum(f.file_size_in_bytes for f in files.values())]

def stamp(s):
    return [int(s.summary[k]) for k in ('total-data-files','total-records','total-files-size')]

def file_stamp(files):
    n,_,rows,size=totals(files)
    return [n,rows,size]

def scan_inventory(t,s,budget=DEFAULT,*,skip_retired=True):
    """Admit a complete, current inventory before constructing any scan masks.

    As on bootstrap, only trusted summaries of past retirement-only data
    manifests may save a fetch. The snapshot totals must still match.
    Pass skip_retired=False for the full enumeration control.
    """
    from ice_catalog import descriptor_stream
    if t.snapshot_by_id(s.snapshot_id)!=s:raise ValueError('unrecognized snapshot')
    files={}
    groups=0
    for retired,f in descriptor_stream(t,s,skip_retired=skip_retired):
        if retired or f.file_path in files:raise ValueError('ambiguous live file')
        if len(files)>=min(budget.fetch_files,budget.files):raise CapacityError('too many files to scan')
        n=len(f.split_offsets or ())
        if not 1<=n<=budget.per_file:raise CapacityError('invalid scan file group count')
        groups+=n
        if groups>budget.groups:raise CapacityError('too many groups to scan')
        files[f.file_path]=f
    if file_stamp(files)!=stamp(s):raise ValueError('manifest did not cover snapshot')
    return files,groups


def summary(entries):
    # One pass. The query path supplies a generator of selected entries.
    files=groups=rows=size=0
    for entry in entries:
        a,b,c,d=entry['counts']
        files+=a
        groups+=b
        rows+=c
        size+=d
    return [files,groups,rows,size]

def validate_root(doc,t,s,n,budget=DEFAULT):
    # JSON numbers and booleans can compare equal in Python. The identity
    # is small. Compare its canonical bytes, including the wire types.
    if dump(doc['identity'])!=dump(root_id(t,s,n)):raise ValueError('wrong snapshot, table or routing policy')
    if type(doc.get('packed',False)) is not bool:raise ValueError('invalid layout flag')
    if 'lists' in doc:
        from ice_lists import check_ref
        if not doc.get('packed') or not isinstance(doc['lists'],list):raise ValueError('invalid companion layout')
        check_ref(doc['lists'])
    parts=doc['parts']
    if not 0<len(parts)<=n:raise ValueError('invalid partition count')
    expected=set()
    for name,d in parts.items():
        i=int(name)
        if str(i)!=name or not 0<=i<n:raise ValueError('invalid partition ID')
        a,b,c,r=d['counts']
        if (any(type(x) is not int for x in (a,b,c,r,d['packed'],d['raw'],d['lo'],d['hi'])) or
            not (1<=a<=b<=c and r>0 and HEX.fullmatch(d['hash']) and
                0<d['packed']<=budget.manifest and 0<d['raw']<=budget.manifest and
                -(1<<31)<=d['lo']<=d['hi']<1<<31)):
            raise ValueError('invalid partition header')
        if a>budget.files or b>budget.groups:raise CapacityError('partition capacity exceeded')
        if ('physical' in d)!=doc.get('packed',False):raise ValueError('inconsistent directory layout')
        if 'physical' in d:
            location,start=d['physical']
            _,size,_=validate_location(location)
            if type(start)!=int or not 0<=start<=size-d['packed']:
                raise ValueError('invalid packed directory offset')
        if d['epochs'] is None:continue  # conservative range fallback
        epochs=d['epochs']
        if not 1<=len(epochs)<=MAX_LAYERS or sorted(set(epochs))!=epochs:
            raise ValueError('invalid routing epochs')
        for seq in epochs:
            if type(seq) is not int or not 1<=seq<=s.sequence_number:raise ValueError('invalid route generation')
            expected.add((seq,i))
    total=summary(parts.values())
    if [total[0],total[2],total[3]]!=stamp(s):raise ValueError('incomplete snapshot inventory')
    for node in doc['routes']:
        validate_objects(node)
        last=-1
        if type(node['epoch']) is not int or not node['members']:raise ValueError('invalid route')
        for slot,i in node['members']:
            member=(node['epoch'],i)
            if (type(i) is not int or type(slot) is not int or member not in expected
                    or not last<slot<node['n']):
                raise ValueError('unexpected route')
            last=slot
            expected.remove(member)
    if expected:raise ValueError('unrouted partition')

def open_directory(w,t,s,n,budget=DEFAULT,*,packed=False):
    obj,data=w.read(key_for(w,s,n,packed),'part_root')
    if len(data)>budget.manifest:raise CapacityError('partition root budget exceeded')
    if obj.sha!=digest(data):raise ValueError('invalid root digest')
    doc=json.loads(data)
    validate_root(doc,t,s,n,budget)
    if bool(doc.get('packed'))!=packed:raise ValueError('incorrect layout')
    return doc

@dataclass(frozen=True)
class File:
    file_path:str
    file_size_in_bytes:int
    record_count:int
    split_offsets:tuple

def descriptor(path,f):
    return [path,f.file_size_in_bytes,f.record_count,list(f.split_offsets)]

def history(doc):
    stripes=doc['stripes']
    return sorted({z['epoch'] for z in stripes})

def bounds(doc):
    # Unindexed groups must remain reachable even for an absent key.
    if doc.get('scan'):return dict(lo=-(1<<31),hi=(1<<31)-1)
    return dict(lo=min(z['objects'][0]['pages'][0][0] for z in doc['stripes']),
                hi=max(z['objects'][-1]['pages'][-1][1] for z in doc['stripes']))

def encode_child(i,n,files,doc,epochs,budget):
    # Keep one copy of each path and the split offsets needed to verify the
    # first data read. A child is reusable independently of its parent root.
    names=sorted(files)
    slot={p:j for j,p in enumerate(names)}
    stripes=[dict(z,parts=[[slot[p],a,b,c] for p,a,b,c in z['parts']]) for z in doc['stripes']]
    payload=dict(bucket=i,width=n,identity=doc['identity'],
                 files=[descriptor(p,files[p]) for p in names],
                 stripes=stripes,routes=doc.get('routes',[]))
    if doc.get('scan'):
        if epochs is not None:raise ValueError('scan coverage must be unconditional')
        payload['scan']=[[slot[p],a,c] for p,a,c in doc['scan']]
    data=dump(payload)
    if len(data)>budget.manifest:raise CapacityError('partition directory too large')
    packed=pa.Codec('zstd',compression_level=1).compress(data,asbytes=True)
    if len(packed)>budget.manifest:raise CapacityError('compressed partition too large')
    entry=dict(hash=digest(packed),packed=len(packed),raw=len(data),counts=totals(files),
               epochs=epochs,**bounds(doc))
    return entry,packed

def child_key(w,d):return w.prefix+'index/'+d['hash']+'.idx'

def extent(w,d,i):
    ref,a=d['physical']
    return object_at(w,ref),a,a+d['packed'],i

def load_child(w,t,s,n,i,d,budget,*,body=None):
    if body is None:
        if 'physical' in d:
            obj,a,b,_=extent(w,d,i)
            body=w.span(obj,a,b,'directory')
        else:
            obj,body=w.read(child_key(w,d),'directory')
            if obj.sha!=d['hash']:raise ValueError('wrong child version')
    if len(body)!=d['packed'] or digest(body)!=d['hash']:
        raise ValueError('directory digest mismatch')
    if not 0<d['raw']<=budget.manifest:raise CapacityError('decoded directory budget exceeded')
    raw=pa.Codec('zstd').decompress(body,d['raw'],asbytes=True)
    if len(raw)!=d['raw']:raise ValueError('invalid decoded size')
    x=json.loads(raw)
    if x['bucket']!=i or x['width']!=n:raise ValueError('wrong partition')
    files={}
    for p,size,rows,offsets in x['files']:
        if (bucket(p,n)!=i or p in files or type(rows)!=int or rows<len(offsets)
                or not offsets or not 0<=offsets[0]<=offsets[-1]<size or
                any(a>=b for a,b in zip(offsets,offsets[1:]))):
            raise ValueError('invalid partition file')
        files[p]=File(p,size,rows,tuple(offsets))
    names=list(files)
    if totals(files)!=d['counts']:raise ValueError('partition counts differ')
    for z in x['stripes']:
        for part in z['parts']:
            if not 0<=part[0]<len(names):raise ValueError('invalid file ordinal')
            part[0]=names[part[0]]
    # Rebind a verified child to the snapshot that still references it.
    ident=x['identity']
    born=SimpleNamespace(snapshot_id=int(ident['snapshot']),sequence_number=ident['sequence'])
    if not 1<=born.sequence_number<=s.sequence_number:raise ValueError('future partition')
    doc=dict(identity=ident,files={p:file_id(f) for p,f in files.items()},
             stripes=x['stripes'],routes=x['routes'])
    if x.get('scan'):
        if d['epochs'] is not None or any(not 0<=j<len(names) for j,_,_ in x['scan']):
            raise ValueError('invalid scan directory')
        doc['scan']=[[names[j],a,c] for j,a,c in x['scan']]
    validate_pages(doc,t,born,files,budget)
    if d['epochs'] is not None and history(doc)!=d['epochs']:raise ValueError('route history differs')
    if any(d[k]!=v for k,v in bounds(doc).items()):raise ValueError('partition bounds differ')
    return born,files,doc

class Layer:
    """One mask per band of up to 32 new partition summaries.

    Each vector is the union of the distinct keys already folded by the
    ZeroLang leaf builder. Very wide vocabularies use a conservative range.
    No reader may interpret a missing summary as proof of absence.
    """
    def __init__(self,w,epoch,folder):
        self.w=w
        self.epoch=epoch
        self.folder=folder
        self.nodes=[]
        self.pending=[]
        self.band=None

    def reset(self):
        self.keys=np.empty(0,dtype='<i4')

    def record(self,stripe,block):
        stripe['epoch']=self.epoch
        if self.keys is None:return
        _,_,keys=check_bytes(block,len(block))
        if len(keys)>131072:self.keys=None
        else:
            self.keys=np.union1d(self.keys,keys)
            if len(self.keys)>131072:self.keys=None

    def add(self,i):
        if i//BAND!=self.band:
            self.flush()
            self.band=i//BAND
        if self.keys is None or not len(self.keys):raise ValueError('missing layer vectors')
        self.pending.append((i,self.keys))

    def flush(self):
        if not self.pending:return
        n=len(self.pending)
        frames=bytearray()
        for _,keys in self.pending:
            frames.extend(pack('<I4s',4+len(keys)*4,b'ZDK1'))
            frames.extend(keys.astype('<i4',copy=False).tobytes())
        block=checked_fold(self.folder,n,frames)
        node=dict(n=n,epoch=self.epoch,members=[[j,i] for j,(i,_) in enumerate(self.pending)],
                  objects=[put_blob(self.w,data,pages) for data,pages in pack_pages(block,n)])
        self.nodes.append(node)
        self.pending.clear()

def retained_routes(old,parts):
    for node in old.get('routes',()):
        members=[[j,i] for j,i in node['members']
                 if node['epoch'] in (parts.get(str(i),{}).get('epochs') or ())]
        if members:yield dict(node,members=members)

def reconcile(w,t,s,n,added,removed,prior,folder,*,engine=None,budget=DEFAULT,
              fan=10,source=None,progress=None,packed_layout=False,initial=None,consolidate=True,
              publish=True,with_lists=False):
    """Apply a verified delta. A precommit draft must never expose a root."""
    width(n)
    with_lists=list_layout(with_lists,prior)
    if with_lists and not packed_layout:raise ValueError('lists require packed directories')
    if with_lists is True:
        from ice_lists import require_room
        require_room(stamp(s)[0],budget)
    if initial is not None and (prior or added or removed):
        raise ValueError('ordered bootstrap cannot be mixed with a delta')
    packer=Pack(w) if packed_layout else None
    if prior and (prior['identity']['uuid']!=str(t.metadata.table_uuid)
                  or bool(prior.get('packed'))!=packed_layout
                  or prior['identity']['buckets']!=n or prior['identity']['format']!=FORMAT
                  or prior['identity']['sequence']>=s.sequence_number):
        raise ValueError('incompatible partition checkpoint')
    if not prior and removed or added.keys()&removed.keys():raise ValueError('invalid change')
    parts=dict(prior['parts']) if prior else {}
    dirty=defaultdict(lambda:({},{}))
    for k,entries in enumerate((added,removed)):
        for p,f in entries.items():
            if f.file_path!=p:raise ValueError('file identity mismatch')
            dirty[bucket(p,n)][k][p]=f
    sequence=s.sequence_number
    layer=Layer(w,sequence,folder)
    merge=History(w,prior) if consolidate and prior else None
    paths=sorted(added,key=lambda p:(bucket(p,n),p))
    def batches():
        if not paths:return
        if source:
            yield from source(paths)
        else:
            if engine is None:raise ValueError('missing index builder')
            yield from source_batches(w,added,paths,engine,budget=budget,fan=fan)
    # A bounded pipeline spans partition boundaries. Small children do
    # not start a new connection pool for every file or every group.
    groups=groupby(batches(),key=lambda x:bucket(x[0],n))
    def old(i):
        if str(i) not in parts:return None,{},None
        return load_child(w,t,s,n,i,parts[str(i)],budget)
    def load_previous(order,reads):
        if not packer or not prior:
            yield from zip(order,windowed(reads,old,order,4),strict=True)
            return
        # Only read affected descriptors. Do not read the full inventory,
        # even after a process restart. Bound each writer wave separately.
        pos=0
        while pos<len(order):
            start=pos
            size=0
            extents=[]
            while pos<len(order) and pos-start<64:
                i=order[pos]
                d=parts.get(str(i))
                if d:
                    if extents and size+d['packed']>min(budget.index_bytes//2,8<<20):break
                    size+=d['packed']
                    extents.append(extent(w,d,i))
                pos+=1
            jobs=ranges(extents,[0,0],budget)
            bodies=dict(fetch(w,jobs,'directory',fan=4))
            for i in order[start:pos]:
                if str(i) in parts:
                    yield i,load_child(w,t,s,n,i,parts[str(i)],budget,body=bodies.pop(i))
                else:yield i,(None,{},None)
    def changes(reads):
        if initial is None:
            for i,(_,before,previous) in load_previous(sorted(dirty),reads):
                plus,minus=dirty[i]
                yield i,plus,minus,before,previous
            return
        # Sorted, partition-at-a-time bootstrap for a streamed inventory.
        # Never build a table-sized Python sequence of files or frames.
        last=-1
        for i,plus in initial:
            if not last<i<n or not plus:raise ValueError('invalid partition stream')
            if any(f.file_path!=p or bucket(p,n)!=i for p,f in plus.items()):
                raise ValueError('wrong bootstrap partition')
            last=i
            yield i,plus,{}, {},None
    rebuilt=blocks=kept=packed=0
    inserted=0
    changed=set()
    pending=[]
    with ThreadPoolExecutor(max_workers=4) as reads,ThreadPoolExecutor(max_workers=4) as writes:
        # Keep hard upper bounds on prefetched manifests and pending writes.
        for i,plus,minus,before,previous in changes(reads):
            changed.add(str(i))
            inserted+=len(plus)
            live=before.copy()
            for p,f in minus.items():
                if p not in live or file_id(live.pop(p))!=file_id(f):
                    raise ValueError('retired file did not match checkpoint')
            if live.keys()&plus.keys():raise ValueError('duplicate immutable file')
            live.update(plus)
            name=str(i)
            if not live:
                del parts[name]
                continue
            directory(live,budget)
            layer.reset()
            def vectors(wanted):
                if set(wanted)!=set(plus):raise ValueError('unexpected build paths')
                if not wanted:return
                if initial is not None:
                    if source is not None:yield from source(wanted)
                    elif engine is not None:yield from source_batches(w,plus,wanted,engine,budget=budget,fan=fan)
                    else:raise ValueError('missing ordered input')
                    return
                cur,items=next(groups,(None,None))
                if cur!=i:raise ValueError('missing or misordered group batch')
                yield from items
            child,stats=build_pages(w,t,s,live,previous,folder,budget=budget,source=vectors,
                                    on_stripe=layer.record,packing=packer,merge=merge,
                                    route_after=max(1,min(256,budget.index_reads//n)))
            rebuilt+=stats['rebuilt']
            blocks+=stats['stripes']
            kept+=stats['reused']
            packed+=stats['packed']
            if progress:progress(rebuilt)
            epochs=history(child)
            old_direct=any(j!=sequence for j in epochs) and parts[name]['epochs'] is None
            # Repair legacy over-depth directories, and restore pruning after
            # a partial file retires. A genuinely wide vocabulary still uses
            # conservative ranges and need not be rescanned on every append.
            refresh=(bool(minus) or len(epochs)>MAX_LAYERS if old_direct
                     else len(epochs)>=MERGE_AT and bool(plus))
            if child.get('scan') or layer.keys is None:
                epochs=None
            elif merge and refresh and merge.refresh(i,child,epochs,layer,direct=old_direct):
                epochs=[sequence]
                layer.add(i)
            elif old_direct or len(epochs)>MAX_LAYERS:epochs=None
            elif plus:layer.add(i)
            def encode(i=i,live=live,child=child,epochs=epochs):
                entry,data=encode_child(i,n,live,child,epochs,budget)
                parts[str(i)]=entry
                return entry,data
            if packer:
                packer.queue(encode,stats['root'])
            else:
                entry,data=encode()
                if len(pending)>=4:pending.pop(0).result()
                pending.append(writes.submit(w.put,child_key(w,entry),data,'directory',identical=True))
        if next(groups,None) is not None:raise ValueError('spurious groups')
        layer.flush()
        if packer:packer.finish()
        for task in pending:task.result()
    routes=list(retained_routes(prior or {},parts))+layer.nodes
    doc=dict(identity=root_id(t,s,n),parts=parts,routes=routes)
    if packer:doc['packed']=True
    extra={}
    if with_lists:
        from ice_lists import build,read_meta
        previous=prior if prior and 'lists' in prior else None
        ref,extra['lists']=build(w,t,s,n,doc,folder,previous=previous,budget=budget,
                                 regional=with_lists=='regional')
        doc['lists']=list(ref)
        # Reread and check the binding before making any root discoverable.
        read_meta(w,doc,ref,budget)
    validate_root(doc,t,s,n,budget)
    raw=dump(doc)
    if len(raw)>budget.manifest:raise CapacityError('partition root budget exceeded')
    if publish:w.put(key_for(w,s,n,packed_layout),raw,'part_root',identical=True)
    return doc,dict(changed=len(changed),unchanged=len(parts.keys()-changed),
                    added=inserted,retired=len(removed),rebuilt=rebuilt-(merge.merged if merge else 0),
                    merged=merge.merged if merge else 0,refreshed=merge.refreshed if merge else 0,blocks=blocks,
                    kept=kept,packed=packed,root=len(raw),children=len(parts),routes=len(routes),
                    fallback=sum(d['epochs'] is None for d in parts.values()),
                    directories=sum(d['packed'] for d in parts.values()),
                    raw=sum(d['raw'] for d in parts.values()),**extra)

def delta(t,base,s,*,budget=DEFAULT):
    """Collapse a bounded history. Charge each action, even if later undone.

    Each side gets one inventory budget. A longer gap needs an intervening
    checkpoint or a streamed bootstrap. No caller gets a truncated delta.
    """
    if t.snapshot_by_id(s.snapshot_id)!=s:raise ValueError('unknown target snapshot')
    counts=[[0,0],[0,0]]
    def charge(retired,f):
        side=counts[int(retired)]
        n=len(f.split_offsets or ())
        if not 1<=n<=budget.per_file:raise CapacityError('delta file group count')
        side[0]+=1
        side[1]+=n
        if side[0]>budget.files or side[1]>budget.groups:
            raise CapacityError('delta change inventory too large')
    if base is None:
        plus,minus=descriptors(t,s,charge=charge,skip_retired=True)
        if minus or file_stamp(plus)!=stamp(s):
            raise ValueError('incomplete initial change inventory')
        return plus,minus,0
    nodes=[]
    cur=s
    while cur and cur.snapshot_id!=base.snapshot_id:
        if len(nodes)>=budget.change_snapshots:raise CapacityError('snapshot history too long')
        nodes.append(cur)
        cur=parent_of(t,cur)
    if not cur or not nodes or cur!=base:raise ValueError('cannot advance checkpoint on this branch')
    new={}
    gone={}
    # A net-zero pair still constrains the next transition. Forgetting it
    # would accept ADD, REMOVE, REMOVE, or a re-add with different offsets.
    cancelled={}
    inventory=stamp(base)
    for snap in reversed(nodes):
        plus,minus=descriptors(t,snap,changed=True,charge=charge)
        # Check every hop. A missing addition and a missing later removal
        # can cancel and leave the final totals apparently correct.
        change=zip(inventory,file_stamp(plus),file_stamp(minus),strict=True)
        inventory=[old+added-removed for old,added,removed in change]
        if inventory!=stamp(snap) or min(inventory)<0:
            raise ValueError('inconsistent intermediate snapshot totals')
        for incoming,active,cancel in ((minus,gone,new),(plus,new,gone)):
            adding=active is new
            for p,f in incoming.items():
                if p in active:raise ValueError('repeated file change')
                if p in cancel:
                    identity=file_id(f)
                    if file_id(cancel.pop(p))!=identity:raise ValueError('file identity changed')
                    cancelled[p]=(adding,identity)
                else:
                    if p in cancelled:
                        last,identity=cancelled.pop(p)
                        if last==adding:raise ValueError('repeated file change after cancellation')
                        if file_id(f)!=identity:raise ValueError('changed identity after cancellation')
                    active[p]=f
    return new,gone,len(nodes)

class Writer:
    """Compatible with the existing one-running, one-pending Latest queue."""
    def __init__(self,w,engine,folder,*,n=32,budget=DEFAULT,fan=10,source=None,packed=False,with_lists=False):
        if with_lists and not packed:raise ValueError('lists require packed directories')
        self.with_lists=list_layout(with_lists,None)
        self.w,self.engine,self.folder=w,engine,folder
        self.n,self.budget,self.fan,self.source=width(n),budget,fan,source
        self.base=self.prior=None
        self.packed=packed

    def restore(self,t,s):
        check_table(t)
        if t.snapshot_by_id(s.snapshot_id)!=s:raise ValueError('unknown checkpoint')
        self.prior=open_directory(self.w,t,s,self.n,self.budget,packed=self.packed)
        self.base=s

    def _confirm(self,t,s,doc,result,hops):
        check=open_directory(self.w,t,s,self.n,self.budget,packed=self.packed)
        if check!=doc:raise ValueError('published directory differs')
        self.prior,self.base=check,s
        return dict(sequence=s.sequence_number,hops=hops,**result)

    def bootstrap(self,t,s,*,spill_limit=None,parent=None):
        """Group an unordered catalog on disk. No existing root is replaced."""
        from ice_spool import inventory
        from ice_catalog import descriptor_stream
        check_table(t)
        if self.base or self.prior:raise ValueError('writer already initialized')
        if t.snapshot_by_id(s.snapshot_id)!=s:raise ValueError('unknown snapshot')
        if self.with_lists is True:
            from ice_lists import require_room
            require_room(stamp(s)[0],self.budget)
        stream=(f for _,f in descriptor_stream(t,s,skip_retired=True))
        with inventory(stream,s,self.n,self.budget,limit=spill_limit,parent=parent) as (initial,staging):
            doc,result=reconcile(self.w,t,s,self.n,{}, {},None,self.folder,initial=initial,
                engine=self.engine,budget=self.budget,fan=self.fan,source=self.source,
                packed_layout=self.packed,with_lists=self.with_lists)
        return self._confirm(t,s,doc,dict(result,staging=staging),0)

    def __call__(self,t,s):
        check_table(t)
        if not self.base and stamp(s)[0]>self.budget.files:return self.bootstrap(t,s)
        plus,minus,hops=delta(t,self.base,s,budget=self.budget)
        doc,result=reconcile(self.w,t,s,self.n,plus,minus,self.prior,self.folder,
                             engine=self.engine,budget=self.budget,fan=self.fan,source=self.source,
                             packed_layout=self.packed,with_lists=self.with_lists)
        return self._confirm(t,s,doc,result,hops)

class CompressedPages:
    """Verified packed ranges, charged against the same posting byte cap.

    Data only. A repeat still decodes and probes with ZeroLang. A budgeted
    lookup retains immutable bytes even if another caller evicts the entry.
    """
    def __init__(self,limit):
        self.limit=limit
        self.entries=OrderedDict()
        self.lock=Lock()
        self.size=self.peak=self.hits=self.loads=self.evicted=0

    def get(self,ref):
        with self.lock:
            body=self.entries.get(ref)
            if body is not None:
                self.entries.move_to_end(ref)
                self.hits+=1
            return body

    def insert(self,ref,body):
        if len(body)>self.limit:return
        with self.lock:
            if ref in self.entries:
                if self.entries[ref]!=body:raise ValueError('different bytes for cached posting')
                return
            while self.size+len(body)>self.limit:
                self.size-=len(self.entries.popitem(last=False)[1])
                self.evicted+=1
            self.entries[ref]=body
            self.size+=len(body)
            self.peak=max(self.size,self.peak)
            self.loads+=1

    def metrics(self):
        return dict(bytes=self.size,peak=self.peak,limit=self.limit,entries=len(self.entries),
                    hits=self.hits,loads=self.loads,evicted=self.evicted)

    def clear(self):
        with self.lock:
            self.entries.clear()
            self.size=0

class AdjustablePages(PageCache):
    """Transfer a portion of the guest allowance to the encoded cache."""
    def __init__(self,guest,budget):
        super().__init__(guest,budget)
        self.maximum=budget

    def reserve(self,amount):
        if not 0<=amount<=self.maximum.cache-PAGE_MAX:
            raise ValueError('reservation leaves too little for a posting page')
        target=replace(self.maximum,cache=self.maximum.cache-amount)
        with self.lock:
            if self.closed:raise RuntimeError('guest session needs recovery')
            while self.size>target.cache:self._remove()
            self.budget=target

class DirectoryCache:
    """LRU of decoded child descriptors, separate from ZeroLang's posting pages.

    Bytes count the uncompressed serialized data, not Python object overhead.
    The lock protects directory metadata. Downloads and decoding happen
    outside the lock. Readers retain immutable child objects across eviction.
    """
    def __init__(self,pages,*,capacity=None,slots=64):
        self.pages=pages
        self.budget=pages.budget
        self.limit=self.budget.manifest if capacity is None else capacity
        if not 1<=self.limit<=self.budget.manifest or not 1<=slots<=MAX_PARTS:
            raise ValueError('invalid directory cache')
        self.slots=slots
        self.compressed=None
        self.adaptive=False
        self.start_evictions=pages.evicted
        self.entries=OrderedDict()
        self.lock=Lock()
        self.size=self.peak=self.hits=self.loads=self.evicted=0

    @classmethod
    def for_guest(cls,guest,budget=None,*,compressed=0,adaptive=False,**kwargs):
        # Directory routing adds small pages. Use the full guest slot table,
        # keep the 4 MiB byte limit and honor smaller caller-imposed caps.
        if budget is None:budget=replace(DEFAULT,pages=256)
        if type(compressed) is not int or not 0<=compressed<budget.cache:
            raise ValueError('invalid compressed cache allowance')
        if adaptive and (compressed or budget.cache<2*PAGE_MAX):
            raise ValueError('invalid adaptive cache allowance')
        pages=(AdjustablePages(guest,budget) if adaptive else
               PageCache(guest,replace(budget,cache=budget.cache-compressed)))
        try:
            result=cls(pages,**kwargs)
            result.adaptive=adaptive
            if compressed:result.compressed=CompressedPages(compressed)
            return result
        except BaseException:
            pages.close()
            raise

    def metrics(self):
        return dict(bytes=self.size,peak=self.peak,entries=len(self.entries),
                    hits=self.hits,loads=self.loads,evicted=self.evicted)

    def clear(self):
        with self.lock:
            self.entries.clear()
            self.size=0
            if self.compressed:self.compressed.clear()
            self.pages.clear()
            if self.adaptive:
                self.compressed=None
                self.pages.reserve(0)
                self.start_evictions=self.pages.evicted

    def check_pressure(self):
        # Only after a complete successful probe. No in-flight page handles
        # may move before the ZeroLang guest has returned their masks.
        with self.lock:
            if not self.adaptive or self.compressed or self.pages.evicted==self.start_evictions:return
            amount=self.budget.cache//2
            self.pages.reserve(amount)
            self.compressed=CompressedPages(amount)

    def _cached(self,view,i,d):
        h=d['hash']
        if h not in self.entries:return None
        (meta,uuid,n,j,seq),item=self.entries[h]
        if (meta!=d or uuid!=view.uuid or n!=view.n or j!=i or seq>view.s.sequence_number):
            raise ValueError('cached directory metadata mismatch')
        self.entries.move_to_end(h)
        return item

    def _admit(self,view,i,seq,item):
        d=view.parts[i]
        with self.lock:
            self.loads+=1
            if d['raw']>self.limit or self._cached(view,i,d) is not None:return
            while self.size+d['raw']>self.limit or len(self.entries)>=self.slots:
                _,(old,_)=self.entries.popitem(last=False)
                self.size-=old[0]['raw']
                self.evicted+=1
            self.entries[d['hash']]=((d,view.uuid,view.n,i,seq),item)
            self.size+=d['raw']
            self.peak=max(self.peak,self.size)

    def children(self,view,ids,spent):
        entries=view.parts
        b=self.budget
        total=summary(entries[i] for i in ids)
        if total[0]>b.files or total[1]>b.groups:
            raise CapacityError('selected directory inventory too large')
        if sum(entries[i]['raw'] for i in ids)>b.manifest:
            raise CapacityError('decoded directory working set too large')
        ready={}
        cold=[]
        with self.lock:
            for i in ids:
                item=self._cached(view,i,entries[i])
                if item is None:cold.append(i)
                else:
                    self.hits+=1
                    ready[i]=item
        if cold:
            def load(i,body=None):
                born,files,doc=load_child(view.w,view.table,view.s,view.n,i,entries[i],b,body=body)
                child=PagedReader(view.w,view.table,born,files,doc,self.pages)
                return born.sequence_number,(files,child.routes,child.stripes,child.scan)
            def fetched():
                if view.packed:
                    jobs=ranges([extent(view.w,entries[i],i) for i in cold],spent,b)
                    for i,body in fetch(view.w,jobs,'directory'):yield i,load(i,body)
                    return
                spent[0]+=len(cold)
                spent[1]+=sum(entries[i]['packed'] for i in cold)
                if spent[0]>b.index_reads or spent[1]>b.index_bytes:
                    raise CapacityError('combined directory and posting budget exceeded')
                workers=min(8,len(cold))
                with ThreadPoolExecutor(max_workers=workers) as pool:
                    yield from zip(cold,windowed(pool,load,cold,workers),strict=True)
            for i,(seq,item) in fetched():
                ready[i]=item
                self._admit(view,i,seq,item)
        return [ready[i] for i in ids]

@dataclass(frozen=True)
class Matches:
    """Only emit positive entries. Negative or unresolved results never mix."""
    snapshot:int
    key:int
    files:dict
    masks:dict
    candidates:tuple
    reads:int
    size:int
    budget:object
    coverage:str='current'

    def query(self,w,db,s,case):
        from ice_sql import selective
        if s.snapshot_id!=self.snapshot or case['key']!=self.key:raise ValueError('stale selection')
        return selective(w,db,s,self.files,case,self.masks,self.coverage,budget=self.budget)

@dataclass(frozen=True)
class Pending:
    """A pinned, unindexed descendant. Reuse only unchanged positive hits.

    Pay for changed manifests once per target snapshot. The old view stays
    valid. No need to fetch a list of the other, unchanged files.
    """
    base:object
    target:object
    added:dict
    removed:dict
    hops:int

    def lookup(self,key,*,spent=None):
        prior=self.base.lookup(key,spent=spent)
        files={}
        masks={}
        for p,f in prior.files.items():
            if p in self.removed:
                if file_id(f)!=file_id(self.removed[p]):
                    raise ValueError('retired selection disagrees with base')
                continue
            if p in self.added:raise ValueError('new path already active')
            files[p]=f
            masks[p]=prior.masks[p]
        files.update(self.added)
        directory(files,prior.budget)
        if len(files)>prior.budget.fetch_files:raise CapacityError('uncovered file limit exceeded')
        for p,f in self.added.items():masks[p]=(1<<len(f.split_offsets))-1
        return Matches(self.target.snapshot_id,key,files,masks,prior.candidates,
                       prior.reads,prior.size,prior.budget,'waiting')

class PartitionReader(PageProbe):
    def __init__(self,w,t,s,n,cache,doc):
        self.w,self.table,self.s,self.n=w,t,s,n
        self.uuid=str(t.metadata.table_uuid)
        self.directories=cache
        self.cache=cache.pages
        validate_root(doc,t,s,n,cache.budget)
        self.packed=bool(doc.get('packed'))
        self.admitted=dict(doc['identity'])
        self.lists=None
        if self.packed:self._batch=self._group_pages
        self.parts={int(i):d for i,d in doc['parts'].items()}
        self.direct=[(i,d['lo'],d['hi']) for i,d in self.parts.items() if d['epochs'] is None]
        self.nodes=[compile_node(w,r,r['members']) for r in doc['routes']]
        if 'lists' in doc:
            from ice_lists import attach
            attach(self,doc,doc['lists'])

    @classmethod
    def open(cls,w,t,s,cache,*,n=32,packed=False):
        check_table(t)
        if t.snapshot_by_id(s.snapshot_id)!=s:raise ValueError('unknown snapshot')
        doc=open_directory(w,t,s,n,cache.budget,packed=packed)
        return cls(w,t,s,n,cache,doc)

    def follow(self,t,s):
        """Bind the fallback once, outside the current-snapshot read path."""
        check_table(t)
        if str(t.metadata.table_uuid)!=self.uuid:raise ValueError('different Iceberg table')
        if s==self.s and t.snapshot_by_id(s.snapshot_id)==s:return self
        b=self.cache.budget
        plus,minus,hops=delta(t,self.s,s,budget=b)
        if len(plus)>b.fetch_files:raise CapacityError('uncovered file limit exceeded')
        directory(plus,b)
        directory(minus,b)
        change=zip(stamp(self.s),file_stamp(plus),file_stamp(minus),strict=True)
        if [base+added-removed for base,added,removed in change]!=stamp(s):
            raise ValueError('incomplete change inventory')
        return Pending(self,s,plus,minus,hops)

    def _group_pages(self,needed,cold,spent):
        cached=self.directories.compressed
        reusable=[]
        items=[]
        for ref in cold:
            body=cached.get(ref) if cached else None
            if body is not None:
                reusable.append((ref,body))
                continue
            obj,p=needed[ref]
            items.append((obj,p[2],p[2]+p[3],ref))
        plan=ranges(items,spent,self.cache.budget)
        def load():
            for ref,body in reusable:
                yield ref,self._decode(ref,needed[ref][1],body)
            for ref,data in fetch(self.w,plan,'page'):
                raw=self._decode(ref,needed[ref][1],data)
                if cached:cached.insert(ref,data)
                yield ref,raw
        return load()

    def lookup(self,key,*,spent=None):
        if type(key) is not int or not -(1<<31)<=key<1<<31:raise ValueError('expected signed INT32')
        # The pinned root is admitted once. Pass the opening cost in spent
        # when root discovery and lookup share one cold request budget.
        if spent is None:spent=[0,0]
        if len(spent)!=2 or any(type(x) is not int or x<0 for x in spent):
            raise ValueError('bad index charge')
        if spent[0]>self.cache.budget.index_reads or spent[1]>self.cache.budget.index_bytes:
            raise CapacityError('initial index charge exceeds request budget')
        if self.lists:
            hit=self.lists.previous(key,spent)
            if hit is not None:return hit
        ids={i for i,lo,hi in self.direct if lo<=key<=hi}
        for hits,members in self._resolve(key,self.nodes,spent):
            ids.update(i for slot,i in members if hits>>slot&1)
        ids=tuple(sorted(ids))
        if self.lists and self.lists.need(ids):return self.lists.lookup(ids,key,spent)
        selected=self.directories.children(self,ids,spent)
        # Probe all selected partitions together, not one network wave
        # per bucket. Reuse one spending counter across all three levels.
        routes=[]
        nodes=[]
        out={}
        for _,upper,leaves,scan in selected:
            routes.extend(upper)
            nodes.extend(leaves)
            if scan:out.update(scan)
        if routes:
            for hits,members in self._resolve(key,routes,spent):
                nodes.extend(leaf for slot,leaf in members if hits>>slot&1)
        for hits,parts in self._resolve(key,nodes,spent):
            for path,first,offset,count in parts:
                bits=((hits>>offset)&((1<<count)-1))<<first
                if bits:out[path]=out.get(path,0)|bits
        tables=dict(zip(ids,selected,strict=True))
        files={p:tables[bucket(p,self.n)][0][p] for p in out}
        if len(files)!=len(out):raise ValueError('missing positive file descriptor')
        if self.packed and self.directories.adaptive:self.directories.check_pressure()
        if self.lists:self.lists.remember(key,ids,files,out)
        return Matches(self.s.snapshot_id,key,files,out,ids,*spent,self.cache.budget)
