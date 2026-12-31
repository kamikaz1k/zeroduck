"""Offline retirement rehearsal for the packed study layout. No R2 deletion.

Require an authoritative root/lease registry and a quiescent writer. A missing
manifest, active writer or unknown live snapshot invalidates a sweep. A local
epoch is only a stand-in for a distributed coordinator. Never use object age
by itself to infer that index pages are unreachable.
"""
from collections import Counter
from contextlib import contextmanager
from dataclasses import dataclass
from threading import RLock
from ice_limits import DEFAULT
from ice_parts import key_for,load_child,open_directory
from ice_ranges import validate_location
from ice_pages import HEX


def references(w,t,s,n):
    doc=open_directory(w,t,s,n,DEFAULT,packed=True)
    found={key_for(w,s,n,True)}
    def object_key(h):
        if not HEX.fullmatch(h):raise ValueError('bad object key')
        found.add(w.prefix+'index/'+h+'.idx')
    def postings(nodes):
        for node in nodes:
            for obj in node['objects']:
                ref=obj.get('physical')
                object_key(validate_location(ref[0])[0] if ref else obj['sha'])
    if 'lists' in doc:
        from ice_lists import REGIONAL,read_meta,regions_for
        meta=read_meta(w,doc,doc['lists'])
        object_key(doc['lists'][0])
        if meta['format']==REGIONAL:
            for entry in meta['regions'].values():
                object_key(validate_location(entry['physical'][0])[0])
        for _,region in regions_for(w,doc,meta,meta['regions'],DEFAULT):
            postings(region['routes'])
            for ref in region['objects']:object_key(validate_location(ref)[0])
    postings(doc['routes'])
    for i,d in doc['parts'].items():
        ref=d.get('physical')
        object_key(validate_location(ref[0])[0] if ref else d['hash'])
        _,_,child=load_child(w,t,s,n,int(i),d,DEFAULT)
        postings(child['stripes'])
        postings(child.get('routes',()))
    return frozenset(found)


@dataclass(frozen=True)
class Sweep:
    epoch:int
    obsolete:frozenset


class Retention:
    """Only consider tracked index objects and explicitly expired roots.

    Releasing a reader and expiring a table version are distinct operations.
    Use the union of all retained and pinned graphs, then a grace period.
    Unknown files, Parquet, fences and the catalog are outside the sweep.
    """
    def __init__(self):
        self.lock=RLock()
        self.roots={}
        self.expired=set()
        self.counts=Counter()
        self.epoch=self.writers=0
        self.since={}

    @contextmanager
    def activity(self):
        with self.lock:
            self.writers+=1
            self.epoch+=1
        try:yield
        finally:
            with self.lock:
                self.writers-=1
                self.epoch+=1

    def add(self,w,t,s,n):
        with self.lock:
            rid=key_for(w,s,n,True)
            refs=references(w,t,s,n)
            return self.register(rid,refs)

    def register(self,rid,refs):
        """Register an independently enumerated, immutable index graph."""
        with self.lock:
            refs=frozenset(refs)
            if not refs or rid not in refs:raise ValueError('incomplete root')
            if rid in self.expired or rid in self.roots and self.roots[rid]!=refs:
                raise ValueError('cannot change retained graph')
            self.roots[rid]=refs
            for key in refs:self.since.pop(key,None)
            self.epoch+=1
            return rid

    @contextmanager
    def pin(self,rid):
        with self.lock:
            if rid in self.expired or rid not in self.roots:raise ValueError('snapshot not available')
            self.counts[rid]+=1
            self.epoch+=1
        try:yield
        finally:
            with self.lock:
                self.counts[rid]-=1
                self.epoch+=1

    def expire(self,rid):
        with self.lock:
            if rid not in self.roots:raise ValueError('untracked root')
            self.expired.add(rid)
            self.epoch+=1

    def mark(self,inventory,now,grace):
        with self.lock:
            if self.writers or grace<=0:raise ValueError('need quiet period and positive grace')
            keep=set()
            retired=set()
            for rid,refs in self.roots.items():
                bucket=retired if rid in self.expired and not self.counts[rid] else keep
                bucket.update(refs)
            if not keep<=inventory:raise ValueError('incomplete protected graph')
            possible=(retired-keep)&inventory
            self.since={k:self.since.get(k,now) for k in possible}
            self.epoch+=1
            return Sweep(self.epoch,frozenset(k for k in possible if now-self.since[k]>=grace))

    def confirm(self,prior,inventory,now,grace):
        with self.lock:
            if self.epoch!=prior.epoch:raise ValueError('expired sweep plan')
            again=self.mark(inventory,now,grace)
            if not prior.obsolete<=again.obsolete:raise ValueError('sweep set changed')
            return prior.obsolete
