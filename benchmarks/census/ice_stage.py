"""Option B prototype for an encoder we control.

Capture closed Parquet dictionaries before the commit. Fold the exact
membership, PUT immutable postings, and hold back the directory until the
winning Iceberg snapshot independently confirms every file and group.
"""
from dataclasses import dataclass
from threading import Lock
from types import SimpleNamespace
from tempfile import TemporaryDirectory
from pathlib import Path
import shutil
import pyarrow as pa
import pyarrow.parquet as pq
from closed import frames
from ice_catalog import check_table
from ice_index import advance,sha,file_spans,identity,checked_build,first_page,runs
from ice_limits import DEFAULT,CapacityError,directory
from ice_pages import build_pages,page_id,validate_pages,publish_pages,update
from ice_sql import mapped_groups
from ice_store import Object,digest,dump,clock

class Closed:
    """Use only the compactor's output bytes. No remote file operations."""
    def __init__(self,path,body):
        h=digest(body)
        if sha(path)!=h:raise ValueError('changed output')
        self.obj=Object(path,len(body),h,h)
        self.body=body
    def head(self,path):
        if path!=self.obj.key:raise ValueError('wrong output')
        return self.obj
    def span(self,obj,a,b,kind):
        if obj!=self.obj or not 0<=a<b<=len(self.body):raise ValueError('invalid output range')
        return self.body[a:b]
    def descriptor(self,limit):
        raw=self.body
        n=8+int.from_bytes(raw[-8:-4],'little')
        if raw[:4]!=b'PAR1' or not 8<n<len(raw)-4:raise ValueError('not a finished Parquet file')
        m=pq.read_metadata(pa.BufferReader(b'PAR1'+raw[-n:]))
        if not 1<=m.num_row_groups<=limit:raise CapacityError('too many output groups')
        groups=[m.row_group(i) for i in range(m.num_row_groups)]
        parser=mapped_groups(raw[-n:],[g.num_rows for g in groups])
        if parser.legacy:raise ValueError('compactor must preserve physical field IDs')
        offsets=[first_page(g.column(0)) for g in groups]
        return SimpleNamespace(file_path=self.obj.key,file_size_in_bytes=len(raw),
                               record_count=m.num_rows,split_offsets=offsets)

@dataclass(frozen=True)
class Draft:
    """No target snapshot ID exists in a draft. Never use as a readable root."""
    parent:dict
    content:bytes
    sha:str

    def bind(self,t,base,target,files,budget=DEFAULT):
        import json
        check_table(t)
        if (self.parent!=identity(t,base) or target.parent_snapshot_id!=base.snapshot_id
                or target.sequence_number<=base.sequence_number or t.snapshot_by_id(target.snapshot_id)!=target
                or target.summary.operation.value!='replace' or digest(self.content)!=self.sha):
            raise ValueError('staged draft does not match the committed rewrite')
        if len(self.content)>budget.manifest:raise CapacityError('staged directory too large')
        doc=json.loads(self.content)
        if 'identity' in doc:raise ValueError('draft already bound')
        doc['identity']=page_id(t,target)
        validate_pages(doc,t,target,files,budget)
        return doc

class Capture:
    """Per-rewrite scratch. Never expose a partial output. One builder stream."""
    def __init__(self,engine,budget=DEFAULT):
        self.engine=engine
        self.budget=budget
        self.lock=Lock()
        self.files={}
        self.segments={}
        self.seals={}
        self.groups=self.bytes=self.input=self.ns=0
    def __enter__(self):
        self.temp=TemporaryDirectory(prefix='zeroduck-closed-')
        self.work=Path(self.temp.name)
        return self
    def __exit__(self,*exc):
        self.temp.cleanup()

    def add(self,path,body):
        with self.lock:
            start=clock()
            if path in self.files:raise ValueError('output staged twice')
            if len(self.files)>=self.budget.files:raise CapacityError('staged file budget exceeded')
            source=Closed(path,body)
            f=source.descriptor(self.budget.per_file)
            if self.groups+len(f.split_offsets)>self.budget.groups:raise CapacityError('staged group budget exceeded')
            obj,rows,spans=file_spans(source,f,self.budget.per_file,partial=True)
            parts=[]
            for first,end in runs(spans):
                if spans[first] is None:
                    parts.append((None,first,rows[first:end],None))
                    continue
                chunk=spans[first:end]
                data=frames(source.span(obj,a,b,'dictionary') for a,b in chunk)
                raw=checked_build(self.engine,len(chunk),data)
                if (self.bytes+len(raw)>self.budget.staging
                        or shutil.disk_usage(self.work).free<len(raw)+(256<<20)):
                    raise CapacityError('staged key-list budget exceeded')
                p=self.work/f'{obj.sha}.{first}'
                with p.open('xb') as out:
                    if out.write(raw)!=len(raw):raise OSError('incomplete staging write')
                parts.append((p,first,rows[first:first+len(chunk)],digest(raw)))
                self.input+=sum(b-a for a,b in chunk)
                self.bytes+=len(raw)
            self.files[path]=f
            self.segments[path]=parts
            self.seals[path]=self.seal(path)
            self.groups+=len(rows)
            self.ns+=clock()-start

    def source(self,paths):
        if set(paths)!=set(self.segments):raise ValueError('wrong staged file set')
        for path in paths:
            yield from self.one(path)

    def seal(self,path):
        from ice_pages import file_id
        return digest(dump([path,file_id(self.files[path]),
                            [[p is None,i,rows,h] for p,i,rows,h in self.segments[path]]]))

    def one(self,path):
        if self.seals[path]!=self.seal(path):raise ValueError('changed staged coverage')
        for p,i,rows,h in self.segments[path]:
            if p is None:
                yield path,i,rows,None
                continue
            raw=p.read_bytes()
            if digest(raw)!=h:raise ValueError('changed staged bytes')
            yield path,i,rows,raw

    def prepare(self,w,t,base,before,removed,order,prior,folder):
        check_table(t)
        validate_pages(prior,t,base,before,self.budget)
        if (not removed or not removed<=before.keys() or not self.files
                or self.files.keys()&before.keys() or len(order)!=len(set(order))
                or set(order)!=set(self.files)):
            raise ValueError('unexpected rewrite plan')
        if sum(before[p].record_count for p in removed)!=sum(f.record_count for f in self.files.values()):
            raise ValueError('rewrite changes row count')
        candidate={p:f for p,f in before.items() if p not in removed}
        candidate.update(self.files)
        directory(candidate,self.budget)
        def in_order(paths):
            if set(paths)!=set(order):raise ValueError('rewrite plan changed')
            yield from self.source(order)
        # Only posting objects are uploaded. The provisional directory
        # cannot be read until it is bound to the winning commit.
        prepared,stats=build_pages(w,t,base,candidate,prior,folder,source=in_order,budget=self.budget)
        del prepared['identity']
        raw=dump(prepared)
        return Draft(identity(t,base),raw,digest(raw)),stats

def finish(w,t,base,before,target,prior,draft,engine,folder,*,budget=DEFAULT,namespace='staged'):
    """Read committed changes even when the writer believes it knows them."""
    check_table(t)
    if t.snapshot_by_id(target.snapshot_id)!=target:raise ValueError('uncommitted target')
    if prior is not None:validate_pages(prior,t,base,before,budget)
    files,hops=advance(t,base,before,target)
    directory(files,budget)
    doc=None
    if draft is not None:
        try:doc=draft.bind(t,base,target,files,budget)
        except (ValueError,KeyError,TypeError):pass
    if doc is None:
        # Rebuild from the actual snapshot via Option A. The draft's list
        # of outputs has no authority over inclusion in the new directory.
        result=update(w,t,target,files,prior,engine,folder,namespace=namespace,budget=budget,force=True)
        return files,dict(staged=False,hops=hops,rebuilt=result['result']['rebuilt'])
    publish_pages(w,t,target,files,doc,budget=budget,namespace=namespace)
    return files,dict(staged=True,hops=hops,rebuilt=0)
