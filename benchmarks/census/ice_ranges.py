"""Bounded coalescing for immutable, individually verified byte ranges."""
from concurrent.futures import ThreadPoolExecutor
from ice_limits import CapacityError,windowed
from ice_store import Object,digest

MAX_GROUP=8<<20
GAP=8192

def validate_location(ref):
    sha,n,tag=ref
    if (not isinstance(sha,str) or len(sha)!=64 or any(c not in '0123456789abcdef' for c in sha)
            or type(n)!=int or not 0<n<=16_000_000 or not isinstance(tag,str)):
        raise ValueError('invalid pack reference')
    return sha,n,tag

def object_at(w,ref):
    sha,n,tag=validate_location(ref)
    return Object(w.prefix+'index/'+sha+'.idx',n,sha,tag)

def location(obj):return [obj.sha,obj.size,obj.tag]

def ranges(items,spent,budget,*,fit=False):
    """Use the existing 8 KiB gap and 8 MiB range policy from Parquet.

    Bound overfetch by the query's remaining index byte budget. Prefer
    smaller gaps when only a subset can be merged. Charge actual requests,
    including bytes that fall between two useful portions.
    """
    items=sorted(items,key=lambda item:(item[0].key,item[1]))
    sizes=sum(b-a for obj,a,b,_ in items)
    room=budget.index_bytes-spent[1]-sizes
    if room<0:raise CapacityError('index byte budget exceeded')
    if len(items)>budget.index_reads*256:
        raise CapacityError('excessive index pieces')
    joins=[]
    for j,(obj,a,b,ref) in enumerate(items):
        if not 0<=a<b<=obj.size:raise ValueError('invalid index extent')
        if j and obj==items[j-1][0]:
            gap=a-items[j-1][2]
            if gap<0:raise ValueError('overlapping index extents')
            if gap<=GAP or fit and obj.size<=MAX_GROUP:joins.append((gap,j))
    merge=set()
    for gap,j in sorted(joins):
        if gap>room:break
        # For small packed lists, trade extra gap bytes for exactly the
        # remaining request deficit. Never widen ordinary index reads.
        if gap>GAP and len(items)-len(merge)+spent[0]<=budget.index_reads:break
        merge.add(j)
        room-=gap
    groups=[]
    for j,(obj,a,b,ref) in enumerate(items):
        if j in merge and b-groups[-1][1]<=MAX_GROUP:
            groups[-1][2]=b
            groups[-1][3].append((a,b,ref))
        else:groups.append([obj,a,b,[(a,b,ref)]])
    spent[0]+=len(groups)
    spent[1]+=sum(b-a for _,a,b,_ in groups)
    if spent[0]>budget.index_reads:raise CapacityError('index request budget exceeded')
    if spent[1]>budget.index_bytes:raise CapacityError('index byte budget exceeded')
    return groups

def fetch(w,groups,kind,*,fan=8):
    if not groups:return
    def get(g):
        obj,a,b,_=g
        raw=w.span(obj,a,b,kind)
        if len(raw)!=b-a:raise ValueError('short packed read')
        return raw
    n=min(fan,len(groups))
    with ThreadPoolExecutor(max_workers=n) as pool:
        for (_,a,_,items),body in zip(groups,windowed(pool,get,groups,n),strict=True):
            for lo,hi,ref in items:yield ref,body[lo-a:hi-a]

class Pack:
    """Write changed posting pages together in key order. No data repacking.

    At most one 8 MiB posting bundle and one batch of child descriptions
    are accumulated. Never move a page from a prior committed version.
    Logical page offsets remain unchanged. The separate physical offsets
    are resolved once, when a reader admits a child.
    """
    def __init__(self,w,*,directory_kind='directory'):
        self.w=w
        self.directory_kind=directory_kind
        self.entries=[]
        self.size=0
        self.peak=0
        self.pending=[]
        self.metadata=0

    def put(self,body,kind):
        h=digest(body)
        obj=self.w.put(self.w.prefix+'index/'+h+'.idx',body,kind,identical=True)
        if obj.sha!=h or obj.size!=len(body):raise ValueError('pack publication mismatch')
        return location(obj)

    def capture(self,data,pages):
        item=dict(sha=digest(data),size=len(data),tag='packed',pages=pages)
        if len(data)>MAX_GROUP:
            item['tag']=self.put(data,'postings')[2]
            return item
        if self.size+len(data)>MAX_GROUP:self.flush_pages()
        self.entries.append((item,data))
        self.size+=len(data)
        self.peak=max(self.peak,self.size)
        return item

    def flush_pages(self):
        if not self.entries:return
        order=[]
        offsets=[]
        for j,(item,_) in enumerate(self.entries):
            offsets.append([None]*len(item['pages']))
            for i,p in enumerate(item['pages']):order.append((p[0],j,i,p[2],p[3]))
        payload=bytearray()
        for _,j,i,start,size in sorted(order):
            offsets[j][i]=len(payload)
            payload.extend(self.entries[j][1][start:start+size])
        if len(payload)!=self.size:raise ValueError('pack lost pages')
        ref=self.put(bytes(payload),'postings')
        for j,(item,_) in enumerate(self.entries):item['physical']=[ref,offsets[j]]
        self.entries.clear()
        self.size=0

    def queue(self,make,amount):
        self.pending.append(make)
        self.metadata+=amount
        if self.metadata>=MAX_GROUP:self.finish()

    def finish(self):
        self.flush_pages()
        items=[]
        raw=bytearray()
        def flush():
            if not raw:return
            ref=self.put(bytes(raw),self.directory_kind)
            for entry,start in items:entry['physical']=[ref,start]
            raw.clear()
            items.clear()
        for make in self.pending:
            entry,body=make()
            if len(body)+len(raw)>MAX_GROUP:flush()
            items.append((entry,len(raw)))
            raw.extend(body)
        flush()
        self.pending.clear()
        self.metadata=0
