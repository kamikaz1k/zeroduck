"""Audit candidate passes, separating scalar byte DISTINCT from other operations."""
from argparse import ArgumentParser
from collections import defaultdict
from statistics import median

from lend_summary import checked
from matched_effects import measure, verified
from paired_lists import ALTERNATE, EXPANDED, LABELS, TRACES


CANDIDATES = {'direct-lend': 'lent-one', 'direct-pages': 'lend-meter'}
BYTE_KEYS = ('phrases100', 'check-original', 'check-titles', 'check-campaign')


def groups(keys, reader, checks):
    assert keys in (list(EXPANDED), list(ALTERNATE))
    active, idle, other = [], [], []
    observed = []
    for k in keys:
        if k not in BYTE_KEYS:
            other.append(k)
            continue
        data = list(checks[k, CANDIDATES[reader], '+'].values())
        busy = sum(row[1] > 0 for row in data)
        (active if busy else idle).append(k)
        observed.append((k, busy, len(data), median(row[5] for row in data)))
    assert set(active + idle + other) == set(keys)
    assert len(active + idle + other) == len(keys)
    return [('All', keys), ('Had help', active), ('No help seen', idle),
            ('Other operations', other)], observed


def describe(reader, passes, subsets):
    print('| Queries | Count | A | B | vs v47 | Faster | CPU | Saved ms | v47 vs DuckDB | Trial vs DuckDB | At 2× | Gap ms | Reads |')
    print('|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|')
    for label, keys in subsets:
        if not keys:
            continue
        r = measure(reader, keys, passes)
        cpu = '—' if r['cpu'] is None else f"{r['cpu']:.3f}×"
        reads = ' / '.join(map(str, r['reads']))
        print(f"| {label} | {len(keys)} | {r['a']:.3f}× | {r['b']:.3f}× | "
              f"{r['relative']:.3f}× | {r['wins']}/{r['count']} | {cpu} | "
              f"{r['delta']:+.2f} | {r['old']:.3f}× | {r['new']:.3f}× | "
              f"{r['hits']}/{r['count']} | {r['gap']:+.2f} | {reads} |")
    print()


def report(tags):
    assert tags and len(tags) == len(set(tags))
    checks, _ = checked(TRACES/'lend48-work.csv')
    blocks = defaultdict(list)
    for tag in tags:
        reader, keys, passes = verified(tag)
        assert reader in CANDIDATES and len(passes) == 24
        blocks[reader, tuple(keys)].append((tag, passes))
    print('# Idle workers on complete passes\n')
    print('Each pass includes v47, the combined reader and DuckDB. The combined '
          'reader also includes direct offsets, compact reducer indexes and an '
          'extra prefetch. The comparisons here measure their joint effect. '
          'See the separate four-reader comparison to isolate the workers.\n')
    print('The grouping uses [separate instrumented runs](lend48-work.md) of the '
          'same files-first schedule and helper limit on the v47 base. Had help '
          'means at least one such run acquired a page. No help seen contains '
          'the other scalar string DISTINCT cases. Which workers actually ran '
          'can vary. There are no counters in the timed reader.\n')
    print('Add times within each pass before comparing. A and B are median '
          'speedups over v47 in the two orders. Faster counts strict wins over '
          'v47. CPU uses guest-wide time and can include other activity. '
          'Savings are paired median milliseconds against v47. At 2× counts '
          'passes taking at most half DuckDB’s time. A positive median gap '
          'is the time in milliseconds still to save. Reads counts calls with '
          'positive guest read volume for v47, trial and DuckDB.\n')
    for (reader, names), trials in blocks.items():
        keys = list(names)
        subsets, observed = groups(keys, reader, checks)
        title = 'Expanded 18' if keys == list(EXPANDED) else 'Other 14'
        print(f'## {title} · {reader}\n')
        for k, active, total, share in observed:
            print(f'- {LABELS[k]} had helpers in {active}/{total} instrumented '
                  f'calls. Their median share of newly observed keys was {share:.2%}.')
        print()
        for tag, passes in trials:
            print(f'### [{tag}]({tag}.md)\n')
            describe(reader, passes, subsets)
        if len(trials) > 1:
            half = len(trials[0][1]) // 2
            ordered = [p for ix in (0, half) for _, trial in trials
                       for p in trial[ix:ix+half]]
            print(f'### Pooled · {len(ordered)} passes\n')
            describe(reader, ordered, subsets)


if __name__ == '__main__':
    assert __debug__
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('tags', nargs='+')
    report(parser.parse_args().tags)
