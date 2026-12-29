"""Range coalescing and exact byte accounting from validated column offsets."""
import numpy as np
from common import WORK,manifest,record,report
from guest import bits
from fetch import digest

CAP=8<<20
GAP=8192
LEVELS=('scan','bulk','gigabyte','quarter','one','current')

def coverage(layout,level):
    if level=='current':return (1<<len(layout['groups']))-1
    if level=='scan':return 0
    return (1<<layout['jobs'][level]['first_group'])-1

def selected(layout,name,covered):
    full=(1<<len(layout['groups']))-1
    assert not covered&~full
    return (bits(layout['expected'][name])|(full^covered)) or full

def plan(layout,mask,*,max_ranges=None):
    # Missing groups break runs. Merge only short gaps between adjacent hits.
    spans=[]
    for i,f in enumerate(layout['files']):
        take=(mask>>f['first'])&((1<<f['groups'])-1)
        if not take:continue
        prev=None
        while take:
            j=f['first']+(take&-take).bit_length()-1
            take&=take-1
            g=layout['groups'][j]
            lo,hi=g['lo'],g['hi']
            if not 4<=lo<hi<=f['bytes'] or hi-lo>CAP:raise ValueError('range outside query budget')
            if prev==j-1 and lo-spans[-1][2]<=GAP and hi-spans[-1][1]<=CAP:
                spans[-1]=(i,spans[-1][1],hi)
            else:
                if max_ranges is not None and len(spans)>=max_ranges:
                    from ice_limits import CapacityError
                    raise CapacityError('query request budget exceeded')
                spans.append((i,lo,hi))
            prev=j
    assert spans
    return spans

def payload(layout,mask):
    ranges=plan(layout,mask)
    return dict(gets=len(ranges),bytes=sum(end-start for _,start,end in ranges),
        groups=mask.bit_count(),files=len({i for i,_,_ in ranges}))

def feature_costs(layout,counts,known):
    """Exact plans for all present features under an arbitrary group coverage mask."""
    assert 0<=known<1<<len(layout['groups']) and counts.shape[0]==len(layout['groups'])
    total=counts.sum(axis=0,dtype=np.int64)
    valid=total>0
    size=len(total)
    body,gets,files,whole,hits=[np.zeros(size,dtype=np.int64) for _ in range(5)]
    start=np.zeros(size,dtype=np.int64)
    for f in layout['files']:
        prev=np.zeros(size,dtype=bool)
        seen=prev.copy()
        end=None
        for j in range(f['first'],f['first']+f['groups']):
            g=layout['groups'][j]
            active=counts[j]>0 if known>>j&1 else valid
            hit=counts[j]>0
            hits+=hit
            seen|=active
            before=g['lo']
            after=g['hi']
            body+=active*(after-before)
            if end is not None and before-end<=GAP:
                extend=active&prev&((after-start)<=CAP)
                body+=extend*(before-end)
                opening=active&~extend
            else:opening=active
            gets+=opening
            start[opening]=before
            prev=active
            end=after
        files+=seen
        whole+=seen*f['bytes']
    return total,valid,hits,body,gets,files,whole

def population(layout,counts,level):
    """Independent vectorized calculation over all present features."""
    known=coverage(layout,level)
    size=counts.shape[1]
    total,valid,hits,body,gets,files,whole=feature_costs(layout,counts,known)
    def average(where,weights=None):
        def avg(a):
            return round(float(np.average(a[where],weights=weights[where] if weights is not None else None)),3)
        return dict(n=int(where.sum()),bytes=avg(body),gets=avg(gets),files=avg(files),whole=avg(whole))
    pop={'uniform':average(valid),'weighted':average(valid,total)}
    for name,where in [('rare',hits<=5),('low',(hits>5)&(hits<=100)),
                       ('partial',(hits>100)&(hits<len(counts)*.9)),('broad',hits>=len(counts)*.9)]:
        if (where&valid).any():pop[name]=average(where&valid)
    checked={}
    for c in layout['cases']:
        k=c['key']
        target=payload(layout,selected(layout,c['name'],known))
        if k<size:
            assert target['bytes']==body[k] and target['gets']==gets[k] and target['files']==files[k]
            assert hits[k]==c['groups']
        checked[c['name']]=target
    return dict(mixes=pop,cases=checked)

def run():
    layout=manifest()
    ref=WORK/'totals.npy'
    assert digest(ref)==layout['input']['reference_totals']
    counts=np.load(ref,mmap_mode='r')[:,0,:]
    result={'cap':CAP,'gap':GAP,'levels':{}}
    for level in LEVELS:
        result['levels'][level]=population(layout,counts,level)
        print(level,result['levels'][level]['cases']['low'],flush=True)
    audit(layout,result)
    record('traffic',result)
    report('traffic',result['levels'])

def audit(layout,data):
    assert data['cap']==CAP and data['gap']==GAP and tuple(data['levels'])==LEVELS
    for level,d in data['levels'].items():
        for c in layout['cases']:
            mask=selected(layout,c['name'],coverage(layout,level))
            assert payload(layout,mask)==d['cases'][c['name']]
        assert sum(d['mixes'][k]['n'] for k in ('rare','low','partial','broad'))==layout['input']['distributions']['present']
    for mix in data['levels']['current']['mixes']:
        sizes=[d['mixes'][mix]['bytes'] for d in data['levels'].values()]
        # As coverage grows, excluding whole selected groups removes their
        # bytes. The small changes in coalescing are counted independently.
        assert sizes[0]>=max(sizes[1:]) and sizes[-1]<=sizes[0]
    return data['levels']

if __name__=='__main__':run()
