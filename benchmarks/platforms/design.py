"""Frozen scheduling experiment and calibration. No runtime or SDK import."""

import random
from statistics import median

from cases import Case
from r2_pages import check, digest, encode
from sizing import Profile


def comparison(spec, *, vary_merge=False):
    """Only implementation identity and nonce may differ in a paired run.

    The S19 matrix explicitly varies two more dimensions, both recorded
    per sample. Keep every other limit, the query and snapshot fixed.
    """
    options = dict(spec["options"])
    options.pop("engine")
    shared = dict(
        pool=dict(spec["pool"]), sql=spec["sql"], snapshot=digest(encode(spec["pin"])),
        options=options,
    )
    if vary_merge:
        options.pop("groups")
    else:
        shared["codec"] = spec["codec"]
    return shared


# Neither query names nor key values enter the scheduler. The sizes here
# deliberately avoid the calibration inventory's 12/16/128 file counts.
HOLDS = {
    "absent": Case(-77, False),
    "rare": Case(12, False),
    "few": Case(37, True, 8),
    "skew": Case(-18, True, 9),
    "spread": Case(3001, False),
    "wide": Case(2019, True, 20),
    "tail": Case(125, True),
}


def fit(blocks, engine):
    """Only the 128-occurrence calibration runs may inform a profile."""
    samples = [b for b in blocks if b["block"][2] == engine]
    narrow = [r for b in samples if b["block"][1] == 1 for r in b["rows"][1:]]
    wide = [r for b in samples if b["block"][1] == 16 for r in b["rows"][1:]]
    check(all(r["dataset"] == "repeated" for r in narrow + wide), "wrong calibration")
    cost = round(median((r["waves_ns"] - r["rpc"]["span_ns"]) / r["tasks"] for r in narrow) / 1000)
    rtt = round(median(r["rpc"]["span_ns"] / r["data_gets"] for r in narrow) / 1000)
    finish = round(median(r["finish_ns"] + r["feed_ns"] for r in narrow) / 1000)
    shared = round(median(r["data_gets"] * 1e9 / r["waves_ns"] for r in wide))
    return Profile(
        task_us=cost, range_us=rtt, file_us=0, warm=16, finish_us=finish, shared_gets_s=shared
    )


POLICIES = (1, 2, 4, 16, None)
DEADLINES = (350, 1000)
TRIALS = 3
SEED = 907113
ENGINES = ("zero", "duckdb")


def design():
    rng = random.Random(SEED)
    for rep in range(TRIALS):
        cells = [(query, ms, engine) for query in HOLDS for ms in DEADLINES for engine in ENGINES]
        rng.shuffle(cells)
        for query, deadline, engine in cells:
            order = list(POLICIES)
            rng.shuffle(order)
            yield [rep, query, deadline, engine, order]


# Short jobs arrive 3, 6 and 9 ms after the first query begins dispatch.
# A second mix adds a competing 17-task job and two different table versions.
MIXES = {
    "light": [
        ("holdout", "wide", 750),
        ("holdout", "rare", 100),
        ("holdout", "absent", 100),
        ("holdout", "few", 100),
    ],
    "busy": [
        ("holdout", "spread", 750),
        ("holdout", "wide", 750),
        ("pin1", "winner", 100),
        ("pin2", "winner", 100),
    ],
}
ORDERS = ("one-query", "fifo", "round-robin", "auto")
REPEATS = 10


def mixed_design():
    rng = random.Random(720191)
    for rep in range(REPEATS):
        cells = [
            (rt, engine, name) for name in MIXES for engine in ENGINES for rt in ("lambda", "pod")
        ]
        rng.shuffle(cells)
        for rt, engine, name in cells:
            modes = list(ORDERS)
            rng.shuffle(modes)
            yield [rep, rt, engine, name, modes]


def limits(mode):
    check(mode in ORDERS, "unknown policy")
    return {
        "order": "round-robin" if mode in ("round-robin", "auto") else "fifo",
        "active": 1 if mode == "one-query" else 4,
        "queued": 3,
        "max_inflight_bytes": 4 << 20,
        "max_bytes": 8 << 20,
        "max_gets": 512,
        "max_calls": 64,
    }
