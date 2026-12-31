"""Independent row histories. Usable by the offline validator with only the standard library."""

from collections import Counter
from random import Random

from cases import Case
from r2_pages import digest

SEED = 121401
CASE = Case(7, True)


def expected(rows):
    # Each cell is the actual row identity. Equal-size substitutions and
    # doubled rows must change this digest even if COUNT(*) is unchanged.
    matches = Counter(cell for cell, key, _ in rows if key == CASE.key)
    csv = "".join(f"{i},{n}\n" for i, n in sorted(matches.items(), key=lambda x: (-x[1], x[0])))
    return dict(
        sha=digest(csv.encode()),
        rows=len(matches),
        bytes=len(csv),
        preview=csv if len(csv) <= 160 else None,
    )


def histories(seed=SEED):
    rng = Random(seed)

    def make(i):
        # A hot first group, variable selectivity, and an all-cold second
        # group. No NULL or duplicate identity. Non-key values can be NULL.
        for j in range(2048):
            k = i * 2048 + j
            hot = j < 1024 and j % (i % 7 + 2) != 1
            yield (k, 7 if hot else rng.choice((None, 3, 8)), None if k % 17 == 0 else k - 38)

    initial = [r for i in range(16) for r in make(i)]
    appended = initial + list(make(16)) + list(make(17))
    compacted = appended.copy()
    rng.shuffle(compacted)
    changed = [(i + 1000000 if i % 13 == 0 else i, k, v) for i, k, v in compacted]
    removed = [r for r in changed if r[0] % 11]
    return dict(
        initial=initial, append=appended, compact=compacted, substitute=changed, delete=removed
    )
