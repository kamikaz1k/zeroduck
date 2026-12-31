"""Indexed S19 crossover on the same preallocated Linux slots for both engines."""

import argparse
import gzip
from hashlib import file_digest
from pathlib import Path
from random import Random

from cases import CASES, Case
from design import comparison
from direct_fixture import inputs as mirror_inputs
from direct_lab import deployment
from fixtures_lab import inputs
from lab import LAB
from oracle import reference
from query_job import definition
from r2_pages import check, encode
from trials import scenario


def top():
    import duckdb

    case = Case(1805, True, 10)
    paths = []
    for path in (LAB / "million-objects").iterdir():
        with path.open("rb") as f:
            if f.read(4) == b"PAR1":
                f.seek(0)
                check(
                    path.name == file_digest(f, "sha256").hexdigest(), "changed source"
                )
                paths.append(str(path))
    check(len(paths) == 16 and duckdb.__version__ == "2.0.1", "pin oracle")
    with duckdb.connect(config={"threads": 1, "memory_limit": "256MiB"}) as db:
        db.read_parquet(paths).create_view("t")
        return case, reference(db, case.sql)


def cases(name, engine, ten):
    control = engine == "duckdb"
    if name == "cell":
        pin, ref = mirror_inputs(False)
        case = CASES["selective"]
        answer = ref["selective"]["answer"]
        batch = 2
    elif name == "top":
        pin, _ = inputs("million")
        case, answer = ten
        batch = 1
    else:
        data, q, batch = {
            "all": ("million", "distinct", 1),
            "overlap": ("repeated", "dense-groups", 8),
            "small": ("pin1", "complete", 1),
            "empty": ("pin1", "empty", 1),
            "nulls": ("pin1", "null-keys", 1),
            "ties": ("pin1", "high", 1),
            "signed": ("pin1", "limits", 1),
            "hot": ("pin1", "winner", 1),
        }[name]
        return scenario(data, q, engine, 4, batch=batch)
    spec = definition(
        pin,
        case.sql,
        readers=4,
        batch=batch,
        index_window=4,
        codec="zlib1",
        case=case if control else None,
    )
    if name == "cell":
        spec["options"].update(data_mib=128, reads=64, index_gets=32, index_mib=2)
    return spec, answer


def run(target, out, count):
    rand = Random(191219)
    names = ["cell"] if target == "mirror" else ["small", "overlap", "all", "top"]
    ten = top() if target != "mirror" else None
    archive = dict(
        target=target, count=count, shared={}, references={}, rows=[], checks=[]
    )
    with deployment(target) as (call, nodes):
        archive["nodes"] = nodes

        def execute(name, engine, fan, rep=0, fault=None, groups=8192):
            spec, answer = cases(name, engine, ten)
            spec["options"]["groups"] = groups
            msg = dict(spec=spec, schedule={"fixed": 4}, reducers=fan)
            if fault:
                msg["fault"] = fault
            r = call(msg)
            check(
                r["answer"] == answer and not r["scan"] and r["handoff"] == "direct",
                "wrong answer or mode",
            )
            check(
                all(not v["put"] and not v["tx"] for v in r["traffic"].values()),
                "storage write",
            )
            check(
                not r.get("exchange", {}).get("uncertain_calls"), "unmeasured transfer"
            )
            key = f"{name}/{groups}"
            shared = comparison(spec)
            check(
                archive["shared"].setdefault(key, shared) == shared, "unmatched limits"
            )
            check(
                archive["references"].setdefault(name, answer) == answer,
                "changing oracle",
            )
            r.update(name=name, rep=rep, fan=fan, fault=fault, settings=key)
            if rep > 0:
                archive["rows"].append(r)
            if rep < 0:
                archive["checks"].append(r)
            return round(r["ns"] / 1e6)

        if target == "emulator":
            for engine in ("zero", "duckdb"):
                for fan in (2, 4):
                    for name in ("empty", "nulls", "ties", "signed", "hot"):
                        execute(name, engine, fan, -1)
                    for fault in ("map", "owner"):
                        execute("small", engine, fan, -1, fault=fault)
                    execute("ties", engine, fan, -1, groups=8)
            print("edge cases and reply loss passed", flush=True)
        for rep in range(count + 1):
            rand.shuffle(names)
            for name in names:
                fans = [1, 2, 4]
                rand.shuffle(fans)
                times = {}
                for fan in fans:
                    engines = (
                        ("zero", "duckdb") if (rep + fan) % 2 else ("duckdb", "zero")
                    )
                    for engine in engines:
                        times[f"{engine}/{fan}"] = execute(name, engine, fan, rep)
                print(target, rep, name, times, flush=True)
    out.write_bytes(gzip.compress(encode(archive), mtime=0))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--target", choices=["emulator", "mirror"], required=True)
    p.add_argument("--runs", type=int, default=20)
    p.add_argument("--out", type=Path, required=True)
    args = p.parse_args()
    run(args.target, args.out, args.runs)
