"""How many extra data bytes can a lookup need while a job is installing?

This is a byte model driven by timed acknowledgements. It does not run a
request queue, infer wall time, or assume a particular client request rate.
"""
from common import RESULT,manifest,read,write,report
from planning import payload,selected,coverage,plan

def change(layout,run,key):
    full=payload(layout,selected(layout,key,coverage(layout,'current')))
    base=payload(layout,selected(layout,key,coverage(layout,'bulk')))
    rows=run['rows']
    end=run['elapsed']
    points=[(0,base)]
    for r in rows:
        f=layout['files'][r['id']]
        trusted=(1<<(f['first']+f['groups']))-1
        points.append((r['verified'],payload(layout,selected(layout,key,trusted))))
    assert points[-1][1]==full
    points.append((end,full))
    # Each query independently pins either the most recent verified local
    # coverage or the previous root. Data and index are never conflated.
    def integrate(column):
        total=sum((b-a)*r[column] for (a,r),(b,_) in zip(points,points[1:]))
        extra=total-end*full[column]
        return dict(current=full[column],previous=base[column],local_average=round(total/end,3),
                    local_extra_per_qps=round(extra/1e9,3),
                    root_extra_per_qps=round(end*(base[column]-full[column])/1e9,3))
    checkpoints=[]
    for k in (0,1,16,32,48,64,80,81):
        t,stats=points[k]
        checkpoints.append(dict(installed=k,seconds=round(t/1e9,4),**stats))
    return dict(bytes=integrate('bytes'),gets=integrate('gets'),points=checkpoints)

def summarize(layout,items):
    result={}
    for mode,run in items.items():
        result[mode]={k:change(layout,run,k) for k in ['rare','low','middle','broad','new']}
        assert result[mode]['broad']['bytes']['root_extra_per_qps']==0
        low=result[mode]['low']['bytes']
        assert low['current']<low['local_average']<low['previous']
    return result

def index_guide(layout,stream,model):
    """Small replay of the verified file prefix and the separate R2 commit.

    Include the three reference bitmaps for display only. The diagram hides
    each bit until the corresponding file has a usable index.
    """
    keys=('low','new','broad')
    batch=layout['jobs']['bulk']
    final=batch['files']
    # Follow one group across every lookup, even when it is skipped.
    # The first hit of the new-only case also illustrates the fallback
    # when a reader has only the previously published index.
    target=next(c['first'] for c in layout['cases'] if c['name']=='new')
    group=layout['groups'][target]
    file_id=target//layout['input']['groups_per_file']
    file=layout['files'][file_id]
    assert batch['first']<=file_id and file['first']<=target<file['first']+file['groups']
    # A group vector has a length word and ZDK1 tag, then INT32 IDs.
    focus=dict(group=target,file=file['name'],rows=group['rows'],keys=(group['index_bytes']-8)//4,
               lo=group['lo'],hi=group['hi'])
    assert stream['mode']=='stream' and len(stream['rows'])==final
    assert stream['absent_before_publish'] and stream['recovery']['reference']==layout['input']['reference']
    frames=[]
    for n in (0,48,final):
        t=stream['rows'][n-1]['verified'] if n else 0
        upto=batch['first']+n
        f=layout['files'][upto-1]
        covered=f['first']+f['groups']
        assert covered==min(upto*layout['input']['groups_per_file'],len(layout['groups']))
        # Acknowledged batches may exist without a complete published root.
        saved=sum(u['done']<=t for u in stream['uploads'])
        plans={}
        for key in keys:
            point=next(p for p in model[key]['points'] if p['installed']==n)
            assert point['seconds']==round(t/1e9,4)
            mask=selected(layout,key,(1<<covered)-1)
            req=payload(layout,mask)
            assert all(point[k]==v for k,v in req.items())
            spans=[[lo,hi] for i,lo,hi in plan(layout,mask) if i==file_id and lo<=focus['lo'] and hi>=focus['hi']]
            assert len(spans)==((mask>>target)&1)
            plans[key]=dict(req,span=spans[0] if spans else None)
        frames.append(dict(seconds=round(t/1e9,4),installed=n,covered=covered,batches=saved,plans=plans))
    assert max(u['done'] for u in stream['uploads'])<stream['root']['done']<=stream['elapsed']
    frames.append(dict(frames[-1],seconds=round(stream['elapsed']/1e9,4),batches=len(stream['uploads'])))
    # A manifest is a directory. Measure it separately from the compressed
    # lists it names, including the batches reused from the old file set.
    restored=stream['recovery']
    reused=len(restored['rows'])-len(stream['uploads'])
    assert reused>=0 and restored['root_bytes']==stream['root']['bytes']
    assert [p['bytes'] for p in restored['rows'][reused:]]==[p['bytes'] for p in stream['uploads']]
    directory=dict(manifest=restored['root_bytes'],reused=reused,
                   batches=sum(p['bytes'] for p in restored['rows']),
                   added=sum(p['bytes'] for p in stream['uploads']))
    return dict(frames=frames,masks={k:layout['expected'][k] for k in keys},focus=focus,directory=directory)

def run():
    items={mode:read(RESULT/(mode+'.json'),{}) for mode in ('capture','backfill','dictionary')}
    for k in ['encoder','closed','stream']:
        if (RESULT/(k+'.json')).exists():items[k]=read(RESULT/(k+'.json'),{})
    layout=manifest()
    result=summarize(layout,items)
    path=RESULT/'exposure.json'
    for mode,prior in read(path,{}).items():assert result[mode]==prior
    write(path,result)
    report('exposure',{k:v['low'] for k,v in result.items()})
    if 'stream' in items:report('indexGuide',index_guide(layout,items['stream'],result['stream']))
    for k,v in result.items():print(k,v['low']['bytes'])

if __name__=='__main__':run()
