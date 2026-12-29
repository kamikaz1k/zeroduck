"""Bound the number of index fragments a long series of appends leaves behind.

Read immutable, verified index bytes only. Old roots and their physical slot
numbers stay unchanged. The normal ZeroLang fold handles both recovered input
lists and new ones. Keep full or already-routed leaf blocks in place.
"""
from collections import OrderedDict
from struct import pack

import numpy as np

from ice_cache import PageProbe, compile_node
from ice_pages import MAX_PAIRS, check_bytes
from ice_store import digest

# Three old fragments plus one arrival. Leave room under the legacy
# eight-generation ceiling if a combined vocabulary cannot fit one list.
MERGE_AT = 4
SMALL_OBJECT = 256 << 10
CACHE = 8 << 20
MAX_TAIL = 1 << 20
MAX_KEYS = 131072


class History(PageProbe):
    def __init__(self,w,prior):
        self.w=w
        self.bodies=OrderedDict()
        self.size=0
        self.routes={}
        self.merged=self.refreshed=0
        for node in (prior or {}).get('routes',()):
            for slot,i in node['members']:
                self.routes[node['epoch'],i]=(node,slot)

    def _range(self,obj,p):
        start,length=p[2:4]
        if obj.size>SMALL_OBJECT:
            return self.w.span(obj,start,start+length,'merge')
        # Tiny leaves for several partitions often share a single object.
        # Keep one bounded cache per publication, never one per partition.
        if obj in self.bodies:
            self.bodies.move_to_end(obj)
        else:
            data=self.w.span(obj,0,obj.size,'merge')
            if len(data)!=obj.size or digest(data)!=obj.sha:
                raise ValueError('merge object digest mismatch')
            while self.size+len(data)>CACHE:
                self.size-=len(self.bodies.popitem(last=False)[1])
            self.bodies[obj]=data
            self.size+=len(data)
        return self.bodies[obj][start:start+length]

    def pages(self,node):
        _,pages,n,_=compile_node(self.w,node,None)
        for obj,p in pages:
            raw=self._decode((p[-1],n),p,self._range(obj,p))
            _,width,keys=check_bytes(raw,len(raw))
            words=np.frombuffer(raw,dtype='<u4',offset=16).reshape(len(keys),width//4)
            yield keys,words[:,1:]

    def tail(self,stripes,routes):
        """Select a suffix so each file's remaining group order is stable."""
        routed={i for r in routes for i,_,_ in r['members']}
        raw=pairs=slots=count=0
        for i in reversed(range(len(stripes))):
            if i in routed:break
            stripe=stripes[i]
            n=stripe['n']
            width=4+4*((n+31)//32)
            for obj in stripe['objects']:
                for p in obj['pages']:
                    raw+=p[4]
                    pairs+=n*((p[4]-16)//width)
            slots+=n
            if raw>MAX_TAIL or pairs>MAX_PAIRS or slots>=256:break
            count+=1
        if count<MERGE_AT-1:return []
        tail=stripes[-count:]
        del stripes[-count:]
        return tail

    def recover(self,tail):
        for node in tail:
            # Only recover live slots. Retired bits in an old block are
            # never assigned to replacement files.
            pages=list(self.pages(node))
            for path,first,offset,length in node['parts']:
                frames=bytearray()
                for j in range(offset,offset+length):
                    raw=b''.join(keys[(m[:,j//32] & (1<<(j%32)))!=0].tobytes()
                                 for keys,m in pages)
                    if not raw or len(raw)>4*MAX_KEYS:
                        raise ValueError('invalid recovered group')
                    frames.extend(pack('<I4s',4+len(raw),b'ZDK1'))
                    frames.extend(raw)
                self.merged+=length
                # fold_batches needs one position per group, no row values.
                yield path,first,range(length),frames

    def refresh(self,i,child,epochs,layer,*,direct):
        """Rebuild routing from summaries, even when the leaves are full.

        Older range-only roots have no summary. Reconstruct those from
        postings, limiting the accumulated distinct keys to one input vector.
        A route may overselect after a retirement. The live slots still
        determine the final result.
        """
        def sources():
            if direct:
                for z in child['stripes']:
                    if z['epoch']!=layer.epoch:
                        for keys,_ in self.pages(z):yield keys
                return
            for epoch in epochs:
                if epoch==layer.epoch:continue
                node,slot=self.routes[epoch,i]
                for keys,masks in self.pages(node):
                    yield keys[(masks[:,slot//32] & (1<<(slot%32)))!=0]

        keys=layer.keys
        for page in sources():
            keys=np.union1d(keys,page)
            if len(keys)>MAX_KEYS:return False
        if not len(keys):raise ValueError('empty routing summary')
        layer.keys=keys
        for z in child['stripes']:z['epoch']=layer.epoch
        self.refreshed+=1
        return True
