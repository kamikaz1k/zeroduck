"""Read-only, scoped Iceberg SQL experiment. No SQL parsing on the host."""
import argparse,json
from pathlib import Path
from ice_catalog import OneTable
from ice_guest import page_session
from ice_parts import DirectoryCache
from ice_store import connect
from live_roles import ReadWire,stats,total
from native_pipe import relay
from native_reader import open_pinned,unindexed,native,Schedule,Prepared


def queries(w,sql,*,sequence=None,schedule=Schedule(),force_scan=False,reuse=False):
    wire=ReadWire(w.ep,w.run,w.base.split('/')[2])
    t=OneTable(wire).load_table()
    if sequence is None:s=t.current_snapshot()
    else:
        choices=[s for s in t.metadata.snapshots if s.sequence_number==sequence]
        if len(choices)!=1:raise ValueError('no unique retained snapshot')
        s=choices[0]
    with page_session() as proc,relay() as pipe:
        cache=DirectoryCache.for_guest(proc,adaptive=True)
        try:
            base=None if force_scan else open_pinned(wire,t,s,cache)
            admission=total(stats(wire))
            bound=prior=None
            for statement in sql:
                wire.data.clear()
                if base is None:out,_=unindexed(wire,t,s,statement,pipe=pipe)
                elif reuse and base.s==s:
                    if statement==prior:out=bound.run(base,t,s,statement)
                    else:
                        bound=Prepared(base,t,s,statement,pipe)
                        prior=statement
                        out=bound.first
                else:out,_=native(base,t,s,statement,schedule=schedule,pipe=pipe)
                yield dict(sequence=s.sequence_number,admission=admission,query=total(stats(wire)),**out)
                admission=None
        finally:cache.pages.close()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--area',required=True,type=Path,help='private local directory from stage_bench.py')
    p.add_argument('--sequence',type=int,help='default is the current snapshot')
    p.add_argument('--sql',required=True,action='append')
    p.add_argument('--predicted-ms',type=int,default=0)
    p.add_argument('--allowance-ms',type=int,default=0)
    p.add_argument('--scan',action='store_true',help='deliberately scan the pinned snapshot')
    p.add_argument('--reuse',action='store_true',help='reuse a prepared plan for consecutive identical statements')
    a=p.parse_args()
    with connect((a.area/'run').read_text().strip()) as (w,_):
        for result in queries(w,a.sql,sequence=a.sequence,force_scan=a.scan,reuse=a.reuse,
                              schedule=Schedule(a.predicted_ms,a.allowance_ms)):
            print(json.dumps(result),flush=True)


if __name__=='__main__':main()
