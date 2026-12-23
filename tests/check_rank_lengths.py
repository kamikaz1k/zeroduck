"""Use a row-by-row model and check every accepted winner and boundary tie."""
from collections import Counter
from itertools import product
from random import Random
import sys

sys.path.insert(0, 'benchmarks/vm')
import numpy as np
from rank_lengths import MODES, ORDERS, certify, evaluate, protection
from topk_bounds import Events


def boundary(n, k):
    return n.most_common(k)[-1][1] if len(n) >= k else 0


def winners(n, k):
    cut = boundary(n, k)
    return {q: v for q, v in n.items() if v >= cut}


def attempt(rows, hashes):
    names = list(dict.fromkeys(x for x, _, _ in rows))
    values = list(dict.fromkeys(y for _, y, _ in rows)) or [None]
    def ids(xs):
        return np.array(xs, dtype=np.int32)
    stream = Events(names, values, ids([names.index(v) for v, _, _ in rows]),
                    ids([values.index(y) for _, y, _ in rows]), ids([p for _, _, p in rows]),
                    None, [(False, 200, 90, None), (True, 240, 120, None),
                           (True, 450, 220, None)], len(rows)).prepare()
    offsets = ids([hashes[k] for k in names])
    truth = Counter((x, y) for x, y, _ in rows)
    n = 0
    for mode in MODES:
        flags = protection(stream, mode, 64)
        def index(x):
            return len(x) if mode != 'low8' else len(x) % 256
        seen = Counter((p, index(x)) for x, y, p in rows if p and len(x) >= 64)
        expected = [bool(p and len(x) >= 64 and mode != 'omit' and seen[p, index(x)] > 1)
                    for x, y, p in rows]
        assert flags.tolist() == expected
        for direction, minimum in product(ORDERS, (64, 128, 256)):
            decisions = {}
            counts = Counter()
            source = list(zip(rows, expected, strict=True))
            if direction == 'reverse':
                source.reverse()
            for (x, y, p), keep in source:
                if p and len(x) >= minimum and hashes[x] not in decisions:
                    decisions[hashes[x]] = keep
                    if not keep:
                        continue
                counts[x, y] += 1
            unknown = {h for h, kept in decisions.items() if not kept}
            worst = max((v for (x, y), v in counts.items() if
                         len(x) >= minimum and hashes[x] in unknown), default=0)
            missing = set(names) - {x for x, _ in counts}
            skipped = sum((max(len(x), 12)+27)//8*8 for x in missing)
            for r in evaluate(stream, offsets, flags, direction, minimum, (1, 2, 5, 63)):
                k = r['k']
                assert r['cutoff'] == boundary(counts, k)
                assert r['occupied'] == len(decisions) and r['omitted'] == len(unknown)
                assert r['touched'] == 4096*len({h//4096 for h in decisions})
                assert r['uncertain'] == worst and r['skipped_bytes'] == skipped
                assert r['singles'] == len(missing)
                if r['outcome'] in ('ordinary', 'proven'):
                    assert winners(counts, k) == winners(truth, k)
                    assert r['second_pass'] == 0
                else:
                    assert r['second_pass'] == 430 and r['saved'] <= 0
                n += 1
    return n


def exhaustive():
    count = 0
    for visible in product(range(5), repeat=3):
        observed = Counter(dict(enumerate(visible)))
        for possible in product(range(2), repeat=3):
            high = max((v for v, flag in zip(visible, possible) if flag), default=0)
            for k in range(1, 4):
                if certify(boundary(observed, k), high, True) != 'proven':
                    continue
                for bump in product(*(range(e+1) for e in possible)):
                    actual = observed + Counter(dict(enumerate((*bump, 1))))
                    assert winners(actual, k) == winners(observed, k)
                    count += 1
    return count


if __name__ == '__main__':
    assert __debug__
    widths = (1, 63, 64, 64, 65, 127, 128, 255, 256, 319, 320, 512, 4096, 4096)
    names = [bytes([i])*w for i, w in enumerate(widths)]
    rng = Random(327989)
    checks = attempt([], {})
    for i in range(55):
        hashes = {x: rng.choice([0, 4095, 4096, 2**22-1, i]) if i%4 else 4095 for x in names}
        rows = [(rng.choice(names), rng.choice([None, -2**63, 0, 2**63-1]), rng.randint(0, 2))
                for _ in range(i*3+2)]
        checks += attempt(rows, hashes)
    long_key = b'x'*(2**20)
    checks += attempt([(long_key, 1, 1), (names[8], 1, 1), (long_key, 0, 2)],
                      {long_key: 2**22-1, names[8]: 2})
    print(f'Checked {exhaustive():,} accepted rank completions and {checks:,} row simulations')
