"""One live compaction from real inputs with a writer and two reader nodes.

All timing endpoints use the supervisor's monotonic clock. SQL completion
and the much cheaper index lookup are different measurements.
"""
import argparse,secrets
from pathlib import Path
from contextlib import ExitStack
import numpy as np
from pyiceberg.io.pyarrow import schema_to_pyarrow

from common import manifest,now,write
from ice_catalog import OneTable,replace,validate_snapshot
from ice_guest import guest
from ice_handoff import by_path,DraftBuilder
from ice_parts import Writer
from ice_rewrite import compact,encode_and_check
from ice_stage import Capture
from ice_store import connect,clock,digest,Wire
from live_commits import subset,oracle
from live_roles import Actor,both,event,stats,total


def channel(w):
    return Wire(w.ep,w.run,w.base.split('/')[2])


def verify(replies,expected,origin,*,warm=False):
    for r in replies:
        masks={k:int(v,16) for k,v in r.pop('matched').items()}
        if r['status']!='current' or masks!=expected:raise ValueError('incorrect selection')
        if warm and r['index']:raise ValueError('warm lookup refetched index')
        r['elapsed']=r.pop('observed')-origin
    return clock()-origin


def mark(w,raw,key,groups,hits):
    h=digest(raw)
    bits=sum(1<<j for j,g in enumerate(groups) if np.any(g.column(1).to_numpy()==key))
    if bits:hits[h]=bits


def run(w,large,save,*,full=False,isolated=True,workspace=None):
    out=dict(at=now(),storage=w.ep.mode,large=large,mode='fresh',
             scope='two reader VMs, one publisher VM, one host, shared Wrangler transport')
    def savepoint(text):
        write(save,out)
        print(now(),text,flush=True)
    if large:
        layout=manifest()
        metadata=layout['files'][26:]
        inputs=[w.base+'census-v1/'+f['sha']+'.parquet' for f in metadata]
        case=next(c for c in layout['cases'] if c['name']=='rare')
        bits=int.from_bytes(bytes.fromhex(layout['expected']['rare']),'little')
        old={f['sha']:(bits>>f['first'])&((1<<f['groups'])-1) for f in metadata}
        old={h:m for h,m in old.items() if m}
        assert sum(x.bit_count() for x in old.values())==1
    else:
        key,_,groups,data=subset()
        inputs=[]
        for raw in data[:4]:
            path=w.root+'/data/'+digest(raw)+'.parquet'
            w.put(path,raw,'rewrite_write')
            inputs.append(path)
        case,old=oracle(inputs,groups,key)
    cat=OneTable(w)
    t=cat.register(inputs)
    before=validate_snapshot(t)
    initial=t.current_snapshot()
    out.update(register=stats(w),files=len(before),rows=sum(f.record_count for f in before.values()),
               input_bytes=sum(f.file_size_in_bytes for f in before.values()))
    savepoint(f"registered {len(before)} inputs, {out['input_bytes']} bytes")
    with ExitStack() as stack:
        pub=stack.enter_context(Actor(w,'publisher'))
        readers=[stack.enter_context(Actor(w,x,isolated=isolated)) for x in ('reader-a','reader-b')]
        out['kernels']=len({r.kernel for r in [*readers,pub]})
        if isolated:assert out['kernels']==3
        base=pub.call(event(t))
        assert base['status']=='published'
        out['base']=base
        savepoint(f"base published in {base['ns']/1e9:.2f} s")
        engine=stack.enter_context(guest('build'))
        folder=stack.enter_context(guest('post'))
        cap=stack.enter_context(Capture(engine))
        draftwire=channel(w)
        wr=Writer(draftwire,engine,folder,packed=True)
        wr.restore(t,initial)
        out['warmup']=both(readers,event(t),case=case,sql=False)
        verify(out['warmup'],old,0)
        for r in out['warmup']:del r['elapsed']
        w.data.clear()
        start=clock()
        hits={}
        if large:
            def progress(n,size):print(now(),'output',n,size,flush=True)
            def observe(raw,batch):
                mark(w,raw,case['key'],batch,hits)
                if workspace:
                    dest=workspace/'closed'/digest(raw)
                    dest.parent.mkdir(parents=True,exist_ok=True)
                    dest.write_bytes(raw)
            outputs=compact(w,[before[p] for p in inputs],schema_to_pyarrow(t.schema()),45,
                            progress,capture=cap,observe=observe)
            paths=[x['path'] for x in outputs]
            removed=before
        else:
            raw=encode_and_check(groups[digest(data[4])],groups[digest(data[4])][0].schema)
            path=w.root+'/data/'+digest(raw)+'.parquet'
            cap.add(path,raw)
            w.put(path,raw,'rewrite_write')
            mark(w,raw,case['key'],groups[digest(raw)],hits)
            paths=[path]
            removed={p:before[p] for p in inputs[1:3]}
        assert hits and set(cap.files)==set(paths)
        out.update(output_bytes=sum(f.file_size_in_bytes for f in cap.files.values()),output_files=len(paths),
                   output_groups=cap.groups,prepared_ns=clock()-start,capture_ns=cap.ns,
                   input_dictionary=cap.input,temporary_bytes=cap.bytes)
        if workspace:
            write(workspace/'outputs.json',dict(hits=hits,order=list(map(lambda p:p.split('/')[-1][:-8],paths))))
        savepoint(f"{cap.groups} closed groups, {out['output_bytes']} bytes")
        hook=DraftBuilder(wr,t,removed,cap)
        target=replace(t,list(removed.values()),paths,before_commit=hook)
        ack=cat.commit_ns
        ev=event(t,target)
        result=pub.call(ev,draft=hook.ref)
        published=clock()-ack
        assert result['build']['staged'] and not result['traffic'].get('dictionary')
        first=both(readers,ev,case=case,sql=False)
        elapsed=verify(first,hits,ack)
        out.update(commit_to_ready_ns=elapsed,published_ns=published,producer_ns=ack-start,
                   draft=hook.metrics,producer=stats(w),stage=stats(draftwire),publisher=result,readers=first)
        savepoint(f"verified both readers after {elapsed/1e9:.3f} s, published after {published/1e9:.3f} s")
        out['indexed_sql']=both(readers,ev,case=case)
        verify(out['indexed_sql'],hits,ack,warm=True)
        out['old']=both(readers,event(t,initial),case=case,sql=True)
        verify(out['old'],old,ack)
        if full or not large:
            out['control']=readers[0].call(ev,case=case,full=True)
            assert {k:int(v,16) for k,v in out['control'].pop('matched').items()}==hits
        readers[1].close()
        cold=stack.enter_context(Actor(w,'reader-b',isolated=isolated))
        at=clock()
        out['restart']=cold.call(ev,case=case,sql=False)
        out['restart']['observed']=clock()
        verify([out['restart']],hits,at)
        out['finished']=now()
        savepoint('SQL, old snapshot and cold restart passed')
        return out


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--r2',action='store_true')
    p.add_argument('--large',action='store_true')
    p.add_argument('--full',action='store_true')
    p.add_argument('--dir',type=Path,required=True)
    args=p.parse_args()
    if args.large and not args.r2:p.error('the large inputs live in the private test bucket')
    args.dir.mkdir(parents=True,exist_ok=False)
    ident=secrets.token_hex(8)
    (args.dir/'run').write_text(ident)
    with connect(ident,local=not args.r2) as (w,_):
        run(w,args.large,args.dir/'result.json',full=args.full,workspace=args.dir)


if __name__=='__main__':main()
