"""How much of a large directory does a small replacement touch?

Actual disk spill, packed writer, list construction and ZeroLang queries.
Synthetic file descriptors and dictionaries. No Parquet payload, catalog
commit or network. Logical traffic counts the bytes handed to the store.
"""
from collections import Counter,defaultdict
from pathlib import Path
from struct import pack
from tempfile import TemporaryDirectory
from threading import Lock
from types import SimpleNamespace
import argparse

from common import now,progress_message,write
from ice_guest import guest,page_session
from ice_limits import DEFAULT,CapacityError
from ice_lists import REGION
from ice_parts import (DirectoryCache,File,PartitionReader,Pending,bucket,descriptor,
                       key_for,open_directory,reconcile)
from ice_spool import inventory as spool
from ice_store import Object,clock,digest,dump
from part_scale import FILE_BYTES,OFFSETS,T,filename,inventory,synthetic

# Keep the original file dimensions. Changing the object count also tests
# smaller objects at a fixed total size, modulo offsets and group density.
SIZES={'smoke':(2048,32),'edge':(65_536,32),'large':(1_953_125,512),
       'double':(3_906_250,1024),'quad':(7_812_500,2048)}


class Disk:
    """Local, immutable objects. Store metadata only in RAM. No remote API."""
    prefix='study/'
    def __init__(self,root):
        self.root=root
        self.lock=Lock()
        self.objects={}
        self.counts=defaultdict(Counter)

    def record(self,kind,op,n):
        with self.lock:
            row=self.counts[kind]
            row[op]+=1
            row['tx' if op=='PUT' else 'rx']+=n

    def put(self,path,body,kind,identical):
        h=digest(body)
        obj=Object(path,len(body),h,h[:32])
        with self.lock:
            if path in self.objects and (not identical or self.objects[path]!=obj):
                raise ValueError('overwriting an immutable directory')
            local=self.root/h
            if not local.exists():
                with local.open('xb') as f:
                    if f.write(body)!=obj.size:raise OSError('short write')
            self.objects[path]=obj
        self.record(kind,'PUT',len(body))
        return obj

    def span(self,obj,a,b,kind):
        if self.objects[obj.key]!=obj or not 0<=a<b<=obj.size:raise ValueError('wrong extent')
        with (self.root/obj.sha).open('rb') as f:
            f.seek(a)
            body=f.read(b-a)
        if len(body)!=b-a:raise OSError('short read')
        self.record(kind,'GET',len(body))
        return body

    def read(self,path,kind):
        obj=self.objects[path]
        body=self.span(obj,0,obj.size,kind)
        if digest(body)!=obj.sha:raise ValueError('corrupt object')
        return obj,body

    def bill(self):
        counts=self.counts
        self.counts=defaultdict(Counter)
        total=sum(counts.values(),Counter())
        return {k:total[k] for k in ('GET','PUT','rx','tx')} | {'detail':dict(counts)}


def file(path):
    return File(path,FILE_BYTES,16_000_000,OFFSETS)


def targets(n,key):
    # Independent reference generator, including a fixed 512-hit search
    # across tables of different widths.
    if key in (-6,-5):
        count=128 if key==-6 else 512
        return [(i*n//count,i%max(1,count//n)) for i in range(count)]
    if key==-4:return []
    if key==-3:return [(0,j) for j in range(n)]
    if key==-2:return [(i,j) for i in range(0,n,n//8) for j in range(n//8)]
    if key==-1:return [(i,0) for i in range(n)]
    if key==1:return [(0,0)]
    raise ValueError('unknown probe')


def vectors(paths,n,replaced,*,regional=False):
    for p in paths:
        prior=replaced.get(p,p)
        i=bucket(prior,n)
        j=int(prior[-12:-8],16)
        first=(i*65536+j)*4
        frames=bytearray()
        # All keys from the old file survive. Moving group 0 to group 3
        # forces the test to check physical offsets as well as cardinality.
        for g in (reversed(range(4)) if p in replaced else range(4)):
            keys=[0,first+g+1]
            if g==0:
                if regional and i%max(1,n//128)==0 and j<max(1,128//n):keys.append(-6)
                if i%max(1,n//512)==0 and j<max(1,512//n):keys.append(-5)
                if i==0 and j<n:keys.append(-3)
                if i%(n//8)==0 and j<n//8:keys.append(-2)
                if j==0:keys.append(-1)
            frames.extend(pack('<I4s'+'i'*len(keys),4+4*len(keys),b'ZDK1',*sorted(keys)))
        yield p,0,[4_000_000]*4,frames


def expected(n,key,moved):
    names=(filename(i,j,n) for i,j in targets(n,key))
    return {moved.get(p,p):8 if p in moved else 1 for p in names}


def changes(n,count,wide):
    if not 1<=count<=n:raise ValueError('bad change width')
    coords=[(j*n//count,0) if wide else (0,j) for j in range(count)]
    moved={filename(i,j,n):filename(i,32768+j,n) for i,j in coords}
    if len(moved)!=count or len(set(moved.values()))!=count:raise ValueError('duplicate identity')
    return moved, {p:file(p) for p in moved.values()}, {p:file(p) for p in moved}


def measure(w,proc,s,n,key,moved,*,pending=None,table=T):
    cache=DirectoryCache.for_guest(proc,DEFAULT)
    try:
        root=open_directory(w,table,s,n,packed=True)
        view=PartitionReader(w,table,s,n,cache,root)
        want=expected(n,key,moved)
        if pending:
            child,plus,minus=pending
            view=Pending(view,child,plus,minus,1)
            want={p:v for p,v in want.items() if p not in minus}
            want.update(dict.fromkeys(plus,15))
        record=dict(key=key,expected=len(want),proof=digest(dump(want)))
        try:hit=view.lookup(key,spent=[1,len(dump(root))])
        except CapacityError as exc:
            return dict(record,refused=str(exc),cold=w.bill())
        cold=w.bill()
        if hit.masks!=want or hit.files!={p:file(p) for p in want}:
            raise ValueError('wrong selected groups or file identity')
        if hit.snapshot!=(child if pending else s).snapshot_id:raise ValueError('stale snapshot')
        retries=cold.get('retries',0)
        if (hit.reads!=cold['GET']-retries or hit.size>cold['rx'] or
                (not retries and hit.size!=cold['rx'])):
            raise ValueError('meter disagrees')
        if hit.reads>DEFAULT.index_reads or hit.size>DEFAULT.index_bytes:
            raise ValueError('admitted over budget')
        if view.lookup(key).masks!=want:raise ValueError('warm query changed')
        warm=w.bill()
        if warm['GET'] or warm['rx']:raise ValueError('repeat fetched index pages')
        return dict(record,cold=cold,warm=warm,partitions=len(hit.candidates),
                    groups=sum(mask.bit_count() for mask in want.values()),
                    lists=None if pending else view.lists.metrics)
    finally:cache.pages.close()

def native_probe(w,proc,t,s,n,row,*,pending=None):
    """Bind actual SQL and compare selection and ranges. No data download.

    Every selected group is assigned an illustrative 2,517,820-byte span
    starting at its stored split offset. There are no Parquet footers here.
    """
    from ice_parts import root_id,summary
    from native_io import session
    from native_reader import selections
    from native_study import statement
    key=row['key']
    child,plus,minus=pending or (s,{}, {})
    cache=DirectoryCache.for_guest(proc,DEFAULT)
    try:
        root=open_directory(w,t,s,n,packed=True)
        view=PartitionReader(w,t,s,n,cache,root)
        spent=[1,len(dump(root))]
        try:
            with session(statement(key)) as z:
                if z.key!=key or z.projection!=3:raise ValueError('unexpected SQL binding')
                lag=z.pin(root_id(t,child,n),root_id(t,s,n),view.admitted,summary(view.parts.values())[1])
                if lag!=bool(pending):raise ValueError('wrong coverage decision')
                files,masks,width=selections(z,view,plus,minus,spent)
                if ('refused' in row or digest(dump(masks))!=row['proof'] or
                        files!={p:file(p) for p in masks}):
                    raise ValueError('native selection differs')
                if z.policy(len(plus)*FILE_BYTES,30000,0,0):raise ValueError('unexpected wait')
                span=2_517_820
                frames=[[(i,j,FILE_BYTES,o,o+span) for j,o in enumerate(OFFSETS) if masks[p]>>j&1]
                        for i,p in enumerate(sorted(files))]
                ranges,size=z.plan(frames)
                want=[(i,lo,hi) for f in frames for i,_,_,lo,hi in f]
                if ranges!=want or size!=row['groups']*span or z.empty!=(None if size else '0,NULL'):
                    raise ValueError('native ranges differ from physical slots')
        except CapacityError as exc:
            if not row.get('refused') or str(exc)!=row['refused']:raise
            return dict(key=key,refused=str(exc),cold=w.bill())
        cold=w.bill()
        if [cold['GET'],cold['rx']]!=spent:raise ValueError('native index meter differs')
        return dict(key=key,proof=digest(dump(masks)),lag=lag,cold=cold,parts=width,
                    groups=len(ranges),payload=size)
    finally:cache.pages.close()

def run(profile,save,*,progress=False,extra_spill=False,native=False,regional=False):
    # The earlier R2 fixture uses a descriptive name in its table field.
    # The binary protocol needs a real UUID, assigned before the local build.
    table=(SimpleNamespace(metadata=SimpleNamespace(
        table_uuid='fc076387-2ed6-4b83-92e0-9f20d6e296c9')) if native else T)
    total,n=SIZES[profile]
    if total//n<n or (total+n-1)//n>=32768:raise ValueError('bad fixture size')
    s=synthetic(total,n)
    def say(text):
        print(now(),profile,text,flush=True)
        if progress:progress_message(f'{total:,} file descriptions · '+text)
    first=next(iter(next(inventory(total,n))[1].values()))
    per=len(dump(descriptor(first.file_path,first)))+1
    doc=dict(at=now(),scope='Synthetic index on local disk. Logical bytes. No Parquet, Iceberg commit or R2.',
             profile=profile,files=total,groups=4*total,partitions=n,probes=[],updates=[],
             spill=dict(record=per,bytes=per*total,limit=DEFAULT.staging,permitted=DEFAULT.staging))
    if regional:doc['layout']='regional'
    def checkpoint():
        write(save,doc)
    with TemporaryDirectory(dir=save.parent) as tmp,guest('post') as fold,page_session() as proc:
        w=Disk(Path(tmp))
        def make(limit):
            stream=(f for _,part in inventory(total,n) for f in part.values())
            return spool(stream,s,n,limit=limit,parent=tmp)
        def through(limit):
            start=clock()
            with make(limit) as (ordered,metrics):
                if metrics['bytes']!=total*per:raise ValueError('wrong spill length')
                doc['spill'].update(metrics,ns=clock()-start)
                checkpoint()
                last=0
                def update(rows):
                    nonlocal last
                    if rows>=last+total//3 or rows==4*total:
                        say(f'Indexed {rows//4:,} of {total:,} file descriptions')
                        last=rows
                start=clock()
                root,info=reconcile(w,table,s,n,{}, {},None,fold,initial=ordered,
                        source=lambda paths:vectors(paths,n,{},regional=regional),packed_layout=True,
                        with_lists='regional' if regional else True,progress=update)
                return root,dict(info,ns=clock()-start,io=w.bill())
        say('Checking temporary storage for the initial build')
        try:root,initial=through(DEFAULT.staging)
        except CapacityError as e:
            if key_for(w,s,n,True) in w.objects:raise ValueError('partial directory visible')
            doc['default_refusal']=str(e)
            if str(e)!='initial file inventory spill limit' or not extra_spill:
                doc.update(refused=str(e),spent=w.bill(),finished=now())
                checkpoint()
                return doc
            if w.objects:raise ValueError('spilled past the no-write boundary')
            doc['spill']['permitted']=per*total
            say('Default spill full · checking with only the required scratch space added')
            checkpoint()
            try:root,initial=through(per*total)
            except CapacityError as e:
                if key_for(w,s,n,True) in w.objects:raise ValueError('partial directory visible')
                doc.update(refused=str(e),spent=w.bill(),finished=now())
                checkpoint()
                return doc
        doc['initial']=initial
        checkpoint()
        if regional:
            # Feed precisely the same children and posting bytes to the
            # original encoder. Its detached control cannot replace the pin.
            from ice_lists import build,read_meta
            from ice_parts import validate_root
            say('Checking a single header on the same immutable partitions')
            original={k:v for k,v in root.items() if k!='lists'}
            pin=key_for(w,s,n,True)
            if w.objects[pin].sha!=digest(dump(root)):raise ValueError('missing initial root')
            t0=clock()
            control={}
            try:
                ref,report=build(w,table,s,n,original,fold)
                read_meta(w,original,ref)
                control['lists']=report
            except CapacityError as exc:
                if str(exc)!='list manifest size':raise
                control['refused']=str(exc)
            control.update(ns=clock()-t0,io=w.bill())
            if 'part_root' in control['io']['detail'] or w.objects[pin].sha!=digest(dump(root)):
                raise ValueError('detached control changed the visible root')
            validate_root(root,table,s,n)
            doc['flat_control']=control
            checkpoint()
            say('Single header '+('exceeded 16 MB' if 'refused' in control else 'fit'))
        keys=(1,-4,-3,-2,-1,-5)+((-6,) if regional else ())
        def probes(s,moved):
            results=[]
            for key in keys:
                row=measure(w,proc,s,n,key,moved,table=table)
                if native:row['native']=native_probe(w,proc,table,s,n,row)
                if 'refused' in row and key in (1,-4,-3,-2,-6):
                    raise ValueError('unexpected refusal on a narrow path '+str((key,row)))
                results.append(row)
            return results
        say('Checking the original index and its request limits')
        doc['probes']=probes(s,{})
        checkpoint()
        # Each experiment forks the same original snapshot. Changing the
        # order of one trial cannot change subsequent histories.
        trials=[(1,False),(8,False),(8,True)]
        if n//REGION>8:trials.append((n//REGION,True))
        for j,(count,wide) in enumerate(trials):
            moved,plus,minus=changes(n,count,wide)
            reverse={p:q for q,p in moved.items()}
            cells={bucket(p,n) for p in plus}
            regions={i//REGION for i in cells}
            child=synthetic(total,n)
            child.sequence_number=j+2
            child.snapshot_id=total+j+1
            child.manifest_list+='-'+str(j)
            say(f"Replacing {count} file{'s' if count!=1 else ''} across {len(regions)} of {n//REGION} regions")
            lag=measure(w,proc,s,n,-4,{},pending=(child,plus,minus),table=table)
            if native:
                lag['native']=native_probe(w,proc,table,s,n,lag,pending=(child,plus,minus))
            if 'refused' in lag or lag['groups']!=4*count:raise ValueError('hidden change')
            before=open_directory(w,table,s,n,packed=True)
            if before!=root:raise ValueError('corrupt parent')
            discovery=w.bill()
            start=clock()
            after,report=reconcile(w,table,child,n,plus,minus,before,fold,
                source=lambda paths:vectors(paths,n,reverse,regional=regional),packed_layout=True)
            ns=clock()-start
            io=w.bill()
            if (report['changed']!=len(cells) or report['added']!=count or report['retired']!=count
                    or report['lists']['rebuilt']!=len(regions)
                    or report['lists']['reused']!=n//REGION-len(regions)):
                raise ValueError('incorrect region reuse')
            if any(after['parts'][str(i)]!=root['parts'][str(i)] for i in range(n) if i not in cells):
                raise ValueError('changed unrelated partition')
            if key_for(w,child,n,True) not in w.objects:raise ValueError('missing root')
            results=probes(child,moved)
            old=measure(w,proc,s,n,1,{},table=table)
            if native:old['native']=native_probe(w,proc,table,s,n,old)
            if old['proof']!=doc['probes'][0]['proof'] or results[0]['proof']==old['proof']:
                raise ValueError('old pin lost or change ignored')
            row=dict(count=count,wide=wide,partitions=len(cells),regions=len(regions),discovery=discovery,
                     build=report,ns=ns,io=io,lag=lag,probes=results,old=old)
            doc['updates'].append(row)
            checkpoint()
            say(f"Verified update · {io['rx']/1e6:.2f} MB read and {io['tx']/1e6:.2f} MB written locally")
        doc['finished']=now()
        checkpoint()
    return doc


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--profile',choices=SIZES,required=True)
    parser.add_argument('--save',type=Path,required=True)
    parser.add_argument('--progress',action='store_true')
    parser.add_argument('--regional',action='store_true',help='store file list headers in independent regions')
    parser.add_argument('--native',action='store_true',help='also bind SQL and check synthetic positions in ZeroLang')
    parser.add_argument('--extra-spill',action='store_true',
                        help='after an actual refusal, allow exactly the fixture length for this study')
    a=parser.parse_args()
    if a.save.exists():raise FileExistsError(a.save)
    a.save.parent.mkdir(exist_ok=True,parents=True)
    r=run(a.profile,a.save,progress=a.progress,extra_spill=a.extra_spill,native=a.native,regional=a.regional)
    print(now(),r.get('refused','All changes verified'))
