"""Repeat real R2 commits, with content deduplication and a cold output cache.

Full runs re-encode and compare all the rows. The files in R2 have already
been uploaded by stage_bench. The writer verifies identical immutable output
and does not retransmit it. A new transaction, manifest list and root are
required on every measured version. A separate reset restores the input
layout between trials. Run only on a dedicated disposable test prefix.
"""
from contextlib import ExitStack
from pathlib import Path
from statistics import median
import argparse,math,os,secrets,time
from pyiceberg.io.pyarrow import schema_to_pyarrow
from pyiceberg.table.snapshots import Operation

from common import SHARED,manifest,now,write,read,progress_message
from ice_catalog import OneTable,CompactFiles,CompactLiveManifests,descriptors,validate_snapshot
from ice_guest import guest
from ice_handoff import DraftBuilder,inventory_hash
from ice_parts import Writer,root_id,key_for,validate_root,open_directory
from ice_store import Object,connect,clock,digest,dump
from ice_stage import Capture
from ice_rewrite import compact
from ice_limits import DEFAULT
from live_roles import Actor,both,event,stats,total
from stage_bench import channel,verify,run


def elapsed_summary(samples):
    times=sorted(r['visible_ns']/1e9 for r in samples if 'visible_ns' in r)
    vals=[r['producer_ns']/1e9 for r in samples if 'producer_ns' in r]
    return dict(trials=len(samples),measured=len(times),met=sum(x<=3 for x in times),
                p50=median(times) if times else None,
                p95=times[math.ceil(len(times)*.95)-1] if times else None,
                maximum=max(times) if times else None,producer_p50=median(vals) if vals else None)


def build_control(t,base_inputs,restored,hook,*,live_manifests=False):
    """Restore only the exact prior file set whose rows were checked on close."""
    if (base_inputs.keys()&restored.keys() or
            sum(f.record_count for f in base_inputs.values())!=sum(f.record_count for f in restored.values())):
        raise ValueError('fixture inventories differ')
    writer = CompactLiveManifests if live_manifests else CompactFiles
    with t.transaction() as tx:
        with writer(operation=Operation.OVERWRITE,transaction=tx,io=t.io) as rw:
            for f in base_inputs.values():rw.delete_data_file(f)
            for f in restored.values():rw.append_data_file(f)
        if hook:hook(tx.table_metadata.current_snapshot(),list(restored.values()))
    return t.current_snapshot()


class ReplayIO:
    """Producer using pinned local copies. Only skip a PUT on a digest match."""
    def __init__(self,w,old,output):
        self.w=w
        self.root=w.root
        self.inputs={w.base+'census-v1/'+f['sha']+'.parquet':SHARED/'data'/f['name']
                     for f in manifest()['files'][26:]}
        if set(old)!=self.inputs.keys():raise ValueError('input set differs from large sample')
        self.output=output
    def head(self,p):
        return Object(p,self.inputs[p].stat().st_size,p.split('/')[-1][:-8],None)
    def whole(self,obj):
        raw=self.inputs[obj.key].read_bytes()
        if digest(raw)!=obj.sha:raise ValueError('changed producer input')
        return raw
    def put(self,path,raw,kind,identical):
        if path not in self.output or not identical:raise ValueError('unexpected physical output')
        obj=self.w.head(path,'dedup')
        if obj.sha!=digest(raw) or obj.size!=len(raw):raise ValueError('changed R2 output')
        return obj


class Campaign:
    def __init__(self,w,t,area,large):
        self.w,self.t,self.area,self.large=w,t,area,large
        snaps=sorted(t.metadata.snapshots,key=lambda s:s.sequence_number)
        if len(snaps)<2 or [s.sequence_number for s in snaps[:2]]!=[1,2]:
            raise ValueError('expected the dedicated staging pilot and its full rewrite')
        a,b=snaps[:2]
        if b.parent_snapshot_id!=a.snapshot_id:raise ValueError('wrong pilot parent')
        self.before=descriptors(t,a)[0]
        self.after=descriptors(t,b)[0]
        self.oldroot=open_directory(w,t,a,32,DEFAULT,packed=True)
        self.newroot=open_directory(w,t,b,32,DEFAULT,packed=True)
        self.removed={p:f for p,f in self.before.items() if p not in self.after}
        self.added={p:f for p,f in self.after.items() if p not in self.before}
        if large:
            meta=read(area/'outputs.json',None)
            self.hits=meta['hits']
            layout=manifest()
            self.case=next(c for c in layout['cases'] if c['name']=='rare')
            bits=int.from_bytes(bytes.fromhex(layout['expected']['rare']),'little')
            self.old={f['sha']:(bits>>f['first'])&((1<<f['groups'])-1) for f in layout['files'][26:]}
            self.old={h:m for h,m in self.old.items() if m}
            self.ordered=[w.base+'census-v1/'+f['sha']+'.parquet' for f in layout['files'][26:]]
            if len(self.removed)!=81 or len(self.added)!=len(meta['order']):raise ValueError('bad pilot input count')
        else:
            from live_commits import subset,oracle
            key,_,groups,data=subset()
            self.case,self.old=oracle(self.before,groups,key)
            _,self.hits=oracle(self.after,groups,key)
            self.raw=data[4]

    def check(self,files,expected):
        if inventory_hash(files)!=inventory_hash(expected):raise ValueError('repeated fixture inventory differs')

    def reuse(self,s,doc,files):
        self.check(validate_snapshot(self.t),files)
        rebound=dict(doc,identity=root_id(self.t,s,32))
        validate_root(rebound,self.t,s,32)
        self.w.put(key_for(self.w,s,32,True),dump(rebound),'reset_root',identical=True)
        if open_directory(self.w,self.t,s,32,DEFAULT,packed=True)!=rebound:
            raise ValueError('unverified reset')

    def reset(self):
        t=self.t
        current=validate_snapshot(t)
        if inventory_hash(current)==inventory_hash(self.after):
            a=build_control(t,self.added,self.removed,None)
        else:
            self.check(current,self.before)
            a=t.current_snapshot()
        self.reuse(a,self.oldroot,self.before)
        return a

    def round(self,wr,readers,pub,*,control,prepared,progress,overlap=False,share_name=True):
        w,t=self.w,self.t
        w.data.clear()
        base=self.reset()
        wr.restore(t,base)
        if not control:
            if pub.call(event(t),adopt=True)['status']!='adopted':raise ValueError('checkpoint not ready')
            warm=both(readers,event(t),case=self.case,sql=False,reset=True)
            verify(warm,self.old,0)
        row=dict(at=now(),base=base.sequence_number,reset=stats(w))
        w.data.clear()
        wr.w.data.clear()
        with ExitStack() as stack:
            cap=None if control else stack.enter_context(Capture(wr.engine))
            row['load']=os.getloadavg()[0]
            cpu=time.process_time_ns()
            start=clock()
            if self.large and not prepared:
                io=ReplayIO(w,self.removed,self.added)
                new=compact(io,[self.before[p] for p in self.ordered],schema_to_pyarrow(t.schema()),45,
                            progress,capture=cap,profile=row.setdefault('pipeline',{}),share_name=share_name)
                if {o['path'] for o in new}!=self.added.keys():raise ValueError('wrong rows')
            else:
                for p in self.added:
                    raw=(self.area/'closed'/p.split('/')[-1][:-8]).read_bytes() if self.large else self.raw
                    if cap:cap.add(p,raw)
                    else:
                        if digest(raw)!=p.split('/')[-1][:-8]:raise ValueError('bad closed inputs')
            hook=DraftBuilder(wr,t,self.removed,cap) if cap else None
            closed=clock()
            target=build_control(t,self.removed,self.added,hook)
            ack=t.catalog.commit_ns
            row['host_cpu_ns']=time.process_time_ns()-cpu
            if not ack or ack<closed:raise ValueError('missing commit acknowledgement')
            if control:
                row.update(sequence=target.sequence_number,producer_ns=ack-start,
                           close_ns=closed-start,producer=stats(w))
                self.reuse(target,self.newroot,self.after)
                return row
            ev=event(t,target)
            if overlap:
                for reader in readers:reader.send(dict(ev=ev,prepare=True))
            received=pub.call(ev,draft=hook.ref,overlap=overlap)
            admitted=clock()
            prefetch=[reader.receive(180) for reader in readers] if overlap else []
            for x in prefetch:
                if (x['status']!='prepared' or x['sequence']!=target.sequence_number or
                        set(x['traffic'])!={'metadata','catalog'}):
                    raise ValueError('only the committed catalog may be prefetched')
            row.update(overlap=overlap,prefetch=prefetch,barrier_ns=clock()-ack)
            if (received['status']!='published' or not received['build']['staged'] or
                    received['traffic'].get('dictionary') or hook.metrics['rebuilt_files']):
                raise ValueError('unexpected fallback')
            first=both(readers,ev,case=self.case,sql=False)
            ready=verify(first,self.hits,ack)
            row.update(sequence=target.sequence_number,producer_ns=ack-start,visible_ns=ready,
                       publish_ns=admitted-ack,readers=first,close_ns=closed-start,
                       capture_ns=cap.ns,draft_ns=hook.metrics['ns'],publisher=received,
                       producer=stats(w),stage=stats(wr.w))
            sql=both(readers,ev,case=self.case,sql=True)
            verify(sql,self.hits,ack,warm=True)
            row['sql']=sql
            self.check(validate_snapshot(t),self.after)
            return row


def repeat(w,area,outfile,n,controls,prepared,*,large=True,progress=False,ordering='serial',isolated=True,
           share_name=True):
    if ordering not in ('serial','overlap','paired'):raise ValueError('unknown order')
    if ordering=='paired' and (n%4 or controls or not prepared):
        raise ValueError('use blocks of four prepared commits without producer controls')
    t=OneTable(w).load_table()
    trial=Campaign(w,t,area,large)
    version='closed files' if prepared else 're-encoded local input, identical remote payloads reused'
    report=dict(at=now(),method=version,storage=w.ep.mode,trials=[],controls=[],setup=stats(w),
                requested=n,control_target=controls,shared_name=bool(large and not prepared and share_name),
                ordering=ordering,isolated=isolated,
                input_files=len(trial.removed),output_files=len(trial.added),
                output_bytes=sum(f.file_size_in_bytes for f in trial.added.values()))
    def save():
        report['summary']=elapsed_summary(report['trials'])
        if report['controls']:
            report['control_p50']=median(r['producer_ns'] for r in report['controls'])/1e9
        if ordering=='paired':
            report['arms']={key:elapsed_summary([r for r in report['trials'] if r.get('overlap')==flag])
                            for key,flag in [('serial',False),('overlap',True)]}
        write(outfile,report)
    began=completed_at=clock()
    def announce(msg):
        if controls and controls==n and not prepared:
            pairs=list(zip(report['trials'],report['controls']))
            if pairs:
                ratio=median((r['producer_ns']/c['producer_ns']-1)*100 for r,c in pairs)
                msg+=f' · {len(pairs)} pairs complete, median change {ratio:+.1f}%'
            completed=len(report['trials'])+len(report['controls'])
            if 2<=completed<n+controls:
                avg=(completed_at-began)/completed
                remaining=round((avg*(n+controls)-(clock()-began))/60e9)
                msg+=f' · about {max(1,remaining)} min left at this pace'
        print(now(),msg,flush=True)
        if progress:progress_message(msg)
    with Actor(w,'publisher',isolated=isolated) as pub,Actor(w,'reader-a',isolated=isolated) as a, \
            Actor(w,'reader-b',isolated=isolated) as b,guest('build') as engine,guest('post') as folder:
        report['kernels']=len({pub.kernel,a.kernel,b.kernel})
        if isolated and report['kernels']!=3:raise ValueError('need three independent kernels')
        wr=Writer(channel(w),engine,folder,packed=True)
        for i in range(n):
            for control in ([True,False] if i<controls and not i%2 else [False,True] if i<controls else [False]):
                overlap=ordering=='overlap' or (ordering=='paired' and i%4 in (1,2))
                name='Matched producer control' if control else 'Staged compaction'
                if prepared:name='Parallel discovery' if overlap else 'Serial discovery'
                def update(j,size):
                    if j%10==0:announce(f'{name} {i+1} of {controls if control else n} · {size/1e9:.2f} GB rewritten and checked')
                announce(f'{name} {i+1} of {controls if control else n} · checking input snapshot')
                try:
                    r=trial.round(wr,(a,b),pub,control=control,prepared=prepared,progress=update,
                                  overlap=overlap and not control,share_name=share_name)
                except Exception as exc:
                    if not control:report['trials'].append(dict(error=type(exc).__name__))
                    save()
                    raise
                report['controls' if control else 'trials'].append(r)
                save()
                completed_at=clock()
                s=report['summary']
                if control:announce(f'Control took {r["producer_ns"]/1e9:.2f} s')
                else:announce(f'{s["met"]} of {s["trials"]} live commits within 3 s · last {r["visible_ns"]/1e9:.3f} s')
    report['finished']=now()
    save()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--dir',type=Path,required=True)
    p.add_argument('--save',type=Path,required=True)
    p.add_argument('--trials',type=int,default=1)
    p.add_argument('--controls',type=int,default=0)
    p.add_argument('--prepared',action='store_true')
    p.add_argument('--separate-names',action='store_true',
                   help='baseline with separate file naming on the upload and capture threads')
    p.add_argument('--progress',action='store_true')
    p.add_argument('--ordering',choices=['serial','overlap','paired'],default='serial')
    p.add_argument('--shared',action='store_true',help='local rehearsal on one kernel')
    p.add_argument('--local',action='store_true',help='create and exercise a fresh small rehearsal')
    args=p.parse_args()
    if args.save.exists():raise FileExistsError(args.save)
    if not 1<=args.trials<=30 or not 0<=args.controls<=args.trials:p.error('trial limits')
    if args.shared and not args.local:p.error('shared kernel only for local rehearsals')
    if args.separate_names and (args.local or args.prepared):
        p.error('separate names requires a full producer run')
    if args.ordering=='paired' and (args.trials%4 or args.controls or not (args.local or args.prepared)):
        p.error('paired requires prepared inputs, no controls and a multiple of four trials')
    if args.local:
        args.dir.mkdir(exist_ok=False,parents=True)
        with connect(secrets.token_hex(8),local=True) as (w,_):
            run(w,False,args.dir/'local.json',isolated=not args.shared)
            repeat(w,args.dir,args.save,args.trials,args.controls,True,large=False,
                   ordering=args.ordering,isolated=not args.shared)
        return
    record=read(args.dir/'result.json',None)
    if not (record and record.get('finished') and record['storage']=='R2' and record['large']):
        raise ValueError('need a completed dedicated live stage pilot')
    with connect((args.dir/'run').read_text().strip()) as (w,_):
        repeat(w,args.dir,args.save,args.trials,args.controls,args.prepared,progress=args.progress,
               ordering=args.ordering,share_name=not args.separate_names)


if __name__=='__main__':main()
