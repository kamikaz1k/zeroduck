"""Check scratch limits against real file shapes on both sides of a rewrite."""
from collections import Counter
from pathlib import Path
import argparse

from common import now,write
from ice_catalog import OneTable,check_table,parent_of
from ice_handoff import inventory_hash
from ice_inflight import ReadWire
from ice_limits import DEFAULT,CapacityError
from ice_parts import descriptor,scan_inventory,totals
from ice_spool import inventory
from ice_store import connect,dump
from live_roles import stats,total


def profile(table,s):
    files,groups=scan_inventory(table,s)
    lengths=Counter(len(dump(descriptor(p,f)))+1 for p,f in files.items())
    amount=sum(k*n for k,n in lengths.items())
    signature=inventory_hash(files)
    with inventory(files.values(),s,32,limit=amount) as (stream,info):
        result={p:f for _,part in stream for p,f in part.items()}
        if (info['bytes']!=amount or inventory_hash(result)!=signature
                or totals(result)!=totals(files) or totals(result)[1]!=groups):
            raise ValueError('spilled inventory differs')
    try:
        with inventory(files.values(),s,32,limit=amount-1):raise ValueError('over-limit inventory admitted')
    except CapacityError as e:
        if str(e)!='initial file inventory spill limit':raise
    return dict(sequence=s.sequence_number,counts=totals(files),inventory=signature,
                spill=amount,rejected=amount-1,record_sizes=sorted(lengths.items()))


def measure(area,save):
    with connect((area/'run').read_text().strip()) as (source,_):
        w=ReadWire(source.ep,source.run,source.base.split('/')[2])
        doc=dict(at=now(),storage=w.ep.mode,limit=DEFAULT.staging,
                 scope='Existing file descriptions only. No Parquet reads or changes to storage.')
        t=OneTable(w).load_table()
        check_table(t)
        s=t.current_snapshot()
        parent=parent_of(t,s)
        doc['before']=profile(t,parent)
        doc['after']=profile(t,s)
        a,b=(doc[k]['counts'] for k in ('before','after'))
        if (a[0],b[0],a[2],b[2])!=(81,45,1_347_714_137,1_347_714_137):
            raise ValueError('expected the repeated study rewrite')
        doc['traffic']=stats(w)
        if set(doc['traffic'])!={'catalog','metadata'} or total(doc['traffic'])['PUT']:
            raise ValueError('unexpected operation')
        doc['finished']=now()
        write(save,doc)
        return doc


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--r2',action='store_true',required=True)
    p.add_argument('--area',type=Path,required=True)
    p.add_argument('--save',type=Path,required=True)
    a=p.parse_args()
    if a.save.exists():raise FileExistsError(a.save)
    report=measure(a.area,a.save)
    for key in ('before','after'):
        r=report[key]
        print(key,r['counts'],'spilled',r['spill'],'bytes')
    print(total(report['traffic']))
