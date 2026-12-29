"""Three-way timing control. Each block includes the old reader twice.

Balance every ordering of old, duplicate old and current within each query
and SQL order. The extra control estimates variation in the same period.
"""
import argparse,itertools,os,random,shutil
from unittest.mock import patch
from common import step,manifest,now,write,read,SHARED
from guard_baseline import HOME,inputs,verified_reference,timed_sql,LocalData,reference_cases
from guard_compare import local_view
from guest import server
from ice_guest import guest
import ice_sql

def run(tag,*,home=HOME):
    dest=home/(tag+'.json')
    if dest.exists():raise FileExistsError(dest)
    partial=home/(tag+'.partial.json')
    table=manifest()
    orig=verified_reference()
    folder,layouts=inputs()
    layout=layouts[0]
    cases=[x for x in table['cases'] if x['name'] in ('rare','new','low')]
    data=LocalData(table)
    files=data.cache(layout)
    prepared=ice_sql.Pinned(files,files)
    modes=('original','control','current')
    rounds=72
    rng=random.Random(49165)
    orders=list(itertools.permutations(modes))
    rows=read(partial,[])
    restarts=read(home/(tag+'.runs.json'),[])
    if rows and len(rows)//3 not in restarts:
        restarts.append(len(rows)//3)
        write(home/(tag+'.runs.json'),restarts)
    use={'move':'move','reuse':'link'}.get(tag,False)
    with guest('read') as engine,server(table,reuse=use) as db,patch.object(ice_sql,'step'),patch.object(orig,'step'):
        view=local_view(engine,folder,layout)
        expected=reference_cases(engine,view.active,cases)
        def old(k):return orig.masks(engine,view.active,[k])[k]
        for cycle in range(-1,rounds//6):
            by_id={}
            for c in cases:by_id[c['key']]=rng.sample(orders,len(orders))
            for slot in range(6):
                block=cycle*6+slot
                shuffled=rng.sample(cases,len(cases))
                if block<-1 or 0<=block<len(rows)//3:continue
                if shutil.disk_usage(SHARED).free<512<<20:raise RuntimeError('need free space for fresh projections')
                if block%6==0:step(f'Fast SQL control · rounds {block+1}–{block+6} of {rounds} · original twice and current once')
                for c in shuffled:
                    probes=[]
                    for name in by_id[c['key']][slot]:
                        fresh=name=='current'
                        r=timed_sql(ice_sql if fresh else orig,view.lookup if fresh else old,c,
                            layout,expected,data,db,prepared if fresh else files,1+cycle%2)
                        probes.append(dict(mode=name,**r))
                    assert all(len({p[k] for p in probes})==1 for k in ('volume','gets','groups'))
                    if block>=0:rows.append(dict(block=block,key=c['name'],order=1+cycle%2,
                                                 load=round(os.getloadavg()[0],2),runs=probes))
                if block>=0:write(partial,rows)
    assert len(rows)==rounds*3
    label={'move':'move','reuse':'recycle'}.get(tag,'truncate-both')
    write(dest,dict(rows=rows,rounds=rounds,restarts=restarts,at=now(),cleanup=label))
    step('In-period SQL controls complete · 1,296 exact answers compared across all reader orders')

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--tag',choices=['triplet','settled','reuse','move'],default='move')
    run(parser.parse_args().tag)
