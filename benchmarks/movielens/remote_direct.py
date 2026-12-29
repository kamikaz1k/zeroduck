"""Native DuckDB httpfs control on the public R2 object, outside the guest."""
from collections import Counter,defaultdict
from contextlib import nullcontext
from hashlib import sha256
from pathlib import Path
import random,re,sys,tempfile
from statistics import mean,median
from time import perf_counter_ns,sleep

import duckdb
from live import RESULTS,write,now
from remote_data import TARGET,HERE,ORDERS_URL,ORDERS_ETAG,order_cases
from remote_guest import guest,build,install,route
from remote_run import progress
from wire import EXT,mirror,measure

def ranges(bits,counts):
    # Exact, verified physical row-group boundaries. Combine adjacent runs.
    intervals=[]
    start=0
    for j,n in enumerate(counts):
        if bits>>j&1:
            if intervals and intervals[-1][1]==start:intervals[-1][1]+=n
            else:intervals.append([start,start+n])
        start+=n
    assert intervals and bits>>len(counts)==0
    return ' OR '.join(f'file_row_number BETWEEN {lo} AND {hi-1}' for lo,hi in intervals)

def logged(db,local,url):
    rows=db.execute("SELECT request.type,request.url,request.headers,response.status,response.headers FROM duckdb_logs_parsed('HTTP')").fetchall()
    counters=Counter()
    for op,link,sent,status,raw in rows:
        assert link==url and op in ('HEAD','GET')
        h={k.lower():v for k,v in raw.items()}
        if not local:
            # DuckDB redacts ETags and arbitrary headers by default. Keep
            # redaction on. Require the exact version as an HTTP condition.
            assert 'if-match' in {k.lower() for k in sent}
            assert h['etag'] in ('redacted',ORDERS_ETAG)
        if op=='HEAD':
            assert status.endswith('_200')
            counters['head']+=1
        else:
            assert status.endswith('_206')
            left,right,n=map(int,re.fullmatch(r'bytes (\d+)-(\d+)/(\d+)',h['content-range']).groups())
            assert 0<=left<=right<n==56174644
            assert int(h['content-length'])==right-left+1
            counters['get']+=1
            counters['size']+=right-left+1
    return counters

def summary(rows):
    table=defaultdict(list)
    for r in rows:
        assert 0<=r['probe_ns']<=r['total_ns']
        assert bool(r['get'])==bool(r['bytes'])
        table[r['lag'],r['read']].append(r)
    output=[]
    for lag in ('scan','0','8'):
        for path in ('first','repeat'):
            observations=table[lag,path]
            assert sorted(t['case'] for t in observations)==list(range(6))
            times=[t['total_ns']/1e6 for t in observations]
            output.append(dict(lag=lag,read=path,n=len(times),mean_ms=round(mean(times),3),
                median_ms=round(median(times),3),**{k:round(mean(t[k] for t in observations),3)
                    for k in ('get','head','bytes','selected')}))
    assert len(rows)==36
    return output

def run(local):
    assert __debug__ and duckdb.__version__=='2.0.1'
    out=(HERE if local else RESULTS/'remote-controls')/'duckdb-httpfs.json'
    if out.exists() and not local:raise RuntimeError('native control already recorded')
    rows=[]
    with tempfile.TemporaryDirectory(dir=TARGET,prefix='r2-') as tmp:
        root=Path(tmp)
        sources,layout,cases,hashes=order_cases(root)
        setup=build(root,'orders',hashes)
        server=mirror([sources[0].path]) if local else nullcontext((ORDERS_URL,None))
        with guest(root,'orders',len(hashes)) as ipc,server as (url,log):
            if local:url+='orders.parquet'
            tasks=[(i,lag) for i in range(len(cases)) for lag in ('scan','0','8')]
            random.Random(5281).shuffle(tasks)
            for sequence,(i,lag) in enumerate(tasks,1):
                c=cases[i]
                if lag!='scan':install(ipc,c,c.known[lag])
                progress(('Local calibration' if local else 'R2 · DuckDB direct')+f' · {sequence} of {len(tasks)} pairs')
                # Fresh database and object cache per pair. Load the pinned
                # extension outside the timer. Repeat on exactly this cache.
                with duckdb.connect(config={'threads':4,'autoinstall_known_extensions':'false',
                                      'autoload_known_extensions':'false'}) as db:
                    db.execute("LOAD '"+str(EXT).replace("'","''")+"'")
                    db.execute("SET enable_server_cert_verification=true")
                    if Path('/etc/ssl/cert.pem').is_file():db.execute("SET ca_cert_file='/etc/ssl/cert.pem'")
                    assert not db.execute("SELECT current_setting('http_proxy')").fetchone()[0]
                    if not local:
                        db.execute(f"""CREATE TEMPORARY SECRET pinned_object
                            (TYPE http, SCOPE '{ORDERS_URL}',
                             EXTRA_HTTP_HEADERS MAP {{'If-Match': '{ORDERS_ETAG}'}})""")
                    db.execute("CALL enable_logging('HTTP')")
                    prev=Counter()
                    for phase in ('first','repeat'):
                        if local:log.clear()
                        start=perf_counter_ns()
                        suffix=arg=''
                        bits,probe=65535,0
                        if lag!='scan':
                            bits,probe=route(ipc,c,c.known[lag])
                            arg=',file_row_number=true'
                            suffix=' AND ('+ranges(bits,layout.counts)+')'
                        sql=f"SELECT count(*),sum(o_orderkey) FROM read_parquet('{url}'{arg}) WHERE o_custkey={c.key}"+suffix
                        result=db.execute(sql).fetchall()
                        total=perf_counter_ns()-start
                        assert result==[tuple(map(int,c.answer.split(',')))]
                        cumulative=logged(db,local,url)
                        stats=cumulative-prev
                        prev=cumulative
                        if local:
                            expected=measure(log)
                            assert all(stats[k]==expected[k] for k in ['get','head','size'])
                        if phase=='first':assert stats['get']>=1 and stats['size']>0
                        rows.append(dict(case=i,band=c.family,lag=lag,read=phase,selected=bits.bit_count(),
                            total_ns=total,probe_ns=probe,get=stats['get'],head=stats['head'],bytes=stats['size']))
                if not local:sleep(.8)
    result=dict(verified=now(),route='loopback' if local else 'public',duckdb=duckdb.__version__,
                ext=sha256(EXT.read_bytes()).hexdigest(),index=setup,rows=rows,summary=summary(rows))
    write(out,result)
    progress('')
    for item in result['summary']:print(item)

if __name__=='__main__':
    if sys.argv[1:] not in (['local'],['public']):raise ValueError('expected local or public')
    run(sys.argv[1]=='local')
