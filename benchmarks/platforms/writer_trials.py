"""Read coexisting Iceberg snapshots under identical budgets on the private TLS mirror."""

import argparse
import gzip
import json
from hashlib import sha256
from pathlib import Path
from random import Random

from cases import CASES, Case
from design import comparison
from direct_lab import deployment, host_sample
from query_job import definition
from r2_pages import check, encode, read_ticket

ROOT = Path(".build/iceflow")
SCALES = (4095, 4096, 4097, 40970, 409700)


def expected(v):
    raw = (v + "\n").encode()
    return dict(
        bytes=len(raw), sha=sha256(raw).hexdigest(), rows=1, preview=raw.decode()
    )


def scenarios(scales, actual):
    refs = json.loads(Path(".build/remote-stream/reference.json").read_bytes())
    check(
        refs["duckdb"] == "2.0.1" and refs["rows"] == 1347714137,
        "unexpected CELLxGENE reference",
    )
    routes = {}
    cases = {}
    for n, folder in scales.items():
        run = f"{n:016x}"
        routes[run] = folder / "pages", ROOT / "inventory" / "data"
        for when, i in (("before", n), ("after", n + 1)):
            pin = dict(read_ticket(folder / f"pin-{i}"), mode="emulator", run=run)
            case = Case(-(n + 1), False)
            answer = expected("0,NULL" if when == "before" else f"1,{n + 1}")
            cases[f"{n}/{when}"] = pin, case, answer
        # Stable lookup on the original pin after the update.
        old = dict(read_ticket(folder / f"pin-{n}"), mode="emulator", run=run)
        cases[f"{n}/old"] = old, Case(-37, False), expected("1,37")
    if actual is not None:
        run = "c000000000000000"
        routes[run] = actual / "pages", actual.parent / (actual.name + "-src") / "data"
        for n in (81, 45):
            pin = dict(read_ticket(actual / f"pin-{n}"), mode="emulator", run=run)
            for name in ("rare", "selective", "absent"):
                case = CASES[name]
                check(case.sql == refs["cases"][name]["sql"], "wrong reference SQL")
                cases[f"cells-{n}/{name}"] = pin, case, refs["cases"][name]["answer"]
    return routes, cases


def run(scales, actual, out, count):
    routes, cases = scenarios(scales, actual)
    archive = dict(count=count, shared={}, refs={}, rows=[])
    rng = Random(19102)
    pins = {(p["run"], p["root"][0]): p for p, _, _ in cases.values()}
    with deployment("mirror", ice=routes, pins=tuple(pins.values())) as (call, nodes):
        archive["nodes"] = nodes
        for rep in range(count + 1):
            order = list(cases)
            if rep:
                rng.shuffle(order)
            for name in order:
                pin, case, answer = cases[name]
                archive["refs"][name] = answer
                for engine in (
                    ("zero", "duckdb") if rep % 2 == 0 else ("duckdb", "zero")
                ):
                    spec = definition(
                        pin,
                        case.sql,
                        readers=4,
                        batch=2,
                        index_window=4,
                        codec="zlib1",
                        case=case if engine == "duckdb" else None,
                    )
                    spec["options"].update(
                        data_mib=256, reads=128, index_gets=64, index_mib=4
                    )
                    settings = comparison(spec)
                    check(
                        archive["shared"].setdefault(name, settings) == settings,
                        "resource mismatch",
                    )
                    if rep == 0:
                        print("Validate", name, engine, flush=True)
                    row = call(dict(spec=spec, schedule=dict(fixed=4)))
                    check(
                        row["answer"] == answer
                        and not row["scan"]
                        and row["handoff"] == "direct",
                        "answer or route",
                    )
                    check(
                        not any(m["put"] or m["tx"] for m in row["traffic"].values()),
                        "object write",
                    )
                    row.update(host=host_sample(), name=name, rep=rep)
                    if rep:
                        archive["rows"].append(row)
                    else:
                        print(
                            round(row["ns"] / 1e6, 2),
                            row["index_bytes"],
                            row["data_bytes"],
                            row["index_gets"],
                            flush=True,
                        )
            print("Finished", rep, flush=True)
    with out.open("xb") as fp:
        fp.write(gzip.compress(encode(archive), mtime=0))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--count", type=int, default=12)
    parser.add_argument("--scales", nargs="*", type=int, choices=SCALES, default=SCALES)
    parser.add_argument("--suffix", default="c")
    parser.add_argument("--actual", type=Path)
    a = parser.parse_args()
    run({n: ROOT / f"pub{n}{a.suffix}" for n in a.scales}, a.actual, a.out, a.count)
