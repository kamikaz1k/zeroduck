"""Compactor role. Rewrite whole rows with new group boundaries, stopping before commit.

The separate oracle is **only** for validation after the timed index build.
No output offsets, membership, paths or manifests cross to the index writer.
"""
from concurrent.futures import ThreadPoolExecutor,Future
from time import thread_time_ns
from collections import deque
import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
from pyiceberg.io.pyarrow import schema_to_pyarrow
from ice_catalog import OneTable,validate_snapshot
from ice_store import digest,connect,clock,BASE
from common import write,read,now,step

def bounds(f):
    return int.from_bytes(f.lower_bounds[1],'little',signed=True),int.from_bytes(f.upper_bounds[1],'little',signed=True)

def ordered(table):
    files=sorted(validate_snapshot(table).values(),key=bounds)
    for left,right in zip(files,files[1:]):
        assert bounds(left)[1]<bounds(right)[0]
    return files

def affected(files,job):
    if job in (1,2,3):
        # Each of these changes covers the next 27 original files.
        source=[f for f in files if '/census-v1/' in f.file_path]
        assert len(source)==107-27*(job-1)
        return source[26:53],18
    if job==4:
        assert len([f for f in files if '/census-v1/' in f.file_path])==26
        prev=[f for f in files if '/data/' in f.file_path]
        assert len(prev)>46
        return prev,45
    raise ValueError(job)

def take_rows(table,schema,n):
    # A cell may span many rows. Preserve whole cells at file boundaries.
    if len(table)>n:
        cells=table['cell_id'].combine_chunks().to_numpy()
        n=int(np.searchsorted(cells,cells[n],side='left'))
    assert 0<n<=len(table)
    group=pa.Table.from_arrays([v.combine_chunks() for v in table.slice(0,n).columns],schema=schema)
    assert all(x.null_count==0 for x in group.columns)
    return group,table.slice(n)

def new_groups(w,files,schema,goal):
    rows=sum(x.record_count for x in files)
    target=(rows//goal//32)+3400
    assert 500000<=target<=1048576
    carry=None
    def get(f):
        obj=w.head(f.file_path)
        assert f.file_size_in_bytes==obj.size
        return w.whole(obj)
    with ThreadPoolExecutor(max_workers=1) as pool:
        nxt=pool.submit(get,files[0])
        for k,f in enumerate(files):
            incoming=nxt.result()
            if k+1<len(files):nxt=pool.submit(get,files[k+1])
            par=pq.ParquetFile(pa.BufferReader(incoming))
            assert par.metadata.num_rows==f.record_count and par.schema_arrow.equals(schema,check_metadata=False)
            for j in range(par.num_row_groups):
                block=par.read_row_group(j,use_threads=False)
                block=pa.Table.from_arrays(block.columns,schema=schema)
                carry=block if carry is None else pa.concat_tables([carry,block])
                while len(carry)>target:
                    group,carry=take_rows(carry,schema,target)
                    yield group
        if carry is not None and len(carry):yield take_rows(carry,schema,len(carry))[0]

def encode_and_check(groups,schema):
    buf=pa.BufferOutputStream()
    with pq.ParquetWriter(buf,schema,compression='snappy',use_dictionary=True,data_page_size=262144,
                          data_page_version='1.0',write_statistics=True) as dest:
        for table in groups:dest.write_table(table,row_group_size=len(table))
    body=buf.getvalue().to_pybytes()
    p=pq.ParquetFile(pa.BufferReader(body))
    assert p.num_row_groups==len(groups) and p.schema_arrow==schema
    for i,expected in enumerate(groups):
        assert p.read_row_group(i,use_threads=False).equals(expected)
    return body

def reference(groups):
    # Compute independent membership digests from every decoded ID for
    # post-run comparisons. Never read by the independent index process.
    out=[]
    for g in groups:
        values=g.column(1).chunk(0).to_numpy()
        keys=np.flatnonzero(np.bincount(values)).astype('<i4')
        out.append(dict(rows=len(g),sha=digest(b'ZDK1'+keys.tobytes()),count=len(keys)))
    return out

def send_closed(w,raw,name,timing):
    """Signal the immutable path as soon as it is known, before the PUT.

    The staging thread validates the bytes independently. Both jobs must
    succeed before compact returns. Neither task can publish a root.
    """
    try:
        started=thread_time_ns()
        path=w.root+'/data/'+digest(raw)+'.parquet'
        timing.append(thread_time_ns()-started)
    except BaseException as exc:
        if name is not None:name.set_exception(exc)
        raise
    if name is not None:name.set_result(path)
    w.put(path,raw,'rewrite_write',identical=True)
    return path


def compact(w,files,schema,goal,progress,*,capture=None,observe=None,profile=None,share_name=True):
    outputs=[]
    buffered=deque()
    stream=iter(new_groups(w,files,schema,goal))
    consumed=False
    naming=[]
    # Disjoint intervals on the control thread. CPU on a naming worker
    # and capture time in the other lane can overlap these intervals.
    waits=upload_wait=reading=encoding=reference_time=0
    def stage(name,raw):
        # The baseline measures a second naming pass. Capture always
        # verifies the input bytes independently, with either scheduling.
        path=name.result() if name is not None else w.root+'/data/'+digest(raw)+'.parquet'
        capture.add(path,raw)
    staged=None
    with ThreadPoolExecutor(max_workers=2) as pool,ThreadPoolExecutor(max_workers=1) as staging:
        while not consumed or buffered:
            then=clock()
            while len(buffered)<32 and not consumed:
                try:buffered.append(next(stream))
                except StopIteration:consumed=True
            reading+=clock()-then
            if not buffered:break
            then=clock()
            batch=list(buffered)
            raw=encode_and_check(batch,schema)
            # Cap single requests below the bridge's input limit.
            while len(raw)>98_000_000:
                assert len(batch)>1
                batch=batch[:-1]
                raw=encode_and_check(batch,schema)
            encoding+=clock()-then
            if len(outputs)>=2:
                then=clock()
                outputs[-2][0].result()
                upload_wait+=clock()-then
            identity=Future() if capture is not None and share_name else None
            future=pool.submit(send_closed,w,raw,identity,naming)
            if capture is not None:
                if staged is not None:
                    then=clock()
                    staged.result()
                    waits+=clock()-then
                staged=staging.submit(stage,identity,raw)
            if observe:observe(raw,batch)
            then=clock()
            proof=reference(batch)
            reference_time+=clock()-then
            outputs.append((future,len(raw),proof))
            for _ in batch:buffered.popleft()
            progress(len(outputs),sum(x[1] for x in outputs))
        if staged is not None:
            then=clock()
            staged.result()
            waits+=clock()-then
        then=clock()
        complete=[dict(path=f.result(),size=size,proof=proof) for f,size,proof in outputs]
        upload_wait+=clock()-then
        if len(naming)!=len(complete):raise ValueError('unverified file identity')
        if profile is not None:
            profile.update(files=len(naming),name_cpu_ns=sum(naming),capture_wait_ns=waits,
                           upload_wait_ns=upload_wait,reading_ns=reading,encoding_ns=encoding,
                           reference_ns=reference_time)
        return complete

def stage(run,job):
    path=BASE/run/f'rewrite-{job}.json'
    if path.exists():raise FileExistsError(path)
    with connect(run) as (w,_):
        start=clock()
        table=OneTable(w).load_table()
        parent=table.current_snapshot()
        assert parent.sequence_number==job
        files,goal=affected(ordered(table),job)
        def progress(n,b):
            step(f'Iceberg · compaction {job} · rewrote and verified {n} files ({b/1e9:.2f} GB) before commit')
        new=compact(w,files,schema_to_pyarrow(table.schema()),goal,progress)
        assert len(new)<len(files) and len({f['path'] for f in new})==len(new)
        nr=sum(f.record_count for f in files)
        assert nr==sum(g['rows'] for f in new for g in f['proof'])
        record=dict(started_at=parent.snapshot_id,at=now(),job=job,inputs=[f.file_path for f in files],
            input_bytes=sum(f.file_size_in_bytes for f in files),output_bytes=sum(f['size'] for f in new),
            rows=nr,outputs=new,stats=w.stats(),elapsed=clock()-start)
        write(path,record)
        print('Verified all rows, staged for commit',len(files),'to',len(new),record['output_bytes'],record['stats'],flush=True)
        step(f'Iceberg · {len(files)} → {len(new)} files verified on the writer · waiting for commit')

if __name__=='__main__':
    from ice_study import init
    import sys
    stage(init(),int(sys.argv[1]))
