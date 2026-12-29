"""Validate answers, partial-coverage selection and publication traces independently."""
import argparse
import csv
import gzip
import hashlib
import re
import statistics
from collections import Counter, defaultdict
from live import RESULTS, WORK, read, write

CASES={
    "base":("initial","initial"),"pending":("append","initial"),"interrupted":("append","initial"),
    "appended":("append","append"),"compacting":("compact","append"),"compacted":("compact","compact"),
    "deleting":("drop","compact"),"dropped":("drop","drop"),"stale":("drop","initial"),
    "daily":("drop","drop"),"duplicates":("reorder","drop"),"unindexed":("first",None),
    "nullable":("first","first"),"changed":("second","first"),"updated":("second","second"),
    **{name:("second",None) for name in ("wrongColumn","missing","corrupt","badmeta","badpointer")}}
EXPECTED=[(31,31),(1,32),(1,31),(0,30),(1,30),(3,3),(1,4)]
METERS=['admit','initial','pin','append','compact','drop','batch','nulls','replace']
def validate(tag,passes):
    answers=read(WORK/'replay-answers.json',{})
    membership=read(WORK/'replay-members.json',{})
    files=membership['files']
    cases={};timings={};observed=set();seats=Counter();native=set();samples=defaultdict(list)
    raw=(WORK/(tag+'.out')).read_bytes()
    logs=(WORK/(tag+'.log')).read_text()
    pubs=[(int(a),int(b)) for a,b in re.findall(r'published [0-9a-f]{64} new=(\d+) files=(\d+)',logs)]
    assert pubs==EXPECTED,pubs
    assert raw.endswith(b"complete\n")
    body=[]
    for line in raw.decode().splitlines()[:-1]:
        if line.startswith('case '):
            _,name,snapshot,uncovered,n=line.split()
            assert name not in cases and snapshot==CASES[name][0]
            live=files[snapshot]
            pinned=set(files.get(CASES[name][1],[]))
            assert int(uncovered)==sum(p not in pinned for p in live)
            assert len(live)==int(n)
            cases[name]=dict(snapshot=snapshot,uncovered=int(uncovered),files=len(live),queries=len(answers[snapshot]))
        elif line.startswith('native '):
            _,q,answer=line.split()
            assert (name,q) not in native and answer==answers[snapshot][q],(name,q,answer)
            native.add((name,q))
        elif line.startswith('id,'):
            header=line.split(',')
            if not body:body.append('snapshot_case,'+','.join(header[:-1]))
        elif line.split(',')[0] in METERS:
            title,wall,user,sys,peak=line.split(',')
            assert title not in timings
            timings[title]=dict(ms=int(wall)/1e6,user_us=int(user),system_us=int(sys),peak_kib=int(peak))
        else:
            row=next(csv.reader([line]))
            r=dict(zip(header,row,strict=True))
            q,e,t,s=r['id'],r['engine'],int(r['pass']),int(r['seat'])
            key=(name,q,e,t)
            assert r['answer']==answers[snapshot][q],(key,r['answer'],answers[snapshot][q])
            assert key not in observed and -1<=t<=passes and 0<=s<4 and e in ['D','DI','Z','ZI']
            observed.add(key)
            seats[name,q,t,s]+=1
            selected=len(live)
            if e in ('DI','ZI') and q not in ('either000','total000','user006'):
                selected=sum(p not in pinned or q in membership['nonempty'][p] for p in live) or len(live)
            assert selected==int(r['files']),(key,r['files'],selected)
            if q=='rare003' and e=='ZI':cases[name]['new_key_files']=selected
            if t>0 and q in ('rare000','rare002','rare003'):
                samples[name,e,q].append(int(r['ns'])/1e6)
            body.append(name+','+','.join(row[:-1]))
    count=sum(data['queries'] for data in cases.values())
    assert list(cases)==list(CASES) and list(timings)==METERS
    assert len(native)==count and len(observed)==count*(passes+2)*4 and set(seats.values())=={1}
    for name,data in cases.items():
        if 'new_key_files' not in data:continue
        data['rare_ms']={e:round(statistics.median(statistics.median(samples[name,e,q]) for q in
                ['rare000','rare002','rare003']),5) for e in ['D','DI','Z','ZI']}
    out=dict(answers=len(observed),native=len(native),cases=cases,refresh=timings,build_counts=pubs,
             digest=hashlib.sha256(raw).hexdigest(),passes=passes)
    (RESULTS/'timings'/(tag+'.csv.gz')).write_bytes(gzip.compress(('\n'.join(body)+'\n').encode(),mtime=0))
    write(RESULTS/(tag+'.json'),out)
    print(tag,len(observed),'four-arm answers and',len(native),'bound answers checked across',len(cases),'snapshots and failure cases')
    print('ms',[(z,round(ob['ms'],1)) for z,ob in timings.items()])
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('tag')
    p.add_argument('passes',type=int)
    args=p.parse_args()
    validate(args.tag,args.passes)
