"""Catalog, immutable range transport and guest framing for the SQL study.

ZeroLang supplies all predicate, range/slot selection, wait and data request
decisions. This adapter materializes the chosen groups in the normal guest
transport and sends exactly the same statement to the unchanged SQL image.
It does not invoke the comparison adapter's lookup, mask or range planner.
"""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
import shutil,subprocess,time
from common import SHARED
from guest import MACHINE
from ice_catalog import check_table,parent_of
from ice_limits import DEFAULT,CapacityError,directory,query_size,windowed
from ice_parts import PartitionReader,Pending,root_id,summary,scan_inventory
from ice_sql import metadata,mapping,_batch
from ice_store import clock
from native_io import session,Rejected


@dataclass(frozen=True)
class Schedule:
    # Zero disables waiting. No caller hint can override an index decision.
    predicted_ms:int=0
    allowance_ms:int=0
    bytes_per_ms:int=30000

    def __post_init__(self):
        if (not 0<=self.predicted_ms<=60000 or not 0<=self.allowance_ms<=60000 or
                not 1<=self.bytes_per_ms<1<<32):
            raise ValueError('bad wait schedule')


def word(mask,slot):
    # The wire only carries the 64-bit lane containing each physical slot.
    return (mask>>(slot&~63))&0xffffffffffffffff,slot&63


def probes(z,view,nodes,spent):
    needed={}
    selected=[]
    candidates=(((p[0],p[1]),(obj,p,n,members))
                for _,pages,n,members in nodes for obj,p in pages)
    for obj,p,n,members in z.select(2,candidates):
        ref=(p[-1],n)
        needed[ref]=(obj,p)
        selected.append((ref,members))
    masks=view.cache.probe(z.key,needed,view._read,spent,view._batch)
    for ref,members in selected:yield masks[ref],members


def routes(z,view,nodes,spent):
    candidates=(((*word(mask,slot),0),item)
                for mask,members in probes(z,view,nodes,spent) for slot,item in members)
    yield from z.select(3,candidates)


def selections(z,view,add,drop,spent):
    # Retain a compact set of verified slots only for a fully covered pin.
    # A pending delta goes through the original retirement / inclusion path.
    prior=view.lists.previous(z.key,spent,native=True) if view.lists and not (add or drop) else None
    if prior is None:
        ids=set(z.select(2,(((a,b),i) for i,a,b in view.direct)))
        ids.update(routes(z,view,view.nodes,spent))
    else:
        ids=prior.candidates
    if prior is not None:
        descriptors=prior.files
        blocks=((bits,[(p,0,0,len(descriptors[p].split_offsets))]) for p,bits in prior.masks.items())
        mandatory=[]
    elif view.lists and view.lists.need(ids):
        descriptors,blocks,scan=view.lists.resolve(ids,z.key,spent,z)
        mandatory=list(scan.items())
    else:
        children=view.directories.children(view,sorted(ids),spent)
        upper=[]
        leaves=[]
        descriptors={}
        mandatory=[]
        for files,routed,direct,scan in children:
            descriptors.update(files)
            upper.extend(routed)
            leaves.extend(direct)
            mandatory.extend(scan.items())
        leaves.extend(routes(z,view,upper,spent))
        blocks=probes(z,view,leaves,spent)
    for p in descriptors.keys()&drop.keys():
        from ice_pages import file_id
        if file_id(descriptors[p])!=file_id(drop[p]):raise Rejected('wrong retirement')
    if descriptors.keys()&add.keys():raise Rejected('ambiguous added file')
    descriptors.update(add)
    def records():
        for mask,parts in blocks:
            for p,first,offset,count in parts:
                for j in range(count):
                    yield (*word(mask,offset+j),int(p in drop)),(p,first+j)
        for p,missing in mandatory:
            for j in range(len(descriptors[p].split_offsets)):
                if missing>>j&1:yield (0,0,1 if p in drop else 2),(p,j)
        for p,f in add.items():
            for j in range(len(f.split_offsets)):yield (0,0,2),(p,j)
    chosen={}
    for p,j in z.select(4,records()):
        if p in drop:raise Rejected('retired output')
        if p not in chosen:
            if len(chosen)>=view.cache.budget.fetch_files:raise CapacityError('too many chosen files')
            chosen[p]=0
        if chosen[p]>>j&1:raise Rejected('duplicate selected group')
        chosen[p]|=1<<j
    if view.directories.adaptive:view.directories.check_pressure()
    files={p:descriptors[p] for p in chosen}
    if view.lists and prior is None and not (add or drop):
        view.lists.remember(z.key,sorted(ids),files,chosen,native=True)
    return files,chosen,len(ids)


@dataclass(frozen=True)
class Plan:
    sql:str
    key:int
    fields:int
    masks:dict
    layout:dict
    cache:dict
    ranges:list
    chosen:int
    size:int
    empty:str|None
    snapshot:tuple
    wire:object


def project(w,z,snap,files,masks,budget):
    directory(files,budget)
    cache={}
    footers=0
    paths=sorted(files)
    if paths:
        with ThreadPoolExecutor(max_workers=8) as pool:
            rows=windowed(pool,lambda p:metadata(w,files[p],budget=budget),paths,8)
            for p,item in zip(paths,rows,strict=True):
                footers+=len(item[1].raw)+8
                if footers>budget.footers:raise CapacityError('footer budget')
                cache[p]=item
    layout=mapping(cache,files,budget=budget)
    chosen=0
    def frames():
        nonlocal chosen
        for i,f in enumerate(layout['files']):
            mask=masks[f['path']]
            if not 0<mask<1<<f['groups']:raise Rejected('bad group number')
            chosen|=mask<<f['first']
            yield [(i,j,f['bytes'],*span) for j,span in enumerate(cache[f['path']][3]) if mask>>j&1]
    spans,size=z.plan(frames(),budget)
    if size!=query_size(spans,len(paths),budget):raise Rejected('wire charge mismatch')
    if sorted({i for i,_,_ in spans})!=list(range(len(paths))):raise Rejected('incomplete request')
    if size+footers+8192*len(paths)+(256<<20)>shutil.disk_usage(SHARED).free:
        raise CapacityError('insufficient projection space')
    return Plan(z.sql,z.key,z.projection,masks,layout,cache,spans,chosen,size,z.empty,
                (snap.snapshot_id,snap.sequence_number,snap.manifest_list),w)


class SQL:
    """Only transport file arguments and byte-exact SQL, never translate a plan."""
    def __init__(self,plan,pipe):
        self.pipe=pipe
        self.plan=plan
        self.nf=len(plan.layout['files'])
    def sql(self,engine,case,files,location,attempt):
        if engine!='Z' or location!='R' or files!=(1<<self.nf)-1:raise Rejected('bad projection')
        if self.pipe:return self.pipe.run(self.plan.sql,self.nf,attempt)
        args=[f"/inputs/census/project/q{attempt}/{f['name']}" for f in self.plan.layout['files']]
        cmd=['container','exec',MACHINE,'taskset','-c','0-3','/tmp/ml32/zero','--sql',self.plan.sql,'','',*args]
        start=clock()
        raw=subprocess.check_output(cmd,timeout=900)
        if not raw.endswith(b'\n') or raw.count(b'\n')!=1:raise Rejected('bad scalar response')
        return raw[:-1].decode('ascii'),clock()-start


def execute(w,plan,snap,pipe=None):
    if plan.wire is not w or plan.snapshot!=(snap.snapshot_id,snap.sequence_number,snap.manifest_list):
        raise Rejected('different pinned snapshot or storage')
    if pipe and (not pipe.ok or pipe.bound!=plan.sql):raise Rejected('SQL binding expired')
    if plan.empty is not None:
        if plan.masks or plan.size:raise Rejected('unexpected empty plan')
        return plan.empty,0,0
    db=SQL(plan,pipe)
    size,fetch,reply=_batch(w,db,plan.cache,plan.layout,plan.chosen,plan.ranges,range(db.nf),
                            None,'Z',False)
    if size!=plan.size:raise Rejected('different SQL payload')
    answer,sql=reply['Z']
    return answer,fetch,sql


def unindexed(w,t,snap,sql,*,budget=DEFAULT,pipe=None):
    """The first snapshot may have no index at all. Admit only a full inventory.

    The third identity is a validated manifest inventory here. No negative
    information comes from it. Pass every group to the guest as mandatory.
    """
    started=clock()
    check_table(t)
    try:files,ng=scan_inventory(t,snap,budget)
    except CapacityError:raise
    except ValueError as exc:raise Rejected(str(exc)) from exc
    ident=root_id(t,snap,32)
    with (pipe.session(sql) if pipe else session(sql)) as z:
        if z.pin(ident,ident,ident,max(1,ng),budget=budget):raise Rejected('wrong scan version')
        masks={}
        records=(((0,0,2),(p,j)) for p,f in files.items() for j in range(len(f.split_offsets)))
        for p,j in z.select(4,records):
            masks[p]=masks.get(p,0)|(1<<j)
        if sum(m.bit_count() for m in masks.values())!=ng:raise Rejected('incomplete scan')
        if z.policy(0,1,0,0):raise Rejected('unexpected wait')
        plan=project(w,z,snap,files,masks,budget)
    planned=clock()
    answer,fetch_ns,sql_ns=execute(w,plan,snap,pipe)
    return dict(answer=answer,key=plan.key,fields=plan.fields,ns=clock()-started,planning_ns=planned-started,
                waited_ns=0,fetch_ns=fetch_ns,sql_ns=sql_ns,groups=ng,
                index_gets=0,index_bytes=0,partitions=0,files=len(files),
                data_gets=len(plan.ranges),data_bytes=plan.size,lag=True,unindexed=True),plan


def open_pinned(w,t,snap,cache,*,n=32,lookback=32):
    """Discover a verified root on this branch. A malformed root is fatal.

    This once-per-snapshot catalog phase precedes the per-query index budget.
    Only a missing root is a reason to continue searching. An expired parent
    ends the search, forcing a full inventory of the pinned snapshot.
    """
    if type(lookback)!=int or not 1<=lookback<=32:raise Rejected('invalid recovery bound')
    check_table(t)
    if t.snapshot_by_id(snap.snapshot_id)!=snap:raise Rejected('unrecognized target')
    for _ in range(lookback):
        try:return PartitionReader.open(w,t,snap,cache,n=n,packed=True)
        except FileNotFoundError:
            snap=parent_of(t,snap)
            if snap is None:break
    return None


def native(view,t,snap,sql,*,schedule=Schedule(),waiter=None,pipe=None):
    """A fixed target snapshot. Allow one bounded recheck of that same root.

    Admission of the catalog and parent is explicit. Rechecking uses the
    same accumulated index request and byte budget. The waiter can wake
    early on notification. A timeout has no authority over coverage.
    """
    started=clock()
    pending=view.follow(t,snap)
    spent=[0,0]
    waited=0
    budget=view.cache.budget
    for attempt in range(2):
        lag=isinstance(pending,Pending)
        base=pending.base if lag else pending
        plus,minus=(pending.added,pending.removed) if lag else ({},{})
        with (pipe.session(sql) if pipe else session(sql)) as z:
            if z.pin(root_id(t,snap,base.n),root_id(t,base.s,base.n),base.admitted,
                     summary(base.parts.values())[1],budget=budget)!=lag:
                raise Rejected('snapshot coverage differs')
            files,masks,parts=selections(z,base,plus,minus,spent)
            remaining=max(0,schedule.allowance_ms-(clock()-started+999999)//1000000)
            pause=z.policy(sum(f.file_size_in_bytes for f in plus.values()),
                           schedule.bytes_per_ms,0 if attempt else schedule.predicted_ms,remaining)
            if not pause:
                plan=project(base.w,z,snap,files,masks,budget)
        if not pause:break
        start=clock()
        if waiter is not None:waiter(pause/1000)
        else:time.sleep(pause/1000)
        waited=clock()-start
        if spent[0]+1>budget.index_reads:raise CapacityError('root retry exceeds budget')
        spent[0]+=1
        try:
            from ice_parts import key_for
            from ice_store import digest
            import json
            obj,raw=base.w.read(key_for(base.w,snap,base.n,base.packed),'part_root')
        except FileNotFoundError:continue
        spent[1]+=len(raw)
        if spent[1]>budget.index_bytes or len(raw)>budget.manifest:raise CapacityError('root retry exceeds byte limit')
        if obj.sha!=digest(raw):raise Rejected('wrong retry root')
        doc=json.loads(raw)
        if bool(doc.get('packed'))!=base.packed:raise Rejected('wrong retry layout')
        pending=PartitionReader(base.w,t,snap,base.n,base.directories,doc)
    else:raise Rejected('wait exceeded one retry')
    planned=clock()
    answer,fetch_ns,sql_ns=execute(base.w,plan,snap,pipe)
    return dict(answer=answer,key=plan.key,fields=plan.fields,ns=clock()-started,planning_ns=planned-started,
                waited_ns=waited,fetch_ns=fetch_ns,sql_ns=sql_ns,groups=plan.chosen.bit_count(),
                index_gets=spent[0],index_bytes=spent[1],partitions=parts,files=len(plan.masks),
                data_gets=len(plan.ranges),data_bytes=plan.size,lag=lag),plan


class Prepared:
    """One single-consumer statement for one fully covered immutable pin.

    Never stores a query answer. At most one plan per connection is usable.
    Rebinding any text invalidates the previous handle, even on failure.
    The caller owns the pin and must retain all of the referenced objects.
    """
    def __init__(self,view,t,snap,sql,pipe):
        if view is None or view.s!=snap:raise Rejected('need a current root')
        self.first,p=native(view,t,snap,sql,pipe=pipe)
        if self.first['lag']:raise Rejected('incomplete coverage')
        self._plan,self._pipe,self._serial=p,pipe,pipe.serial
        self._id=root_id(t,snap,view.n)
        self._view,self._budget=view,view.cache.budget

    def run(self,view,t,snap,sql):
        start=clock()
        p,pipe=self._plan,self._pipe
        if (view is not self._view or view.cache.budget!=self._budget
                or pipe.serial!=self._serial or p.sql!=sql or view.s!=snap
                or root_id(t,snap,view.n)!=self._id or t.snapshot_by_id(snap.snapshot_id)!=snap):
            raise Rejected('prepared statement does not match this query and pin')
        check_table(t)
        planned=clock()
        result,fetch,query=execute(view.w,p,snap,pipe)
        return dict(answer=result,ns=clock()-start,planning_ns=planned-start,key=p.key,fields=p.fields,
                    fetch_ns=fetch,sql_ns=query,waited_ns=0,groups=p.chosen.bit_count(),
                    index_bytes=0,index_gets=0,partitions=0,files=len(p.masks),
                    data_gets=len(p.ranges),data_bytes=p.size,lag=False,prepared=True)
