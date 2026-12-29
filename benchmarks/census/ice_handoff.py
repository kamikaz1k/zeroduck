"""Compactor handoff. Stage on close, bind to a committed delta, publish last.

A trusted producer can hand off a digest of a precomputed directory. It
cannot commit an Iceberg table by doing so. The independent publisher
re-derives both sides of the delta before choosing this optimization.
"""
from dataclasses import dataclass
import json
from ice_catalog import check_table
from ice_pages import file_id,source_batches
from ice_parts import HEX,delta,key_for,reconcile,root_id,validate_root
from ice_store import dump,digest,clock


def inventory_hash(files):
    return digest(dump([[p,*file_id(files[p])] for p in sorted(files)]))


def by_path(files):
    out={f.file_path:f for f in files}
    if len(files)!=len(out):raise ValueError('duplicate file in rewrite')
    return out


class Pieces:
    """Stream a verified file at a time. One bad piece does not poison its peers."""
    def __init__(self,writer,added,cap):
        self.writer=writer
        self.added=added
        self.cap=cap
        self.used=self.rebuilt=0

    def usable(self,p):
        f=self.added[p]
        if p not in self.cap.files or file_id(f)!=file_id(self.cap.files[p]):return False
        # Preflight before yielding any part of this file. The second read
        # still checks the hash. A race causes an abort, never a partial mix.
        first=rows=0
        try:
            for _,i,counts,_ in self.cap.one(p):
                if first!=i or not counts or min(counts)<1:return False
                first+=len(counts)
                rows+=sum(counts)
        except (FileNotFoundError,KeyError,ValueError):return False
        return first==len(f.split_offsets) and rows==f.record_count

    def __call__(self,paths):
        w=self.writer
        if len(set(paths))!=len(paths) or not set(paths)<=self.added.keys():
            raise ValueError('bad staged inventory')
        for p in paths:
            if self.usable(p):
                self.used+=1
                yield from self.cap.one(p)
            else:
                self.rebuilt+=1
                yield from source_batches(w.w,self.added,[p],w.engine,budget=w.budget,fan=w.fan)


def binding(writer,t,target,plus,minus):
    if not writer.packed or not writer.base or writer.prior is None:
        raise ValueError('a packed parent is required')
    if (target.parent_snapshot_id!=writer.base.snapshot_id or
            target.summary.operation.value!='replace' or
            target.sequence_number<=writer.base.sequence_number):
        raise ValueError('wrong draft generation')
    validate_root(writer.prior,t,writer.base,writer.n,writer.budget)
    label=dict(version=1,parent=digest(dump(writer.prior)),target=root_id(t,target,writer.n),
               added=inventory_hash(plus),removed=inventory_hash(minus))
    from ice_parts import list_layout
    layout=list_layout(writer.with_lists,writer.prior)
    if layout:label['lists']=layout
    return label


@dataclass
class DraftBuilder:
    writer:object
    table:object
    removed:dict
    capture:object
    ref:str|None=None
    metrics:dict|None=None

    def __call__(self,target,outputs):
        start=clock()
        wr=self.writer
        t=self.table
        check_table(t)
        if wr.base!=t.current_snapshot() or t.snapshot_by_id(target.snapshot_id) is not None:
            raise ValueError('draft needs the uncommitted candidate')
        plus=by_path(outputs)
        label=binding(wr,t,target,plus,self.removed)
        pieces=Pieces(wr,plus,self.capture)
        doc,report=reconcile(wr.w,t,target,wr.n,plus,self.removed,wr.prior,wr.folder,
                             source=pieces,budget=wr.budget,packed_layout=True,publish=False,
                             with_lists=wr.with_lists)
        if pieces.used+pieces.rebuilt!=len(plus):raise ValueError('incomplete draft')
        raw=dump(dict(binding=label,doc=doc))
        if len(raw)>wr.budget.manifest:raise ValueError('draft too large')
        h=digest(raw)
        wr.w.put(wr.w.prefix+'index/'+h+'.idx',raw,'draft',identical=True)
        self.ref=h
        self.metrics=dict(staged_files=pieces.used,rebuilt_files=pieces.rebuilt,
                          build=report,bytes=len(raw),ns=clock()-start)


def fetch_draft(wr,ref):
    """Fetch only this study's immutable object. The bytes confer no authority."""
    if not isinstance(ref,str) or not HEX.fullmatch(ref):raise ValueError('bad draft digest')
    return wr.w.read(wr.w.prefix+'index/'+ref+'.idx','draft')


def receive(wr,t,target,plus,minus,ref,*,pending=None):
    if not isinstance(ref,str) or not HEX.fullmatch(ref):raise ValueError('bad draft digest')
    expect=binding(wr,t,target,plus,minus)
    obj,body=pending.result() if pending is not None else fetch_draft(wr,ref)
    if (len(body)>wr.budget.manifest or obj.sha!=ref or digest(body)!=ref or
            obj.size!=len(body) or obj.key!=wr.w.prefix+'index/'+ref+'.idx'):
        raise ValueError('draft content differs')
    draft=json.loads(body)
    if dump(draft['binding'])!=dump(expect):raise ValueError('commit did not match draft')
    doc=draft['doc']
    if not doc.get('packed'):raise ValueError('draft must use packed layout')
    validate_root(doc,t,target,wr.n,wr.budget)
    if ('lists' in doc)!=bool(expect.get('lists')):raise ValueError('wrong draft layout')
    if 'lists' in doc:
        from ice_lists import read_meta
        if (len(doc['lists'])==4)!=(expect['lists']=='regional'):
            raise ValueError('wrong draft list format')
        read_meta(wr.w,doc,doc['lists'],wr.budget,verify_all=True)
    if len(dump(doc))>wr.budget.manifest:raise ValueError('root exceeds budget')
    return doc


def publish(wr,t,target,ref,*,capture=None,pending=None):
    """An invalid draft only disables the shortcut. Never suppress a bad commit."""
    check_table(t)
    if t.current_snapshot()!=target:raise ValueError('uncommitted or stale target')
    plus,minus,hops=delta(t,wr.base,target,budget=wr.budget)
    try:doc=receive(wr,t,target,plus,minus,ref,pending=pending)
    except (FileNotFoundError,ValueError,TypeError,KeyError,IndexError,AttributeError):
        doc=None
    if doc is None:
        pieces=Pieces(wr,plus,capture) if capture is not None else None
        doc,report=reconcile(wr.w,t,target,wr.n,plus,minus,wr.prior,wr.folder,engine=wr.engine,
                             budget=wr.budget,fan=wr.fan,source=pieces,packed_layout=True,with_lists=wr.with_lists)
        metrics=dict(staged=False,verified_files=pieces.used if pieces else 0,
                     rebuilt_files=pieces.rebuilt if pieces else len(plus),**report)
    else:
        raw=dump(doc)
        wr.w.put(key_for(wr.w,target,wr.n,True),raw,'part_root',identical=True)
        metrics=dict(staged=True,verified_files=len(plus),rebuilt_files=0,root=len(raw))
    return wr._confirm(t,target,doc,metrics,hops)
