"""Admission limits for the isolated Iceberg adapter, in bytes and occurrences.

The resident directory and the paged representation have distinct contracts.
A rejected query must never be treated as a negative result.
"""
from dataclasses import dataclass

MIB=1<<20
SLOTS=128
BATCH=32
FRAME=16_000_000
RAW_MAX=BATCH*(8+4*131072)
ROOT_MAX=16_000_000

class CapacityError(ValueError):
    """Request exceeds an advertised limit. Retry with a different plan."""

@dataclass(frozen=True)
class Budget:
    # Per active resident directory. The guest keeps its own copy.
    resident:int=256*MIB
    # Temporary complete key lists during a compactor-integrated rewrite.
    staging:int=256*MIB
    # Paged mode still has a bounded manifest and a pinned inventory.
    files:int=65_536
    groups:int=1_048_576
    per_file:int=4096
    cache:int=4*MIB
    pages:int=64
    # Maximum permitted payload of one validated SQL plan.
    data:int=8<<30
    reads:int=4096
    fetch_files:int=4096
    # Serialized, mapped footer bytes retained per SQL inventory. Python's
    # decoded offsets and in-flight HTTP payloads are separate working space.
    footers:int=64*MIB
    index_reads:int=512
    index_bytes:int=32*MIB
    # Byte budget for one directory, including the complete live file map.
    manifest:int=ROOT_MAX
    # Bound the metadata chain even when every change cancels out.
    change_snapshots:int=4096
    def __post_init__(self):
        if any(type(x) is not int or x<=0 for x in vars(self).values()):
            raise ValueError('expected positive integer budgets')
        if self.pages>256:raise CapacityError('too many guest cache slots')
        if self.manifest>ROOT_MAX:raise CapacityError('manifest exceeds storage limit')
        if self.per_file>65535:raise CapacityError('file group limit too high')

DEFAULT=Budget()

def directory(files,budget=DEFAULT,*,resident=False):
    if len(files)>budget.files or (resident and len(files)>SLOTS):
        raise CapacityError('reader capacity exceeded')
    total=0
    limit=min(budget.per_file,BATCH) if resident else budget.per_file
    for f in files.values():
        n=len(f.split_offsets or ())
        if not 1<=n<=limit:raise CapacityError('row group count outside directory capacity')
        total+=n
    if total>budget.groups:raise CapacityError('snapshot group budget exceeded')
    return total

def resident_size(index,budget=DEFAULT):
    if len(index)>min(budget.files,SLOTS):raise CapacityError('reader capacity exceeded')
    total=groups=0
    for info in index.values():
        n=len(info['rows'])
        length=info['index_bytes']
        if not 1<=n<=min(budget.per_file,BATCH) or not 0<length<FRAME:
            raise CapacityError('resident frame exceeds directory capacity')
        if 'packed' in info and not 0<info['packed']<=FRAME:
            raise CapacityError('invalid stored segment size')
        total+=length
        groups+=n
    if total>budget.resident or groups>budget.groups:
        raise CapacityError('resident index budget exceeded')
    return total

def query_size(ranges,nfiles,budget=DEFAULT):
    if len(ranges)>budget.reads or nfiles>budget.fetch_files:
        raise CapacityError('query request budget exceeded')
    size=sum(hi-lo for _,lo,hi in ranges)
    if size>budget.data:raise CapacityError('query byte budget exceeded')
    return size

def windowed(pool,fn,items,count):
    """Bound submitted work as well as the worker count. Preserve input order."""
    from collections import deque
    it=iter(items)
    queue=deque()
    for _ in range(count):
        try:item=next(it)
        except StopIteration:break
        queue.append(pool.submit(fn,item))
    while queue:
        result=queue.popleft().result()
        try:item=next(it)
        except StopIteration:pass
        else:queue.append(pool.submit(fn,item))
        yield result
