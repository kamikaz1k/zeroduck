"""Exercise stale, partially installed and missing index generations using SQL."""
from common import manifest,SHARED,RESULT,read,record,step,report,now
from guest import server,files_for,bits
from planning import coverage,selected
from fetch import digest

def scenarios(layout):
    full=coverage(layout,'current')
    base=coverage(layout,'bulk')
    added=bits(layout['expected']['new'])
    assert added.bit_count()>1 and not added&base
    # Complete previous slots are still allocated. The new snapshot may
    # trust only groups admitted by content and generation.
    first=added&-added
    return [('last-root',base),('one-hit-ready',base|first),
            ('last-hit-missing',full^(1<<(added.bit_length()-1))),('current',full)]

def audit(layout,data):
    assert data['reference']==layout['input']['reference'] and data['checks']==4*len(layout['cases'])
    for (name,known),r in zip(scenarios(layout),data['rows'],strict=True):
        answer=selected(layout,'new',known)
        assert r['name']==name and r['known']==known.bit_count()
        assert r['files']==files_for(answer,layout).bit_count() and r['groups']==answer.bit_count()
        assert r['D_ns']>0 and r['Z_ns']>0
    rows=data['rows']
    assert rows[0]['files']==layout['jobs']['bulk']['files'] and rows[-1]['files']==2
    return dict(answers=2*len(rows),probes=data['checks'],pending=rows[0]['files'],current=rows[-1]['files'])

def run():
    if (RESULT/'interruption.json').exists():raise FileExistsError('interruption')
    layout=manifest()
    assert read(RESULT/'packs.json',{})['incomplete_rejected']
    assert all(read(RESULT/(n+'.json'),{})['absent_before_publish'] for n in ['capture','backfill','dictionary'])
    ref=digest(SHARED/'restored')
    assert ref==layout['input']['reference']
    case=next(c for c in layout['cases'] if c['name']=='new')
    result=dict(reference=ref,rows=[],checks=0)
    with server(layout,'restored') as reader:
        reader.pin(reader.full)
        for name,known in scenarios(layout):
            step('Checking the new-only answer · '+name)
            reader.pin(known)
            for c in layout['cases']:
                mask,_=reader.probe(c)
                assert mask==selected(layout,c['name'],known)
                result['checks']+=1
            mask,_=reader.probe(case)
            chosen=files_for(mask,layout)
            row=dict(name=name,known=known.bit_count(),files=chosen.bit_count(),groups=mask.bit_count())
            for engine in ['D','Z']:
                row[engine+'_ns']=reader.sql(engine,case,chosen)
            result['rows'].append(row)
    result.update(finished=now(),summary=audit(layout,result))
    record('interruption',result)
    report('interruption',result['summary'])
    print(result['summary'],flush=True)
    step('')

if __name__=='__main__':run()
