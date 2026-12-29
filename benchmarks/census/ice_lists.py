"""Optional 64-file access path for lookups too wide for ordinary directories.

Read verified index objects only. A companion is content-addressed and
usable only with its exact parent. New packed snapshots can include the
receipt atomically. Existing immutable roots can use a trusted receipt
from the catalog. Narrow reads never fetch list objects.
"""
from collections import OrderedDict,defaultdict
from struct import pack,unpack_from
from threading import Lock
import json
import pyarrow as pa

from ice_cache import PageProbe,compile_node
from ice_limits import DEFAULT,FRAME,CapacityError,directory
from ice_pages import (HEX,HEADER,WIDTH,check_bytes,pack_pages,Routing,validate_objects)
from ice_parts import (bucket,descriptor,File,load_child,summary,validate_root,Matches)
from ice_ranges import MAX_GROUP,Pack,fetch,object_at,ranges,validate_location
from ice_store import digest,dump

WIDTH_FILES=64
REGION=4
FORMAT='ZDL1'
REGIONAL='ZDL2'
# ZDL1 entries always carry 10 integers and a 64-byte hex digest. Ignore
# separators between entries, enclosing regions, offsets and routes. This
# floor can rule out an impossible build, never establish that it will fit.
MIN_ENTRY=len(dump([0,0,1,5,'0'*64,0,1,1,1,0,0]))
CODEC=pa.Codec('zstd',compression_level=1)
INT_MIN=-(1<<31)
INT_MAX=(1<<31)-1


def require_room(files,budget=DEFAULT,*,indexed_groups=0):
    """A list is a slice of one stripe, or a packet of mandatory scans."""
    packets=max((files+WIDTH_FILES-1)//WIDTH_FILES,(indexed_groups+255)//256)
    if packets*MIN_ENTRY>budget.manifest:raise CapacityError('list manifest size')


class Source(PageProbe):
    """Writer cache. Packed pages are interleaved, so read whole immutable packs."""
    def __init__(self,w):
        self.w=w
        self.prefix=w.prefix
        self.read=w.read
        self.cache=OrderedDict()
        self.size=0

    def span(self,obj,a,b,kind):
        if not 0<=a<b<=obj.size<=FRAME:raise ValueError('bad input pack size')
        if obj not in self.cache:
            while self.cache and self.size+obj.size>32<<20:
                self.size-=len(self.cache.popitem(last=False)[1])
            raw=self.w.span(obj,0,obj.size,'repack')
            if digest(raw)!=obj.sha or len(raw)!=obj.size:raise ValueError('different input pack')
            self.cache[obj]=raw
            self.size+=obj.size
        self.cache.move_to_end(obj)
        return self.cache[obj][a:b]

    def block(self,node,limit):
        _,pages,n,_=compile_node(self,node,None)
        length=16+sum(p[4]-16 for _,p in pages)
        if length>limit:raise CapacityError('stripe too wide for optional list format')
        buf=bytearray(16)
        for obj,p in pages:
            body=self.span(obj,p[2],p[2]+p[3],'repack')
            raw=self._decode((p[-1],n),p,body)
            buf.extend(raw[16:])
        width=4+4*((n+31)//32)
        HEADER.pack_into(buf,0,b'ZDI1',n,width,(length-16)//width)
        check_bytes(buf,length)
        return bytes(buf)


def group_sources(root):
    entries=defaultdict(list)
    for name,d in root['parts'].items():
        i=int(name)
        entries[i//REGION].append((i,d['hash']))
    return {str(i):sorted(items) for i,items in sorted(entries.items())}


def build_region(w,source,t,s,n,root,items,folder,packer,budget):
    """Keep posting slots in their original order, including any retired gaps."""
    r=dict(inputs=digest(dump(items)),objects=[],lists=[],routes=[])
    pending=bytearray()

    def flush():
        if not pending:return
        r['objects'].append(packer.put(bytes(pending),'lists'))
        pending.clear()

    def store(node,block):
        for body,pages in pack_pages(block,node['n']):
            node['objects'].append(packer.capture(body,pages))

    router=Routing(folder,store,r['routes'])

    def add(i,files,parts,block):
        for pos in range(0,len(parts),WIDTH_FILES):
            piece=parts[pos:pos+WIDTH_FILES]
            h=dump([[*descriptor(p,files[p]),a,b,c] for p,a,b,c in piece])
            raw=pack('<I',len(h))+h+block
            if len(raw)>budget.manifest:raise CapacityError('oversized list packet')
            data=CODEC.compress(raw,asbytes=True)
            if len(data)>MAX_GROUP:raise CapacityError('oversized compressed list packet')
            if len(data)+len(pending)>MAX_GROUP:flush()
            lo,hi=INT_MIN,INT_MAX
            if block:
                _,_,keys=check_bytes(block,len(block))
                lo,hi=int(keys[0]),int(keys[-1])
                router.add(len(r['lists']),block)
            # Each entry has at least a 64-character digest. Bound even a
            # pathological region before accumulating an oversized header.
            if len(r['lists'])>=budget.manifest//64:raise CapacityError('list region too large')
            r['lists'].append([len(r['objects']),len(pending),len(data),len(raw),digest(data),
                               i,sum(c for p,a,b,c in piece),len(piece),
                               sum(len(files[p].split_offsets) for p,a,b,c in piece),lo,hi])
            pending.extend(data)

    for i,_ in items:
        d=root['parts'][str(i)]
        _,files,child=load_child(source,t,s,n,i,d,budget)
        for stripe in child['stripes']:
            block=source.block(stripe,budget.manifest)
            add(i,files,stripe['parts'],block)
        add(i,files,[(p,first,0,nrows) for p,first,nrows in child.get('scan',())],b'')
    router.flush()
    flush()
    return r


def parent_hash(root):
    # Hash every field except the new reference back to this manifest.
    return digest(dump({k:v for k,v in root.items() if k!='lists'}))


def check_ref(ref):
    if (not isinstance(ref,(tuple,list)) or len(ref) not in (3,4) or len(ref)==4 and ref[3]!=REGIONAL
            or not isinstance(ref[0],str) or not HEX.fullmatch(ref[0])
            or any(type(x)!=int or not 0<x<=FRAME for x in ref[1:3])):
        raise ValueError('invalid companion reference')


def unpack_header(body,length):
    # Codec failures refer to bytes already in memory. Keep them distinct
    # from a transport error while retrieving the immutable object.
    try:raw=CODEC.decompress(body,length,asbytes=True)
    except OSError as exc:raise ValueError('invalid compressed list header') from exc
    if len(raw)!=length:raise ValueError('list header size')
    return json.loads(raw)


def read_meta(w,root,ref,budget=DEFAULT,*,spent=None,verify_all=False):
    check_ref(ref)
    if 'lists' in root and list(ref)!=root['lists']:raise ValueError('conflicting list receipts')
    h,size,raw=ref[:3]
    if size>budget.manifest or raw>budget.manifest:raise CapacityError('companion header budget')
    if spent is not None:
        if spent[0]+1>budget.index_reads or spent[1]+size>budget.index_bytes:
            raise CapacityError('companion header budget')
        spent[0]+=1
        spent[1]+=size
    obj,body=w.read(w.prefix+'index/'+h+'.idx','list_root')
    if obj.sha!=h or size!=len(body) or digest(body)!=h:raise ValueError('wrong list manifest')
    meta=unpack_header(body,raw)
    if meta['format']!=(REGIONAL if len(ref)==4 else FORMAT):
        raise ValueError('different list format')
    validate(meta,root,budget)
    if verify_all and meta['format']==REGIONAL:
        for _ in regions_for(w,root,meta,meta['regions'],budget):pass
    return meta


def validate(meta,root,budget=DEFAULT):
    if meta['format'] not in (FORMAT,REGIONAL) or meta['parent']!=parent_hash(root):
        raise ValueError('lists do not describe this directory')
    regions=meta['regions']
    by_region=group_sources(root)
    if regions.keys()!=by_region.keys():raise ValueError('missing list region')
    for rid,items in by_region.items():
        r=regions[rid]
        if meta['format']==FORMAT:
            validate_region(r,root,items)
            continue
        if r['inputs']!=digest(dump(items)):raise ValueError('wrong region generation')
        ref,start=r['physical']
        _,length,_=validate_location(ref)
        a,b=r['packed'],r['raw']
        if (any(type(v)!=int for v in (start,a,b,r['lists'],r['routes']))
                or not isinstance(r['hash'],str) or not HEX.fullmatch(r['hash'])
                or not 0<a<=min(MAX_GROUP,budget.manifest) or not 0<b<=budget.manifest
                or not 0<=start<=length-a or length>MAX_GROUP
                or not 0<=r['routes']<=r['lists'] or not 1<=r['lists']<=b//MIN_ENTRY):
            raise ValueError('invalid regional list header')


def validate_region(r,root,items):
    if r['inputs']!=digest(dump(items)):raise ValueError('wrong region generation')
    expected={i:root['parts'][str(i)]['counts'][1] for i,_ in items}
    sizes=[validate_location(a)[1] for a in r['objects']]
    cursor=[0]*len(sizes)
    lists=r['lists']
    for o,a,b,size,h,i,num,files,groups,lo,hi in lists:
        if (any(type(x)!=int for x in (o,a,b,size,i,num,files,groups,lo,hi)) or
                i not in expected or not 0<=o<len(cursor) or a!=cursor[o] or not 0<b<=MAX_GROUP
                or not 4<size<=FRAME or not isinstance(h,str) or not HEX.fullmatch(h) or not 1<=files<=WIDTH_FILES
                or not files<=num<=groups or not INT_MIN<=lo<=hi<=INT_MAX):
            raise ValueError('invalid list header')
        expected[i]-=num
        cursor[o]+=b
    if cursor!=sizes or any(expected.values()):raise ValueError('incomplete region coverage')
    assigned=set()
    for route in r['routes']:
        validate_objects(route)
        if type(route['n'])!=int or not 1<=route['n']==len(route['members'])<=256:
            raise ValueError('bad list route')
        for j,(k,slot) in enumerate(route['members']):
            if type(k)!=int or type(slot)!=int or j!=slot or not 0<=k<len(lists) or k in assigned:
                raise ValueError('bad list slot')
            assigned.add(k)


def regions_for(w,root,meta,ids,budget,*,spent=None,fan=8):
    """Read complete, independently verified headers for the selected regions.

    Queries reserve all selected decoded bytes and physical requests first.
    Publication and retention stream a pack at a time without a query budget.
    """
    ids=sorted(set(ids),key=int)
    entries=meta['regions']
    if meta['format']==FORMAT:
        for rid in ids:yield rid,entries[rid]
        return
    inputs=group_sources(root)
    slices=[]
    for rid in ids:
        r=entries[rid]
        ref,start=r['physical']
        slices.append((object_at(w,ref),start,start+r['packed'],rid))
    if spent is not None:
        if sum(entries[k]['raw'] for k in ids)>budget.manifest:
            raise CapacityError('selected region headers too large')
        stream=fetch(w,ranges(slices,spent,budget,fit=True),'list_region',fan=fan)
    else:
        def whole():
            packs=defaultdict(list)
            for obj,a,b,rid in slices:packs[obj].append((a,b,rid))
            for obj,pieces in packs.items():
                raw=w.span(obj,0,obj.size,'list_region')
                if len(raw)!=obj.size or digest(raw)!=obj.sha:raise ValueError('region pack checksum')
                for a,b,rid in pieces:yield rid,raw[a:b]
        stream=whole()
    seen=set()
    for rid,body in stream:
        if rid in seen:raise ValueError('duplicate region header')
        seen.add(rid)
        r=entries[rid]
        if len(body)!=r['packed'] or digest(body)!=r['hash']:
            raise ValueError('regional header checksum')
        region=unpack_header(body,r['raw'])
        validate_region(region,root,inputs[rid])
        if (len(region['lists']),len(region['routes']))!=(r['lists'],r['routes']):
            raise ValueError('regional header counts')
        yield rid,region
    if seen!=set(ids):raise ValueError('missing region header')


def encode_region(region,root,items,budget):
    validate_region(region,root,items)
    raw=dump(region)
    if len(raw)>budget.manifest:raise CapacityError('list region too large')
    body=CODEC.compress(raw,asbytes=True)
    if len(body)>min(MAX_GROUP,budget.manifest):raise CapacityError('compressed list region too large')
    return dict(inputs=region['inputs'],packed=len(body),raw=len(raw),hash=digest(body),
                lists=len(region['lists']),routes=len(region['routes'])),body


def build(w,t,s,n,root,folder,*,previous=None,budget=DEFAULT,progress=None,regional=False):
    """Build only changed regions. A retained region refers to immutable objects."""
    validate_root(root,t,s,n,budget)
    if not root.get('packed'):raise ValueError('need a packed directory')
    previous_regions={}
    old_format=None
    if previous is not None:
        if isinstance(previous,Lists):
            oldmeta=previous.admit([0,0])
            validate(oldmeta,previous._root,budget)
        else:
            oldmeta=read_meta(w,previous,previous['lists'],budget)
        previous_regions=oldmeta['regions']
        old_format=oldmeta['format']
        if old_format==REGIONAL:regional=True

    def capacity(parts):
        # Mandatory scan packets may cover more than 256 groups. Exclude
        # unconditional partitions from the stripe-based refusal test.
        require_room(sum(d['counts'][0] for d in parts),budget,
                     indexed_groups=sum(d['counts'][1] for d in parts if d['epochs'] is not None))
    sources=group_sources(root)
    if regional:
        for items in sources.values():capacity([root['parts'][str(i)] for i,_ in items])
    else:capacity(root['parts'].values())
    source=Source(w)
    packer=Pack(w,directory_kind='list_region')
    meta=dict(format=REGIONAL if regional else FORMAT,parent=parent_hash(root),regions={})
    changed=kept=0
    # The flat format adds physical offsets at flush. Reject it as soon
    # as the current lower bound alone exceeds its decoded budget.
    minimum=len(dump(meta))
    sealed=[]
    for rid,items in sources.items():
        old=previous_regions.get(rid)
        reuse=old and old['inputs']==digest(dump(items))
        if reuse:
            r=old
            kept+=1
        else:
            r=build_region(w,source,t,s,n,root,items,folder,packer,budget)
            changed+=1
        if regional and not (reuse and old_format==REGIONAL):
            # Queue until posting offsets are known, exactly as for normal
            # partition directories. Old packs stay immutable. A flat parent
            # can supply trusted region bodies directly during conversion.
            def frame(r=r,rid=rid,items=items):
                entry,body=encode_region(r,root,items,budget)
                meta['regions'][rid]=entry
                return entry,body
            packer.queue(frame,len(dump(r)))
            sealed.append(rid)
        else:
            minimum+=len(dump({rid:r}))-2+bool(meta['regions'])
            if minimum>budget.manifest:raise CapacityError('list manifest size')
            meta['regions'][rid]=r
        if progress:progress(changed+kept)
    packer.finish()
    validate(meta,root,budget)
    raw=dump(meta)
    if len(raw)>budget.manifest:raise CapacityError('list manifest size')
    body=CODEC.compress(raw,asbytes=True)
    if len(body)>budget.manifest:raise CapacityError('compressed list manifest size')
    ref=(digest(body),len(body),len(raw))
    if regional:
        # Confirm all new header bytes before exposing the parent pointer.
        # Unchanged headers are already bound to a verified prior snapshot.
        for _ in regions_for(w,root,meta,sealed,budget):pass
        ref+=(REGIONAL,)
    obj=w.put(w.prefix+'index/'+ref[0]+'.idx',body,'list_root',identical=True)
    if obj.sha!=ref[0] or obj.size!=ref[1]:raise ValueError('different list root')
    def count(key):
        return sum(r[key] if regional else len(r[key]) for r in meta['regions'].values())
    report=dict(rebuilt=changed,reused=kept,lists=count('lists'),routes=count('routes'),
                manifest=len(body),raw=len(raw))
    if regional:
        report.update(region_bytes=count('raw'),region_packed=count('packed'),sealed=len(sealed))
    return ref,report


def preflight(entries,budget):
    if sum(x[7] for x in entries)>budget.files or sum(x[8] for x in entries)>budget.groups:
        raise CapacityError('selected list inventory too large')
    if sum(x[3] for x in entries)>budget.manifest:raise CapacityError('decoded list budget')


def decode(entry,body,n,budget):
    o,a,b,size,h,i,num,count,groups,lo,hi=entry
    if len(body)!=b or digest(body)!=h:raise ValueError('list packet checksum')
    raw=CODEC.decompress(body,size,asbytes=True)
    if len(raw)!=size:raise ValueError('list packet length')
    end=4+unpack_from('<I',raw)[0]
    if not 4<end<=size:raise ValueError('list header length')
    rows=json.loads(raw[4:end])
    if len(rows)!=count:raise ValueError('descriptor count mismatch')
    block=raw[end:]
    if block:
        slots,width,keys=check_bytes(block,len(block))
        if not len(keys) or int(keys[0])!=lo or int(keys[-1])!=hi:raise ValueError('bad list key bounds')
    elif lo!=INT_MIN or hi!=INT_MAX:raise ValueError('unreachable mandatory list')
    files={}
    parts=[]
    last=0
    for p,length,nrows,offsets,first,slot,k in rows:
        if (bucket(p,n)!=i or not 1<=len(offsets)<=budget.per_file or nrows<len(offsets)
                or not 0<=offsets[0]<=offsets[-1]<length or any(x>=y for x,y in zip(offsets,offsets[1:]))
                or not 0<=first<first+k<=len(offsets)
                or block and not last<=slot<slot+k<=slots or not block and slot!=0):
            raise ValueError('invalid list descriptor')
        f=File(p,length,nrows,tuple(offsets))
        if files.setdefault(p,f)!=f:raise ValueError('inconsistent duplicate file')
        parts.append((p,first,slot,k))
        last=slot+k
    if sum(q[3] for q in parts)!=num or sum(len(q[3]) for q in rows)!=groups:
        raise ValueError('incomplete group coverage')
    return files,parts,block

def records_for_key(z,key,records):
    if z:
        yield from z.select(2,records)
    else:
        for (lo,hi),val in records:
            if lo<=key<=hi:yield val


def inline_probes(view,key,decoded,spent,z):
    """A list contains the actual posting bytes. Bound guest pages to 2,048 keys."""
    def candidates():
        for parts,block in decoded:
            n,width,keys=check_bytes(block,len(block))
            for a in range(0,len(keys),WIDTH):
                b=min(len(keys),a+WIDTH)
                yield (int(keys[a]),int(keys[b-1])),(parts,n,block,width,a,b)
    rows=[]
    needed={}
    for parts,n,block,width,a,b in records_for_key(z,key,candidates()):
        raw=HEADER.pack(b'ZDI1',n,width,b-a)+block[16+a*width:16+b*width]
        ref=(digest(raw),n)
        needed[ref]=(raw,(0,0,0,0,len(raw)))
        rows.append((ref,parts))
    def supplied(payload,cold,charged):
        return ((ref,payload[ref][0]) for ref in cold)
    masks=view.cache.probe(key,needed,None,spent,supplied)
    return [(masks[ref],parts) for ref,parts in rows]


class Lists:
    """Optional attachment. Narrow lookups load no additional metadata."""
    def __init__(self,view,root,ref,*,force=False,fan=8):
        if type(fan) is not int or not 1<=fan<=16:raise ValueError('invalid list concurrency')
        self.fan=fan
        validate_root(root,view.table,view.s,view.n,view.cache.budget)
        if not view.packed or root['identity']!=view.admitted or view.parts!={int(k):d for k,d in root['parts'].items()}:
            raise ValueError('mismatched base directory')
        check_ref(ref)
        if 'lists' in root and list(ref)!=root['lists']:raise ValueError('conflicting list receipts')
        self._root=root
        self._ref=tuple(ref)
        self._view=view
        self.force=force
        self._lock=Lock()
        self._last=None
        self.meta=None
        self.metrics=None

    def need(self,ids):
        if not ids:return False
        if self.force:return True
        b=self._view.cache.budget
        parts=self._view.parts
        f,g,_,_=summary(parts[i] for i in ids)
        return f>b.files or g>b.groups or sum(parts[i]['raw'] for i in ids)>b.manifest

    def admit(self,spent):
        if self.meta is not None:return self.meta
        meta=read_meta(self._view.w,self._root,self._ref,self._view.cache.budget,spent=spent)
        with self._lock:self.meta=meta
        return meta

    def resolve(self,ids,key,spent,z=None):
        view=self._view
        b=view.cache.budget
        meta=self.admit(spent)
        want=set(ids)
        direct=[]
        routed=[]
        rids={str(i//REGION) for i in ids}
        regions=dict(regions_for(view.w,self._root,meta,rids,b,spent=spent,fan=self.fan))
        for name in sorted(regions,key=int):
            rid=int(name)
            region=regions[name]
            lists=region['lists']
            seen=set()
            for node in region['routes']:
                members=[]
                for k,slot in node['members']:
                    seen.add(k)
                    if lists[k][5] in want:members.append((slot,(rid,k)))
                if members:routed.append(compile_node(view.w,node,members))
            direct.extend(((entry[9],entry[10]),(rid,k)) for k,entry in enumerate(lists)
                          if entry[5] in want and k not in seen)
        chosen=set(records_for_key(z,key,direct))
        if z:
            from native_reader import routes
            chosen.update(routes(z,view,routed,spent))
        else:
            for bits,members in view._resolve(key,routed,spent):
                chosen.update(k for slot,k in members if bits>>slot&1)
        entries=[]
        extents=[]
        for rid,k in sorted(chosen):
            r=regions[str(rid)]
            d=r['lists'][k]
            obj=object_at(view.w,r['objects'][d[0]])
            extents.append((obj,d[1],d[1]+d[2],len(entries)))
            entries.append(d)
        preflight(entries,b)
        pieces=ranges(extents,spent,b,fit=True)
        descriptors={}
        decoded=[]
        scan={}
        seen=set()
        for j,body in fetch(view.w,pieces,'lists',fan=self.fan):
            if j in seen:raise ValueError('duplicate list packet')
            seen.add(j)
            files,parts,block=decode(entries[j],body,view.n,b)
            for p,f in files.items():
                if descriptors.setdefault(p,f)!=f:raise ValueError('descriptor mismatch between lists')
            if block:decoded.append((parts,block))
            else:
                for p,first,_,n in parts:
                    mask=((1<<n)-1)<<first
                    if mask&scan.get(p,0):raise ValueError('overlapping mandatory lists')
                    scan[p]=scan.get(p,0)|mask
        if len(seen)!=len(entries):raise ValueError('missing list packet')
        directory(descriptors,b)
        hits=inline_probes(view,key,decoded,spent,z)
        self.metrics=dict(lists=len(entries),files=len(descriptors),ranges=len(pieces),
                          decoded=sum(d[3] for d in entries),useful=sum(d[2] for d in entries),
                          overfetch=sum(r[2]-r[1] for r in pieces)-sum(d[2] for d in entries))
        return descriptors,hits,scan

    def previous(self,key,spent,*,native=False):
        """A pinned selection belongs to a single version and planner.

        The shared reference adapter cannot seed the native SQL planner.
        Every native repeat still passes its slots to the guest.
        """
        view=self._view
        b=view.cache.budget
        with self._lock:prior=self._last
        if prior and prior[0]==key and prior[2]==b and prior[3]==native:
            if view.cache.closed:raise RuntimeError('guest session needs recovery')
            files,masks=prior[4:]
            return Matches(view.s.snapshot_id,key,dict(files),dict(masks),prior[1],*spent,b)
        return None

    def remember(self,key,ids,files,masks,*,native=False):
        b=self._view.cache.budget
        if len(files)>b.fetch_files:return
        charge=8*len(ids)+sum(len(p)+64+8*len(f.split_offsets) for p,f in files.items())
        if charge<=min(1<<20,b.cache):
            entry=(key,tuple(ids),b,native,dict(files),dict(masks))
            with self._lock:self._last=entry

    def lookup(self,ids,key,spent):
        """Retain at most one small, immutable selection. No cached row data."""
        view=self._view
        b=view.cache.budget
        inventory,blocks,masks=self.resolve(ids,key,spent)
        for bits,parts in blocks:
            for p,first,offset,count in parts:
                chosen=((bits>>offset)&((1<<count)-1))<<first
                if masks.get(p,0)&chosen:raise ValueError('overlapping lists')
                if chosen:masks[p]=masks.get(p,0)|chosen
        files={p:inventory[p] for p in masks}
        self.remember(key,ids,files,masks)
        return Matches(view.s.snapshot_id,key,files,masks,ids,*spent,b)


def attach(view,root,ref,*,force=False,fan=8):
    """Pass the publication receipt from a trusted catalog. No table mutation."""
    view.lists=Lists(view,root,ref,force=force,fan=fan)
    return view
