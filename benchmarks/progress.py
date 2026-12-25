"""Build the single local dashboard from complete, checksum-checked trials."""
import argparse
from contextlib import redirect_stdout
import csv
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path
from datetime import datetime, timezone
from statistics import geometric_mean, median, quantiles

from vm.goal_report import SUITE, EXPANDED, load
from vm.retrospective import results as replay_results
from sizes import checked as size_history

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'benchmarks/results/goal'
JOURNAL = DATA / 'progress.jsonl'
DUCK = 'd889f0b27a8f601ec6a83b76806509de8269c0d9f07966cd6d9460ef07a07627'
TIMER = '925ead931c4c2dab5dec8f7093ce171223e6786fb0d9a1eceba0ecd06d3b9bf0'

# Only complete campaigns in the same Apple guest, warm, on local files.
# The first two versions come from the same three-engine rotation.
HISTORY = [
    ('v32', 'v36-panel', 'Baseline', 'v36', 0),
    ('v36', 'v36-panel', 'Shared string work', 'v36', 2),
    ('v37', 'v37-direct', 'Partitioned integer sets'),
    ('v38', 'v38-direct', 'Page scheduling'),
    ('v39', 'v39-direct', 'Page bounds'),
    ('v40', 'v40-direct', 'Shared page helpers'),
    ('v42', 'v42-direct', 'Reducer and I/O fixes'),
    ('v44', 'v44-direct', 'Grouped pairs and short keys'),
    ('v45', 'v45-direct', 'Batched keys and sparse offsets'),
    ('v46', 'v46-direct', 'Compact keys and parallel ranking'),
    ('v47', 'v47-repeat-direct', 'Mixed pages and grouped counts · repeat'),
]
EXPANSION = [
    ('v43', 'v43-expanded', 'First expanded run'),
    ('v44', 'v44-expanded', 'Partitioned pairs and composite counts'),
    ('v45', 'v45-expanded', 'Batched keys and sparse offsets'),
    ('v46', 'v46-expanded', 'Compact keys and parallel ranking'),
    ('v47', 'v47-repeat-expanded', 'Mixed pages and grouped counts · repeat'),
]
TRIALS = [
    ('v43-expanded', 'v43', 'Baseline', True),
    ('pair-guard', 'pair-cache', 'Partitioned sets', False),
    ('pair-inline', 'pair-primary', 'First integer inline', False),
    ('pair-page-cache', 'pair-hot', 'Page counters', False),
    ('pair-slot-fold', 'pair-fold', 'Fold high bits', False),
    ('pair-both', 'pair-bounded', 'Bounded probes', False),
    ('pair-shift', 'pair-shift', 'Alternate shift', False),
    ('pair-short-guard', 'pair-short-mix', 'Short words', False),
    ('combined44-pair', 'combined44', 'Integrated v44', False),
    ('v44-expanded', 'v44', 'Complete expanded suite', True),
    ('paired-int', 'pair-repeat', 'Integer measure loop', False),
    ('queue-probes', 'key-pipeline', 'Batched key lookup', False),
    ('queue-combined', 'group-queue', 'Batched keys and measures', False),
    ('v45-expanded', 'v45', 'Complete expanded repeat', True),
    ('keys-cache-guards', 'keys-cache', 'Short records and counter alignment', False),
    ('id-high-reverse', 'id-high', 'Eight wide IDs per batch', False),
    ('id-high-revB', 'id-high', 'Wide IDs, reverse order', False),
    ('dict-direct-revB', 'dict-direct', 'Dictionary references', False),
    ('find-all-both', 'find-all', 'Substring endpoints', False),
    ('find-adapt-steps', 'find-adapt', 'Adaptive substring search', False),
    ('keys-mix64-variedB', 'keys-mix64', 'Mixed record address', False),
    ('gate-alias-gateB', 'gate-alias', 'Shared workers, private byte map', False),
    ('rank-split-testA', 'rank-split', 'Parallel top K', False),
    ('rank-split-testB', 'rank-split', 'Parallel top K, reverse order', False),
    ('gate-both-bothA', 'gate-both', 'Private map for grouped counts', False),
    ('gate-both-bothB', 'gate-both', 'Grouped counts, reverse order', False),
    ('group-pass-groupB', 'group-pass', 'Consecutive integer groups', False),
    ('counter-cached-intsB', 'counter-cached', 'Direct counter lookup', False),
    ('log-private-intsB', 'log-private', 'Private partition log', False),
    ('gate-rank-mergedA', 'gate-rank', 'Allocation and ranking', False),
    ('gate-keys-mergedA', 'gate-keys', 'Combined byte keys', False),
    ('gate-keys-mergedB', 'gate-keys', 'Combined keys, busy host', False),
    ('group-idmap-mapA', 'group-idmap', 'Integer dictionary groups, busy host', False),
    ('group-mark-mapA', 'group-mark', 'Group presence, busy host', False),
    ('log-dense-compact', 'log-dense', 'Smaller pair records', False),
    ('log-adapt-compact', 'log-adapt', 'Adaptive pair cache', False),
    ('log-recent-compact', 'log-recent', 'Recent pair cache', False),
    ('group-mark-mapB', 'group-mark', 'Group presence, reverse order', False),
    ('gate-ready-records', 'gate-ready', 'Shared key map and wide IDs, busy host', False),
    ('gate-compact-records', 'gate-compact', 'Compact keys, busy host', False),
    ('span-mix-integr', 'span-mix', 'Integrated strings, busy host', False),
    ('span-int-integr', 'span-int', 'Integer presence, busy host', False),
    ('span-recent-integr', 'span-recent', 'Recent pair cache, busy host', False),
    ('span-recent-pre', 'span-recent', 'Recent pairs in both orders', False),
    ('span-prelog-pre', 'span-prelog', 'Store hash with counter offset', False),
    ('slot-end-both', 'slot-end', 'Shorter probe loop', False),
    ('slot-eight-both', 'slot-eight', 'Eight million initial slots', False),
    ('slot-sixteen-both', 'slot-sixteen', 'Sixteen million initial slots', False),
    ('span-stream-both', 'span-stream', 'Keep previous pair in registers', False),
    ('span-stream4-both', 'span-stream4', 'Four repeated pairs', False),
    ('span-recent-both', 'span-recent', 'Fixed cache on 16 controls', False),
    ('span-adaptive-both', 'span-adaptive', 'Periodic cache sampling', False),
    ('slot-near-dist', 'slot-near', 'Compact overflow at three-slot intervals', False),
    ('slot-twin-dist', 'slot-twin', 'Two probes before overflow', False),
    ('slot-double-dist', 'slot-double', 'Compact overflow at two-slot intervals', False),
    ('set-bit-trial', 'set-bit', 'Presence bit in the length', False),
    ('set-header-trial', 'set-header', 'Remove unused pointer for DISTINCT', False),
    ('find-adapt-hybrid', 'find-adapt', 'Adaptive search, both orders', False),
    ('find-window-hybrid', 'find-window', 'Larger vector cutoff', False),
    ('span-block-epoch', 'span-block', 'Cache activity per reservation', False),
    ('fill-initial-fill', 'fill-initial', 'Prepare initial slot pages', False),
    ('fill-slab-fill', 'fill-slab', 'Prepare each record allocation', False),
    ('double-header-fill', 'double-header', 'Smaller scalar header with closer overflow', False),
    ('tier-4-choices', 'tier-4', 'Four secondary probes and a final range', False),
    ('tier-16-choices', 'tier-16', 'Sixteen secondary probes and a final range', False),
    ('tier-32-choices', 'tier-32', 'Thirty-two secondary probes and a final range', False),
    ('inline-seven-packed', 'inline-seven', 'One-word sets for short byte keys', False),
    ('atom-publish-atom', 'atom-publish', 'Atomic key publication', False),
    ('atom-byte-atom', 'atom-byte', 'Atomic byte counts', False),
    ('atom-pair-atom', 'atom-pair', 'Atomic pair counts', False),
    ('tag-wide-tags', 'tag-wide', 'Hash and length tag with wide overflow', False),
    ('tag-four-tags', 'tag-four', 'Hash and length tag with four secondary probes', False),
    ('tag-eight-tags', 'tag-eight', 'Hash and length tag with eight secondary probes', False),
    ('tag-sixteen-tags', 'tag-sixteen', 'Hash and length tag with sixteen secondary probes', False),
    ('v46-expanded', 'v46', 'Compact keys and parallel ranking', True),
    ('page-order-bounds', 'page-order', 'Restore mixed-page skips', False),
    ('composite-fast-fast', 'composite-fast', 'Composite measure loop', False),
    ('composite-offsets-fast', 'composite-offsets', 'Composite group offsets', False),
    ('composite-look-fast', 'composite-look', 'Prefetch composite keys', False),
    ('page-broadcast-overlap', 'page-broadcast', 'Single-byte Snappy copies', False),
    ('page-periodic-overlap', 'page-periodic', 'Repeating Snappy copies', False),
    ('parts-128-sizes', 'parts-128', '128 partitions', False),
    ('parts-256-sizes', 'parts-256', '256 partitions', False),
    ('parts-512-sizes', 'parts-512', '512 partitions', False),
    ('null-marker-null', 'null-marker', 'Mark only NULL measures', False),
    ('offsets-only-single', 'offsets-only', 'Isolated vector offsets', False),
    ('composite-offsets-single', 'composite-offsets', 'Composite loop repeat', False),
    ('tag-range-addresses', 'tag-range', 'Pointer bounds on probes', False),
    ('tag-split-addresses', 'tag-split', 'Disjoint overflow segments', False),
    ('tag-divide-addresses', 'tag-divide', 'Combined overflow changes', False),
    ('cover-copy-copy', 'cover-copy', 'Copy two vectors together', False),
    ('cover-match-copy', 'cover-match', 'Compare two vectors together', False),
    ('cover-both-copy', 'cover-both', 'Paired copies and comparisons', False),
    ('log-hint16-populate', 'log-hint16', 'Prepare 16 KiB of pairs', False),
    ('log-hint64-populate', 'log-hint64', 'Prepare 64 KiB of pairs', False),
    ('log-hint256-populate', 'log-hint256', 'Prepare 256 KiB of pairs', False),
    ('tag-late-prefetch', 'tag-late', 'Acquire only on a tag match', False),
    ('tag-ahead-prefetch', 'tag-ahead', 'Prefetch key data four slots ahead', False),
    ('tag-scout-prefetch', 'tag-scout', 'Prefetch and defer acquire', False),
    ('grow-near-growth', 'grow-near', 'Adapt overflow to published records', False),
    ('reuse-prepare-cache', 'reuse-prepare', 'Prepare pair cursors', False),
    ('reuse-reg-cache', 'reuse-reg', 'Keep the last pair in registers', False),
    ('reuse-bit-cache', 'reuse-bit', 'Recheck reuse on each new block', False),
    ('reuse-both-cache', 'reuse-both', 'Register pair and adaptive cache', False),
    ('page-match-repeat', 'page-match', 'String comparison with balanced ordering', False),
    ('page-offsets-cross', 'page-offsets', 'Composite counts and group offsets', False),
    ('page-marker-cross', 'page-marker', 'Group offsets and NULL markers', False),
    ('page-compared-cross', 'page-compared', 'Also compare two string spans', False),
    ('log-slim-compact', 'log-slim', 'Twelve-byte pairs', False),
    ('log-tight-compact', 'log-tight', 'Contiguous pair append', False),
    ('log-bulk-block', 'log-bulk', 'Larger blocks for pairs', False),
    ('v47-repeat-expanded', 'v47', 'Mixed pages and grouped counts · repeat', True),
    ('gap-index-gaps', 'gap-index', 'Skip padding by directory', False),
    ('gap-fast-gaps', 'gap-fast', 'Shorter cursor check', False),
    ('gap-flush-seal', 'gap-flush', 'Close each reservation once', False),
    ('first-measure-first', 'first-measure', 'Keep the first measure in its group', False),
    ('first-check-first', 'first-check', 'Read before claiming the first value', False),
    ('grow-seven-overflow', 'grow-seven', 'Seven overflow banks', False),
    ('grow-span-overflow', 'grow-span', 'Use all remaining overflow slots', False),
    ('page-compared-strings', 'page-compared', 'Compare two vectors at a time', False),
    ('compare-lines-strings', 'compare-lines', 'Compare four vectors per reduction', False),
    ('active-cache-active', 'active-cache', 'Reuse pairs by recent hit rate', False),
    ('active-span-active', 'active-span', 'Recent pairs and adjacent repeats', False),
    ('pair-raw-span', 'pair-raw', 'Compare raw group offsets', False),
    ('pair-span-span', 'pair-span', 'Skip runs of four equal pairs', False),
    ('first-measure-late', 'first-measure', 'First measure, second trial', False),
    ('first-late-late', 'first-late', 'Bypass the first MiB of groups', False),
    ('first-guide-late', 'first-guide', 'Prefetch upcoming group counters', False),
    ('slots-four-slots', 'slots-four', 'Four-byte pair slots', False),
    ('slots-two-slots', 'slots-two', 'Two million initial pair slots', False),
    ('slots-one-slots', 'slots-one', 'One million initial pair slots', False),
    ('claim-base-claim', 'claim-base', 'Count the first inline row on claim', False),
    ('claim-both-claim', 'claim-both', 'Also count the first shared row on publish', False),
    ('offset-four-offset', 'offset-four', 'Four saturated offsets', False),
    ('offset-eight-offset', 'offset-eight', 'Eight saturated offsets', False),
    ('id-refs-byteid', 'id-refs', 'Compact repeated byte dictionaries', False),
    ('id-full-byteid', 'id-full', 'Compact all eligible byte dictionaries', False),
    ('bank-four-bank', 'bank-four', 'Read four slots', False),
    ('bank-peek-bank', 'bank-peek', 'Peek before acquiring', False),
    ('bank-fold-bank', 'bank-fold', 'Compare four tags together', False),
    ('stream-direct-stream', 'stream-direct', 'Produce group offsets directly', False),
    ('stream-runs-stream', 'stream-runs', 'Skip spans of empty strings', False),
    ('reduce-index-index', 'reduce-index', 'Four-byte index · busy host', False),
    ('reduce-offset-index', 'reduce-offset', 'Eight-byte index · busy host', False),
    ('carry-hash-carry', 'carry-hash', 'Save the pair hash for reduction', False),
    ('carry-plain-carry', 'carry-plain', 'Recover the counter and rehash', False),
    ('grow-seven-blend', 'grow-seven', 'Seven banks, second trial', False),
    ('grow-blend-blend', 'grow-blend', 'Mix both portions of the key hash', False),
    ('read-next-read', 'read-next', 'Local control · mount-only branch', False),
    ('read-ready-read', 'read-ready', 'Prepare selected local pages', False),
    ('start-one-starts', 'start-one', 'Start with a single slot', False),
    ('start-two-starts', 'start-two', 'Start with two slots', False),
    ('ahead-next-ahead', 'ahead-next', 'Prefetch the next probe range', False),
    ('ahead-two-ahead', 'ahead-two', 'Earlier overflow and second prefetch', False),
    ('rank-head-head', 'rank-head', 'Compact top K', False),
    ('active-cache-cycle', 'active-cache', 'Original pair filter', False),
    ('cycle-page-cycle', 'cycle-page', 'Remember aligned cursor', False),
    ('cycle-probe-cycle', 'cycle-probe', 'Start after first reservation', False),
    ('reduce-index-repeatindex', 'reduce-index', 'Four-byte references · repeat', False),
    ('reduce-offset-repeatindex', 'reduce-offset', 'Eight-byte references · repeat', False),
    ('reduce-index-stamp', 'reduce-index', 'Four byte slots, third run', False),
    ('stamp-index-stamp', 'stamp-index', 'Partition number per slot', False),
    ('stamp-clear-stamp', 'stamp-clear', 'Partition number and full clear', False),
    ('stream-direct-offsets', 'stream-direct', 'Direct offsets alone', False),
    ('ahead-next-offsets', 'ahead-next', 'Prefetch alone', False),
    ('direct-next-offsets', 'direct-next', 'Direct offsets and prefetch', False),
    ('stream-direct-combined', 'stream-direct', 'Direct offsets, third trial', False),
    ('direct-index-combined', 'direct-index', 'Direct offsets and index', False),
    ('direct-index-next-combined', 'direct-index-next', 'Offsets, index and prefetch', False),
    ('exact-slim-marker', 'exact-slim', 'Remove output pointer', False),
    ('exact-sign-marker', 'exact-sign', 'Presence in length', False),
    ('exact-dense-marker', 'exact-dense', 'Dense scalar records', False),
    ('publish-first-publish', 'publish-first', 'First occurrence', False),
    ('exact-dense-publish', 'exact-dense', 'Compact presence', False),
    ('publish-dense-publish', 'publish-dense', 'First and compact', False),
    ('control-copy-quiet', 'control-copy', 'Identical reader', False),
    ('direct-index-quiet-quiet', 'direct-index-quiet', 'Prefetch disabled at the same address', False),
    ('direct-index-next-quiet', 'direct-index-next', 'Compact index, direct offsets and prefetch', False),
    ('neighbor-set-neighbor', 'neighbor-set', 'Adjacent keys in DISTINCT', False),
    ('neighbor-wide-neighbor', 'neighbor-wide', 'Adjacent keys from 16 bytes', False),
    ('neighbor-all-neighbor', 'neighbor-all', 'Adjacent keys at all lengths', False),
    ('counter-wide-counter', 'counter-wide', '2048 private counters', False),
    ('counter-half-counter', 'counter-half', '512 pairs of counters', False),
    ('counter-two-counter', 'counter-two', '1024 pairs of counters', False),
    ('exact-sign-presence', 'exact-sign', 'Presence in length', False),
    ('publish-sign-presence', 'publish-sign', 'First presence in length', False),
    ('publish-dense-presence', 'publish-dense', 'First presence, dense', False),
    ('direct-index-next-fused', 'direct-index-next', 'Index + offsets + prefetch', False),
    ('fused-sign-fused', 'fused-sign', 'With presence bit', False),
    ('fused-once-fused', 'fused-once', 'With first credit', False),
    ('append-fall-append', 'append-fall', 'Fall through', False),
    ('append-stream-append', 'append-stream', 'Non-temporal store', False),
    ('append-ahead-append', 'append-ahead', 'Bounded write prefetch', False),
    ('lend-one-lend', 'lend-one', 'One idle worker per chunk', False),
    ('lend-pages-lend', 'lend-pages', 'Up to three idle workers', False),
    ('lend-soon-lend', 'lend-soon', 'Offer help at 256 KiB', False),
    ('share-one-share', 'share-one', 'One worker on group keys', False),
    ('share-groups-share', 'share-groups', 'Up to three workers on group keys', False),
    ('share-soon-share', 'share-soon', 'Group keys with 256 KiB left', False),
    ('direct-index-next-blendhelper', 'direct-index-next', 'Direct offsets and compact reducer with prefetch', False),
    ('lend-fixed-blendhelper', 'lend-fixed', 'One scalar helper', False),
    ('direct-lend-blendhelper', 'direct-lend', 'Direct offsets and one scalar helper', False),
    ('direct-index-next-manyhelper', 'direct-index-next', 'Offsets, reducer and prefetch', False),
    ('direct-lend-manyhelper', 'direct-lend', 'Combined reader and one helper', False),
    ('direct-pages-manyhelper', 'direct-pages', 'Combined reader and three helpers', False),
]
DIGESTS = {}


def query_statistics(rows, column):
    """Use the same paired estimator and millisecond budget for every table."""
    ratios = [r[1]/r[column] for r in rows]
    d = median(r[1] for r in rows)
    z = median(r[column] for r in rows)
    return dict(r=median(ratios), d=d, z=z, n=len(rows),
                w=sum(r>1 for r in ratios), gap=z-d/2)


def series(name, report, label, trial=None, column=2, *, controls=False):
    import re
    evidence = DATA / (report+'.md')
    sources = re.findall(r'\]\(([-a-zA-Z0-9_]+\.csv)\)', evidence.read_text())
    assert sources and len(sources)==len(set(sources)), report
    by_case, signature = {}, None
    for source in sources:
        data, outputs, hashes = load(DATA / source, trial or name, trial is None)
        assert (hashes[1], hashes[3]) == (DUCK, TIMER), report
        assert signature in (None, (hashes, outputs)), report
        signature = hashes, outputs
        for key, entries in data.items():
            if key not in EXPANDED:
                assert controls
                continue
            assert DIGESTS.setdefault(key, outputs[key]) == outputs[key], (report, key)
            by_case.setdefault(key, []).extend(entries)
    if not controls:
        suite = EXPANDED if report.endswith('-expanded') else SUITE
        assert set(suite)==set(by_case)
    reader = ROOT / '.build/runtime-bin' / name
    if reader.exists():
        assert hashlib.sha256(reader.read_bytes()).hexdigest()==hashes[column], name
    cases = {k:query_statistics(rows,column) for k,rows in by_case.items()}
    assert cases and len({r['n'] for r in cases.values()}) == 1
    result = dict(name=name, label=label, source=evidence.name, files=sources,
                  cases=cases, count=len(cases), n=next(iter(cases.values()))['n'])
    if not controls:
        ratios = [r['r'] for r in cases.values()]
        duck, zero = [sum(r[k] for r in cases.values()) for k in ('d','z')]
        result.update(g=geometric_mean(ratios), s=duck/zero, d=duck, z=zero,
                      won=sum(x>1 for x in ratios), hit=sum(x>=2 for x in ratios))
        if suite==EXPANDED:
            # Compute the split on this run only. The separate core
            # campaign has its own DuckDB timings and system conditions.
            for label,core in [('shared',True),('added',False)]:
                rows=[c for k,c in cases.items() if (k in SUITE)==core]
                d,z=[sum(r[k] for r in rows) for k in ('d','z')]
                result[label]=dict(z=z,d=d,s=d/z,g=geometric_mean(r['r'] for r in rows))
        trace = DATA/(report+'-load.csv')
        if trace.exists():
            with trace.open() as stream:
                rows = list(csv.DictReader(stream))
            assert rows and rows[0]['point']=='start' and rows[-1]['point']=='finish'
            cpus = {int(r['cpus']) for r in rows}
            assert len(cpus)==1
            samples = [float(r['load_1m']) for r in rows]
            result['host'] = dict(source=trace.name, cpus=cpus.pop(), low=min(samples),
                                  high=max(samples))
        if '-repeat-' in report:
            prior = series(name, report.replace('-repeat-', '-'), label)
            assert prior['n']==result['n'] and set(prior['cases'])==set(result['cases'])
            result['first'] = {k:prior[k] for k in ('source','files','host','g','s','hit')}
    return result


def pass_detail(reader,rows,files,keys=EXPANDED):
    assert set(rows)==set(keys)
    cases={k:query_statistics(rows[k],0) for k in keys}
    z,d=[sum(v[col] for v in cases.values()) for col in 'zd']
    return dict(name=reader,cases=cases,count=len(cases),files=files,z=z,d=d,s=d/z,
                g=geometric_mean(v['r'] for v in cases.values()))


def release_history():
    """Combine repetitions only after auditing the complete third campaign."""
    core=[series(*item) for item in HISTORY]
    expanded=[series(*item) for item in EXPANSION]
    if not (DATA/'v47-pooled.md').is_file():
        return core,expanded
    sys.path.insert(0,str(ROOT/'benchmarks/vm'))
    from release_pool import combine
    sys.path.pop(0)
    tags=['v47','v47-repeat','v47-third']
    reports=combine('v47',tags)
    assert all((DATA/name).read_text()==value for name,value in reports.items())
    for panel,kind in [(core,'direct'),(expanded,'expanded')]:
        index=next(i for i,item in enumerate(panel) if item['name']=='v47')
        pool=series('v47',f'v47-pooled-{kind}','Mixed pages and grouped counts · 3 runs')
        tests=[series('v47',f'{tag}-{kind}',tag) for tag in tags]
        assert pool['files']==[path for item in tests for path in item['files']]
        assert pool['n']==sum(item['n'] for item in tests)
        pool['campaigns']=[{k:item[k] for k in ('g','s','d','z','hit','source','host','n','files')}
                           for item in tests]
        pool['overview']='v47-pooled.md'
        panel[index]=pool
    return core,expanded


def sweeps(stem,reader):
    """Complete runs are a separate experiment with less repeated-query locality."""
    source=stem+'.md'
    assert (DATA/source).is_file()
    runs=[]
    pool={k:[] for k in EXPANDED}
    files=[]
    expected=hashlib.sha256((ROOT/'.build/runtime-bin'/reader).read_bytes()).hexdigest()
    for order in 'ab':
        path=DATA/f'{stem}-{order}.csv'
        keys=list(EXPANDED)
        if order=='b':
            keys.reverse()
        rows,outputs,sign=load(path,'table',True)
        assert sign==(expected,DUCK,expected,TIMER) and list(rows)==keys
        assert outputs=={k:DIGESTS[k] for k in keys}
        count=len(rows[keys[0]])
        with path.open() as f:
            calls=[(int(r['round']),int(r['position']),r['case']) for r in csv.DictReader(f)]
        assert calls==[(i,pos,k) for i in range(count+1) for pos in (0,1) for k in keys]
        assert order=='a' or len(runs)==count
        files.append(path.name)
        for key in keys:
            pool[key].extend(rows[key])
        for i in range(count):
            cases={}
            for label,group in [('all',keys),('shared',list(SUITE)),('added',[k for k in keys if k not in SUITE])]:
                z,d=[sum(rows[k][i][col] for k in group) for col in (0,1)]
                cases[label]=dict(z=z,d=d,r=d/z)
            first='DuckDB' if i%2==0 else 'ZeroLang'
            direction='Forward' if order=='a' else 'Reverse'
            runs.append(dict(name=order.upper()+str(i+1),label=direction+' · '+first+' first',
                             cases=cases,file=path.name,n=1,
                             details=pass_detail(reader,{k:[rows[k][i]] for k in keys},[path.name])))
    ratios=[r['cases']['all']['r'] for r in runs]
    return dict(runs=runs,reader=reader,source=source,r=median(ratios),hit=sum(r>=2 for r in ratios),
                details=pass_detail(reader,pool,files))


def standalone():
    """Pool only the two designated repetitions of the same reader and schedule."""
    sys.path.insert(0,str(ROOT/'benchmarks/vm'))
    from solo_summary import check_scores,collect
    from other_sweep import ALTERNATE, collect as collect_other
    sys.path.pop(0)
    results={}
    for key,reader,version in [('soloBase','v47',47),('soloTrial','direct-index-next',48)]:
        runs,files,records=[],[],[]
        for index,prefix in enumerate(('soloFirst','soloNext')):
            tag=prefix+str(version)
            name,block=collect(tag)
            study=sweeps(tag,reader)
            assert name==reader and len(block)==len(study['runs'])==16
            records.extend(block)
            files.extend(study['details']['files'])
            for run in study['runs']:
                run['name']='ABCD'[2*index+int(run['name'][0]=='B')]+run['name'][1:]
                run['label']=f'Study {index+1} · '+run['label']
                runs.append(run)
        for run,rec in zip(runs,records,strict=True):
            for k,(z,d) in rec['timing'].items():
                cell=run['details']['cases'][k]
                assert cell['z']==z/1000 and cell['d']==d/1000
        pool={k:[[x/1000 for x in rec['timing'][k]] for rec in records] for k in EXPANDED}
        scores=check_scores(records,list(EXPANDED))
        details=pass_detail(reader,pool,files)
        assert all(abs(scores[k]-details[k])<1e-7 for k in 'gzds')
        directions=[check_scores([r for r in records if r['side']==side],list(EXPANDED))
                    for side in 'ab']
        results[key]=dict(runs=runs,reader=reader,source='solo48.md',details=details,
                          directions=directions,**scores)
    # A partially measured study must not change the published scores.
    for tag,prefix in (('otherSolo48','other'),('otherRepeat48','otherRepeat')):
        if not (DATA/f'{tag}-evidence.sha256').is_file():
            continue
        studies=collect_other(tag,audit=True)
        for key,reader in [(prefix+'Base','v47'),(prefix+'Trial','direct-index-next')]:
            files,records,runs=[],[],[]
            for ident,(tested,block) in enumerate(studies,1):
                if tested!=reader:
                    continue
                assert len(block)==16
                for i,rec in enumerate(block):
                    side=rec['side']
                    assert side=='ab'[i//8]
                    file=f'{tag}-{ident}-{side}.csv'
                    if file not in files:
                        files.append(file)
                    records.append(rec)
                    pairs={k:[[z/1000,d/1000]] for k,(z,d) in rec['timing'].items()}
                    details=pass_detail(reader,pairs,[file],ALTERNATE)
                    first='DuckDB' if rec['first']=='duck' else 'ZeroLang'
                    direction='Reverse' if side=='b' else 'Forward'
                    name='ABCD'[len(files)-1]+str(i%8+1)
                    label=f'Study {ident} · {direction} · {first} first'
                    cases={'all':dict(z=details['z'],d=details['d'],r=details['s'])}
                    runs.append(dict(name=name,label=label,cases=cases,file=file,n=1,details=details))
            assert len(records)==32 and len(files)==4
            pool={k:[[v/1000 for v in rec['timing'][k]] for rec in records] for k in ALTERNATE}
            scores=check_scores(records,list(ALTERNATE))
            details=pass_detail(reader,pool,files,ALTERNATE)
            assert all(abs(scores[k]-details[k])<1e-7 for k in 'gzds')
            directions=[check_scores([r for r in records if r['side']==side],list(ALTERNATE))
                        for side in 'ab']
            results[key]=dict(runs=runs,reader=reader,source=tag+'.md',details=details,
                              labels=ALTERNATE,directions=directions,alternate=True,
                              repeat=prefix=='otherRepeat',**scores)
    # Per-direction measurements, deliberately not attributed to one call.
    snapshots={}
    for campaign in results.values():
        for run in campaign['runs']:
            order=Path(run['file']).stem
            file=order+'-load.csv'
            if file not in snapshots:
                with (DATA/file).open() as stream:
                    rows=list(csv.DictReader(stream))
                assert rows[0]['point']=='start' and rows[-1]['point']=='finish'
                assert all(r['order']==order and r['cpus']==rows[0]['cpus'] for r in rows)
                values=[float(r['load_1m']) for r in rows]
                snapshots[file]=dict(file=file,cpus=int(rows[0]['cpus']),
                                     low=min(values),high=max(values),start=rows[0]['utc'])
            run['host']=snapshots[file]
    return results


def matched_passes(budgets=None, candidate_times=None):
    """Preserve separate scorecards for changes of query set or process lifetime."""
    sys.path.insert(0,str(ROOT/'benchmarks/vm'))
    from paired_lists import ALTERNATE, PILOT
    sys.path.pop(0)
    results=[]
    configs=sorted(DATA.glob('*-config.txt'),key=lambda f:(f.name!='alternate-control47-config.txt',f.name))
    for config in configs:
        tag=config.name.removesuffix('-config.txt')
        if not (DATA/f'{tag}-evidence.sha256').is_file():
            continue
        drivers=DATA/f'{tag}-drivers.sha256'
        if not drivers.is_file() or 'benchmarks/vm/paired_lists.py' not in drivers.read_text():
            continue
        args=config.read_text().split()
        if len(args)<3 or args[2:]==list(PILOT) or args[2:] not in (list(ALTERNATE),list(EXPANDED)):
            continue
        reader,rounds,*keys=args
        alt=keys==list(ALTERNATE)
        command=[sys.executable,'benchmarks/vm/paired_lists.py',tag,reader,'--audit','--rounds',rounds]
        if alt:
            command.append('--alternate')
        subprocess.run(command,cwd=ROOT,check=True,stdout=subprocess.DEVNULL)
        files=[f'{tag}-{side}.csv' for side in 'ab']
        batches=[load(DATA/file,reader)[0] for file in files]
        pool={k:batches[0][k]+batches[1][k] for k in keys}
        if budgets is not None:
            def micros(ms):
                value=round(ms*1000)
                assert value/1000==ms
                return value
            budgets[len(keys)][tag]=[
                {k:tuple(micros(x) for x in pool[k][i][:2]) for k in keys}
                for i in range(2*int(rounds))]
            if candidate_times is not None and reader!='control-copy':
                candidate_times.setdefault(reader,{}).setdefault(len(keys),{})[tag]=[
                    {k:(micros(pool[k][i][2]),micros(pool[k][i][1])) for k in keys}
                    for i in range(2*int(rounds))]
        def detail(name,column):
            cases={k:query_statistics(pool[k],column) for k in keys}
            z,d=[sum(c[m] for c in cases.values()) for m in 'zd']
            actual=[]
            for n in range(2*int(rounds)):
                elapsed,reference=[sum(pool[k][n][i] for k in keys) for i in (column,1)]
                actual.append(dict(z=elapsed,d=reference,r=reference/elapsed))
            return dict(name=name,cases=cases,count=len(keys),files=files,z=z,d=d,s=d/z,
                        g=geometric_mean(v['r'] for v in cases.values()),actual=actual,
                        hit=sum(t['z']<=t['d']/2 for t in actual),r=median(t['r'] for t in actual))
        reference=detail('v47',0)
        trial=detail(reader,2)
        change=[a['z']/b['z'] for a,b in zip(reference['actual'],trial['actual'],strict=True)]
        with (DATA/f'{tag}-a-load.csv').open() as stream:
            start=next(csv.DictReader(stream))
        assert start['point']=='start' and start['order']==tag+'-a'
        stamp=datetime.fromisoformat(start['utc']).astimezone(timezone.utc)
        results.append(dict(tag=tag,reader=reader,alternate=alt,source=tag+'.md',
                            started=stamp.isoformat(),
                            labels=ALTERNATE if alt else EXPANDED,baseline=reference,trial=trial,
                            relative=median(change),wins=sum(v>1 for v in change)))
    results.sort(key=lambda r:r['started'])
    assert results and results[0]['tag']=='alternate-control47'
    return results


def workspace_comparison(stem,study=None):
    """Expose only complete, verified mixed-query sequences."""
    if not (DATA/f'{stem}-evidence.sha256').exists():
        return None
    # The audit also checks the input results against the verified release
    # and the order, timing, executable and memory accounting contracts.
    labels=EXPANDED
    if study:
        sys.path.insert(0,str(ROOT/'benchmarks/vm'))
        from paired_lists import ALTERNATE
        sys.path.pop(0)
        panel,*keys=(DATA/f'{stem}-protocol.txt').read_text().split()
        assert panel in ('expanded','other')
        if panel=='other':
            labels=ALTERNATE
        assert keys==list(labels)
        if stem.startswith('reclaim'):
            engines=['duck','v47','channel-fresh','channel-keys','channel-free','channel-hard']
            cmd=['benchmarks/vm/reclaim.py',stem,panel]
        else:
            engines=(DATA/f'{stem}-readers.txt').read_text().split()
            assert engines[:2]==['duck','v47'] and len(set(engines))==len(engines)==6
            cmd=['benchmarks/vm/request_sweep.py',stem,panel,'--readers',*engines[2:]]
    else:
        cmd=['benchmarks/vm/channel_sweep.py',stem]
        engines=['duck','v47','channel-fresh','channel-keys','channel-small','channel-all']
    subprocess.run([sys.executable,*cmd,'--audit'],cwd=ROOT,check=True,stdout=subprocess.DEVNULL)
    passes={}
    for side in 'ab':
        with (DATA/f'{stem}-{side}.csv').open() as f:
            for row in csv.DictReader(f):
                ident=side.upper()+str(int(row['block'])+1)+'·'+row['pass']
                group=passes.setdefault(ident,{})
                reader=group.setdefault(row['engine'],dict(calls={},stop=0))
                assert row['case'] in labels and row['case'] not in reader['calls']
                reader['calls'][row['case']]=[int(row['us']),int(row['rss_kib'])]
                reader['stop']+=int(row['stop_us'])
    assert len(passes)==24
    assert all(set(group)==set(engines) for group in passes.values())
    assert all(set(e['calls'])==set(labels) for group in passes.values() for e in group.values())
    return dict(source=stem+'.md',files=[stem+'-'+side+'.csv' for side in 'ab'],
                engines=engines,passes=passes,labels=labels,study=study or 'Retained slots')


def request_studies(previous=None):
    # Newest experiment first. No short pilots or incomplete directions.
    studies={}
    previous=previous or {}
    for experiment,title in [('borrow','Scalar helpers'),('log','Grouped DISTINCT storage'),('resident','Grouping and memory reuse'),('pool','Decoder reuse'),
                             ('idle','Idle worker memory'),('reclaim','Reclaimable pages')]:
        suffixes=('Repeat','Main','Other') if experiment=='idle' else ('Main','Other')
        for suffix in suffixes:
            stem=f'{experiment}{suffix}48'
            label=title
            if experiment=='idle' and suffix!='Other':
                label+=(' · repeat' if suffix=='Repeat' else ' · high load')
            comparison=previous.get(stem) or workspace_comparison(stem,label)
            if comparison:
                if stem=='idleMain48':
                    comparison['warning']='Host load exceeded 180 during the forward run. All timings are included.'
                studies[stem]=comparison
    assert previous.keys() <= studies.keys()
    return studies


def connected_studies(previous=()):
    """Steady-state lists with both engines open, independent of CLI results."""
    studies=[]
    existing={r['tag']:r for r in previous}
    assert len(existing)==len(previous)
    for config in sorted(DATA.glob('*-connected.txt')):
        tag=config.name.removesuffix('-connected.txt')
        if not (DATA/f'{tag}-evidence.sha256').is_file():
            continue
        if tag in existing:
            studies.append(existing.pop(tag))
            continue
        reader,panel,rounds,*keys=config.read_text().split()
        if panel=='pilot':
            continue
        assert len(keys)=={'other':14,'expanded':18}[panel]
        subprocess.run([sys.executable,'benchmarks/vm/connected.py',tag,reader,panel,
                        '--rounds',rounds,'--audit'],cwd=ROOT,check=True,stdout=subprocess.DEVNULL)
        observations=[]
        peak=[0,0]
        for side in 'ab':
            with (DATA/f'{tag}-{side}.csv').open() as f:
                groups=[{reader:{},'duck':{}} for _ in range(int(rounds))]
                for row in csv.DictReader(f):
                    if int(row['round'])==0:
                        continue
                    g=groups[int(row['round'])-1][row['engine']]
                    assert row['case'] not in g
                    g[row['case']]=int(row['us'])
                    for i,field in enumerate(('reader_rss_kib','duck_rss_kib')):
                        peak[i]=max(peak[i],int(row[field]))
                assert all(set(v)==set(keys) for g in groups for v in g.values())
                observations.extend(groups)
        totals=[[sum(g[e].values()) for e in (reader,'duck')] for g in observations]
        z,d=[sum(median(g[e][k] for g in observations) for k in keys) for e in (reader,'duck')]
        ratios=[b/a for a,b in totals]
        studies.append(dict(reader=reader,panel=panel,tag=tag,source=tag+'.md',rss=peak,
                            totals=totals,median=median(ratios),hits=sum(v>=2 for v in ratios),
                            summed=d/z,zero=z,duck=d))
    assert not existing
    return studies


def file_checks(score):
    """Summarize the fixed extra inputs separately from all reader selection runs."""
    frozen=json.loads((DATA/'sample48-selection.json').read_text())
    session=json.loads((DATA/'sample48-open-selection.json').read_text())
    # The session audit also checks the two CLI runs and shared answer set.
    subprocess.run([sys.executable,'benchmarks/vm/sample_open.py','sample48-live',
                    '--selection','sample48','--audit'],cwd=ROOT,check=True,stdout=subprocess.DEVNULL)
    checks=[]
    keys=frozen['cases']
    for name,shards in frozen['samples'].items():
        entries=[]
        for stem,readers,report in (
                (f'sample48-{name}',['table',frozen['reader']],'sample48.md'),
                (f'sample48-live-{name}',[session['reader']],f'sample48-live-{name}.md')):
            passes=[]
            for side in 'ab':
                rounds=[{} for _ in range(frozen['rounds'])]
                with (DATA/f'{stem}-{side}.csv').open() as f:
                    for row in csv.DictReader(f):
                        n=int(row['round'])
                        if n:
                            rounds[n-1][row['engine'],row['case']]=int(row['us'])
                passes.extend(rounds)
            for reader in readers:
                measurements=[{k:(p[reader,k],p['duck',k]) for k in keys} for p in passes]
                entries.append(dict(reader=reader,source=report,**score(measurements,keys)))
        checks.append(dict(name=name,shards=shards,entries=entries))
    return checks


def archive(extras=()):
    """Archive labels are the original file dates. All times here are replays."""
    with (ROOT/'benchmarks/milestones.tsv').open() as f:
        milestones = list(csv.DictReader(f,delimiter='\t'))
    history, events = [], []
    panels = ['taxi',*extras]
    samples = {}
    for panel in panels:
        folder = DATA/f'history-{panel}'
        runs, hashes = replay_results(folder,panel)
        for key, h in hashes.items():
            assert DIGESTS.setdefault(key,h)==h
        for version, cases in runs.items():
            for key, rows in cases.items():
                duck, zero = [median(r[j] for r in rows) for j in (1,0)]
                ratios = [r[1]/r[0] for r in rows]
                slot=samples.setdefault(version,{})
                assert key not in slot, (panel,version,key)
                # Keep variation visible when comparing two changing medians.
                # Every archive point has at least two measured pairs per order.
                spread = {label:quantiles((r[j] for r in rows), method='inclusive')[::2]
                          for j,label in enumerate(('z','d'))}
                slot[key] = dict(
                    z=zero, d=duck, r=median(ratios), w=sum(x>1 for x in ratios),
                    n=len(rows), spread=spread,
                    files=[f'{folder.name}/{order}-v{version}.csv' for order in 'ab'])
    for m in milestones:
        time = datetime.fromisoformat(m['utc']).replace(tzinfo=timezone.utc).isoformat()
        src = '../'+m['evidence']
        assert (DATA/src).is_file() and (DATA/src).resolve().is_relative_to(DATA.parent)
        name = m['build']
        events.append(dict(time=time,kind='Milestone',title=name+' · '+m['change'],
                           body=m['observation'],source=src))
        if not name.startswith('v'):
            continue
        i = int(name[1:])
        cases = samples.pop(i,{})
        assert (i==6) == (not cases), name
        history.append(dict(name=name,label=m['change'],time=time,body=m['observation'],
                            source=src,cases=cases))
    assert not samples and [r['name'] for r in history]==[f'v{i}' for i in range(1,len(history)+1)]
    assert events == sorted(events,key=lambda e:e['time'])
    return history, events


def read_published(template,page,notes):
    """Reuse the last verified scores while a timed run is active."""
    assert template.count('@@DATA@@')==1
    prefix,suffix=template.split('@@DATA@@')
    assert suffix and page.startswith(prefix) and page.endswith(suffix)
    payload=json.loads(page[len(prefix):-len(suffix)])
    previous=[p for p in payload['notes'] if p['kind']!='Milestone']
    assert previous==sorted(notes,key=lambda n:n['time'],reverse=True), 'Refresh all measurements first'
    return payload


def add_sql(payload):
    from sql.report import snapshot
    from sql.capabilities import PAGE, checked, markdown
    payload['sql']=snapshot()
    rows=checked()
    assert PAGE.read_text()==markdown(rows), 'Regenerate the SQL capability table'
    payload['capabilities']=rows
    from sql.joins.study import chart as join_chart
    payload['joinStudy']=join_chart()
    from sql.joins.promotion import snapshot as promotion
    latest=payload['joinPromotion']=promotion()
    builds={r['name']:r['sha256'] for r in payload['sizes']['rows']}
    assert payload['joinStudy']['image']==builds['Joins']==latest['baseline']
    assert latest['image']==builds['Buffered']
    from sql.joins.compact import snapshot as compact
    compact_readers=payload['compact']=compact()
    assert compact_readers['previous']==latest['image']
    assert compact_readers['image']==builds['Shared']
    assert compact_readers['checks']['decoder']['image']==builds['Decoder']
    from sql.joins.profile.report import chart as join_profile
    payload['joinProfile']=join_profile()
    assert latest['joins']['summary']==payload['joinProfile']['repeat']['summary']
    assert latest['matched']==payload['joinProfile']['policy']['relative']
    from sql.joins.balance.report import chart as join_balance
    payload['joinBalance']=join_balance()
    from footprint.report import checked as instruction_counts
    payload['dispatch']=instruction_counts()
    if (DATA.parent/'hosted-arm64/chart.json').is_file():
        from hosted.campaign import verify as hosted
        payload['hosted']=hosted()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--note',nargs=3,metavar=('KIND','TITLE','TEXT'))
    parser.add_argument('--source')
    parser.add_argument('--note-only',action='store_true',
                        help='Add a note without recalculating scores during a timed run')
    parser.add_argument('--include-sessions',action='store_true',
                        help='With --note-only, also audit and include newly completed session studies')
    parser.add_argument('--include-sql',action='store_true',
                        help='With --note-only, audit completed SQL campaigns and update their panel')
    args = parser.parse_args()
    if args.include_sessions and not args.note_only:
        parser.error('--include-sessions requires --note-only')
    if args.note_only and not args.note:
        parser.error('--note-only requires --note')
    template = Path(__file__).with_name('progress.template').read_text()
    assert template.count('@@DATA@@') == 1
    notes = [json.loads(entry) for entry in JOURNAL.read_text().splitlines() if entry]
    if args.note_only:
        payload=read_published(template,(ROOT/'PROGRESS.html').read_text(),notes)
        events=[p for p in payload['notes'] if p['kind']=='Milestone']
    else:
        core, expanded = release_history()
        controls = [series(name, src, label, None if direct else name, controls=True)
                    for src,name,label,direct in TRIALS]
        history, events = archive(['click8','full100','release46','release47','grouped8','composite8','filtered100','grouped100','composite100','measures','advertising','strings','substring'])
    stamp = datetime.now(timezone.utc).isoformat(timespec='seconds')
    if args.note:
        kind, title, body = args.note
        notes.append(dict(time=stamp,kind=kind,title=title,body=body,source=args.source))
    for note in notes:
        assert note['kind'] in ('Finding','Testing','Verified','Decision','Benchmark','Next')
        if note.get('source'):
            assert (DATA / note['source']).is_file(), note['source']
    assert notes==sorted(notes,key=lambda n:n['time'])
    journal = sorted(notes+events, key=lambda n:n['time'],reverse=True)
    if args.note_only:
        payload.update(updated=stamp,notes=journal)
        if args.include_sql:
            add_sql(payload)
        if args.include_sessions:
            payload['requests']=request_studies(payload['requests'])
            payload['connected']=connected_studies(payload['connected'])
        publish(payload,template,notes,events,args.note)
        return
    budgets={18:{},14:{}}
    candidate_times={}
    payload = dict(fixed=core, expanded=expanded, trials=controls, history=history, sizes=size_history(),
                   sweeps=sweeps('sweep47','v47'),
                   pressure=sweeps('press47','v47'),
                   standalone=standalone(),
                   workspaces=workspace_comparison('mixed47'),
                   requests=request_studies(),
                   connected=connected_studies(),
                   matched=matched_passes(budgets,candidate_times),
                   labels=EXPANDED, updated=stamp, notes=journal)
    if (DATA.parent/'sql/proofs.json').is_file():
        add_sql(payload)
    sys.path.insert(0,str(ROOT/'benchmarks/vm'))
    from control_distance import report, score
    sys.path.pop(0)
    if (DATA/'sample48-live-spaced-evidence.sha256').is_file():
        payload['fileChecks']=file_checks(score)
    payload['pooled']={}
    for size,name in ((18,'expanded'),(14,'other')):
        observations=[p for calls in budgets[size].values() for p in calls]
        if observations:
            keys=list(observations[0])
            assert len(keys)==size
            payload['pooled'][name]=score(observations,keys)
    payload['repeated']={}
    for reader,studies in candidate_times.items():
        # A study contains both query orders. Include every verified
        # round for a reader once it has two studies on each workload.
        if any(len(studies.get(size,{}))<2 for size in (18,14)):
            continue
        paired={}
        for size,name in ((18,'expanded'),(14,'other')):
            runs=studies[size]
            control=[p for tag in runs for p in budgets[size][tag]]
            trial=[p for records in runs.values() for p in records]
            keys=list(control[0])
            assert len(keys)==size
            assert all(list(a)==list(b)==keys and all(a[k][1]==b[k][1] for k in keys)
                       for a,b in zip(control,trial,strict=True))
            paired[name]=dict(tags=sorted(runs),baseline=score(control,keys),trial=score(trial,keys))
        payload['repeated'][reader]=paired
    distance=DATA/('.distance-%d.tmp'%os.getpid())
    with distance.open('w') as stream, redirect_stdout(stream):
        report(budgets)
    distance.replace(DATA/'distance48.md')
    publish(payload,template,notes,events,args.note)
    for run in (core[-1],expanded[-1]):
        print(f"{run['name']} {run['count']} queries {run['g']:.2f}× {run['s']:.2f}× summed")


def publish(payload,template,notes,events,append):
    html = template.replace('@@DATA@@',json.dumps(payload,ensure_ascii=False).replace('<','\\u003c'))
    tmp = ROOT / ('.progress-%d.tmp'%os.getpid())
    tmp.write_text(html)
    if append:
        with JOURNAL.open('a') as stream:
            print(json.dumps(notes[-1],ensure_ascii=False),file=stream)
    tmp.replace(ROOT/'PROGRESS.html')
    print(f"PROGRESS.html · {len(notes)} notes · {len(events)} milestones · {payload['updated']}")


if __name__=='__main__':
    main()
