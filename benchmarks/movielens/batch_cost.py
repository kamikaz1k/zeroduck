"""Replay delayed index publication against pinned stream snapshots.

Measure cold projection sizes once by HTTP. All aggregation across snapshots
is a model. No engine queries, PUTs or provider latencies are timed here.
"""
import csv
import gzip
import hashlib
import io
from bisect import bisect_right
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

from live import WORK, RESULTS, read, write
from stream_check import BASE, CYCLE, STEP, snapshots
from stream_stats import NS, describe
from workload import STRATA

INTERVALS = (0, 10, 100, 1000)
TAGS = ('long100', 'long500')
MILLION = 1_000_000

def meter():
    """Send the adapter's real ranges and validate both downloaded columns."""
    import pyarrow.parquet as pq
    from prepare import TARGET, digest
    from wire import mirror, fetch, measure
    src = TARGET / 'stream'
    files = [src / f'{i:03d}.parquet' for i in range(CYCLE)]
    assert digest(src/'check') == read(RESULTS/'stream-input.json', {})['check_sha256']
    expected = {p: h for h,p in (r.split() for r in (src/'check').read_text().splitlines())}
    sizes = {p.name: p.stat().st_size for p in files}
    cost = {}
    with TemporaryDirectory(dir=WORK, prefix='meter-') as tmp, mirror(files) as (url, log):
        for i,p in enumerate(files):
            assert digest(p) == expected['stream/'+p.name]
            log.clear()
            folder = Path(tmp)
            fetch(url,[p.name],sizes,[1],folder,0,{})
            fields = ['movie_id', 'rating_x2']
            original = pq.ParquetFile(p)
            assert original.num_row_groups == 1
            assert pq.ParquetFile(folder/p.name).read(columns=fields,use_threads=False).equals(
                original.read(columns=fields,use_threads=False))
            observed = measure(log)
            assert observed['objects'] == 1 and not observed['head'] and not observed['whole']
            assert observed['unique'] == observed['size']
            cost[BASE+i] = (observed['get'],observed['size'])
    return cost

def expiry(v):
    """A small file dies at the next compaction. An output lives eight groups."""
    return v+8*STEP if v%STEP == 0 else v+(STEP-v%STEP)

def publication(stops, lengths, ms):
    # Round acknowledgements forward to the next boundary. A flush covers a
    # contiguous prefix. Omit a version only if its successor is also covered.
    end = 0
    count = stale = saved = 0
    while end < len(stops):
        start = end
        if not ms:
            end += 1
        else:
            step = ms*MILLION
            tick = ((stops[start]+step-1)//step)*step
            end = bisect_right(stops,tick,lo=start)
        count += 1
        for v in range(start+1,end+1):
            if expiry(v) <= end:
                stale += 1
                saved += lengths[v-1]
    return dict(uploads=count,omittable=stale,saved=saved,total=sum(lengths),
                retained=sum(lengths)-saved)

def schedule(tag):
    info=read(RESULTS/'stream'/f'{tag}.json',{})
    trace=(RESULTS/'timings'/f'stream-{tag}.csv.gz').read_bytes()
    assert hashlib.sha256(trace).hexdigest()==info['timings_sha256']
    config=info['config']
    assert config['mode'] in ('lease','combine') and config['seconds']==120
    # Only replace completion times. The same versions, arrivals, summary
    # lengths, source rows and column sizes must occur in the same order.
    rows=[(int(r[6]),tuple(map(int,(r[1],r[2],r[7],*r[11:]))))
          for r in csv.reader(io.StringIO(gzip.decompress(trace).decode())) if r[0]=='U']
    stops=[x[0] for x in rows]
    assert len(stops)==config['rate']*config['seconds'] and stops==sorted(stops)
    return stops,[x[1] for x in rows]

def replay(tag, cost, clock=None):
    info = read(RESULTS/'stream'/f'{tag}.json',{})
    config = info['config']
    assert config['mode']=='lease' and config['seconds']==120
    gold = read(WORK/'stream-gold.json',{})
    private = (WORK/f'stream-{tag}.csv').read_bytes()
    assert config['raw_sha256']==hashlib.sha256(private).hexdigest()
    records = list(csv.reader(io.StringIO(private.decode())))
    stops = [int(r[6]) for r in records if r[0]=='U']
    if clock is not None:
        reference,versions=schedule(tag)
        assert reference==stops
        stops,other=schedule(clock)
        assert versions==other
    rounds = (info['checked']-16)//(4*68)
    queries = [r for r in records if r[0]=='Q' and r[7]=='DI' and r[5] in STRATA and 0<=int(r[1])<rounds*68]
    assert Counter(r[5] for r in queries)=={f:rounds*4 for f in STRATA}
    states = snapshots({int(r[3]) for r in queries},gold['parts'])
    out = io.StringIO()
    dest = csv.writer(out,lineterminator='\n')
    for r in queries:
        stamp,visible = int(r[2]),int(r[3])
        active = states[visible][0]
        # Check the replacement rule against an independent snapshot replay.
        expected = [v for v in range(max(-7*STEP,visible-8*STEP),visible+1)
                    if (v>0 or v%STEP==0) and expiry(v)>visible]
        assert expected == [v for v,k in active[BASE:]]
        frame = gold['oracle'][r[4]]['frame']
        assert len(frame)==1
        hits = set(gold['membership'][str(frame[0])])
        # Check the real indexed response. The model pins a little earlier
        # (before seat 1), so it can observe more missing versions.
        assert int(r[9])==sum(1<<j for j,(v,k) in enumerate(active) if v>int(r[8]) or k in hits)
        assert any(k in hits for _,k in active)  # No zero-mask fallback here.
        for ms in INTERVALS:
            tick = stamp if not ms else stamp//(ms*MILLION)*(ms*MILLION)
            prefix = bisect_right(stops,tick)
            assert prefix <= visible
            extras = [k for v,k in active if v>prefix and k not in hits]
            gets = sum(cost[k][0] for k in extras)
            size = sum(cost[k][1] for k in extras)
            dest.writerow([r[1],r[5],ms,len(extras),gets,size])
    return gzip.compress(out.getvalue().encode(),mtime=0)

def aggregate(tag, blob, clock=None):
    info = read(RESULTS/'stream'/f'{tag}.json',{})
    stops,versions=schedule(clock or tag)
    if clock:assert versions==schedule(tag)[1]
    lengths=[v[2] for v in versions]
    samples = {ms:[] for ms in INTERVALS}
    prior = {}
    for group,family,ms,objects,gets,size in csv.reader(io.StringIO(gzip.decompress(blob).decode())):
        row = (int(objects),int(gets),int(size))
        assert 0<=row[0]<=24 and row[1]>=row[0] and (row[0]==0)==(row[1]==row[2]==0)
        seen = prior.setdefault(group,[])
        assert int(ms)==INTERVALS[len(seen)] and (not seen or all(x<=y for x,y in zip(seen[-1],row)))
        seen.append(row)
        samples[int(ms)].append((family,*row))
    runs = {}
    for ms,rows in samples.items():
        assert Counter(r[0] for r in rows)=={k:4*((info['checked']-16)//(4*68)) for k in STRATA}
        def metrics(seq):
            return {k:describe([r[i] for r in seq]) for i,k in enumerate(('files','get','bytes'),1)}
        runs[str(ms)] = dict(publication=publication(stops,lengths,ms),balanced=metrics(rows),
                            bands={k:metrics([r for r in rows if r[0]==k]) for k in STRATA})
    assert all(len(v)==len(INTERVALS) for v in prior.values())
    return dict(queries=len(prior),rate=info['config']['rate'],seconds=info['config']['seconds'],
                sha256=hashlib.sha256(blob).hexdigest(),runs=runs)

def audit():
    published = read(RESULTS/'batch-cost.json',{})
    if not published:return
    # A compaction at event 17 replaces the first sixteen inputs. At
    # 10 ms/event boundaries ten have already left in the first batch.
    example = [i*MILLION for i in range(1,18)]
    for tick,n,kept in [(0,17,17),(10,2,11),(100,1,1)]:
        case = publication(example,[1]*17,tick)
        assert (case['uploads'],case['retained'])==(n,kept)
    assert expiry(17)==153 and expiry(16)==17 and expiry(18)==34
    assert published['metered']==CYCLE and published['get']>=CYCLE and published['size']>0
    for tag in TAGS:
        blob = (RESULTS/'timings'/f'batch-{tag}.csv.gz').read_bytes()
        assert aggregate(tag,blob)==published[tag]
        print(tag,published[tag]['queries'],'pinned queries ×',len(INTERVALS),'publication policies')
    for clock,summary in published.get('other_clocks',{}).items():
        tag='long'+str(summary['rate'])
        blob=(RESULTS/'timings'/f'batch-{clock}.csv.gz').read_bytes()
        assert aggregate(tag,blob,clock)==summary
        ref=(RESULTS/'timings'/f'batch-{tag}.csv.gz').read_bytes()
        def queries(b):
            return [r[:3] for r in csv.reader(io.StringIO(gzip.decompress(b).decode()))]
        assert queries(ref)==queries(blob)
        print(clock,summary['queries'],'fixed queries from',tag)

def run():
    assert __debug__
    cost = meter()
    result = dict(metered=len(cost),get=sum(t[0] for t in cost.values()),size=sum(t[1] for t in cost.values()))
    for tag in TAGS:
        blob = replay(tag,cost)
        result[tag] = aggregate(tag,blob)
        (RESULTS/'timings'/f'batch-{tag}.csv.gz').write_bytes(blob)
        for ms,row in result[tag]['runs'].items():
            w = row['publication']
            print(tag,ms,w['uploads'],w['retained'],*[round(v['mean'],2) for v in row['balanced'].values()])
    for p in sorted((RESULTS/'stream').glob('*.json')):
        c=read(p,{})['config']
        tag='long'+str(c['rate'])
        if tag not in TAGS or tag==p.stem or c['seconds']!=120 or c['mode'] not in ('lease','combine'):continue
        blob=replay(tag,cost,p.stem)
        result.setdefault('other_clocks',{})[p.stem]=aggregate(tag,blob,p.stem)
        (RESULTS/'timings'/f'batch-{p.stem}.csv.gz').write_bytes(blob)
    write(RESULTS/'batch-cost.json',result)
    audit()

if __name__=='__main__':run()
