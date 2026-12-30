"""Bounded pools on a logical PB and on 4,097 physically different small Parquet inputs."""

import argparse
import json
import os
import random
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from bench import DB
from cases import CASES, Case
from coordinator import Options, Pool, run
from duck_control import Duck
from native import Zero, image_sha
from r2_pages import MIB, Local, check, read_ticket
from space import GIB, require_space

CASES_HERE = {
    "near64": Case(2, True),
    "far64": Case(-3, True),
    "absent80": Case(0, False),
    "distinct": CASES["full-output"],
}


def inventory(study):
    if study == "capacity":
        for rep in range(3):
            for name in ("near64", "far64"):
                for w in (1, 2, 4):
                    for method in ("zi", "di"):
                        yield name, rep, w, method
        for method in ("zi", "di"):
            yield "absent80", 0, 4, method
    else:
        for method in ("zi", "di", "zs", "ds"):
            yield "distinct", 0, 4, method


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("study", choices=("capacity", "distinct"))
    p.add_argument("source", type=Path)
    p.add_argument("--bin", type=Path, default=Path("/inputs/remote"))
    p.add_argument("--db", default=DB)
    p.add_argument("--single", nargs=3, help=argparse.SUPPRESS)
    a = p.parse_args()
    capacity = a.study == "capacity"
    batch = 2 if capacity else 8
    groups = 4096 if capacity else 128
    ref = json.loads((a.source / "reference.json").read_text())
    if a.single:
        method, name, width = a.single
        case = CASES_HERE[name]
        check(ref["cases"][name]["sql"] == case.sql, "SQL changed")
        engine = Zero(a.bin) if method[0] == "z" else Duck(a.bin, a.db, case)
        result = run(
            engine,
            Local(a.source / "objects"),
            read_ticket(a.source / "pin"),
            case.sql,
            Options(scan=method[1] == "s", groups=groups),
            Pool(int(width), batch),
        )
        check(result["answer"] == ref["cases"][name]["answer"], "answer changed")
        check(
            result["plan_sha"] == (ref["plans"][name] if capacity else ref["plan_sha"]),
            "wrong occurrences or masks",
        )
        result["answer"].pop("preview")
        print(json.dumps(result, separators=(",", ":")))
        return

    cpus = sorted(os.sched_getaffinity(0))[:4]
    check(len(cpus) == 4, "need four guest CPUs")
    version = subprocess.check_output([a.db, "-version"], text=True).strip()
    check(version.startswith("v" + ref["duckdb"] + " "), "DuckDB changed")
    env = os.environ.copy()
    if capacity:
        # With at most eight staged groups of 5.77 MB, the 64 MiB Linux
        # tmpfs accommodates the sparse files without churning the VM disk.
        check(shutil.disk_usage("/dev/shm").free >= 52 * MIB, "tmpfs too small")
        env["TMPDIR"] = "/dev/shm"
    with TemporaryDirectory(prefix="zd-scale-", dir="/tmp") as folder:
        local = Path(folder)
        # These two fixtures occupy under 0.5 GiB each on disk. Include
        # room for transient group state, spills and filesystem metadata.
        require_space(a.source, local, 3 * GIB)
        shutil.copytree(a.source / "objects", local / "objects")
        for name in ("pin", "reference.json"):
            shutil.copyfile(a.source / name, local / name)
        source = json.loads((a.source / "source.json").read_text())
        print(
            json.dumps(
                {
                    "study": a.study,
                    "source": source,
                    "version": version,
                    "cpu_ids": cpus,
                    "order_seed": 11247,
                    "batch": batch,
                    "keys": groups,
                    "storage": "tmpfs" if capacity else "disk",
                    "binary": {n: image_sha(a.bin / n) for n in ("plan", "partial", "gather")},
                }
            ),
            flush=True,
        )
        order = list(inventory(a.study))
        random.Random(11247).shuffle(order)
        for name, rep, w, method in order:
            require_space(a.source, local, 2 * GIB)
            cmd = [
                "taskset",
                "-c",
                ",".join(map(str, cpus[:w])),
                sys.executable,
                "-B",
                "-S",
                __file__,
                a.study,
                str(local),
                "--bin",
                str(a.bin),
                "--db",
                a.db,
                "--single",
                method,
                name,
                str(w),
            ]
            row = json.loads(subprocess.check_output(cmd, env=env, timeout=360))
            row.update(case=name, repeat=rep, readers=w, method=method)
            print(json.dumps(row, separators=(",", ":")), flush=True)
            print(name, rep, w, method, f"{row['ns'] / 1e6:.1f} ms", file=sys.stderr, flush=True)


if __name__ == "__main__":
    main()
