"""Stand-alone file-change indexing. Reads only catalog, R2 and previous index.

No compactor receipt or benchmark layout is an input to these operations.
Strict format checks apply to the experiment's pinned Iceberg schema/codec.
"""
from concurrent.futures import ThreadPoolExecutor
from struct import unpack_from
import json
import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
from ice_store import clock,dump,digest
from ice_catalog import OneTable,descriptors
from closed import frames
from storage import encode
from remote_data import Part
import dictionary
from ice_limits import (BATCH,FRAME,DEFAULT,CapacityError,directory,
                        resident_size,windowed)

def identity(table,snap):
    return dict(uuid=str(table.metadata.table_uuid),snapshot=str(snap.snapshot_id),
                sequence=snap.sequence_number,field=2,format='ZCZ1-groups-v1')

def root_key(w,snap):
    return w.prefix+'index/'+str(snap.snapshot_id)+'.json'

def sha(path):return path.rsplit('/',1)[-1][:-8]

def validate(index,files,budget=DEFAULT):
    if set(index)!=set(files):raise ValueError('file coverage mismatch')
    resident_size(index,budget)
    for path,info in index.items():
        f=files[path]
        if (info['sha']!=sha(path) or f.file_size_in_bytes!=info['bytes']
                or sum(info['rows'])!=f.record_count or len(info['rows'])!=len(f.split_offsets)
                or not 1<=len(info['rows'])<=32 or not 0<info['index_bytes']<16_000_000):
            raise ValueError('wrong file or index descriptor')

def read_index(w,t,s,files,budget=DEFAULT):
    directory(files,budget,resident=True)
    _,b=w.read(root_key(w,s),'root')
    if len(b)>budget.manifest:raise CapacityError('manifest budget exceeded')
    doc=json.loads(b)
    if doc['identity']!=identity(t,s):raise ValueError('index identity mismatch')
    validate(doc['entries'],files,budget)
    return doc['entries']

def bootstrap(w):
    cat=OneTable(w)
    table=cat.load_table()
    s=table.current_snapshot()
    files,_=descriptors(table,s)
    return table,s,files

def advance(t,previous,files,target):
    # Reconcile every intervening commit. If the indexed snapshot is not
    # an ancestor (rollback, expiration), replan from the current live set.
    chain=[]
    snap=target
    while snap and snap.snapshot_id!=previous.snapshot_id:
        chain.append(snap)
        snap=t.snapshot_by_id(snap.parent_snapshot_id) if snap.parent_snapshot_id else None
    if not snap:return descriptors(t,target)[0],0
    state=files.copy()
    for s in reversed(chain):
        add,drop=descriptors(t,s,changed=True)
        if not set(drop)<=state.keys() or set(add)&state.keys():
            raise ValueError('inconsistent manifest changes')
        for path,df in drop.items():
            old=state.pop(path)
            if old.record_count!=df.record_count or old.file_size_in_bytes!=df.file_size_in_bytes:
                raise ValueError('wrong retired file')
        state.update(add)
        if len(state)!=int(s.summary['total-data-files']) or sum(x.record_count for x in state.values())!=int(s.summary['total-records']):
            raise ValueError('incomplete Iceberg change')
    return state,len(chain)

def first_page(col):
    return col.dictionary_page_offset if col.has_dictionary_page else col.data_page_offset

def footer(w,f,*,limit=BATCH):
    if not 1<=len(f.split_offsets or ())<=limit:raise CapacityError('unsupported row group count')
    obj=w.head(f.file_path)
    if f.file_size_in_bytes!=obj.size or obj.sha!=sha(f.file_path):raise ValueError('wrong file')
    tail=w.span(obj,max(0,obj.size-65536),obj.size,'footer')
    n=int.from_bytes(tail[-8:-4],'little')+8
    if not 8<n<obj.size-4 or tail[-4:]!=b'PAR1':raise ValueError('invalid footer')
    if n>len(tail):tail=w.span(obj,obj.size-n,obj.size,'footer')
    end=tail[-n:]
    m=pq.read_metadata(pa.BufferReader(b'PAR1'+end))
    if m.num_rows!=f.record_count or m.num_columns!=3 or not 1<=m.num_row_groups<=limit:
        raise ValueError('unsupported layout')
    rows=[];parts=[];starts=[];projection=[]
    for j in range(m.num_row_groups):
        g=m.row_group(j)
        col=g.column(1)
        count=g.column(2)
        starts.append(first_page(g.column(0)))
        a,b=first_page(col),first_page(count)
        if (col.path_in_schema!='feature_id' or count.path_in_schema!='value_count'
                or not a or not b or a+col.total_compressed_size!=b
                or b+count.total_compressed_size>obj.size-len(end)):
            raise ValueError('unsupported column layout')
        parts.append(Part(0,a,b,b''))
        rows.append(g.num_rows)
        projection.append((a,b+count.total_compressed_size))
    if starts!=list(f.split_offsets):raise ValueError('split offsets differ')
    return obj,end,rows,parts,projection

class NeedsScan(ValueError):
    """The older resident layout has no representation for missing coverage."""

def file_spans(w,f,limit,*,partial=False):
    obj,end,rows,parts,_=footer(w,f,limit=limit)
    from ice_sql import mapped_groups
    mapped_groups(end,rows)
    spans=dictionary.spans(end,parts,obj.size,partial=True)
    if not spans:raise ValueError('unsupported index footer')
    if not partial and None in spans:raise NeedsScan('row groups require scanning')
    if any(p and p[1]-p[0]>1048576+65536 for p in spans):
        raise CapacityError('dictionary page exceeds transport budget')
    return obj,rows,spans

def runs(spans,first=0):
    """Cut into contiguous, uniform coverage runs of at most 30 groups."""
    while first<len(spans):
        end=first+1
        while (end<min(len(spans),first+30)
               and (spans[end] is None)==(spans[first] is None)):end+=1
        yield first,end
        first=end

def read_frames(w,obj,spans,requests):
    chunks=windowed(requests,lambda p:w.span(obj,*p,'dictionary'),spans,16)
    body=frames(chunks)
    return body,sum(b-a for a,b in spans)

def load_frames(w,f,requests):
    obj,rows,spans=file_spans(w,f,BATCH)
    return rows,*read_frames(w,obj,spans,requests)

def lists(raw,rows):
    pos=0
    for _ in rows:
        if len(raw)-pos<4:raise ValueError('truncated index frame length')
        n=unpack_from('<I',raw,pos)[0]
        pos+=4
        if n<4 or n%4 or n>524292 or pos+n>len(raw) or raw[pos:pos+4]!=b'ZDK1':
            raise ValueError('bad index frame')
        yield raw[pos:pos+n]
        pos+=n
    if pos!=len(raw):raise ValueError('extra group bytes')

def checked_build(builder,groups,body):
    """Check the ZeroLang result against each physical dictionary before use.

    This independent writer-side check reuses the bytes already fetched. An
    unused dictionary value is a legal extra candidate. Determining which
    entries are actually used requires reading the column's data pages.
    """
    raw=builder.build(groups,body)
    codec=pa.Codec('snappy')
    pos=0
    for i,frame in enumerate(lists(raw,range(groups))):
        if len(body)-pos<8:raise ValueError('truncated dictionary header')
        n,size=unpack_from('<II',body,pos)
        pos+=8
        if not (1<=n<=131072 and 1<=size<=1048576 and pos+size<=len(body)):
            raise ValueError('bad dictionary bounds')
        decoded=codec.decompress(memoryview(body)[pos:pos+size],4*n)
        pos+=size
        expected=np.unique(np.frombuffer(decoded,dtype='<i4'))
        actual=np.frombuffer(frame,dtype='<i4',offset=4)
        if not np.array_equal(expected,actual):
            raise ValueError(f'index keys differ from dictionary at group {i}')
    if pos!=len(body):raise ValueError('extra dictionary bytes')
    return raw

def publish(w,t,s,files,old,builder,progress=None,fan=10,*,budget=DEFAULT):
    # Check knowable limits before remote work. Exact decoded sizes become
    # available while building. A failed job never publishes a partial root.
    directory(files,budget,resident=True)
    if not 1<=fan<=32:raise CapacityError('request fan-out outside supported range')
    started=clock()
    existing={k:old[k] for k in files.keys()&old.keys()}
    paths=sorted(set(files)-old.keys())
    rows=[]
    ready=existing.copy()
    total=resident_size(ready,budget)
    validate(ready,{p:files[p] for p in ready},budget)
    groups=0
    def send(segment,info):
        w.put(w.prefix+'index/'+info['hash']+'.idx',segment,'segment',identical=True)
        return clock()
    with ThreadPoolExecutor(max_workers=fan) as requests,ThreadPoolExecutor(max_workers=3) as loads,ThreadPoolExecutor(max_workers=3) as uploads:
        queue={}
        pending=[]
        def schedule(i):
            if i<len(paths):queue[i]=loads.submit(load_frames,w,files[paths[i]],requests)
        for i in range(3):schedule(i)
        for i,path in enumerate(paths):
            counts,body,volume=queue.pop(i).result()
            schedule(i+3)
            sent=clock()
            raw=checked_build(builder,len(counts),body)
            made=clock()
            total+=len(raw)
            if len(raw)>=FRAME or total>budget.resident:
                raise CapacityError('resident index budget exceeded')
            info=dict(sha=sha(path),bytes=files[path].file_size_in_bytes,rows=counts,index_bytes=len(raw))
            segment=encode(0,info,raw,True)
            info.update(hash=digest(segment),packed=len(segment))
            ready[path]=info
            if len(pending)>=6:pending[-6].result()
            pending.append(uploads.submit(send,segment,info))
            groups+=len(counts)
            rows.append(dict(groups=len(counts),bytes=info['bytes'],rx=volume,tx=len(segment),
                             raw=len(raw),sent=sent-started,built=made-started))
            if progress and (i%4==0 or i+1==len(paths)):progress(i+1,len(paths),groups)
        for r,future in zip(rows,pending,strict=True):r['sent_to_r2']=future.result()-started
    validate(ready,files,budget)
    body=dump(dict(identity=identity(t,s),entries=ready))
    if len(body)>budget.manifest:raise CapacityError('resident manifest too large')
    last=clock()
    w.put(root_key(w,s),body,'root',identical=True)
    stopped=clock()
    return dict(start=started,uploaded=last,published=stopped,groups=groups,items=rows,
          root_bytes=len(body),root_hash=digest(body),added=len(paths),reused=len(existing),
          retired=len(old)-len(existing),fan=fan)
