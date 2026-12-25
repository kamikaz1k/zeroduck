"""Audit the single-file dashboard and the sources linked from its JSON."""
from datetime import datetime
import csv
from pathlib import Path
from statistics import geometric_mean, median, quantiles
import json
import re
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'benchmarks'))
from vm.retrospective import PANELS, results  # noqa: E402
from sql.report import snapshot as sql_snapshot  # noqa: E402
from sql.capabilities import checked, markdown, PAGE  # noqa: E402
import progress as dashboard  # noqa: E402
from sizes import checked as size_history  # noqa: E402
from footprint.report import checked as instruction_counts  # noqa: E402

page = (ROOT/'PROGRESS.html').read_text()
measurements, script = re.findall(r'<script[^>]*>(.*?)</script>', page,re.S)
data = json.loads(measurements)
if shutil.which('node'):
    subprocess.run(['node','--check'],input=script, text=True,check=True)
assert '@@DATA@@' not in page
assert len(re.findall(r' id="([^"]+)"',page.partition('<script')[0])) == len(
    set(re.findall(r' id="([^"]+)"',page.partition('<script')[0])))
assert "select('history');" in script
sizes = data['sizes']
assert sizes == size_history()
assert 'showSizes(data.sizes)' in script and 'href="#size"' in page
assert all(f'id="{name}"' in page for name in ('sizePlot','sizeBuild','sizeFile','sizeMapped',
                                              'sizeRows','sizePoint','sizeFactor','sizeChange'))
assert [r['name'] for r in sizes['rows'][8:55]] == [h['name'] for h in data['history']]
assert sizes['duck']['sha256'] == 'd889f0b27a8f601ec6a83b76806509de8269c0d9f07966cd6d9460ef07a07627'
assert [r['name'] for r in sizes['rows'] if r['mapped'] != r['bytes']] == ['v3','v6']
assert sum(r['delta'] for r in sizes['rows'][55:-8]) == 8268
assert [r['delta'] for r in sizes['rows'][-8:]] == [24160,480,224,592,112,0,-4172,-4200]
for row in sizes['rows']+sizes['extra']:
    assert (ROOT/row['source']).is_file() and len(row['sha256']) == 64
    assert 0 < row['mapped'] <= row['bytes']
    if row['name'].startswith('v') and row['name']!='v6':
        suite = 'taxi' if int(row['name'][1:]) < 46 else 'release'+row['name'][1:]
        log = ROOT/'benchmarks/results/goal'/('history-'+suite)/('a-'+row['name']+'.log')
        assert row['sha256'] in log.read_text(), row['name']
builds = {r['name']:r for r in sizes['rows']}
assert builds['SQL']['sha256'] == data['sql']['image']
assert builds['Joins']['sha256'] == data['joinStudy']['image'] == data['joinPromotion']['baseline']
assert builds['Buffered']['sha256'] == data['joinPromotion']['image'] == data['joinProfile']['repeat']['image']
assert data['joinPromotion']['joins']['summary'] == data['joinProfile']['repeat']['summary']
assert builds['Shared']['sha256'] == data['compact']['image'] == data['compact']['joins']['image']
assert builds['Buffered']['sha256'] == data['compact']['previous']
assert builds['Decoder']['sha256'] == data['compact']['checks']['decoder']['image']
assert data['compact']['duck'] == sizes['duck']['sha256']
assert data['compact']['checks']['shared']['saved'] == builds['Buffered']['bytes']-builds['Shared']['bytes']
assert all(f'id="{key}"' in page for key in ('compact','compactFinding','compactChecks','compactResults'))
assert 'showCompact(data.compact)' in script
assert all(f'id="{key}"' in page for key in ('sqlVersion','promotionFinding','promotionChecks'))
assert data['dispatch']==instruction_counts()
assert len(data['dispatch']['cases'])==22 and 'showDispatch(data.dispatch)' in script
assert all(f'id="{name}"' in page for name in ('dispatch','dispatchQuery','dispatchChart','dispatchNote'))
assert len(data['joinStudy']['joins']['queries']) == 18 and 'showJoins(data.joinStudy)' in script
assert 'showBalance(data.joinBalance)' in script
assert all(f'id="{key}"' in page for key in ('joinBalance','balanceQuery','balanceMode','balanceGrid','balanceInsight','balanceGoal'))
assert len(data['joinBalance']['rows'])==25
assert 'id="balanceClients"' in page and 'value="clients"' in page
assert set(data['joinBalance']['clients'])=={'all','taxi-multi','lineitem-groups','clickbench','supplier10'}
for test in data['joinBalance']['clients'].values():
    for engine in data['joinBalance']['labels']:
        assert len(test[engine])==3
        for row in test[engine]:
            assert 0<row['busy']<=8 and row['qps']>0
            assert 0<=row['finish_fraction']<=1 and len(row['orders'])==2 and min(row['orders'])>0
for row in data['joinBalance']['rows'].values():
    for engine in data['joinBalance']['labels']:
        assert len(row['scaling'][engine])==3 and min(row['scaling'][engine])>0
        for width in (4,8):
            values=row[str(width)][engine]
            assert 0<values['pooled_busy']<=width and len(values['ranks'])==width
            assert values['ranks']==sorted(values['ranks'])
            assert 0<=values['cpu_needed']<=values['needed']<=1
            assert 0<=values['schedule_limit']<=1
for name, ratios in [('SQL',[1325,1000]), ('Buffered',[914,690]), ('Decoder',[963,727]), ('Shared',[1018,768])]:
    assert [round(sizes['duck'][k] / builds[name][k]) for k in ('bytes','mapped')] == ratios
assert "['elapsed','ZeroLang time" in script and 'Math.log2(a)' in script
assert 'id="axis"' in page and 'value="date"' in page and 'atDate(dates[i])' in script
assert 'id="resetTrend"' in page and 'zeroTrend' in script
assert 'id="compareQuery"' in page and "['compare','Both engines" in script
assert 'id="querySource"' in page and "querySource.value==='times'" in script

sql = data['sql']
assert sql == sql_snapshot(), 'Rebuild the SQL panel from the audited evidence'
assert len(sql['direct']['queries']) == 18 and sql['direct']['summary']['pairs'] == 864
assert sql['lists']['passes'] == 12 and len(sql['campaigns']) == 3
assert sql['release_lists']['passes'] == sql['positional_lists']['passes'] == 12
assert sql['other']['summary']['pairs'] == 224 and sql['other']['lists']['passes'] == 16
assert set(sql['series']) == set(sql['direct']['queries'])
assert all(len(s) == 6 for s in sql['series'].values())
assert 'showSQL(data.sql)' in script and 'sqlSelected' in script
if (ROOT/'benchmarks/results/hosted-arm64/chart.json').is_file():
    from hosted.campaign import verify as hosted
    assert data['hosted']==hosted()
    assert 'id="hostedMetric"' in page and 'showHosted(data.hosted)' in script
assert data['capabilities']==checked() and markdown(checked())==PAGE.read_text()
assert 'showCapabilities(data.capabilities)' in script and 'id="capFilter"' in page
assert len(data['capabilities'])==28 and sum(bool(r['works']) for r in data['capabilities'])==16
assert len({r['feature'] for r in data['capabilities'] if r['gap']})==24
assert all(f'id="{name}"' in page for name in ('sqlStudy', 'sqlFocus', 'sqlObservation',
           'sqlSort', 'sqlRows', 'sqlTable', 'sqlRuns', 'sqlCode', 'sqlComparisons'))

base = ROOT / 'benchmarks/results/goal'
def validate_link(path):
    assert path.resolve().is_relative_to(ROOT) and path.is_file(), path


for href in re.findall('href="([^"]+)"',page.partition('<script')[0]):
    if not href.startswith(('#','data:image/svg+xml,')):
        validate_link(ROOT/href)
for href in re.findall('href="(benchmarks/results/sql/[a-z.0-9-]+)"',script):
    validate_link(ROOT/href)
assert 'showMixed' in script and 'Speedup by pass' in script
assert 'passQuery' in script and 'passBudget' in script
assert 'passCampaign' in script and 'showPressure' in script
assert 'coverageGoal' in script and 'id="scope"' in page
assert set(data['labels'])==set(data['expanded'][-1]['cases'])
assert 'matchedStudy' in script and 'inspectChecks' in script and 'matchedDetails' in script
assert data['matched'][0]['tag']=='alternate-control47'
assert 'repeatGrid' in script and 'compareRuns' in script and 'repeatMetric' in script
assert 'id="pooled"' in page and 'compareOther' in script and 'poolSummary()' in script
assert 'id="outlook"' in page and 'showOutlook()' in script and 'inspectTrial' in script
assert 'data.standalone.soloTrial.reader' in script and 'label(a,b)' in script
pooled = {'expanded':[], 'other':[]}
by_reader={}
assert 'id="poolView"' in page and 'allComparisons' in script
assert "'Summed gap','Median cut'" in script and 'time still to save' in page
dates=[s['started'] for s in data['matched']]
assert dates==sorted(set(dates))
for study in data['matched']:
    validate_link(base/study['source'])
    with (base/(study['tag']+'-a-load.csv')).open() as f:
        assert next(csv.DictReader(f))['utc']==study['started']
    labels=study['labels']
    assert (len(labels)==14 and set(labels).isdisjoint(data['labels'])) if study['alternate'] else labels==data['labels']
    for key,engine in [('baseline','table'),('trial',study['reader'])]:
        details=study[key]
        assert list(labels)==list(details['cases'])
        count=len(details['actual'])
        assert count%12==0 and count>0
        actual=[]
        for fname in details['files']:
            validate_link(base/fname)
            with (base/fname).open() as file:
                timings=list(csv.DictReader(file))
            for nth in range(1,count//2+1):
                rows=[row for row in timings if int(row['round'])==nth]
                assert len(rows)==3*len(labels)
                actual.append([sum(int(r['us']) for r in rows if r['engine']==e)/1000 for e in (engine,'duck')])
                workload='other' if study['alternate'] else 'expanded'
                per_engine={name:{r['case']:int(r['us']) for r in rows if r['engine']==source}
                            for name,source in (('table',engine),('duck','duck'))}
                assert all(set(group)==set(labels) for group in per_engine.values())
                if key=='baseline':
                    pooled[workload].append(per_engine)
                if study['reader']!='control-copy':
                    pair=by_reader.setdefault(study['reader'],{}).setdefault(
                        workload,dict(baseline=[],trial=[],tags=set()))
                    pair[key].append(per_engine)
                    pair['tags'].add(study['tag'])
        for (z,d),record in zip(actual,details['actual'],strict=True):
            assert abs(z-record['z'])<1e-8 and abs(d-record['d'])<1e-8 and abs(d/z-record['r'])<1e-8
        assert sum(2*z<=d for z,d in actual)==details['hit']
        assert abs(median(d/z for z,d in actual)-details['r'])<1e-8
        assert abs(details['s']-details['d']/details['z'])<1e-10
        assert abs(details['g']-geometric_mean(r['r'] for r in details['cases'].values()))<1e-10
    speedups=[a['z']/b['z'] for a,b in zip(study['baseline']['actual'],study['trial']['actual'],strict=True)]
    assert sum(x>1 for x in speedups)==study['wins'] and median(speedups)==study['relative']
    print(study['tag'],count,'paired lists, both readers verified')
def check_pool(name,passes,result):
    queries=passes[0]['table'].keys()
    z,d=[sum(median(p[k][case] for p in passes) for case in queries)/1000 for k in ('table','duck')]
    g=geometric_mean(median(p['duck'][case]/p['table'][case] for p in passes) for case in queries)
    totals=[(sum(p['table'].values()),sum(p['duck'].values())) for p in passes]
    r=median(d1/z1 for z1,d1 in totals)
    assert result['n']==len(passes) and result['hit']==sum(2*z1<=d1 for z1,d1 in totals)
    for k,value in dict(g=g,z=z,d=d,s=d/z,r=r,gap=z-d/2,need=max(0,1-r/2),
                        pass_gap=median(z1-d1/2 for z1,d1 in totals)/1000).items():
        assert abs(result[k]-value)<1e-9,(name,k,value,result[k])
    print(f"{name} pooled results checked against {len(passes)} complete passes")
assert ('fileChecks' in data)==(base/'sample48-live-spaced-evidence.sha256').exists()
if 'fileChecks' in data:
    assert 'id="validation"' in page and 'href="#validation"' in page
    control,=[s for s in data['matched'] if s['tag']=='controllists47']
    assert control['reader']=='control-copy'
    for side in 'ab':
        lines=(base/f'controllists47-{side}.log').read_text().splitlines()
        assert lines[0].split()[0]==lines[2].split()[0]
    a,b=(control[seat]['s'] for seat in ('baseline','trial'))
    assert f'{a:.2f}× and {b:.2f}× summed' in page.partition('<script')[0]
    checks=data['fileChecks']
    assert [c['name'] for c in checks]==['adjacent','spaced']
    assert [c['shards'] for c in checks]==[list(range(61,69)),list(range(5,83,11))]
    for case in checks:
        name=case['name']
        assert [r['reader'] for r in case['entries']]==['table','direct-index-next','channel-idle']
        for entry in case['entries']:
            engine=entry['reader']
            live=engine=='channel-idle'
            stem=f'sample48-live-{name}' if live else f'sample48-{name}'
            assert entry['source']==(stem+'.md' if live else 'sample48.md')
            validate_link(base/entry['source'])
            calls=[]
            for side in 'ab':
                with (base/f'{stem}-{side}.csv').open() as stream:
                    timings=list(csv.DictReader(stream))
                for n in range(1,13):
                    one={k:{r['case']:int(r['us']) for r in timings
                            if r['engine']==e and int(r['round'])==n}
                         for k,e in [('table',engine),('duck','duck')]}
                    assert set(one['duck'])==set(one['table'])==set(data['matched'][0]['labels'])
                    calls.append(one)
            check_pool(f'{name} {engine}',calls,entry)
            label='Both' if live else f"{name} | Both | {engine if engine!='table' else 'v47'}"
            row,=[l for l in (base/entry['source']).read_text().splitlines() if l.startswith(f'| {label} |')]
            assert f"| {entry['s']:.3f}× |" in row and f"| {entry['r']:.3f}× | {entry['hit']}/24 |" in row
for name,passes in pooled.items():
    if passes:
        check_pool(name,passes,data['pooled'][name])
    else:
        assert name not in data['pooled']
eligible={name for name,studies in by_reader.items() if len(studies)==2
          and all(len(s['tags'])>=2 for s in studies.values())}
assert set(data['repeated'])==eligible and 'direct-index-next' in eligible
for reader in eligible:
    for workload,paired in by_reader[reader].items():
        item=data['repeated'][reader][workload]
        assert item['tags']==sorted(paired['tags'])
        for key in ('baseline','trial'):
            check_pool(f'{reader} {workload} {key}',paired[key],item[key])
        assert item['trial']['d']==item['baseline']['d']
assert 'workspaceQuery' in script and 'showWorkspaces' in script
assert (data['workspaces'] is not None)==(base/'mixed47-evidence.sha256').is_file()
if data['workspaces']:
    w=data['workspaces']
    validate_link(base/w['source'])
    assert w['engines']==['duck','v47','channel-fresh','channel-keys','channel-small','channel-all']
    assert list(w['passes'])==[f'{s}{n}·{p}' for s in 'AB' for n in range(1,7) for p in (1,2)]
    checked=0
    for side,name in zip('AB',w['files'],strict=True):
        validate_link(base/name)
        with (base/name).open() as f:
            for row in csv.DictReader(f):
                ident=side+str(1+int(row['block']))+'·'+row['pass']
                layout=w['passes'][ident][row['engine']]
                assert layout['calls'][row['case']]==[int(row['us']),int(row['rss_kib'])]
                if row['case']==list(data['labels'])[-1 if side=='A' else 0]:
                    assert layout['stop']==int(row['stop_us'])
                else:
                    assert int(row['stop_us'])==0
                checked+=1
    assert checked==2592
    summary=(base/w['source']).read_text()
    for reader in w['engines'][1:]:
        def duration(e):
            return sum(t[0] for t in e['calls'].values())+e['stop']
        paired=[duration(g['duck'])/duration(g[reader]) for g in w['passes'].values()]
        assert f'{median(paired):.3f}× | {sum(v>=2 for v in paired)}/24' in summary
    print(f'{checked} mixed workspace timings verified')
assert 'id="workspaceStudy"' in page and 'id="workspaceMethod"' in page
expected=set()
for experiment in ('reclaim','idle','pool','resident','log','borrow'):
    for panel in ('Main','Other','Repeat'):
        tag=f'{experiment}{panel}48'
        if (base/f'{tag}-evidence.sha256').is_file():
            expected.add(tag)
assert set(data['requests'])==expected
assert 'id="sessionTotals"' in page and 'href="#reuse"' in page
validate_link(base/'session-pool48.md')
for size in (18,14):
    segment=(base/'session-pool48.md').read_text().split(f'## {size} queries\n')[1].split('\n## ')[0]
    section=segment.split('### Every study')[1]
    pool=[q for q in data['requests'].values() if 'channel-idle' in q['engines'] and len(q['labels'])==size]
    assert len(pool)==section.count(' | v47 CLI | ')-3
    assert all(f"({q['source']})" in section for q in pool)
    for engine,label in [('channel-idle','Reuse'),('v47','v47 CLI')]:
        def duration(study,e):
            return sum(v[0] for v in study[e]['calls'].values())+study[e]['stop']
        ratios=[duration(r,'duck')/duration(r,engine) for q in pool for r in q['passes'].values()]
        line,=[l for l in section.splitlines() if l.startswith(f'| All | {label} |')]
        assert f'| {median(ratios):.3f}× | {sum(r>=2 for r in ratios)}/{len(ratios)} |' in line
        print(size,engine,'median pass',round(median(ratios),3),'on',len(ratios),'passes')
# Rebuild every other session to exercise incremental dashboard updates.
for key,build in (('requests',dashboard.request_studies),('connected',dashboard.connected_studies)):
    complete=data[key]
    retained=(dict(list(complete.items())[1::2]) if isinstance(complete,dict) else complete[1::2])
    rebuilt=json.loads(json.dumps(build(retained)))
    assert rebuilt==complete and list(rebuilt)==list(complete)
    assert build(complete)==complete
for tag,w in data['requests'].items():
    assert w['source']==tag+'.md' and w['files']==[f'{tag}-{s}.csv' for s in 'ab']
    if tag=='idleMain48':
        assert '180' in w['warning'] and 'high load' in w['study']
    validate_link(base/w['source'])
    assert list(w['passes'])==[f'{s}{n}·{p}' for s in 'AB' for n in range(1,7) for p in (1,2)]
    panel,*keys=(base/(tag+'-protocol.txt')).read_text().split()
    assert list(w['labels'])==keys and len(keys)=={'expanded':18,'other':14}[panel]
    assert w['engines'][:2]==['duck','v47'] and len(set(w['engines']))==6
    assert w['study'] and all("'"+engine+"':[" in script for engine in w['engines'][2:])
    checked=0
    for side,filename in zip('AB',w['files'],strict=True):
        validate_link(base/filename)
        with (base/filename).open() as f:
            for row in csv.DictReader(f):
                group=w['passes'][side+str(1+int(row['block']))+'·'+row['pass']]
                assert set(group)==set(w['engines'])
                entry=group[row['engine']]
                assert list(entry['calls'])==keys[::1 if side=='A' else -1]
                assert entry['calls'][row['case']]==[int(row['us']),int(row['rss_kib'])]
                if row['case']==list(entry['calls'])[-1]:
                    assert entry['stop']==int(row['stop_us'])
                else:
                    assert int(row['stop_us'])==0
                checked+=1
    assert checked==len(keys)*144
    summary=(base/w['source']).read_text().splitlines()
    for reader in w['engines'][1:]:
        def elapsed(entry):
            return sum(t for t,rss in entry['calls'].values())+entry['stop']
        ratios=[elapsed(g['duck'])/elapsed(g[reader]) for g in w['passes'].values()]
        result,=[s for s in summary if s.startswith(f'| Both | {reader} |')]
        assert f'| {median(ratios):.3f}× | {sum(v>=2 for v in ratios)}/24 |' in result
    print(f'{tag} · {checked} timings, RSS and all 24 complete passes verified')
assert len(data['sweeps']['runs'])==len(data['pressure']['runs'])
budget=subprocess.check_output([sys.executable,'benchmarks/vm/pass_budget.py'],cwd=ROOT,text=True)
assert budget==(base/'pass-budget47.md').read_text()
assert 'id="connections"' in page and 'id="liveStudy"' in page
completed={p.name.removesuffix('-connected.txt') for p in base.glob('*-connected.txt')
           if p.read_text().split()[1]!='pilot' and p.with_name(p.name.replace('-connected.txt','-evidence.sha256')).is_file()}
assert {study['tag'] for study in data['connected']}==completed
for study in data['connected']:
    tag=study['tag']
    validate_link(base/study['source'])
    reader,panel,n,*keys=(base/f'{tag}-connected.txt').read_text().split()
    assert panel==study['panel'] and reader==study['reader'] and study['source']==tag+'.md'
    calls={}
    rss=[0,0]
    for side in 'ab':
        with (base/f'{tag}-{side}.csv').open() as f:
            for row in csv.DictReader(f):
                if int(row['round'])==0:
                    continue
                member=(side,int(row['round']),row['engine'],row['case'])
                assert member not in calls
                calls[member]=int(row['us'])
                rss=[max(val,int(row[field])) for val,field in zip(rss,('reader_rss_kib','duck_rss_kib'))]
    trials=[(s,i) for s in 'ab' for i in range(1,int(n)+1)]
    assert len(calls)==2*len(keys)*len(trials) and rss==study['rss']
    values=[[sum(calls[s,i,e,k] for k in keys) for e in (reader,'duck')] for s,i in trials]
    assert values==study['totals'] and median(d/z for z,d in values)==study['median']
    assert sum(d>=2*z for z,d in values)==study['hits']
    z,d=[sum(median(calls[s,i,e,k] for s,i in trials) for k in keys) for e in (reader,'duck')]
    assert study['summed']==d/z and study['zero']==z and study['duck']==d
    assert f'| {study["median"]:.3f}× | {study["hits"]}/{len(values)} |' in (base/study['source']).read_text()
    print(f'{tag} verified {len(calls)} connected calls')


def check_detail(detail,rounds,labels):
    assert detail['count']==len(labels) and set(detail['cases'])==set(labels)
    for k,c in detail['cases'].items():
        pairs=[{r['engine']:int(r['us'])/1000 for r in block if r['case']==k} for block in rounds]
        ratios=[p['duck']/p['table'] for p in pairs]
        z,d=[median(p[col] for p in pairs) for col in ('table','duck')]
        assert c['n']==len(rounds) and c['w']==sum(r>1 for r in ratios)
        assert abs(c['d']-d)<1e-7 and abs(c['z']-z)<1e-7
        assert abs(c['gap']-(z-d/2))<1e-7 and abs(c['r']-median(ratios))<1e-7
    for name in detail['files']:
        validate_link(base/name)
    for col in 'zd':
        assert abs(sum(c[col] for c in detail['cases'].values())-detail[col])<1e-7
    assert abs(detail['s']-detail['d']/detail['z'])<1e-7
    assert abs(detail['g']-geometric_mean(c['r'] for c in detail['cases'].values()))<1e-7

assert 'id="passLine"' in page and 'passLine.onchange' in script
standalone_keys={'soloTrial','soloBase','otherTrial','otherBase'}
if (base/'otherRepeat48-evidence.sha256').is_file():
    standalone_keys.update({'otherRepeatBase','otherRepeatTrial'})
assert set(data['standalone'])==standalone_keys
for campaign,mixed in [('sweeps',data['sweeps']),('pressure',data['pressure']),*data['standalone'].items()]:
    standalone=campaign in data['standalone']
    other=campaign.startswith('other')
    labels=data['matched'][0]['labels'] if other else data['labels']
    count=14 if other else 18
    assert len(labels)==count and mixed.get('alternate',False)==other
    if other:
        assert mixed['labels']==labels and set(mixed['labels']).isdisjoint(data['labels'])
    groups=4 if standalone else 2
    if standalone:
        assert len(mixed['runs'])==mixed['n']==32
        assert mixed['reader']==('v47' if campaign.endswith('Base') else 'direct-index-next')
        series='otherRepeat48' if campaign.startswith('otherRepeat') else 'otherSolo48'
        assert mixed.get('repeat',False)==(series=='otherRepeat48')
        assert mixed['source']==(series+'.md' if other else 'solo48.md')
    validate_link(base/mixed['source'])
    passes=[]
    ratios=[]
    assert len(mixed['runs']) and len(mixed['runs'])%4==0
    for i,run in enumerate(mixed['runs']):
        order,num=divmod(i,len(mixed['runs'])//groups)
        assert run['name']=='ABCD'[order]+str(num+1)
        if standalone:
            study=1+order//2
            if other:
                study=([1,4] if campaign.endswith('Base') else [2,3])[order//2]
                tag=f'{series}-{study}'
                assert list(run['cases'])==['all']
            else:
                tag=('soloFirst' if order<2 else 'soloNext')+('47' if campaign=='soloBase' else '48')
            assert run['file']==tag+'-'+'ab'[order%2]+'.csv'
            assert run['label'].startswith('Study '+str(study)+' · '+('Reverse' if order%2 else 'Forward'))
            host=run['host']
            assert host['file']==Path(run['file']).stem+'-load.csv'
            validate_link(base/host['file'])
            with (base/host['file']).open() as f:
                stats=list(csv.DictReader(f))
            assert host['start']==stats[0]['utc'] and host['cpus']==int(stats[0]['cpus'])
            loads=[float(s['load_1m']) for s in stats]
            assert (host['low'],host['high'])==(min(loads),max(loads))
        path=base/run['file']
        validate_link(path)
        with path.open() as f:
            cells=[r for r in csv.DictReader(f) if int(r['round'])==num+1]
        assert len(cells)==2*count and all(int(r['position'])==i//count for i,r in enumerate(cells))
        assert [r['case'] for r in cells]==list(labels)[::(-1 if order%2 else 1)]*2
        assert cells[0]['engine']==('table' if num%2 else 'duck')
        passes.append(cells)
        check_detail(run['details'],[cells],labels)
        assert run['label'].endswith(('ZeroLang' if num%2 else 'DuckDB')+' first')
        for key,subset in [('all',None),('shared',True),('added',False)]:
            if other and subset is not None:
                continue
            rows=[r for r in cells if subset is None or (r['case'] in data['fixed'][-1]['cases'])==subset]
            z,d=[sum(int(r['us']) for r in rows if r['engine']==e)/1000 for e in ('table','duck')]
            group=run['cases'][key]
            assert abs(group['z']-z)<1e-7 and abs(group['d']-d)<1e-7 and abs(group['r']-d/z)<1e-7
        ratios.append(run['cases']['all']['r'])
    check_detail(mixed['details'],passes,labels)
    assert mixed['hit']==sum(r>=2 for r in ratios) and abs(mixed['r']-median(ratios))<1e-7
    if standalone:
        assert mixed['details']['files']==list(dict.fromkeys(r['file'] for r in mixed['runs']))
        assert all(abs(mixed[k]-mixed['details'][k])<1e-7 for k in 'dzgs')
        assert abs(mixed['gap']-mixed['z']+mixed['d']/2)<1e-7
        assert abs(mixed['need']-max(0,1-median(ratios)/2))<1e-7
        assert len(mixed['directions'])==2
        for side,v in enumerate(mixed['directions']):
            chosen=[block for i,block in enumerate(passes) if i//8%2==side]
            assert v['n']==len(chosen)==16
            values=[sum(median(int(r['us']) for block in chosen for r in block
                               if r['engine']==e and r['case']==key) for key in labels)
                    for e in ('table','duck')]
            assert abs(v['s']-values[1]/values[0])<1e-7
        span='Both' if other else 'All'
        assert (f"| {mixed['reader']} | {span} | {mixed['g']:.3f}× | {mixed['s']:.3f}× | "
                f"{mixed['z']:,.1f} | {mixed['d']:,.1f} | {mixed['gap']:+.1f} | "
                f"{mixed['r']:.3f}× | {mixed['hit']}/32 | {mixed['need']:.1%} |") in (base/mixed['source']).read_text()
    print(f"{len(ratios)} complete passes · {mixed['hit']} reached 2× · {median(ratios):.2f}× median")
for group in ('fixed','expanded','trials'):
    for run in data[group]:
        cases = list(run['cases'].values())
        assert all(abs(c['z']-c['d']/2-c['gap'])<1e-7 for c in cases)
        if group!='trials':
            assert abs(geometric_mean(c['r'] for c in cases)-run['g'])<1e-7
            assert abs(sum(c['d'] for c in cases)/sum(c['z'] for c in cases)-run['s'])<1e-7
        if group=='expanded':
            assert 'sameRun' in script
            for key,shared in [('shared',True),('added',False)]:
                part=[c for k,c in run['cases'].items() if (k in data['fixed'][-1]['cases'])==shared]
                assert len(part)==(14 if shared else 4)
                assert all(abs(sum(c[x] for c in part)-run[key][x])<1e-7 for x in 'dz')
                assert abs(run[key]['d']/run[key]['z']-run[key]['s'])<1e-7
                assert abs(geometric_mean(c['r'] for c in part)-run[key]['g'])<1e-7
            for col in 'dz':
                assert abs(run['shared'][col]+run['added'][col]-run[col])<1e-7
        for name in [run['source']]+run['files']:
            validate_link(base/name)
        if 'campaigns' in run:
            tests=run['campaigns']
            assert len(tests)==3 and sum(record['n'] for record in tests)==run['n']
            assert [f for record in tests for f in record['files']]==run['files']
            assert len(set(run['files']))==6
            validate_link(base/run['overview'])
            for record in [*tests,run]:
                validate_link(base/record['source'])
                if 'host' in record:
                    trace=base/record['host']['source']
                    validate_link(trace)
                    with trace.open() as f:
                        readings=[float(r['load_1m']) for r in csv.DictReader(f)]
                    assert (min(readings),max(readings))==(record['host']['low'],record['host']['high'])
                raw={k:[] for k in run['cases']}
                for f in record['files']:
                    with (base/f).open() as stream:
                        calls=[r for r in csv.DictReader(stream) if int(r['round'])]
                    assert len(calls)%2==0
                    for a,b in zip(calls[::2],calls[1::2],strict=True):
                        assert (a['case'],a['round'])==(b['case'],b['round'])
                        by_name={r['engine']:int(r['us'])/1000 for r in (a,b)}
                        raw[a['case']].append((by_name['table'],by_name['duck']))
                assert all(len(t)==record['n'] for t in raw.values())
                z,d=[sum(median(v[i] for v in rows) for rows in raw.values()) for i in (0,1)]
                ratios={k:median(b/a for a,b in t) for k,t in raw.items()}
                assert all(abs(record[k]-v)<1e-7 for k,v in dict(z=z,d=d,g=geometric_mean(ratios.values()),s=d/z).items())
                assert record['hit']==sum(r>=2 for r in ratios.values())
                if record is run:
                    assert all(abs(run['cases'][k]['r']-r)<1e-7 for k,r in ratios.items())
        if 'first' in run:
            first=run['first']
            assert first['source']==run['source'].replace('-repeat-', '-')
            assert set(first['files']).isdisjoint(run['files'])
            for name in [first['source'],first['host']['source'],*first['files']]:
                validate_link(base/name)
            assert f"{first['g']:.2f}×" in (base/first['source']).read_text()
            assert f"{first['s']:.2f}×" in (base/first['source']).read_text()
        if 'host' in run:
            trace=base/run['host']['source']
            validate_link(trace)
            with trace.open() as f:
                rows=list(csv.DictReader(f))
            loads=[float(r['load_1m']) for r in rows]
            assert (min(loads),max(loads))==(run['host']['low'],run['host']['high'])
            assert {int(r['cpus']) for r in rows}=={run['host']['cpus']}
assert data['fixed'][0]['name']=='v32' and data['expanded'][0]['name']=='v43'
times = [datetime.fromisoformat(n['time']) for n in data['notes']]
assert times==sorted(times,reverse=True)
assert data['notes'][-1]['title'].startswith('Probe')
assert all(n.get('source')!='window48-summary.md' for n in data['notes'])
assert all('window48-' not in t['source'] for t in data['trials'])
for entry in [*data['notes'],*data['history']]:
    if entry.get('source'):
        validate_link(base/entry['source'])
history = data['history']
assert history[0]['name']=='v1' and history[-1]['name']==data['fixed'][-1]['name']
assert not history[5]['cases'] and history[5]['name']=='v6'
assert [v['name'] for v in history]==[f'v{n}' for n in range(1,len(history)+1)]
saved = [datetime.fromisoformat(v['time']) for v in history]
assert all(a < b for a,b in zip(saved,saved[1:]))
for n,v in enumerate(history,1):
    assert ('archive-taxi' in v['cases']) == (n!=6)
    for key in PANELS['click8'][1]:
        assert (key in v['cases']) == (n>=20)
        assert key in script
    for key,point in v['cases'].items():
        assert min(point['d'],point['z'],point['r'])>0
        for name in point['files']:
            validate_link(base/name)
covered=set()
for panel,(versions,keys) in PANELS.items():
    if min(versions)>len(history) or not any(k in row['cases'] for k in keys for row in history):
        assert panel not in ('taxi','click8')
        continue
    folder = base / history[versions[0]-1]['cases'][keys[0]]['files'][0].split('/')[0]
    replay, hashes = results(folder,panel)
    for version in versions:
        for key in keys:
            assert (version,key) not in covered
            covered.add((version,key))
            rows = replay[version][key]
            c = history[version-1]['cases'][key]
            assert c['files']==[f'history-{panel}/{order}-v{version}.csv' for order in 'ab']
            assert c['n']==len(rows) and c['d']==median(r[1] for r in rows)
            assert c['z']==median(r[0] for r in rows)
            assert c['r']==median(r[1]/r[0] for r in rows)
            assert c['w']==sum(r[1]>r[0] for r in rows)
            for j,label in enumerate(('z','d')):
                lower,upper=c['spread'][label]
                assert 0<lower<=c[label]<=upper
                assert [lower,upper]==quantiles((r[j] for r in rows),method='inclusive')[::2]
    print(f'{panel} · {len(versions)} builds · {len(keys)} queries · {len(rows)} pairs each')
assert covered=={(n,k) for n,row in enumerate(history,1) for k in row['cases']}
if any((20,k) in covered for k in PANELS['full100'][1]):
    assert '100 shards · speedup' in script and '100 shards · time (ms)' in script
    for n,v in enumerate(history,1):
        assert all((k in v['cases'])==(n in PANELS['full100'][0] or n>45)
                   for k in PANELS['full100'][1])
for scale in ('8','100'):
    distinct=PANELS['grouped'+scale]
    pairs=PANELS['composite'+scale]
    assert pairs[0]==[v for v in distinct[0] if v>=27]
    if (20,distinct[1][0]) in covered:
        assert 'groups'+scale in script and 'groupedKeys' in script
        for versions,keys in (distinct,pairs):
            for key in keys:
                assert [n for n in range(1,48) if (n,key) in covered]==versions
if (29,'original37') in covered:
    assert 'rankings100' in script
    for k in ('original37','original38'):
        assert [n for n in range(1,48) if (n,k) in covered]==list(range(29,48))
for panel in ('measures','advertising','strings','substring'):
    versions,keys=PANELS[panel]
    if (versions[0],keys[0]) in covered:
        for key in keys:
            assert [n for n in range(1,48) if (n,key) in covered]==versions
print(f"{len(data['notes'])} entries, {len(history)} versions, scores, order and local links verified")
