"""Record one research milestone in the existing private dashboard."""
import argparse
import json
from datetime import datetime, timedelta, timezone
from common import WORK,RESULT,live,read,write
from statistics import median
from math import ceil
from protocol_audit import (bursts,continuous,handoffs,manifests,rollup,slots,
                            catalog_ack,cold_inventory,competing_drafts,guard as check_guard,scale_change,
                            layout_costs,movie_checks,shape,stored_change)

STAGES=[
    ('Publish','Two readers follow live commits','Missed events, failed uploads and old snapshots'),
    ('Stage','Prepare the index while writing Parquet','Measure time added to the producer and saved after commit'),
    ('SQL','Let ZeroDuck choose the ranges','Use the bound SQL predicate and account for missing coverage'),
    ('Workers','Share the build across workers','Measure sustained throughput, restarts and backlog'),
    ('Scale','Serve widely scattered matches','Stay within the single-reader request and memory budgets'),
]

def visibility(*,archived=False):
    fresh=read(RESULT/'live-stage-large.json',None)
    repeated=read(RESULT/'live-stage-trials.json',None)
    if not repeated and not archived:repeated=read(WORK/'stage-trials-1.json',None)
    if not fresh or not repeated:return None
    return live.repeat_metrics(repeated,fresh['commit_to_ready_ns']/1e9)


def paired_rows(data):
    """Only publish a pair after both handoffs have returned their checks."""
    rows=[]
    if not data or data.get('ordering')!='paired':return rows
    samples=data['trials']
    for i in range(0,len(samples)-1,2):
        a,b=samples[i:i+2]
        if any('error' in r or len(r.get('sql',[]))!=2 for r in (a,b)):break
        if (a['overlap'],b['overlap'])!=((False,True) if i%4==0 else (True,False)):
            raise ValueError('unmatched discovery pair')
        serial,parallel=(b,a) if a['overlap'] else (a,b)
        rows.append([round(r['visible_ns']/1e9,5) for r in (serial,parallel)])
    return rows


def producer_rows(data):
    """One point per completed control + rewrite. Never mix the two campaigns."""
    rows=[]
    if not data:return rows
    for i,(staged,control) in enumerate(zip(data['trials'],data['controls'])):
        if 'error' in staged or 'error' in control:break
        if (staged['sequence']-control['sequence']!=(2 if i%2==0 else -2)
                or len(staged['sql'])!=2 or len(staged['readers'])!=2):
            raise ValueError('incomplete or out-of-order producer pair')
        a,b=control['producer_ns'],staged['producer_ns']
        item=dict(control=a/1e9,staged=b/1e9,change=100*(b/a-1),ready=staged['visible_ns']/1e9)
        if 'pipeline' in staged:
            item.update(wait=staged['pipeline']['capture_wait_ns']/1e9,
                        draft=staged['draft_ns']/1e9,background=staged['capture_ns']/1e9)
        rows.append(item)
    return rows


def slot_rows(data):
    """Compare complete balanced triples only, even during a running study."""
    if not data:return None
    n=len(data["builds"])//3
    if not n:return None
    rows=data["builds"][:3*n]
    proof=read(RESULT/"worker-fixed.json",{})["builds"][0]["proof"]
    if (not 1<=n<=6 or data["source"]!="R2" or
            "".join(x["mode"] for x in rows)!="".join(data["orders"][:n]) or
            any(x["proof"]!=proof or x["requests"]["peak"]>16 or
                x["requests"]["calls"]!={"head":45,"footer":45,"dictionary":1439}
                for x in rows)):
        raise ValueError("slot comparison did not cover equivalent work")
    result=[]
    for key in "ABC":
        items=[x for x in rows if x["mode"]==key]
        elapsed=sum(x["elapsed_ns"] for x in items)
        build=sum(x["build"]["ns"] for x in items)
        service=sum(sum(x["requests"]["ns"].values()) for x in items)
        if len(items)!=n or not 0<service<=build*16:raise ValueError("request timing")
        result.append(dict(active=service/build,call_ms=service/n/1529e6,job_s=elapsed/n/1e9))
    return dict(rounds=n,rows=result)


def read_summary(name):
    raw=read(RESULT/name,None)
    if not raw or not raw.get('finished'):return None
    def row(values):
        return [round(values['ms'][p],2) for p in ('p50','p95')]+[
            int(values[k]['p50']) for k in ('GET','HEAD','rx','data_bytes','index_gets')]
    return dict(n=raw['iterations'],rows={k:{e:row(m) for e,m in modes.items()}
                for k,modes in raw['warm'].items()})


def network_layouts():
    docs=[read(RESULT/(name+'.json'),None) for name in
          ('change-r2','regional-r2','flat-replay-r2','split-replay-r2')]
    if all(d and d.get('finished') for d in docs):return layout_costs(*docs)


def evidence_tables():
    """Send only aggregate numbers and labels to the dashboard."""
    def report(name):
        d=read(RESULT/(name+'.json'),None)
        return d if d and d.get('finished') else None
    def dist(samples):
        vals=sorted(samples)
        return [f'{median(vals):.2f}',f'{vals[ceil(.95*len(vals))-1]:.2f}']
    def cost(rows):
        # Proportional operation rates kept fixed for comparability with the
        # other R2 experiments. This is an estimate, not a bucket invoice.
        return (sum(r.get('GET',0)+r.get('HEAD',0) for r in rows)*.36+
                sum(r.get('PUT',0) for r in rows)*4.50)/1e6
    tables=[]
    def group(title,head,rows,notes):
        tables.append(dict(title=title,head=head,rows=rows,notes=notes))
    # Show the result of each comparison only after its independent checks.
    mix=network_layouts()
    if mix:
        rows=[]
        timing=[]
        for pair in mix:
            for kind,label in [('flat','One'),('split','Split')]:
                arm=pair[kind]
                name=f"{pair['regions']} · {label}"
                rows.append([name,f"{arm['update']/1e6:.2f}",f"{arm['cold']/1e6:.2f}",
                             f"{arm['update_usd']*1e6:.2f}"])
                timing.append([name,f"{arm['seconds'][0]:.2f}",f"{arm['seconds'][1]:.2f}",
                               f"{arm['gets']}/{arm['heads']}/{arm['puts']}"])
        group('What did splitting the directory cost on R2?',['Regions','Job MB','Cold MB','$/M jobs'],rows,[
            'One directory vs split. The update replaces eight files in one region or eight regions. Job MB includes reads, confirmation and uploads. Cold MB is a separate search with 512 matches. Bytes repeated exactly.',
            'The last column projects the cost of requests for a million identical updates. Both layouts verified every pre-existing object with HEAD on replay. Excludes storage and search cost.'])
        group('Do the time savings repeat?',['Regions','First s','Again s','G/H/P'],timing,[
            'One and Split use the same source files and new locations. The replay counts each GET, HEAD check and PUT attempt. Update times exclude the 14 lookup checks per layout in each round.',
            'Both rounds measured identical transfers but the winner changed for eight regions. Timing one network path twice gives no general speed ranking.'])
    movie=report('regional-movielens')
    if movie:
        movie_checks(movie,regional=True)
        rows=[[f"{c['hits']:,}",str(c['groups']),f"{c['selected']['volume']/1e6:.2f}",
               str(c['native_repeat']['index_gets'])] for c in movie['cases']]
        group('MovieLens · split directory and real SQL',['Matches','Groups','Data MB','Warm GETs'],rows,[
            'Local check on 32,000,204 ratings. A projected scan read 89.62 MB. Both engines agreed with the source arrays in all five cases. The last column counts extra index reads for a repeated native query.',
            'We forced the split layout and checked every candidate group. For the most popular movie, every group contained a hit.'])
    shapes=report('shape-r2')
    if shapes:
        measurements=shape(shapes,report('inventory-r2'))
        rows=[]
        for label,name in (('Before','before'),('After','after')):
            r=measurements[name]
            rows.append([label,str(r['files']),f"{r['bytes_per_file']:.1f}",f"{r['scratch_limit_tb']:.1f}"])
        group('What fits on the first build?',['Rewrite','Files','B / file','TB est.'],rows,[
            'The same 1.35 billion rows on R2. We wrote the exact file descriptions to local disk, then repeated with one byte too little and verified a clean stop.',
            'TB estimates repeat that data layout until the 256 MiB scratch budget fills. They exclude other limits and depend on file size, paths and row groups.',
            'Eight read requests, 266,345 bytes of metadata, zero Parquet reads or uploads in this check.'])
    change=report('change-r2')
    if change:
        checked=stored_change(change)
        rows=[]
        for label,item in zip(('Together','Scattered'),checked['updates'],strict=True):
            io=item['io']
            rows.append([label,f"{item['seconds']:.2f}",f"{io['GET']} / {io['PUT']}",
                         f"{io['rx']/1e6:.2f} / {io['tx']/1e6:.2f}"])
        group('Eight replacements on private R2',['Placement','Seconds','GET / PUT','MB in / out'],rows,[
              'One run per layout. Real index traffic on a synthetic directory of 1,953,125 files. No Parquet transfers. The clock runs from opening the old root to storing the new index object.',
              'All 14 lookup checks passed, including a lagging reader and an earlier version. The two clocks exclude verification and do not measure an Iceberg commit.',
              f"Setup and verification included, the test used {checked['total']['GET']:,} GETs and {checked['total']['PUT']} PUTs. The operation estimate is ${checked['operations_usd']:.6f}."])
    results=[]
    for tag,place in [('compactors-local','Local'),('compactors-r2','R2')]:
        trial=report(tag)
        if not trial:continue
        checks=competing_drafts(trial,local=place=='Local')
        results.append([place,'1 of 2',str(checks['rebuilt']),str(checks['comparisons'])])
    if results:
        group('Which compactor can publish?',['Table','Winner','Rebuilt','SQL cases'],results,[
            'Two valid rewrites of eight rows put key 7 in different groups. Both producers lost the response to their catalog write. Only the catalog can tell the publisher which file won.',
            'We sent the genuine losing draft first. The publisher rejected it and rebuilt the right file. For each query we compared full scans, the two shared index paths and the ZeroLang planner while waiting, after publication, on the old version and on a warm repeat.'])
    results=[]
    for tag,place in [('catalog-local','Local'),('catalog-r2','R2')]:
        trial=report(tag)
        if not trial:continue
        checked=catalog_ack(trial,local=place=='Local')
        results.append([place,str(checked['versions']),'3 / 3',str(checked['comparisons'])+' / 14'])
    if results:
        group('What if the commit reply disappears?',['Store','Versions','Replies lost','SQL cases'],results,[
            'A response was deliberately lost after each of three real writes. The client made one conditional attempt and one read to check the outcome each time.',
            'When another writer went first, the append was absent. When it went second, the append was present. Neither outcome justified replaying the append. Both engines checked rows across all five versions.'])
    results=[]
    for tag,place in [('inventory-local','Local'),('inventory-r2','R2')]:
        trial=report(tag)
        if not trial:continue
        checks=cold_inventory(trial,local=place=='Local')
        for arm,label in [('all','all'),('pruned','live')]:
            v=checks[arm]
            results.append([place+' · '+label,str(v['logical']),f"{v['seconds']['p50']:.3f}",
                            f"{v['traffic']['rx']/4e6:.2f}"])
    if results:
        group('Opening a table without an index',['Lists','GETs','p50 s','Avg MB'],results,[
            'Four pairs. Each starts with the table pointer. All opens every file list. Live skips older lists with no active files. GETs count logical reads per load. Bytes include retries.',
            'This measures the cost of finding the live files. It excludes Parquet reads, index creation and SQL. We checked every proposed omission against its entries and compared the result with the table scan planner.'])
    remote=report('early-bursts-r2')
    joined=[]
    for raw,where in [(report('early-bursts-local'),'Local'),(remote,'R2')]:
        if not raw:continue
        summary=bursts(raw,local=where=='Local')
        for key,name in [('ordinary','plain'),('joined','shared')]:
            d=summary[key]
            batches=d['requests']['n']
            io=d['traffic']
            joined.append([where+' · '+name,f"{d['requests']['p50']:g}",f"{io['rx']/batches/1e6:.2f}",
                           f"{d['finished_ms']['p50']:.0f}"])
    if joined:
        notes=['Each burst issues ten statements before publication on two reader processes. Only identical, overlapping metadata downloads may be shared within a reader. All ten statements read their own rows.',
               'Median GET + HEAD count per burst, mean total MB per burst and median SQL completion in ms from commit. Local uses the small sample. R2 uses the 3.60 GB rewrite. Compare modes within one location.']
        if remote:
            a,b=summary['ordinary'],summary['joined']
            notes.extend([f"Each R2 mode has {a['requests']['n']} bursts. The two reader VMs share a link. Median wait fell from {a['waited_ms']['p50']:.0f} to {b['waited_ms']['p50']:.0f} ms." if a['waited_ms']['p50']>b['waited_ms']['p50'] else
                          f"Each R2 mode has {a['requests']['n']} bursts. The two reader VMs share a link. Median wait was {a['waited_ms']['p50']:.0f} ms plain and {b['waited_ms']['p50']:.0f} ms shared.",
                          f"Reader operations per 1,000 bursts at the study rates cost about ${a['operations_usd']*1000/a['requests']['n']:.3f} plain and ${b['operations_usd']*1000/b['requests']['n']:.3f} shared."])
        group('Can ten searches share a download?',['Transport','Calls','MB','Done ms'],joined,notes)
    if remote:
        rows=[]
        for i,t in enumerate(remote['trials']):
            qs=[q for d in t['readers'] for q in d['queries']]
            io=rollup(*(d['traffic'] for d in t['readers']))
            label='shared' if t['share_metadata'] else 'plain'
            rows.append([f"{i+1} · {label}",f"{io['GET']} / {io['HEAD']}",f"{median(x['waited_ns'] for x in qs)/1e6:.0f}",f"{max(x['done_ns'] for x in qs)/1e6:.0f}"])
        n=summary['covered']
        forecast=max(summary[k]['worst_projection'] for k in ('ordinary','joined'))
        group('Searches during the R2 handoff',['Burst','GET / H','Wait ms','Last ms'],rows,[
            f"{n} of {n} SQL answers matched. Each row covers ten queries. H means HEAD. Wait is the median explicit pause. Last includes table admission through the final SQL answer.",
            f"With 990 modeled covered searches and ten measured early arrivals, the worst projection was {forecast/1e9:.2f} GB of Parquet versus {summary['immediate']/1e9:.2f} GB with immediate fallback. Every search stayed within the 8 MiB safety limit. A refusal would count as a failure."])
    comparison=report('overlap-r2')
    if comparison:
        analysis=handoffs(comparison,24,0,paired=True)
        rows=[]
        for flag,name in [('serial','Serial'),('overlap','Parallel')]:
            arm=analysis['arms'][flag]
            rows.append([name,f"{arm['p50']:.2f}",f"{arm['p95']:.2f}",f"{arm['met']} / {arm['n']}"])
        group('What can happen in parallel?',['Discovery','p50 s','p95 s','≤ 3 s'],rows,[
            f"Parallel was faster in {analysis['wins']} of 12 adjacent pairs. The median paired reduction was {analysis['paired_reduction_pct']:.1f}%. The p95 is the slowest observation in each mode.",
            '24 new commits on R2, alternating order across pairs. Both modes verify the same already closed files. This is separate from the original 30 full rewrites.'])
    baseline,revision=report('live-stage-trials'),report('producer-recheck')
    if baseline:
        rows=[]
        effects=[]
        for data,what in [(baseline,'Original'),(revision,'Revised')]:
            if not data:continue
            shifts=[]
            for i,(a,b) in enumerate(zip(data['trials'],data['controls'])):
                shift=100*(a['producer_ns']/b['producer_ns']-1)
                shifts.append(shift)
                rows.append([what+' '+str(i+1),f"{b['producer_ns']/1e9:.1f}",f"{a['producer_ns']/1e9:.1f}",f"{shift:+.1f}%"])
            effects.append(what+' median '+f"{median(shifts):+.2f}%")
        group('How much time does the producer add?',['Pair','Off · s','On · s','Δ time'],rows,[
            ' · '.join(effects)+'. Target below +5%. Each version alternates which job runs first. Compare members of a pair on the same host.',
            'Each job rewrites and checks all rows, verifies the identical remote files by HEAD and commits the table. The revised pipeline computes the file name once while keeping independent content checks.'])
        if revision:
            checked=handoffs(revision,6,6)
            parts=checked["producer_parts_s"]
            detail=[]
            for k,label in [('reading','Input'),('encoding','Encode'),('reference','Check rows'),
                            ('upload_wait','File wait'),('capture_wait','Index wait'),
                            ('other','Other'),('draft','Index draft'),('commit','Commit'),('elapsed','Overall')]:
                detail.append([label,f"{parts['control'][k]:.2f}",f"{parts['stage'][k]:.2f}",
                               f"{median(checked['paired_parts_s'][k]):+.2f}"])
            loo=checked['without_one_pair']
            group('Where did the writer spend time?',['Seconds','Off','On','Paired Δ'],detail,[
                'Medians over six pairs. Only time the producer spent waiting for the background tasks counts as a wait. Commit excludes draft preparation. The median differences need not add up to the median total.',
                f"Capturing the index took {parts['stage']['capture']:.2f} s in the background. Removing any one pair puts the median overall overhead between {min(loo):+.2f}% and {max(loo):+.2f}%."])
        summary=handoffs(baseline,30,5,original=True)
        ops=[]
        for name,kind in [('Producer','producer'),('Staging','stage'),('Publisher','publisher'),('Both readers','discovery')]:
            io=summary[kind]
            ops.append([name,f"{io['GET']+io['HEAD']:,}",f"{io['PUT']:,}",f"{(io['rx']+io['tx'])/1e6:.2f}"])
        group('What did 30 updates transfer?',['Role','Reads','Writes','MB'],ops,[
            'GET plus HEAD and PUT attempts, with incoming and outgoing payloads. Includes retries. Excludes setup, resets, matched controls and subsequent SQL statements. No fresh remote Parquet uploads in these repeats.',
            f"The 30 post-commit handoffs alone cost about ${summary['handoff_operations_usd']:.6f} in operations at the study rates. All estimates use $0.36 per million reads and $4.50 per million writes before allowances and storage."])
        additional=[]
        for label,bucket in (('35 resets','resets'),('5 controls','controls'),('SQL checks','validation_sql')):
            io=summary[bucket]
            additional.append([label,f"{io['GET']+io['HEAD']:,}",f"{io['PUT']:,}",f"{(io['rx']+io['tx'])/1e6:.2f}"])
        group('What did repeating the test cost?',['Extra','Reads','Writes','MB'],additional,[
            'Additional recorded work outside the 30 timed handoffs. A reset restores the old files before each staged job and control. The two readers also run both SQL engines on the selected group after the timer stops.',
            f"These steps added approximately ${summary['additional_operations_usd']:.5f} in operations at the study rates. Setup, warmups and storage are separate. A live table would not need the test resets."])
        group('Why did later commits read more?',['Rewrite','Writer','Publisher','Wait s'],[
            [str(i+1),str(summary['metadata_gets']['producer'][i]),str(summary['metadata_gets']['publisher'][i]),
             f"{baseline['trials'][i]['visible_ns']/1e9:.2f}"] for i in (0,9,17,24,29)],[
            'Metadata GETs before and after the commit on the same large table. Wait ends when both readers confirm the lookup. Old lists of retired files accumulated during the repeated rewrites and resets.',
            f"Both follow-up SQL comparisons finished within three seconds on {summary['sql_by_3s']} of 30 commits. Their median finish time was {summary['sql_s']['p50']:.2f} s. The three-second target measures visibility before these checks."])
    history=[]
    for name,place in [('manifest-local','Local'),('manifest-r2','R2')]:
        raw=report(name)
        if not raw:continue
        summary=manifests(raw,local=place=='Local',sql=place=='R2')
        for key,arm in [('usual','all'),('trim','live')]:
            u=summary[key]
            history.append([place+' · '+arm,str(u['last_gets']),str(u['metadata']['GET']),
                            f"{u['tail_ms']['p50']:.0f}"])
    if history:
        group('Keep history without rereading it',['Lists','Last','Total','Last 6 ms'],history,[
            '12 pairs of metadata commits on two small tables. Last and Total count metadata GETs on commit 12 and across all 12. The last column shows median commit time for the final six in each mode.',
            'All carries previous retirement records. Live keeps the latest changes and all live files. Every old pin and the changes from each to the latest were checked. These are separate tables from the large compaction study.'])
    follow=[]
    for name,place in [('manifest-sql-local','Local'),('manifest-r2','R2')]:
        raw=report(name)
        if not raw:continue
        data=manifests(raw,local=place=='Local',sql=True)
        for key,arm in [('usual','all'),('trim','live')]:
            measure=data[key]
            follow.append([place+' · '+arm,'13','12',str(measure['cases'])+' / 10'])
    if follow:
        group('Do the results point to the right files?',['Lists','Pins','Changes','SQL cases'],follow,[
            'The rewrite moves rows but keeps their values. The same count of six and sum of 491 could hide a stale index. We check the exact file and group for every hit.',
            'Each table tested a hit and a miss with an old index, after catch-up, warm, at the original version and with a separate index built from scratch. Both scans, both shared paths and native ZeroDuck must agree.'])
    large=read_summary('prepared-large.json')
    fresh=report('live-stage-large')
    if large and fresh:
        row=large['rows']['rare']
        allrows=[[name,f'{ms:.1f}',f'{p95:.1f}',f'{get+head} · {rx/1e6:.2f}']
                 for name,(ms,p95,get,head,rx,_,_) in row.items()]
        control=fresh['control']['scan']
        group('Read one group from 3.60 GB on R2',['Prepared','p50 ms','p95 ms','GET · MB'],allrows,[
            '12 repeats. Each reader has its plan and still reads the matching data. Zero additional index GETs. The two shared paths use one common transfer.',
            f"The separate full scan checked both engines. It fetched {control['volume']/1e9:.2f} GB in {control['gets']} data requests. It was measured once."])
    head=read_summary('prepared-head.json')
    if head and large:
        pin=report('prepared-head')
        values=[]
        for name,row in head['rows']['rare'].items():
            values.append([name,f"{large['rows']['rare'][name][0]:.1f}",f"{row[0]:.1f}",str(row[6])])
        group('Does a long table history slow down reads?',['Prepared','Old ms','New ms','Extra GET'],values,[
            f"Median times for the same hit on versions 2 and {pin['sequence']}. Each had 12 warm repeats. Extra GET counts index requests per repeat. All three paths read the same 2.52 MB data range.",
            'Both root lookups together need four reads including the table pointer and metadata. The old and new measurements were made at different times. Network and host load can change the latency.'])
    for tag,label in [('read-protocol','First'),('read-final','Repeat')]:
        guard=read(RESULT/(tag+'.json'),None)
        if not guard:continue
        check_guard(guard)
        rows=[]
        for q in guard['gate']['tests']:
            name=q['name'].replace(' Z',' · ZeroDuck').replace(' D',' · DuckDB')
            rows.append([name,f"{q['shift']:+.1f}%",f"{q['change']:+.3f}",'Review' if q['investigate'] else 'OK'])
        group(label+' check · did the fast paths stay fast?',['Local path','Paired','Δ ms','Gate'],rows,[
            '1,296 SQL answers. Each block runs the original reader twice and the default guarded path once, in balanced order. All selected volumes and answers agreed.',
            'Investigate if paired median time rises by over 5% and more than 0.05 ms for planning or 1 ms for SQL. A separate diagnostic disabled temporary-file reuse and was slower.'])
    workers=report('worker-fixed')
    local=report('worker-local')
    if workers and local:
        rows=[]
        for d,kind in [(workers,'R2'),(local,'Local')]:
            for n,v in d['summary'].items():
                runs=[x for x in d['builds'] if x['n']==int(n)]
                rows.append([f'{kind} × {n}',*dist([x['elapsed_ns']/1e9 for x in runs]),f"{v['throughput']:.1f}"])
        io=workers['builds'][0]['traffic']
        notes=['Three builds per cell. p95 is the slowest run. Each job rebuilds all 1,439 groups from the same 45 files. Includes in-memory publication and probes. The R2 runs share a 16-request ceiling.',
               f"Each remote pass used 1,484 GETs and 45 HEADs for 92.91 MB of payload. About ${1000*cost(io.values()):.2f} per 1,000 jobs at our reference operation rates. The local input replay makes no R2 requests."]
        group('How much do more workers help?',['Workers','p50 s','p95 s','Groups/s'],rows,notes)
    stream=report('worker-continuous-r2')
    if stream and workers:
        sustained=continuous(stream,workers['builds'][0]['proof'])
        results=[[str(i+1),str(r['workers']),f"{r['ns']/1e9:.1f}",f"{sustained['blocks'][i]:.1f}"]
                 for i,r in enumerate(stream['blocks'])]
        group('Do workers keep up without breaks?',['Block','Workers','Total s','Groups/s'],results,[
            f"Across six full builds per mode, one worker processed {sustained['throughput']['1']:.1f} groups/s and four processed {sustained['throughput']['4']:.1f}. The measured ratio was {sustained['speedup']:.2f}× against a 2× goal.",
            'Each block contains three complete jobs without a break. All worker counts shared the same 16-request limit, network and final validation. This is a short load test on R2 with in-memory publication.'])
        upload=report('live-stage-large')
        if upload:
            writer=upload['producer_ns']/1e9
            rebuild=upload['output_groups']/sustained['throughput']['4']
            targets=[[f"{s} s",f"{upload['output_bytes']/s/1e6:.1f}",f"{writer/s:.1f}×",f"{rebuild/s:.2f}×"]
                     for s in [60,30,10]]
            group('Could one node keep up with 3.60 GB jobs?',['Every','Need MB/s','Rewrite','Rebuild'],targets,[
                'These are separate workloads. Each ratio divides the observed time by the proposed interval. Above 1×, even an empty queue would start to fall behind if every job took that long.',
                f"Rewrite uses the one fresh upload, including encoding, verification and staging ({writer:.1f} s). Rebuild starts with the files already in R2, using the four-worker average ({rebuild:.2f} s) from the back-to-back test. It includes in-memory publication and probes.",
                'This is a capacity estimate. The short burst test below measures arrivals. The post-commit lookup target starts after the rewrite.'])
    for tag,place in [('worker-slots-local','Local'),('worker-slots-r2','Private R2')]:
        sample=report(tag)
        if not sample or not workers:continue
        rates=slots(sample,workers["builds"][0]["proof"],local=place=='Local')
        rows=[]
        for key,label in [('one','One'),('fixed','Four · fixed'),('shared','Four · shared')]:
            b=rates['modes'][key]
            rows.append([label,f"{b['mean_occupied']:.1f}",f"{b['seconds']['p50']:.2f}",f"{b['throughput']:.1f}"])
        io=rates['traffic']
        extra=rates['modes']['shared']['optimistic_saving_pct']
        group(place+' · can workers share slots?',['Workers','Busy','p50 s','Groups/s'],rows,[
            'Busy counts average requests in flight during the worker phase, out of 16 available. Groups/s includes all six jobs per layout, merging, verification and probes. Each round ran the three layouts in a different order.',
            f"Sharing slots won {rates['wins']} of six rounds against four fixed queues. Median time saved was {rates['paired_reduction_pct']:.1f}%. Overall throughput versus one worker was {rates['fixed']:.2f}× fixed and {rates['speedup']:.2f}× shared.",
            f"The 18 jobs used {io['GET']+io['HEAD']:,} reads and {io['rx']/1e9:.3f} GB, including {io['retries']} retries. Every job verified the same 1,439 groups."])
        if place=='Private R2':
            tables[-1]['notes'].append(f"Filling every idle slot could save at most another {extra:.1f}% of elapsed time in the shared run if durations stayed fixed and all processing overlapped the downloads.")
    for tag,place in [('worker-blocks-local','Local'),('worker-blocks-r2','R2')]:
        items=report(tag)
        if not items or not workers:continue
        result=slots(items,workers['builds'][0]['proof'],blocks=True,local=place=='Local')
        names={"A":"One","B":"Fixed","C":"Shared"}
        rows=[]
        for i,b in enumerate(items["blocks"],1):
            seconds=b["ns"]/1e9
            rows.append([str(i),names[b["mode"]],f"{seconds:.1f}",f"{b['groups']/seconds:.1f}"])
        rates=result["modes"]
        t=lambda k:rates[k]["block_throughput"]
        notes=["Three jobs in a row in each block. One means a single worker. Fixed and shared each use four workers. All three have 16 request slots. A block includes both searches at the end of every job.",
               f"Total throughput in groups/s was {t('one'):.1f} for one worker, {t('fixed'):.1f} for four fixed and {t('shared'):.1f} for four sharing. Shared reached {result['speedup']:.2f}× the single worker.",
               f"Time saved by sharing in each pair was {result['pairs'][0]:+.1f}% and {result['pairs'][1]:+.1f}%. Combined saving {result['reduction_pct']:+.1f}%. The rule required a win in both directions and at least 5% overall."]
        if place=='R2':
            io=result["traffic"]
            notes.append(f"{io['GET']+io['HEAD']:,} read attempts for {io['rx']/1e9:.3f} GB, including {io['retries']} retries. Both probes and the membership digest passed on all 18 jobs. This is a separate study from the first continuous test.")
        group(place+' · does sharing help back to back?',['Block','Mode','Total s','Groups/s'],rows,notes)
        if place=='R2':
            profile=result['blocks']
            rows=[]
            for idx in (1,2,3,4):
                info=profile[idx]
                rows.append([str(idx+1)+' · '+names[items['blocks'][idx]['mode']],f"{info['active']:.1f}",
                             f"{info['mean_ms']:.1f}",f"{info['other_s']:.2f}"])
            group('Why did the order matter?',['Block','Active','Call ms','Other s'],rows,[
                'Active is average calls in flight out of 16. Call measures one request inside the adapter. Other is total block time outside the worker phase. All blocks issued 4,587 logical reads.',
                f"At the measured occupancy and other work, calls in the two shared blocks would need to average below {profile[2]['break_even_ms']:.1f} ms and {profile[3]['break_even_ms']:.1f} ms to beat their fixed partners. That arithmetic helps explain this run. It cannot identify why a request slowed down."])
    waves=[]
    volume=[]
    for name,kind in [('worker-arrivals','Local'),('worker-arrivals-r2','R2')]:
        samples=report(name)
        if not samples:continue
        for run in samples['load']:
            pace=str(run['interval_s'])+' s' if run['interval_s'] else 'burst'
            waves.append([kind+' · '+pace,str(len(run['completed']))+'/'+str(run['offered']),
                          str(max(run['queue'])),f"{run['max_lag_s']:.1f}"])
            if kind=='R2':
                io=run['io']
                volume.append([pace,f"{io['GET']+io['HEAD']:,}",f"{io['rx']/1e6:.1f}",f"{max(run['dispatch_delay_ns'])/1e6:.0f}"])
    if waves:
        group('What happens when changes pile up?',['Spacing','Done','Busy','Max lag s'],waves,[
            'Four workers on one job. Busy is the most unfinished jobs seen when another arrived. At three, the next job gets a visible refusal. Lag includes queue time.',
            'These are short arrival tests on the same 3.60 GB of prepared inputs. Each accepted job rebuilds all postings. This excludes the original file rewrite and a new catalog commit.'])
    if volume:
        group('How much did the queue read on R2?',['Spacing','Calls','MB','Late ms'],volume,[
            'Calls count all GETs and HEADs. Late shows the largest delay between the planned and actual job submission. Queue lag above includes that delay. A refusal schedules no file downloads.',
            'Each admitted job reindexes 3.60 GB by reading about 93 MB. Setup, the first reference build and later validation queries are separate.'])
    scale=report('lists-embedded')
    if scale:
        rows=[]
        for k,label in [(-3,'1 partition'),(-2,'8 partitions'),(-1,'512 scattered'),(-4,'Missing key')]:
            trials=[a for a in scale['cases'] if a['key']==k and a['mode']=='auto']
            rows.append([label,*dist([a['ns']/1e9 for a in trials]),str(trials[0]['io']['GET'])+' · '+f"{trials[0]['io']['rx']/1e6:.2f}"])
        extra=scale['embedded_bytes']
        group('Same 512 hits, different locations',['Cold index','p50 s','p95 s','GET · MB'],rows,[
            f"Synthetic catalog on private R2. Each row has three cold runs. No Parquet was read. Smaller lists add {extra} bytes to the directory, with zero extra requests for localized searches.",
            'Each run repeated its search 12 times with no more index GETs. The previous eight-partition path made 222 more GETs across 12 repeats. A broad request still stops explicitly at the inventory limit.',
            f"Creating the optional lookup layer used {scale['build']['io']['rx']/1e6:.1f} MB of index reads and {scale['build']['io']['tx']/1e6:.1f} MB of writes. Scattered reads cost about ${512*.36/1000:.2f} per 1,000 queries for GETs alone."])
    sensitivity=report('lists-sweep')
    if sensitivity:
        rows=[]
        for tag,row in sorted(sensitivity['summary'].items(),reverse=True):
            items=[x for x in sensitivity['cases'] if str(x['target'])+'/'+str(x['fan'])==tag]
            rows.append([tag.replace('/',' · '),*dist([x['ns']/1e9 for x in items]),f"{row['rx']/1e6:.2f}"])
        group('How many requests should overlap?',['GET · fan','p50 s','p95 s','MB'],rows,[
            'Fan is the maximum number of simultaneous list downloads. Same synthetic directory on R2, three cold trials per setting, supplied list reference. Fewer GETs may fetch unwanted bytes between matches.'])
    early=remote['trials'][0] if remote else None
    if early:
        rows=[]
        for i,d in enumerate(early['readers']):
            for j,q in enumerate(d['queries']):
                rows.append([f"{'AB'[i]} · {j+1}",f"{q['waited_ns']/1e6:.1f}",f"{q['done_ns']/1e6:.0f}",f"{q['data_bytes']/1e6:.2f}"])
        pr=early['projection']
        group('First R2 burst · all ten searches',['Reader','Wait ms','Done ms','MB'],rows,[
            f"Two VMs shared one link. Wait is the explicit pause before rechecking. Done includes catalog admission, planning, transfer and SQL after the commit. {early['covered']} of 10 used the new index.",
            f"Measured payload for ten early arrivals was {pr['observed_early_bytes']/1e6:.2f} MB. Adding 990 modeled covered searches gives {pr['with_wait']/1e9:.2f} GB versus {pr['immediate']/1e9:.2f} GB with immediate fallback. This test rejects any single data plan over 8 MiB."])
    return tables


def growth():
    """Only complete, independently checked updates are selectable."""
    result=[]
    for profile in ('edge','large','double','quad'):
        regional=profile=='quad'
        name='regional' if regional else 'change'
        report=read(RESULT/f'{name}-{profile}.json',None)
        if not report or not report.get('finished'):continue
        item=scale_change(report,profile,regional=regional)
        item.update(partitions=report['partitions'],scratch=report['spill']['limit'],regional=regional)
        if item.get('refused'):
            item.pop('io')
        else:
            q=next(p for p in report['probes'] if p['key']==-5)
            row=next(p for p in report['probes'] if p['key']==-1)
            def cold(probe):
                return dict(groups=probe['expected'],gets=probe['cold']['GET'],rx=probe['cold']['rx'],
                            refused=probe.get('refused'))
            item.update(fixed=cold(q),distributed=cold(row))
            if len(report['updates'])>3:
                last=report['updates'][-1]
                item.update(across=cold(next(p for p in last['probes'] if p['key']==-5)))
            if regional:
                item.update(narrower=cold(next(p for p in report['probes'] if p['key']==-6)),
                            after_narrower=cold(next(p for p in last['probes'] if p['key']==-6)),
                            flat_refused=report['flat_control'].get('refused'),
                            region_bytes=report['initial']['lists']['region_bytes'])
        result.append(item)
    return result


def populate(track,*,archived=False):
    """Regenerate the measurements independently of the narrative and log."""
    track['tables']=evidence_tables()
    track['growth']=growth()
    mix=network_layouts()
    if mix:track['layouts']=mix
    shapes=read(RESULT/'shape-r2.json',None)
    if shapes and shapes.get('finished'):
        track['shapes']=shape(shapes,read(RESULT/'inventory-r2.json',None))
    remote_change=read(RESULT/'change-r2.json',None)
    if remote_change and remote_change.get('finished'):
        track['placement']=[dict(seconds=u['seconds'],rx=u['io']['rx'],tx=u['io']['tx'])
                            for u in stored_change(remote_change)['updates']]
    stats=visibility(archived=archived)
    if stats:track['visibility']=stats
    # Keep the original live chart stable when measuring later variants.
    original=read(RESULT/'live-stage-trials.json',None)
    if original and original.get('finished'):
        track['receipts']=[[round(t['producer_ns']/1e9,3),round(t['publish_ns']/1e9,4),
                            round(max(r['elapsed'] for r in t['sql'])/1e9,4)]
                           for t in original['trials']]
    comparison=read(RESULT/'overlap-r2.json',None)
    if not comparison and not archived:comparison=read(WORK/'overlap-r2-1.json',None)
    if comparison:
        track['parallel']=paired_rows(comparison)
    revision=read(RESULT/'producer-recheck.json',None)
    current=revision if archived else revision or read(WORK/'producer-recheck-1.json',None)
    recent=producer_rows(current)
    track['costPairs']=[producer_rows(original),recent]
    if track.get('story')=='producer' and recent:
        effect=median(x['change'] for x in recent)
        elapsed=median(x['wait'] for x in recent)
        track['results']=[[f"{len(recent)} / 6","Matched pairs","Shared file name"],
                          [f"{effect:+.1f}%","Median change","Target under +5%"],
                          [f"{elapsed:.2f} s","Writer blocked","Median capture wait"]]
    if revision and revision.get('finished'):
        revised=handoffs(revision,6,6)
        track['revision']=dict(pairs=len(revised['overheads_pct']),overhead=revised['median_overhead_pct'])
    schedule=read(RESULT/'worker-slots-r2.json',None)
    if not schedule and not archived:schedule=read(WORK/'worker-slots-r2-1.json',None)
    sample=slot_rows(schedule)
    if sample:track['slots']=sample
    measured=read_summary('native-r2.json')
    if measured:track['matched']=measured
    prepared=read_summary('prepared-r2.json')
    if prepared:track['prepared']=prepared
    return stats


def check_saved(status):
    """Read only the bundled archive. A local scratch directory can be stale."""
    from protocol_audit import same,require
    saved=status['roadmap']
    expected={}
    populate(expected,archived=True)
    expected=json.loads(json.dumps(expected,allow_nan=False))
    required={'tables','visibility','receipts','parallel','revision','costPairs','matched','prepared','slots','growth','placement','shapes','layouts'}
    same(set(expected),required,'archived dashboard inputs')
    for key,values in expected.items():
        same(saved.get(key),values,'dashboard '+key)
    same(saved['stages'],[list(s) for s in STAGES],'dashboard goals')
    require(len(saved['states'])==5 and set(saved['evidence'])==set('12345'),'incomplete dashboard')
    if status.get('done'):
        require(not any(saved.get(k) for k in ('eta','estimates','finishWindow')),'obsolete dashboard estimate')
    return len(expected['tables'])


def refresh(status=None):
    status=status or live.status()
    stats=populate(status['roadmap'],archived=status.get('done',False))
    # A later cohort may be writing its own progress after the first 30.
    progress=read(live.WORK/'progress.json',{})
    if status.get('done') or (stats and stats['done'] and progress.get('at','')<=status.get('at','')):
        write(live.WORK/'progress.json',{})
    write(live.STATE,status)
    write(live.RESULTS/'status.json',status)


def post(phase,headline,found,working,upnext,minutes,*,title=None,states=None,results=None,done=False,
         evidence=None,estimates=None,story=None,remaining=None):
    if not 1<=phase<=5 or not headline.endswith('.') or not headline.strip():
        raise ValueError('need one active stage and goal sentence')
    if states is not None and len(states)!=len(STAGES):raise ValueError('one state per goal')
    live.set_goal(headline)
    status=live.status()
    track=status.get('roadmap',{})
    when=datetime.now(timezone.utc)
    track.update(stages=STAGES,found=found,working=working,upnext=upnext,
                 eta=(when+timedelta(minutes=minutes)).isoformat(timespec='seconds') if minutes else None,
                 states=states or track.get('states',['Testing']+['Planned']*4))
    if results is None and track.get('story')!=story:track.pop('results',None)
    track['story']=story
    if results is not None:track['results']=results
    if evidence:track.setdefault('evidence',{}).update({str(k):v for k,v in evidence.items()})
    if estimates:track['estimates']=estimates
    if remaining is not None:
        lo,hi=remaining
        if not 0<lo<hi:raise ValueError('expected a completion range in minutes')
        track['finishWindow']=[(when+timedelta(minutes=n)).isoformat(timespec='seconds') for n in remaining]
    if done:
        track.pop('estimates',None)
        track.pop('finishWindow',None)
    status.update(phase=phase,roadmap=track,at=live.now(),done=done)
    status['log'].insert(0,[status['at'],title or STAGES[phase-1][1],found+' '+working])
    refresh(status)
    print(status['at'],phase,track['states'],track['eta'])


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true',help='compare bundled measurements without writing files')
    if parser.parse_args().check:
        count=check_saved(read(live.RESULTS/'status.json',{}))
        print('Dashboard charts and',count,'tables match the saved study.')
    else:
        refresh()
