"""Bounded initial grouping of unordered, committed Iceberg file entries.

Only the writer uses temporary disk space. One short-lived directory per
attempt holds fixed hash buckets. The input is consumed once, before any
object uploads. Identities can only repeat within the same bucket.
"""
from collections import OrderedDict
from contextlib import contextmanager
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import json
from ice_limits import CapacityError,DEFAULT
from ice_parts import File,bucket,descriptor,stamp,width
from ice_store import dump

@contextmanager
def inventory(stream,s,n,budget=DEFAULT,*,limit=None,parent=None):
    width(n)
    limit=budget.staging if limit is None else limit
    if type(limit)!=int or limit<=0:raise ValueError('invalid spill allowance')
    info=dict(files=0,partitions=0,bytes=0,peak_files=0,peak_groups=0,peak_handles=0)
    with TemporaryDirectory(prefix='index-build-',dir=parent) as tmp:
        root=Path(tmp)
        handles=OrderedDict()
        counters={}
        digests={}
        buffers={}
        block=min(256<<10,(8<<20)//n)
        def flush(i):
            if not buffers[i]:return
            if i in handles:handles.move_to_end(i)
            else:
                if len(handles)>=32:handles.popitem(last=False)[1].close()
                handles[i]=(root/str(i)).open('ab')
            body=buffers[i]
            if handles[i].write(body)!=len(body):raise OSError('short inventory write')
            digests[i].update(body)
            body.clear()
            info['peak_handles']=max(info['peak_handles'],len(handles))
        records=size=0
        try:
            for f in stream:
                p=f.file_path
                i=bucket(p,n)
                groups=len(f.split_offsets or ())
                if not 1<=groups<=budget.per_file:raise CapacityError('invalid file group count')
                row=dump(descriptor(p,f))+b'\n'
                if info['bytes']+len(row)>limit:raise CapacityError('initial file inventory spill limit')
                files,total,amount=counters.get(i,(0,0,0))
                files+=1
                total+=groups
                amount+=len(row)
                if files>budget.files or total>budget.groups or amount>budget.manifest:
                    raise CapacityError('initial file partition too large')
                counters[i]=(files,total,amount)
                if i not in buffers:
                    buffers[i]=bytearray()
                    digests[i]=sha256()
                buffers[i].extend(row)
                if len(buffers[i])>=block:flush(i)
                info['peak_files']=max(info['peak_files'],files)
                info['peak_groups']=max(info['peak_groups'],total)
                info['bytes']+=len(row)
                info['files']+=1
                records+=f.record_count
                size+=f.file_size_in_bytes
            for i in buffers:flush(i)
        finally:
            while handles:handles.popitem()[1].close()
        info['partitions']=len(counters)
        if [info['files'],records,size]!=stamp(s):raise ValueError('incomplete initial table')
        def ordered():
            for i in sorted(counters):
                path=root/str(i)
                files,total,amount=counters[i]
                if path.stat().st_size!=amount:raise ValueError('incomplete partition')
                group={}
                check=sha256()
                with path.open('rb') as f:
                    for line in f:
                        check.update(line)
                        p,size,rows,offsets=json.loads(line)
                        if bucket(p,n)!=i or p in group:raise ValueError('duplicate or misplaced file')
                        group[p]=File(p,size,rows,tuple(offsets))
                if (check.digest()!=digests[i].digest() or len(group)!=files or
                        sum(len(f.split_offsets) for f in group.values())!=total):
                    raise ValueError('inconsistent partition inventory')
                yield i,group
        yield ordered(),info
