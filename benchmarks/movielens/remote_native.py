"""DuckDB httpfs controls for the private partition, outside the SQL guest.

A read-only loopback mirror forwards every HEAD and every byte interval
chosen by DuckDB to the versioned private source. Only the forwarder has
the transient Wrangler session header. No file or URL goes in the report.
"""
from contextlib import nullcontext
from hashlib import sha256
from pathlib import Path
from statistics import mean
from time import perf_counter_ns,sleep
import argparse,random,tempfile
import duckdb
from live import RESULTS,now,read,write
from prepare import TARGET
from remote_data import HERE
from remote_guest import guest,build,install,route
from remote_run import progress
from remote_window import fixtures,OBSERVATIONS
from wire import EXT,mirror,measure,DBSQL

PATH=RESULTS/'remote-controls/movie-httpfs.json'
# 100 ms of delay at either 100 or 500 appends/s, and corresponding merges.
LEVELS={'append':('scan','0','10','50'),'merged':('scan','0','1','4')}

def order():
    tasks=[(layout,lag,i) for layout,levels in LEVELS.items() for lag in levels for i in range(8)]
    random.Random(241753).shuffle(tasks)
    return tasks

class Forward:
    def __init__(self,objects,ep):
        self.source={o.path:o for o in objects}
        self.expected={o.path:o.path.read_bytes() for o in objects}
        self.ep=ep
        self.attempts=[]
    def __call__(self,path,lo,hi,head):
        from r2_private import request
        obj=self.source[path]
        tag=self.ep.etags[obj.key]
        op='HEAD' if head else 'GET'
        extra={} if head else {'If-Match':tag,'Range':f'bytes={lo}-{hi-1}'}
        for trial in range(4):
            code,h,body=request(self.ep,op,obj.key,extra=extra)
            self.attempts.append((op,code,len(body)))
            if code in (429,500,502,503,504) and trial<3:
                sleep(.5*2**trial)
                continue
            assert h['x-storage']=='R2' and h['x-source']==obj.sha and h['etag']==tag
            if head:assert code==200 and not body and int(h['x-size'])==obj.size
            else:
                assert code==206 and h['content-range']==f'bytes {lo}-{hi-1}/{obj.size}'
                assert body==self.expected[path][lo:hi]
            return tag,body
        raise AssertionError()

def summarize(data,reference):
    assert __debug__ and data['duckdb']=='2.0.1'
    assert data['route']==reference['route'] and data['route'] in ('local','r2')
    assert data['fixture']==reference['fixture'] and data['index']['vectors']==68
    if data['route']=='r2':
        assert data['objects']['head']==68 and data['objects']['check_get']==1
    rows=data['rows']
    assert [(r['layout'],r['lag'],r['case'],r['read']) for r in rows]==[
        (*task,phase) for task in order() for phase in ('first','repeat')]
    for r in rows:
        ref=next(a for a in reference['panels'][r['layout']]
                 if a['lag']==r['lag'] and a['case']==r['case'])
        assert r['mask']==ref['mask'] and r['selected']==ref['selected']
        assert 0<=r['probe_ns']<r['total_ns'] and r['retry']>=0 and r['retry_bytes']>=0
        assert r['head']>=0 and r['get']>=r['objects']>=0 and r['size']>=r['unique']>=0
        assert bool(r['get'])==bool(r['size'])==bool(r['objects'])
        if r['read']=='first':
            assert r['get']>0 and r['head']>0 and r['objects']<=r['selected']
    summary=[]
    for layout,levels in LEVELS.items():
        for lag in levels:
            for phase in ('first','repeat'):
                group=[r for r in rows if (r['layout'],r['lag'],r['read'])==(layout,lag,phase)]
                assert len(group)==8
                stats={k:round(mean(r[k] for r in group),3) for k in
                       ('selected','objects','get','head','size','unique','retry','retry_bytes')}
                summary.append(dict(layout=layout,lag=lag,read=phase,
                    mean_ms=round(mean(r['total_ns']/1e6 for r in group),3),**stats))
    return summary

def run(mode):
    real=mode=='r2'
    out=PATH if real else HERE/PATH.name
    partial=HERE/'native.partial.json'
    if real and (out.exists() or partial.exists()):raise RuntimeError('review existing native control')
    assert __debug__ and duckdb.__version__=='2.0.1'
    ref=read(OBSERVATIONS if real else HERE/OBSERVATIONS.name,{})
    assert ref['route']==mode
    if real:from r2_private import private
    with tempfile.TemporaryDirectory(dir=TARGET,prefix='r2-') as tmp:
        root=Path(tmp)
        sources,cases,hashes=fixtures(root)
        result=dict(route=mode,started=now(),duckdb=duckdb.__version__,ext=sha256(EXT.read_bytes()).hexdigest(),
                    fixture=sha256(''.join(o.sha for o in sources).encode()).hexdigest(),
                    index=build(root,'movie',hashes),rows=[])
        assert ref['fixture']==result['fixture']
        if real:progress('Private R2 · checking native DuckDB inputs')
        client=private(sources,list(range(len(sources)))) if real else nullcontext(None)
        with client as ep,guest(root,'movie',len(sources)) as invoke:
            result['objects']=ep.stats if ep else None
            forward=Forward(sources,ep) if ep else None
            with mirror([o.path for o in sources],backend=forward) as (base,log):
                for step,(layout,lag,i) in enumerate(order(),1):
                    if real:progress(f'Private R2 · DuckDB cold and warm · {step} of 64 pairs')
                    case=cases[layout][i]
                    if lag!='scan':install(invoke,case,case.known[lag])
                    with duckdb.connect(config={'threads':4,'autoinstall_known_extensions':'false',
                                                 'autoload_known_extensions':'false'}) as db:
                        db.execute("LOAD '"+str(EXT).replace("'","''")+"'")
                        assert not db.execute("SELECT current_setting('http_proxy')").fetchone()[0]
                        for phase in ('first','repeat'):
                            log.clear()
                            if forward:forward.attempts.clear()
                            t=perf_counter_ns()
                            bits,probe=(1<<len(case.active))-1,0
                            if lag!='scan':bits,probe=route(invoke,case,case.known[lag])
                            files=[sources[k].path.name for j,k in enumerate(case.active) if bits>>j&1]
                            paths=",".join("'"+base+p+"'" for p in files)
                            answer=db.execute(DBSQL.format(paths,'movie_id='+str(case.key))).fetchall()
                            total=perf_counter_ns()-t
                            assert answer==[tuple(map(int,case.answer.split(',')))]
                            assert all(req[0] in files for req in log)
                            counts=measure(log)
                            retries=[]
                            if forward:
                                attempts=forward.attempts
                                assert sum(op=='GET' and code==206 for op,code,_ in attempts)==counts['get']
                                assert sum(op=='HEAD' and code==200 for op,code,_ in attempts)==counts['head']
                                assert sum(n for op,code,n in attempts if code==206)==counts['size']
                                retries=[n for op,code,n in attempts if code not in (200,206)]
                            result['rows'].append(dict(layout=layout,case=i,lag=lag,read=phase,
                                total_ns=total,probe_ns=probe,mask=format(bits,'x'),selected=len(files),
                                retry=len(retries),retry_bytes=sum(retries),**counts))
                    if real:write(partial,result)
    result.update(finished=now(),summary=summarize(result,ref))
    write(out,result)
    if real:
        partial.unlink()
        progress('')
    print(mode,len(result['rows']),'answers verified')
    for item in result['summary']:print(item)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('mode',choices=['local','r2'])
    run(p.parse_args().mode)
