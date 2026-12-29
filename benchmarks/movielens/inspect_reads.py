"""Untimed profiles. DuckDB JSON counters and explicit ZeroDuck group entries."""
import csv,json,sys,statistics,subprocess,hashlib
import numpy as np
import pyarrow.parquet as pq
from live import WORK,RESULTS,write,read,ROOT
from prepare import TARGET, GROUP
from analyze import requests
from workload import LABELS
P=TARGET/'profiles'
Q=requests('dev',4)
def prepare(layout):
    P.mkdir(exist_ok=True,parents=True)
    files=sorted((TARGET/layout).glob('*.parquet'))
    movies=[np.unique(pq.read_table(p,columns=['movie_id'])['movie_id'].to_numpy()) for p in files]
    (P/'cases').write_text(''.join(k+'\n' for k in Q))
    (P/'requests').write_text(''.join('\t'.join((k,*v))+'\n' for k,v in Q.items()))
    for engine in ['D','DI']:
        out=["SET threads=4; SET enable_progress_bar=false; SET enable_profiling='json';"]
        for q,(family,keys,pred) in Q.items():
            rows=list(map(int,keys.split(','))) if keys!='-' and engine=='DI' else []
            chosen=[p for p,v in zip(files,movies) if any(k in v for k in rows)] or files
            paths=','.join("'"+layout+'/'+p.name+"'" for p in chosen)
            where=' WHERE '+pred if pred!='-' else ''
            out.append(f"SET profiling_output='profiles-admin/{q}.json'; SELECT count(*),sum(rating_x2) FROM read_parquet([{paths}]){where};")
        (P/f'{layout}-{engine}.sql').write_text('\n'.join(out)+'\n')
def scan(o):
    if o.get('type')=='TABLE_SCAN' and o['name']=='READ_PARQUET':yield o
    for a in o.get('children',o.get('operator',[])):yield from scan(a)
def analyze(layout,raw):
    answers={q:n+','+s for q,n,s in csv.reader((TARGET/'dev.answers').open(),delimiter='\t')}
    coverage=read(WORK/(layout+'-coverage.json'),{})['dev']
    data={};valid=0;armed=None
    for line in raw.decode().splitlines():
        if line.startswith('answers '):armed=line.split()[1];seq=iter(Q)
        elif line=='end':assert next(seq,None) is None;armed=None
        elif armed:
            q=next(seq);assert line==answers[q],(q,line,answers[q]);valid+=1
        elif line.startswith('duck '):
            _,engine,q,record=line.split(' ',3)
            stats=json.loads(record)
            nodes=list(scan(stats))
            assert len(nodes)<=1
            extra=nodes[0].get('extra_info',{}) if nodes else {}
            files=extra.get('Total Files Read')
            node=nodes[0] if nodes else {}
            r=dict(files=int(files) if files is not None else None,bytes=stats['io']['total_bytes_read'],
                   peak_bytes=stats['system']['peak_buffer_memory'],cpu_s=stats['query']['cpu_time'],
                   read_ops=stats['io']['total_read_operations'],groups=node.get('row_groups_scanned'),
                   chunks=node.get('bytes_scanned'),binding_s=stats['planner']['binding_time'],
                   parser_s=stats['parser']['total_time'])
            data[engine,q]=r
        else:
            _,engine,q,result,opened,unique,groups,skipped,rows=line.split()
            assert result==answers[q],(q,engine,result,answers[q]);valid+=1
            unique=int(unique);groups=int(groups)
            expect=32 if engine=='Z' else coverage[q]['files']
            # A schema bind may open the original first argument even if
            # the active predicate excludes it from the execution list.
            assert expect<=unique<=min(32,expect+1),(q,engine,unique,expect)
            limit=coverage[q]['groups'] if engine in ('ZG','ZC','ZP') else expect*8
            assert 0<=groups<=limit,(q,engine,groups,limit)
            data[engine,q]=dict(files=unique,opens=int(opened),groups=groups,eligible=limit,
                                skipped_pages=int(skipped),skipped_values=int(rows))
            if engine in ('ZC','ZP'):assert groups==data['ZG',q]['groups']
            if engine!='ZP':assert int(skipped)==int(rows)==0
            if engine=='ZP':
                assert int(skipped)<=groups*7 and int(rows)<=groups*GROUP
                if Q[q][0] in ('user','since','hit','absent','missing','total','either'):
                    assert int(skipped)==0
    engines=['D','DI','Z','ZI']+(['ZG','ZC','ZP'] if layout=='u32' else [])
    assert valid==len(data)==len(engines)*len(Q)
    by={}
    for family in LABELS:
        by[family]={}
        for engine in engines:
            rows=[data[engine,q] for q,(f,_,_) in Q.items() if family==f]
            by[family][engine]={k:statistics.mean(v[k] for v in rows) if all(v[k] is not None for v in rows) else None for k in rows[0]}
    for k in ('rare','mid','top','user','union'):
        print(k,[(e,v['files'],v.get('groups',v.get('bytes'))) for e,v in by[k].items()])
    write(RESULTS/f'profile-{layout}.json',dict(families=by,answers=valid,sha256=hashlib.sha256(raw).hexdigest()))
if __name__=='__main__':
    for layout in sys.argv[1:]:
        assert layout in ('u32','m32')
        prepare(layout)
        raw=subprocess.check_output([ROOT/'benchmarks/vm/guests.sh','apple','bash','/scripts/movielens/inspect.sh',layout],cwd=ROOT)
        (WORK/(layout+'-profile.txt')).write_bytes(raw)
        analyze(layout,raw)
