"""Report sampled Linux ARM64 PCs for the workers, helpers and parent."""
from collections import Counter,defaultdict
from pathlib import Path
import csv
import hashlib
import sys

version,path = sys.argv[1],Path(sys.argv[2])
limit = {'v33':9394, 'v34':9770, 'v35':10009, 'v37':10459, 'v38':10574,
         'v40':10972, 'pair-radix':11205, 'v44':11407, 'v45':11515,
         'span-int':12065, 'v46':12080, 'log-hint64':12094,
         'gap-fast':12110, 'log-tight':12120, 'v47':12155,
         'page-compared':12162, 'compare-lines':12183,
         'direct-index':12197, 'direct-index-next':12206}[version]
images = Path('.build/runtime-bin')
files = [images/version, images/('profile'+(version[1:] if version.startswith('v') else '-'+version))]
log = path.with_suffix('.log').read_text()
for f in files:
    assert hashlib.sha256(f.read_bytes()).hexdigest() in log
assert len(files[0].read_bytes())==120+4*limit
sampler_limit = (len(files[1].read_bytes())-120)//4
ranges = {
    'Snappy':[(773,783),(1244,1327),(1656,1696),(4544,4557),(8677,8714),(8778,8784)],
    'Contains':[(4804,4824),(4846,4855)],
    'Integer reduction':[(1708,1732),(6880,6901)],
    'IDs':[(741,773),(783,844),(4196,4259),(4449,4502),(4533,4544),(9004,9392)],
    'Integer set':[(5831,5872),(5876,5882),(6050,6058),(6536,6548)],
    'Byte hash':[(5392,5404),(5676,5687)],
    'Byte lookup':[(5404,5432),(5704,5715),(6156,6174),(8987,8993)],
    'Reserve and copy':[(5432,5448),(5573,5580),(5644,5673),(5692,5704),(8445,8455)],
    'Publish':[(5448,5453)],
    'Counters':[(5540,5555),(5716,5757),(5808,5821),(8307,8333),(8415,8445)],
    'Byte spans':[(2816,2852),(4780,4804),(5520,5539),(8405,8409)],
    'Ranking':[(5580,5638),(6136,6145),(8455,8465)],
}
if 'pairs' in path.stem or limit>=11205:
    ranges.update({
        'Pair lookup':[(5904,5909),(5982,5997),(6180,6194)],
        'Pair insert':[(5910,5915),(5997,6021)],
        'Pair counts':[(6021,6024),(6124,6132),(6154,6156),(7825,7837)],
        'Pair hash':[(5971,5982),(6116,6124),(7820,7825)],
        'Measure loop':[(2061,2092),(5888,5897),(5968,5971),(7808,7820)],
        'Group offsets':[(6080,6116)],
    })
if limit>=9770:
    for name,span in [('Integer reduction',(9394,9489)),('Contains',(9489,9538)),
                      ('IDs',(9538,9640)),('Integer set',(9640,9673)),('Snappy',(9733,9770))]:
        ranges[name].append(span)
if limit>=10009:
    ranges['Snappy'].append((9770,9812))
    ranges['Byte spans'].append((9812,9888))
    ranges['IDs'].append((9888,9966))
    ranges['Read hints'] = [(9966,10009)]
if limit>=10459:
    ranges['Byte spans'].append((10009,10059))
    ranges['Counters'].append((10059,10115))
    ranges['Byte hash'].append((10119,10133))
    ranges['Reserve and copy'].append((10133,10143))
    ranges['Byte lookup'].append((10143,10158))
    ranges['Integer partition'] = [(10158,10249),(10349,10388)]
    ranges['Integer reduction phase'] = [(10249,10349)]
    ranges['IDs'].append((10388,10459))
if limit>=10574:
    ranges['File scheduling'] = [(10459,10527)]
    ranges['Byte batch'] = [(10527,10561)]
    ranges['Byte lookup'].append((10561,10574))
if limit>=10972:
    ranges['Page bounds'] = [(10574,10817)]
    ranges['Worker setup'] = [(10817,10972)]
if limit>=11205:
    ranges['Counter mapping'] = [(11069,11105)]
    ranges['Partition log'] = [(11105,11137)]
    ranges['Pair reduction'] = [(11150,11191),(11195,11198)]
    ranges['Pair counts'] += [(11137,11150),(11191,11195)]
    ranges['Replay'] = [(11198,11205)]
if limit >= 11407:
    ranges['Pair reduction'] += [(11326,11332)]
    ranges['Pair counts'] += [(11205,11245),(11289,11322)]
    ranges['Inline pair'] = [(11245,11259)]
    ranges['Ranking'] += [(11259,11289)]
    ranges['Integer grouping'] = [(1989,2035),(4686,4712)]
    ranges['Membership'] = [(11345,11407)]
if limit >= 11515:
    ranges['Measure loop'].append((11407,11440))
    ranges['Group offsets'].append((11440,11453))
    ranges['Pair reduction'].append((11453,11465))
    ranges['Byte batch'].append((11465,11515))
if limit >= 12065:
    ranges['Worker setup'].append((11515,11624))
    ranges['Reserve and copy'].append((11624,11630))
    ranges['Rank split'] = [(11630,11716)]
    ranges['Rank workers'] = [(11716,11758)]
    ranges['Pair hash'].append((11758,11765))
    ranges['IDs'].append((11765,11813))
    ranges['Measure loop'].append((11813,11824))
    ranges['Ranking'].append((11824,11830))
    ranges['Byte hash'].append((11830,11841))
    ranges['Contains'].append((11841,11934))
    ranges['Integer grouping'] += [(11934,12065)]
if limit>=12080:
    ranges['Byte lookup'].append((12065,12080))
if version=='log-hint64':
    ranges['Prepare pages']=[(12080,12094)]
elif version=='gap-fast':
    ranges['Rank split'].append((12080,12110))
elif version=='log-tight':
    ranges['Partition log'].append((12080,12103))
    ranges['Pair reduction'].append((12103,12120))
elif version in ('v47','page-compared','compare-lines','direct-index','direct-index-next'):
    ranges['Measure loop'].append((12080,12103))
    ranges['Group offsets'].append((12103,12134))
    ranges['Distinct presence']=[(12134,12155)]
    if version in ('direct-index','direct-index-next'):
        ranges['Group offsets'].append((12155,12183))
        ranges['Pair reduction'].append((12183,12197))
        if limit>12197:
            ranges['Byte batch'].append((12197,limit))
    elif limit>12155:
        ranges['Byte lookup'].append((12155,limit))
labels = {}
for name,r in ranges.items():
    for start,end in r:
        for pc in range(start,end):
            assert pc not in labels
            labels[pc] = name
groups = defaultdict(Counter)
details = defaultdict(Counter)
with path.open() as f:
    for row in csv.DictReader(f):
        pc,rem = divmod(int(row['pc'])-0x400078,4)
        assert 0<=pc<sampler_limit and not rem
        key = row['case']
        groups[key][labels.get(pc,'Other')]+=int(row['samples'])
        details[key][pc]+=int(row['samples'])
print(f'## Sampled CPU locations in {version}\n')
print('These are shares of interrupted instructions across the entire process tree. '
      'Kernel time can be attributed to the instruction following a fault. '
      'The samples are separate from the latency trials. Small counts are noisy.\n')
print('| Query | Samples | Largest shares | Five most frequent instruction numbers |')
print('|---|---:|---|---|')
for key,g in groups.items():
    n = g.total()
    text = ', '.join(f'{label} {count/n:.1%}' for label,count in g.most_common(4))
    pcs = ', '.join(f'{p} ({c/n:.1%})' for p,c in details[key].most_common(5))
    print(f'| {key} | {n:,} | {text} | {pcs} |')
print(f'\n[Raw samples]({path.name}) · [Checksums]({path.stem}.log)')
