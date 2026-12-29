"""Local estimates from the already read Iceberg lists and actual Parquet offsets.

No new R2 requests. Use the same feature cohort before and after physical rewrites.
"""
import argparse
import numpy as np
from common import WORK,manifest,read,write
from fetch import digest
from ice_index import lists
from ice_store import BASE,digest as hash_bytes
from ice_study import init
from planning import feature_costs,payload

def inputs(folder,source):
    refs={f['sha']:[dict(rows=g['rows'],sha=g['sha']) for g in
             source['groups'][f['first']:f['first']+f['groups']]] for f in source['files']}
    for k in range(1,5):
        for f in read(folder/f'rewrite-{k}.json',{})['outputs']:
            key=f['path'].rsplit('/',1)[-1][:-8]
            assert key not in refs
            refs[key]=f['proof']
    return refs

def membership(root,layout,refs,nkeys):
    matrix=np.zeros((len(layout['groups']),nkeys),dtype=bool)
    j=0
    for f in layout['files']:
        assert f['first']==j
        proof=refs[f['path']]
        assert len(proof)==f['groups']
        raw=(root/(f['path']+'.lists')).read_bytes()
        for frame,g in zip(lists(raw,proof),proof,strict=True):
            assert hash_bytes(frame)==g['sha'] and layout['groups'][j]['rows']==g['rows']
            keys=np.frombuffer(frame,dtype='<i4',offset=4)
            assert 0<=keys[0] and keys[-1]<nkeys and np.all(keys[1:]>keys[:-1])
            matrix[j,keys]=True
            j+=1
    assert j==len(matrix)
    return matrix

def model(layout,matrix,known,cohorts,weights,samples):
    _,valid,_,body,gets,files,_=feature_costs(layout,matrix,known)
    assert np.array_equal(valid,weights>0)
    full=(1<<len(matrix))-1
    result={}
    for name,subset in cohorts.items():
        w=weights[subset] if name=='weighted' else None
        def avg(values):return round(float(np.average(values[subset],weights=w)),3)
        result[name]=dict(n=int(subset.sum()),volume=avg(body),gets=avg(gets),files=avg(files))
    # Check all preselected positive IDs against the scalar planner.
    probes={}
    for c in samples:
        k=c['key']
        if c['count']==0:continue
        chosen=sum(1<<int(j) for j in np.flatnonzero(matrix[:,k])) | (full^known)
        p=payload(layout,chosen)
        assert p['gets']==gets[k] and p['bytes']==body[k] and p['files']==files[k]
        probes[c['name']]=p
    return dict(covered=known.bit_count(),mixes=result,probes=probes)

def estimate(folder):
    src=manifest()
    root=folder/'plans'
    refs=inputs(folder,src)
    path=WORK/'totals.npy'
    assert digest(path)==src['input']['reference_totals']
    original=np.load(path,mmap_mode='r')[:,0,:]
    weights=original.sum(axis=0,dtype=np.int64)
    valid=weights>0
    hits=(original>0).sum(axis=0)
    cutoff=len(original)*.9
    cohorts=dict(uniform=valid,weighted=valid,rare=valid&(hits<=5),
                 low=(hits>5)&(hits<=100),partial=(hits>100)&(hits<cutoff),broad=hits>=cutoff)
    sql=read(folder/'sql.json',{})['trials']
    previous=set()
    snapshots=[]
    for seq in range(1,6):
        layout=read(root/f'snapshot-{seq}.json',{})
        groups=layout['groups']
        assert sum(g['rows'] for g in groups)==src['input']['entries']
        matrix=membership(root,layout,refs,len(weights))
        full=(1<<len(matrix))-1
        same=sum(((1<<f['groups'])-1)<<f['first'] for f in layout['files'] if f['path'] in previous)
        previous={f['path'] for f in layout['files']}
        scan=payload(layout,full)
        point=dict(sequence=seq,groups=len(groups),scan=scan)
        for label,known in [('current',full),('waiting',same)]:
            if seq==1 and label=='waiting':continue
            point[label]=model(layout,matrix,known,cohorts,weights,src['cases'])
        for t in sql:
            if t['sequence']!=seq:continue
            p=scan if t['level']=='scan' else point[t['level']]['probes']['low']
            assert p['bytes']==t['volume'] and all(t[k]==p[k] for k in ('groups','gets','files'))
        snapshots.append(point)
        print(seq,point['current']['mixes']['uniform'],flush=True)
    return snapshots

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--verify',action='store_true',help='recompute and check the saved local plan estimates')
    args=parser.parse_args()
    folder=BASE/init()
    out=folder/'population.json'
    if args.verify:
        assert estimate(folder)==read(out,None)
        print('Matched the five snapshot estimates against saved plans and SQL reads.')
    else:
        if out.exists():raise FileExistsError(out)
        write(out,estimate(folder))
