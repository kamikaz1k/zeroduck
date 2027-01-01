"""Price the actual ./zeroduck command at every file count on the same inputs."""
import argparse
import random
import sys
import time
from pathlib import Path

from cases import cases, require
from collect import PROBES, WORK, SEED, event, read_env, sample


def balanced(rounds, seed):
    """Latin squares with every ordered pair of neighbours equally frequent."""
    require(rounds > 0 and rounds % 4 == 0, "use complete squares")
    rng = random.Random(seed)
    engines = list(PROBES)
    for _ in range(rounds // 4):
        rng.shuffle(engines)
        order = [[engines[(k+j)%4] for j in (0,1,3,2)] for k in range(4)]
        rng.shuffle(order)
        yield from order


def bound(c):
    # The shell canonicalizes file names. Give all four the same absolute
    # paths including those embedded in the SQL text.
    paths = [str(Path(p).resolve()) for p in c["paths"]]
    sql = c["sql"]
    for before, after in zip(c["paths"], paths, strict=True):
        require("'" + before + "'" in sql, f"unbound path in {c['key']}")
        sql = sql.replace("'" + before + "'", "'" + after + "'")
    return dict(c, paths=paths, sql=sql)


def main(args):
    env = read_env()
    selected = [bound(c) for c in cases(WORK) if c["suite"] != "probe" and
                (not args.only or c["key"] in args.only)]
    require(selected and (not args.only or set(args.only) == {x["key"] for x in selected}), "missing cases")
    event("begin", policy=env, start=int(time.time()), cpus=args.cpus, engines=PROBES, mode="entry",
          count=len(selected), rounds=args.rounds)
    for i, c in enumerate(selected):
        checks = [sample(c, e, args.cpus, "fresh") for e in PROBES]
        require(len({(r["sha"],r["rows"]) for r in checks}) == 1, "preflight mismatch")
        event("checked", key=c["key"], sha=c["sha"], suite=c["suite"], rows=checks[0]["rows"])
        for rep, order in enumerate(balanced(args.rounds, SEED+i)):
            for seat, e in enumerate(order):
                event("sample", key=c["key"], engine=e, repeat=rep, seat=seat, mode="fresh",
                      **sample(c, e, args.cpus, "fresh"))
        print(c["key"], "OK", file=sys.stderr, flush=True)
    require(env == read_env(), "images changed")
    event("end", end=int(time.time()))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--rounds", type=int, default=8)
    p.add_argument("--cpus", type=int, choices=(4,8), default=8)
    p.add_argument("--only", nargs="+")
    main(p.parse_args())
