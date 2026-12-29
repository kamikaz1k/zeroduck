"""Measure lagged and current R2 read volume for the original selective query.

Both SQL engines consume one shared set of original predicate and measure
chunks per case. The two SQL timers start *after* staging. This is a byte
and correctness comparison, not independent native HTTP timings.
"""
from concurrent.futures import ThreadPoolExecutor,FIRST_COMPLETED,wait
from collections.abc import Mapping
from types import MappingProxyType
from contextlib import ExitStack
from functools import lru_cache
import os,secrets,shutil
from ice_limits import DEFAULT,CapacityError,query_size,directory,windowed
import pyarrow as pa
import pyarrow.parquet as pq
from common import SHARED,manifest,read,write,now,step
from guest import server
from ice_catalog import OneTable,descriptors,SCHEMA
from ice_index import footer,read_index,advance
from ice_store import BASE,connect,clock,Wire
from ice_study import init
from ice_read import masks,install
from ice_guest import guest
from planning import plan
from remote_data import Groups

def save_layout(folder,sequence,layout,resident):
    """Retain the already fetched lists and offsets for offline population estimates."""
    root=folder/'plans'
    root.mkdir(exist_ok=True)
    for f in layout['files']:
        rec=resident[f['path']]
        # Keep the remote locations out of even these local planning tables.
        f['path']=rec.info['sha']
        local=root/(f['path']+'.lists')
        if not local.exists():local.write_bytes(rec.raw)
        elif local.read_bytes()!=rec.raw:raise ValueError('local index content differs')
    write(root/f'snapshot-{sequence}.json',layout)

@lru_cache(maxsize=1)
def schema_headers():
    # descriptors() has verified this exact schema and the legacy name mapping.
    # Match the complete physical schema bytes. In particular, never override
    # an unknown, conflicting or partially assigned ID in an incoming file.
    def header(schema):
        buf=pa.BufferOutputStream()
        pq.write_table(pa.table([[0] for _ in schema],schema=schema),buf)
        data=buf.getvalue().to_pybytes()
        p=Groups(data[-8-int.from_bytes(data[-8:-4],'little'):],[1])
        return p.raw[:p.start]
    canonical=pa.schema([f.with_metadata({'PARQUET:field_id':str(i)})
                         for i,f in enumerate(SCHEMA,1)])
    return header(SCHEMA),header(canonical)

def mapped_groups(footer_bytes,counts):
    legacy,canonical=schema_headers()
    parser=Groups(footer_bytes,counts)
    head=parser.raw[:parser.start]
    if head==legacy:
        # Only change the schema prefix of the transient projection. Keep
        # original byte offsets even when the projected footer gets longer.
        raw=canonical+parser.raw[parser.start:]
        parser=Groups(raw+len(raw).to_bytes(4,'little')+b'PAR1',counts)
    elif head!=canonical:raise ValueError('unrecognized or conflicting Parquet field IDs')
    parser.legacy=head==legacy
    return parser

def metadata(w,f,*,budget=DEFAULT):
    obj,b,counts,_,spans=footer(w,f,limit=budget.per_file)
    h=w.span(obj,0,4,'header')
    if h!=b'PAR1':raise ValueError('invalid Parquet header')
    return obj,mapped_groups(b,counts),obj.size-len(b),spans

def mapping(cache,files,*,budget=DEFAULT):
    if len(files)>budget.files:raise CapacityError('snapshot file budget exceeded')
    items=[]
    groups=[]
    size=0
    for i,p in enumerate(sorted(files)):
        obj,parser,_,spans=cache[p]
        size+=len(parser.raw)+8
        if size>budget.footers:raise CapacityError('SQL footer budget exceeded')
        if not 0<len(spans)<=budget.per_file or len(groups)+len(spans)>budget.groups:
            raise CapacityError('snapshot group budget exceeded')
        items.append(dict(name=f'{i:04d}.parquet',path=p,first=len(groups),groups=len(spans),bytes=obj.size))
        groups.extend(dict(rows=rows,lo=a,hi=b) for rows,(a,b) in zip(parser.counts,spans,strict=True))
    return dict(files=items,groups=groups)

class Pinned(Mapping):
    """Read-only set of offsets prepared once for one immutable inventory."""
    def __init__(self,cache,files,*,budget=DEFAULT):
        if len(files)>budget.files:raise CapacityError('snapshot file budget exceeded')
        self._data=MappingProxyType({k:cache[k] for k in files})
        self.layout=mapping(self,self,budget=budget)
        self.budget=budget
    def __iter__(self):return iter(self._data)
    def __len__(self):return len(self._data)
    def __getitem__(self,k):return self._data[k]

def mask(layout,choices,*,allow_empty=False):
    # Keys absent from *coverage* are always read. Files absent from the
    # pinned snapshot are ignored. Never interpret missing as a negative.
    b=0
    for f in layout['files']:
        full=(1<<f['groups'])-1
        val=choices.get(f['path'],full)
        if not 0<=val<=full:raise ValueError('bad group selection')
        b|=val<<f['first']
    # Historical SQL controls explicitly send empty searches to both
    # engines. An exact aggregate plan can resolve a covered miss directly.
    return b if b or allow_empty else (1<<len(layout['groups']))-1

def empty(w,snap,key,level):
    # The only supported aggregate here is COUNT(*), SUM(value_count).
    # Its SQL answer for the empty input is (0, NULL), even for nullable data.
    if key['count']!=0:raise ValueError('negative index result disagrees with reference')
    return dict(sequence=snap.sequence_number,level=level,expected=[0,None],volume=0,gets=0,
        files=0,groups=0,fetch=0,mapped=0,batches=0,sql={},stats=w.stats(),at=now())

def selective(w,db,snap,files,key,choices,level,*,budget=DEFAULT):
    """Load offsets only for possible matches. Never need all footers in RAM."""
    directory(files,budget)
    paths=[]
    for p,f in files.items():
        value=choices.get(p)
        if value is not None and not 0<=value<1<<len(f.split_offsets):
            raise ValueError('bad group selection')
        if value!=0:paths.append(p)
        if len(paths)>budget.fetch_files:raise CapacityError('query file budget exceeded')
    if not paths:return empty(w,snap,key,level)
    size=0
    cache={}
    with ThreadPoolExecutor(max_workers=8) as pool:
        offsets=windowed(pool,lambda p:metadata(w,files[p],budget=budget),paths,8)
        for p,value in zip(paths,offsets,strict=True):
            size+=len(value[1].raw)+8
            if size>budget.footers:raise CapacityError('SQL footer budget exceeded')
            cache[p]=value
    return query(w,db,snap,cache,cache,key,choices,level,budget=budget)

def fetch(w,ranges,files,cache,handles):
    it=iter(ranges)
    total=sum(b-a for _,a,b in ranges)
    progress=0
    tick=0
    with ThreadPoolExecutor(max_workers=8) as pool:
        pending={}
        def more():
            part=next(it,None)
            if part:
                i,a,b=part
                obj=cache[files[i]['path']][0]
                pending[pool.submit(w.span,obj,a,b,'query')]=part
        for _ in range(12):more()
        while pending:
            ready,_=wait(pending,return_when=FIRST_COMPLETED)
            for future in ready:
                i,a,b=pending.pop(future)
                raw=future.result()
                more()
                if len(raw)!=b-a or os.pwrite(handles[i],raw,a)!=b-a:
                    raise OSError('incomplete projected range')
                progress+=b-a
                if total>500_000_000 and progress>=tick:
                    step(f'Iceberg · fetching actual SQL ranges from R2 · {progress/1e9:.2f} of {total/1e9:.2f} GB')
                    tick=progress+350_000_000
    if progress!=total:raise ValueError('incomplete projected file')
    return total

def _batch(w,db,cache,layout,chosen,parts,indices,key,order,partial):
    # Number files within this request. Sparse selections at high table
    # ordinals can still be executed in a single SQL call.
    attempt=secrets.randbelow(2**32-1)+1
    original=len(layout['files'])<=db.nf
    folder=SHARED/'project'/f'q{attempt}'
    with ExitStack() as cleanup:
        scratch=getattr(db,'scratch',None)
        folder.mkdir(parents=True,mode=0o700,exist_ok=False)
        cleanup.callback(folder.rmdir)
        fds={}
        start=clock()
        for slot,i in enumerate(indices):
            f=layout['files'][i]
            path=f['path']
            select=(chosen>>f['first'])&((1<<f['groups'])-1)
            group_ids=[j for j in range(f['groups']) if select>>j&1]
            if not group_ids:raise ValueError('empty file selection')
            obj,parser,offset,_=cache[path]
            if obj.size!=f['bytes']:raise ValueError('projected file size changed')
            dest=folder/(f['name'] if original else f'{slot:04d}.parquet')
            if scratch is not None:h=cleanup.enter_context(scratch.lease(slot,dest))
            else:
                h=os.open(dest,os.O_EXCL|os.O_CREAT|os.O_WRONLY,0o600)
                cleanup.callback(dest.unlink,missing_ok=True)
                cleanup.callback(os.close,h)
                # A virtiofs host can keep the unlinked inode open for hours.
                cleanup.callback(os.ftruncate,h,0)
            fds[i]=h
            tail=parser.choose(group_ids)
            if os.pwrite(h,b'PAR1',0)!=4 or os.pwrite(h,tail,offset)!=len(tail):
                raise OSError('incomplete projection header or footer')
        total=fetch(w,parts,layout['files'],cache,fds)
        latency=clock()-start
        pick=sum(1<<f for f in fds) if original else (1<<len(fds))-1
        call=db.scalar if partial else db.sql
        return total,latency,{e:call(e,key,pick,location='R',attempt=attempt) for e in order}

def prepare(db,cache,files,choices,*,budget=DEFAULT):
    """Check an entire plan, including temporary space, before staging."""
    if not 0<db.nf<=256:raise CapacityError('invalid SQL batch width')
    if len(files)>budget.files:raise CapacityError('snapshot file budget exceeded')
    pinned=isinstance(cache,Pinned) and files is cache and cache.budget is budget
    layout=cache.layout if pinned else mapping(cache,files,budget=budget)
    chosen=mask(layout,choices,allow_empty=True)
    if not chosen:return layout,0,[],[],0
    parts=plan(layout,chosen,max_ranges=budget.reads)
    indices=list(dict.fromkeys(i for i,_,_ in parts))
    size=query_size(parts,len(indices),budget)
    if len(indices)>db.nf and not callable(getattr(db,'scalar',None)):
        raise CapacityError('SQL backend cannot combine partial results')
    # Bound temporary data to a single batch. Check all limits before
    # staging the first byte, including the worst batch's disk use.
    batches=[]
    pos=0
    for a in range(0,len(indices),db.nf):
        selection=indices[a:a+db.nf]
        start=pos
        while pos<len(parts) and parts[pos][0]<=selection[-1]:pos+=1
        batches.append((parts[start:pos],selection))
    required=max(sum(b-a for _,a,b in ranges)+sum(len(cache[layout['files'][i]['path']][1].raw)
                 +8192 for i in selected) for ranges,selected in batches)
    if required+256*(1<<20)>shutil.disk_usage(SHARED).free:
        raise CapacityError('insufficient free space to stage SQL inputs')
    return layout,chosen,parts,batches,size

def query(w,db,snap,cache,files,key,choices,level,*,budget=DEFAULT):
    layout,chosen,parts,batches,size=prepare(db,cache,files,choices,budget=budget)
    if not chosen:return empty(w,snap,key,level)
    step(f'Iceberg · snapshot {snap.sequence_number} · {level} coverage · SQL checks on both engines')
    order='DZ' if (snap.sequence_number+(level=='waiting'))%2 else 'ZD'
    total=latency=0
    multi=len(batches)>1
    sums={e:[0,None] for e in order}
    sql={e:0 for e in order}
    for ranges,selected in batches:
        volume,t,result=_batch(w,db,cache,layout,chosen,ranges,selected,key,order,multi)
        total+=volume
        latency+=t
        if not multi:
            sql=result
            continue
        # The harness supports exactly count(*) and sum(INT32). Combine
        # disjoint SQL answers, preserving NULL for an empty aggregate.
        if result['D'][1]!=result['Z'][1]:raise ValueError('batch answers differ')
        for e,(elapsed,answer) in result.items():
            count,value=answer.split(',')
            sql[e]+=elapsed
            sums[e][0]+=int(count)
            if value!='NULL':sums[e][1]=(sums[e][1] or 0)+int(value)
    if multi and any(v!=[key['count'],key['total'] if key['count'] else None] for v in sums.values()):
        raise ValueError('wrong combined SQL answer')
    if total!=size:raise ValueError('SQL ranges differ from plan')
    return dict(sequence=snap.sequence_number,level=level,expected=[key['count'],key['total']],
        volume=total,gets=len(parts),files=sum(len(sel) for _,sel in batches),groups=chosen.bit_count(),fetch=latency,
        mapped=sum(cache[layout['files'][i]['path']][1].legacy for _,sel in batches for i in sel),
        batches=len(batches),sql=sql,stats=w.stats(),at=now())

def run_checks(run):
    folder=BASE/run
    dest=folder/'sql.json'
    if dest.exists():raise FileExistsError(dest)
    partial=folder/'sql.mapped.partial.json'
    results=read(partial,[])
    layout=manifest()
    key=next(c for c in layout['cases'] if c['name']=='low')
    cache={}
    resident={}
    with connect(run) as (w,_),guest('read') as engine,server(layout) as db:
        table=OneTable(w).load_table()
        snapshots=sorted(table.metadata.snapshots,key=lambda s:s.sequence_number)
        assert [s.sequence_number for s in snapshots]==[1,2,3,4,5]
        def test(level,choices):
            if any(x['sequence']==s.sequence_number and x['level']==level for x in results):return
            stage=Wire(w.ep,run,os.environ['ZERODUCK_R2_BUCKET'])
            result=query(stage,db,s,cache,files,key,choices,level)
            print(s.sequence_number,level,result,flush=True)
            results.append(result)
            write(partial,results)
        for i,s in enumerate(snapshots):
            if i==0:files,_=descriptors(table,s)
            else:files,_=advance(table,snapshots[i-1],files,s)
            tasks=table.scan(snapshot_id=s.snapshot_id).plan_files()
            assert {task.file.file_path for task in tasks}==set(files)
            step(f'Iceberg · verifying snapshot {i+1} against the PyIceberg scan plan')
            missing=sorted(files.keys()-cache.keys())
            with ThreadPoolExecutor(max_workers=8) as pool:
                cache.update(zip(missing,pool.map(lambda p:metadata(w,files[p]),missing),strict=True))
            if i==4:
                assert len(set(files)&resident.keys())==26
                test('waiting',masks(engine,resident,[key['key']])[key['key']])
            index=read_index(w,table,s,files)
            resident,_=install(w,engine,resident,index,i+1)
            test('current',masks(engine,resident,[key['key']])[key['key']])
            if i==4:test('scan',{})
            save_layout(folder,i+1,mapping(cache,files),resident)
        write(dest,dict(trials=results,preparation=w.stats(),key=key['key']))
        step('Iceberg · both SQL engines returned the correct count and sum at every snapshot')

if __name__=='__main__':run_checks(init())
