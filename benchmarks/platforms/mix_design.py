"""Frozen S17 traffic and policy comparisons. Workers see no labels or future arrivals."""

from dataclasses import asdict
from itertools import product
from random import Random

from cases import Case
from r2_pages import MIB, check
from sizing import Profile

# Independent of S14. Draw without replacement by file count and longest
# within-file posting only. All queries are equality probes on the same pin.
SEED = 171423
STRATA = ((1, 1, 1, 3), (2, 3, 1, 3), (6, 10, 2, 2), (14, 18, 2, 2), (28, 35, 3, 3), (1, 1, 7, 1))
KEYS = (3024, 20378, 1196, 8051, 18508, 9599, 18310, 22283, 12033, 8933, 421, 21283, 3947, 19077)
GROUP = (1, 4, 6, 8, 10, 12)
ITEMS = {str(k): Case(k, i in GROUP, 10 if i in GROUP else 0) for i, k in enumerate(KEYS)}
ITEMS["miss"] = Case(-2, False)
# Open-loop arrivals in milliseconds. A two-scenario holdout with rotating
# keys, no simultaneous replay of the same request. Odd and even rounds
# also switch which short query is a grouped query.
MIXES = {
    "paced": ((0, (8, 9)), (35, (0, 1)), (55, ()), (75, (4, 5)), (100, (2, 0)), (140, (6, 7))),
    "burst": (
        (0, (10, 11, 12)),
        (3, (7, 6)),
        (6, (1, 2)),
        (9, ()),
        (12, (13,)),
        (15, (3, 4)),
        (18, (0, 1)),
    ),
}
POLICIES = ("one", "two", "four", "auto", "balanced")
FIXED = {"one": 1, "two": 2, "four": 4}
LINKS = {"local": (0, 0, 20), "shared": (25, 32, 20)}
POOL = dict(
    active=3,
    queued=4,
    max_inflight_bytes=48 * MIB,
    max_calls=96,
    max_gets=192,
    max_bytes=256 * MIB,
    hold_uncertain=True,
    order="round-robin",
)
BUDGET = dict(data_mib=128, reads=64, index_mib=2, index_gets=32, result_mib=4)
LIMITS = dict(max_calls=24, max_inflight_mib=48)
TARGETS = {"local": (125, 1000), "shared": (500, 6000)}


def mix(mode, name, rep):
    for ms, choices in MIXES[name]:
        k = choices[rep % len(choices)] if choices else -1
        key = "miss" if k < 0 else str(KEYS[k])
        yield ms, key, TARGETS[mode][int(k >= 6)], "short" if k < 6 else "long"


def schedule(mode):
    rand = Random(SEED)
    for rep in range(LINKS[mode][2]):
        cells = list(product(MIXES, POLICIES))
        rand.shuffle(cells)
        for name, policy in cells:
            engines = (
                ("zero", "duckdb") if (rep + POLICIES.index(policy)) % 2 else ("duckdb", "zero")
            )
            for engine in engines:
                yield rep, name, policy, engine


def calibration(reads, mode, engine):
    """Use only the prior one-query S14 cohort, never a timed mix."""

    def sample(link, key, w):
        return next(v for v in reads[link][key] if v["engine"] == engine and v["workers"] == w)

    rare = sample("local", "rare", 1)
    one = sample(mode, "selective", 1)
    wide = sample(mode, "selective", 4)
    ms, rate, _ = LINKS[mode]
    mib = one["parquet"] / MIB
    single = round(1000 * mib / max(1, one["read"] - ms * one["gets"]))
    shared = rate or round(4000 * mib / wide["read"])
    check(rare["worker"] > rare["read"] and single > 0, "invalid calibration")
    return asdict(
        Profile(
            task_us=(rare["worker"] - rare["read"]) * 1000,
            file_us=0,
            range_us=ms * 1000,
            reader_mib_s=single,
            shared_mib_s=shared,
            warm=4,
            cold_ms=0,
            finish_us=one["finish"] * 1000,
            reply_pct=1,
        )
    )
