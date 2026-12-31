"""S14 paired bandwidth sensitivity, one host and the same four workers throughout."""

import argparse
from collections import defaultdict
import gzip
from pathlib import Path
from random import Random
from statistics import median

from evidence import RESULT, MIB, check, encode, hexword, validate_row
from direct_evidence import ENGINES, archive, host_range, inspect_nodes, metrics
from merge_evidence import load

REPS = 10
# Fingerprint of the 48 observed (path, first byte, end byte) tuples,
# including multiplicity. Keeps archived trials comparable across reruns.
RANGES = "edbed7c6e8ee1a15bf9c0d6ac9da78b65bbe28eb4ba0852e4e74e94ab594076b"


def schedule():
    rand = Random(141723)
    for rep in range(REPS):
        engines = list(ENGINES)
        rand.shuffle(engines)
        for engine in engines:
            for k in (1, 2) if (rep + engines.index(engine)) % 2 else (2, 1):
                yield rep, engine, k


def verify(data):
    inspect_nodes(data["nodes"], "mirror", 25, 32)
    old, refs = archive()
    check(
        data["contract"] == load(RESULT / "direct-shared.json.gz")["shared"]["selective/4"],
        "changed link test settings",
    )
    ids, samples, unique = set(), defaultdict(list), set()
    for row, (rep, e, k) in zip(data["rows"], schedule(), strict=True):
        r, traffic = row["trial"], row["traffic"]
        check(
            (row["rep"], r["engine"], row["links"]) == (rep, e, k)
            and r["query"] == "selective"
            and r["readers"] == 4
            and r["sizing"]["fixed"] == 4
            and r["sizing"]["peak_readers"] == 4
            and not r["retries"]
            and r["spec_id"] not in unique,
            "changed topology trial",
        )
        unique.add(r["spec_id"])
        validate_row(r, refs, runtimes=("container",))
        prior = old["selective", e]
        for field in (
            "plan_sha",
            "data_bytes",
            "data_gets",
            "index_bytes",
            "index_gets",
            "tasks",
            "groups",
        ):
            check(r[field] == prior[field], "different range coverage")
        nodes = traffic["by_node"]
        check(
            len(nodes) == 5 and all(n["gets"] > 0 and n["bytes"] > 0 for n in nodes),
            "missing participant",
        )
        check(
            nodes[4] == dict(gets=r["index_gets"], bytes=r["index_bytes"])
            and sum(n["gets"] for n in nodes[:4]) == r["data_gets"]
            and sum(n["bytes"] for n in nodes[:4]) == r["data_bytes"],
            "server and client disagree",
        )
        ids.add(hexword(traffic["ranges"]))
        shares = [sum(n["bytes"] for n in nodes[i::k]) for i in range(k)]
        check(r["ns"] >= max(shares) * 1e9 / (32 * MIB), "faster than modeled bandwidth")
        samples[e, k].append((r, shares))
    check(ids == {RANGES}, "different requested bytes")
    result = {}
    candidate = True
    for e in ENGINES:
        one = samples[e, 1]
        two = samples[e, 2]
        pairs = [(a["ns"], b["ns"]) for (a, _), (b, _) in zip(one, two, strict=True)]
        ratios = [a / b for a, b in pairs]
        # Predeclared in TPCH-PB-PLAN. The decision uses unrounded ratios.
        saved = median(1 - 1 / x for x in ratios)
        wins = sum(x > 1 for x in ratios)
        candidate &= saved >= 0.20 and wins >= 8
        # Sensitivity only. Add one non-overlapped coordination delay
        # to the complete split query, never to every task or GET.
        scenarios = []
        for delay in range(0, 1501, 50):
            change = [1 - (b + delay * 1_000_000) / a for a, b in pairs]
            fraction = median(change)
            faster = sum(p > 0 for p in change)
            scenarios.append(
                dict(
                    ms=delay,
                    saved_pct=round(100 * fraction, 1),
                    wins=faster,
                    passes=fraction >= 0.20 and faster >= 8,
                )
            )
        result[e] = dict(
            single=metrics([r for r, _ in one]),
            split=metrics([r for r, _ in two]),
            paired=round(median(ratios), 3),
            wins=wins,
            saved_pct=round(100 * saved, 1),
            scenarios=scenarios,
            floor=round(median(max(s) for _, s in two) * 1000 / (32 * MIB)),
            second_pct=round(100 * median(s[1] / sum(s) for _, s in two), 1),
        )
    return dict(
        count=len(unique),
        reps=REPS,
        engines=result,
        candidate=candidate,
        host=host_range(data["rows"]),
    )


def main(out):
    from cases import CASES
    from design import comparison
    from direct_fixture import inputs
    from direct_lab import deployment, host_sample
    from query_job import definition
    from trials import summarize

    temp = out.with_suffix(".unverified.gz")
    check(not out.exists() and not temp.exists(), "choose a new receipt")
    pin, reference = inputs(False)
    key = "selective"
    data = {"rows": []}
    with deployment("mirror", delay_ms=25, mib_s=32, topology=True) as (call, nodes, switch):
        data["nodes"] = nodes
        for rep, e, k in [(-1, "zero", 1), (-1, "duckdb", 2), *schedule()]:
            background = host_sample()
            switch(k)
            case = CASES[key]
            spec = definition(
                pin,
                case.sql,
                readers=4,
                batch=2,
                index_window=4,
                codec="zlib1",
                case=case if e == "duckdb" else None,
            )
            spec["options"].update(data_mib=128, reads=64, index_gets=32, index_mib=2)
            check(
                data.setdefault("contract", comparison(spec)) == comparison(spec),
                "settings changed",
            )
            r = call(dict(spec=spec, schedule=dict(fixed=4, max_calls=20)))
            receipt = switch(1)
            check(r["answer"] == reference[key]["answer"], "changed result")
            if rep >= 0:
                data["rows"].append(
                    dict(
                        rep=rep,
                        links=k,
                        traffic=receipt,
                        host=background,
                        trial=summarize("container", "cell", key, spec, r, r["rpc"]),
                    )
                )
            print(
                rep, e, k, round(r["ns"] / 1e6), [n["gets"] for n in receipt["by_node"]], flush=True
            )
    with temp.open("xb") as fp:
        fp.write(gzip.compress(encode(data), mtime=0))
    s = verify(data)
    print("Paired speed ratios", [s["engines"][e]["paired"] for e in ENGINES])
    temp.rename(out)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("out", type=Path)
    main(p.parse_args().out)
