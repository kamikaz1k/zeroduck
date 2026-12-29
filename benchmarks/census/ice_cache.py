"""Read only the posting pages containing a signed key. Serialized guest sessions."""
from bisect import bisect_left
from collections import OrderedDict
from concurrent.futures import ThreadPoolExecutor
from threading import Lock
import pyarrow as pa
from ice_limits import CapacityError,DEFAULT,windowed
from ice_pages import FORMAT,check_bytes,open_root,validate_pages
from ice_store import Object,digest
from ice_read import install,masks

class PageCache:
    """One byte-limited LRU per ZeroLang guest. No SQL answers are cached."""
    def __init__(self,guest,budget=DEFAULT):
        if getattr(guest,'page_cache',None) is not None:
            raise ValueError('guest already has a page cache')
        guest.page_cache=self
        self.guest=guest
        self.budget=budget
        self.entries=OrderedDict()
        self.free=list(reversed(range(budget.pages)))
        self.size=self.peak=self.evicted=self.loads=self.hits=self.high=0
        self.lock=Lock()
        self.closed=False

    def metrics(self):
        return dict(bytes=self.size,slots=len(self.entries),peak=self.peak,high=self.high,
                    evictions=self.evicted,loads=self.loads,hits=self.hits)

    def _remove(self):
        ref=next(iter(self.entries))
        slot,n=self.entries[ref]
        try:self.guest.drop_page(slot)
        except BaseException:
            # The guest may have acted even if the acknowledgement failed.
            # Its stream and slot map can only be discarded together.
            self.closed=True
            raise
        del self.entries[ref]
        self.free.append(slot)
        self.size-=n
        self.evicted+=1

    def clear(self):
        with self.lock:
            if self.closed:raise RuntimeError('guest session needs recovery')
            while self.entries:self._remove()

    def close(self):
        with self.lock:
            if self.closed:return
            while self.entries:self._remove()
            self.closed=True
            self.guest.page_cache=None

    def _load(self,ref,raw):
        while not self.free or self.size+len(raw)>self.budget.cache:self._remove()
        slot=self.free.pop()
        try:self.guest.load_page(slot,raw)
        except BaseException:
            self.closed=True
            raise
        self.entries[ref]=(slot,len(raw))
        self.size+=len(raw)
        self.loads+=1
        self.peak=max(self.size,self.peak)
        self.high=max(len(self.entries),self.high)
        return slot

    def probe(self,key,needed,read,spent=None,batch=None):
        # No slot number survives a lock release. Resolve hits immediately,
        # fetch cold bytes without the lock, then admit and probe a bounded
        # batch atomically. Other queries may evict or load those same pages.
        with self.lock:
            if self.closed:raise RuntimeError('guest session needs recovery')
            hot=[];cold=[]
            for ref in needed:
                (hot if ref in self.entries else cold).append(ref)
            # Charge both levels to one logical lookup. A failure after a
            # directory read never silently widens the budget or loses hits.
            if spent is None:spent=[0,0]
            incoming=None
            if batch and cold:incoming=batch(needed,cold,spent)
            else:
                spent[0]+=len(cold)
                spent[1]+=sum(needed[r][1][3] for r in cold)
            if spent[0]>self.budget.index_reads:raise CapacityError('index request budget exceeded')
            if spent[1]>self.budget.index_bytes:
                raise CapacityError('index byte budget exceeded')
            if any(needed[r][1][4]>self.budget.cache for r in cold):
                raise CapacityError('one page exceeds cache budget')
            answers={}
            def check(refs):
                if not refs:return
                slots=[self.entries[ref][0] for ref in refs]
                try:
                    for r,m in zip(refs,self.guest.probe_pages(slots,key),strict=True):
                        if m>>r[1]:raise ValueError('invalid bits in posting mask')
                        answers[r]=m
                except BaseException:
                    self.closed=True
                    raise
            # Consume hits before making room, preserving the preflight cost.
            check(hot)
            for ref in hot:self.entries.move_to_end(ref)
            self.hits+=len(hot)
            if not cold:return answers
            limit=self.budget
        def admit(pages):
            with self.lock:
                if self.closed:raise RuntimeError('guest session needs recovery')
                # The adaptive cache may have shrunk during this download.
                pending=[];size=0
                for ref,raw in pages:
                    if len(raw)>self.budget.cache:raise CapacityError('one page exceeds cache budget')
                    if len(pending)==self.budget.pages or size+len(raw)>self.budget.cache:
                        check(pending)
                        pending=[];size=0
                    if ref in self.entries:
                        self.entries.move_to_end(ref)
                    else:self._load(ref,raw)
                    size+=len(raw)
                    pending.append(ref)
                check(pending)
        def single():
            n=min(8,len(cold))
            with ThreadPoolExecutor(max_workers=n) as pool:
                yield from zip(cold,windowed(pool,lambda r:read(r,needed[r]),cold,n),strict=True)
        waiting=set(cold)
        pages=[];size=0
        for ref,raw in incoming if incoming is not None else single():
            if ref not in waiting or len(raw)!=needed[ref][1][4]:
                raise ValueError('unexpected posting response')
            waiting.remove(ref)
            if len(pages)==limit.pages or size+len(raw)>limit.cache:
                admit(pages)
                pages=[];size=0
            pages.append((ref,raw))
            size+=len(raw)
        if waiting:raise ValueError('incomplete posting response')
        admit(pages)
        return answers

def compile_node(w,stripe,entries):
    pages=[]
    for entry in stripe['objects']:
        if 'physical' in entry:
            from ice_ranges import object_at
            loc,starts=entry['physical']
            obj=object_at(w,loc)
            for start,p in zip(starts,entry['pages'],strict=True):
                if not 0<=start<=obj.size-p[3]:raise ValueError('invalid packed page offset')
                pages.append((obj,(*p[:2],start,*p[3:])))
            continue
        if entry['tag']=='packed':raise ValueError('unpublished posting bundle')
        obj=Object(w.prefix+'index/'+entry['sha']+'.idx',entry['size'],entry['sha'],entry['tag'])
        pages.extend((obj,p) for p in entry['pages'])
    return ([p[1] for o,p in pages],pages,stripe['n'],entries)

class PageProbe:
    """Shared batch resolution for upper directories and leaf postings."""
    _batch=None
    def _read(self,ref,item):
        obj,page=item
        return self._decode(ref,page,self.w.span(obj,page[2],page[2]+page[3],'page'))

    def _decode(self,ref,page,body):
        lo,hi,_,n,size,check=page
        if len(body)!=n or digest(body)!=check:raise ValueError('postings checksum mismatch')
        raw=pa.Codec('zstd').decompress(body,size,asbytes=True)
        groups,_,keys=check_bytes(raw,size)
        if groups!=ref[1] or not len(keys) or keys[0]!=lo or keys[-1]!=hi:
            raise ValueError('postings page does not match directory')
        return raw

    def _resolve(self,key,nodes,spent):
        needed={}
        chosen=[]
        for bounds,pages,groups,parts in nodes:
            i=bisect_left(bounds,key)
            if i==len(bounds) or key<pages[i][1][0]:continue
            ref=(pages[i][1][-1],groups)
            chosen.append((ref,parts))
            needed[ref]=pages[i]
        result=self.cache.probe(key,needed,self._read,spent,self._batch)
        for ref,parts in chosen:
            hits=result[ref]
            if hits:yield hits,parts

class PagedReader(PageProbe):
    def __init__(self,w,t,s,files,doc,cache):
        validate_pages(doc,t,s,files,cache.budget)
        self.w=w
        self.cache=cache
        self.doc=doc
        self.paths=tuple(files)
        self.scan={}
        for path,first,length in doc.get('scan',()):
            self.scan[path]=self.scan.get(path,0)|(((1<<length)-1)<<first)
        leaves=[compile_node(w,b,b['parts']) for b in doc['stripes']]
        self.routes=[]
        linked=set()
        for node in doc.get('routes',()):
            members=[(slot,leaves[i]) for i,slot,_ in node['members']]
            self.routes.append(compile_node(w,node,members))
            linked.update(i for i,_,_ in node['members'])
        self.stripes=[b for i,b in enumerate(leaves) if i not in linked] if linked else leaves

    def lookup(self,key):
        if not -(1<<31)<=key<1<<31:raise ValueError('expected signed INT32')
        spent=[0,0]
        nodes=self.stripes
        if self.routes:
            nodes=nodes.copy()
            for hits,members in self._resolve(key,self.routes,spent):
                nodes.extend(leaf for slot,leaf in members if hits>>slot&1)
        out=dict.fromkeys(self.paths,0)
        out.update(self.scan)
        for hits,parts in self._resolve(key,nodes,spent):
            for path,first,offset,count in parts:
                out[path]|=((hits>>offset)&((1<<count)-1))<<first
        return out

class ResidentReader:
    def __init__(self,w,s,doc,engine,previous,budget):
        self.engine=engine
        old=previous.active if isinstance(previous,ResidentReader) and previous.engine is engine else {}
        with engine.session:
            self.active,_=install(w,engine,old,doc['entries'],s.sequence_number,budget=budget)
        self.doc=doc
    def lookup(self,key):
        with self.engine.session:return masks(self.engine,self.active,[key])[key]

def reader(w,t,s,files,*,resident=None,cache=None,previous=None,namespace='index',budget=DEFAULT):
    """Dispatch once at snapshot admission. A resident query never consults the page cache."""
    doc=open_root(w,t,s,files,namespace=namespace,budget=budget)
    if doc['identity']['format']==FORMAT:
        if cache is None or cache.budget!=budget:raise ValueError('matching page cache required')
        return PagedReader(w,t,s,files,doc,cache)
    if resident is None:raise ValueError('resident guest required')
    return ResidentReader(w,s,doc,resident,previous,budget)
