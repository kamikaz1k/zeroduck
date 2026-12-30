"""On the Linux guest, time complete local queries against a separate DuckDB scan."""

import argparse
import json
import os
import platform
import random
import shutil
import subprocess
import sys
from hashlib import file_digest
from pathlib import Path
from tempfile import TemporaryDirectory

from cases import CASES
from coordinator import Options, Pool, run
from duck_control import Duck, direct
from native import Zero, image_sha
from r2_pages import Local, check, read_ticket
from space import GIB, require_space

DB = "/store/parquet/duckdb"


def trial(root, binary, db, case, key, readers, batch):
    if key == "direct":
        files = sorted((root / "data").iterdir())
        return direct(db, files, case.sql, readers)
    engine = Zero(binary) if key[0] == "z" else Duck(binary, db, case)
    opts = Options(scan=key[1] == "s", groups=8192)
    return run(
        engine,
        Local(root / "objects", root / "data"),
        read_ticket(root / "pin"),
        case.sql,
        opts,
        Pool(readers=readers, batch_files=batch),
    )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    p.add_argument("--bin", type=Path, default=Path("/inputs/remote"))
    p.add_argument("--db", default=DB)
    p.add_argument("--runs", type=int, default=3)
    p.add_argument("--batch", type=int, default=4)
    p.add_argument("--cases", nargs="+", default=["selective", "all"], choices=CASES)
    p.add_argument("--readers", nargs="+", type=int, default=[1, 2, 4])
    methods = ["zi", "di", "zs", "ds", "direct"]
    p.add_argument("--methods", nargs="+", choices=methods, default=methods)
    p.add_argument("--single", help=argparse.SUPPRESS)
    a = p.parse_args()
    if a.single:
        row = trial(a.source, a.bin, a.db, CASES[a.cases[0]], a.single, a.readers[0], a.batch)
        row["answer"].pop("preview")
        print(json.dumps(row, separators=(",", ":")))
        return

    ref = json.loads((a.source / "reference.json").read_text())
    version = subprocess.check_output([a.db, "-version"], text=True).strip()
    check(version.startswith("v" + ref["duckdb"] + " "), "DuckDB version mismatch")
    cpus = sorted(os.sched_getaffinity(0))
    check(len(cpus) >= max(a.readers), "insufficient CPU allocation")
    rng = random.Random(917)
    with TemporaryDirectory(prefix="zd-real-") as tmp:
        # Never benchmark host/guest file sharing. Preflight all original objects
        # by an independent directory listing. No planner involved in the scan.
        root = Path(tmp)
        # Allow an entire projected copy, per-process spill and overhead.
        # Re-check outside each query clock. Files removed inside a VM can
        # still consume host blocks until the guest disk is discarded.
        source_bytes = sum(p.stat().st_size for p in (a.source / "data").iterdir())
        spill = (max(a.readers) + 1) * Options().scratch_mib * (1 << 20)
        trial_bytes = source_bytes + spill + GIB
        require_space(a.source, root, source_bytes + trial_bytes)
        shutil.copytree(a.source / "objects", root / "objects")
        shutil.copyfile(a.source / "pin", root / "pin")
        shutil.copytree(a.source / "data", root / "data")
        sources = sorted((root / "data").iterdir())
        check(len(sources) == ref["files"], "independent inventory count")
        for obj in sources:
            with obj.open("rb") as f:
                check(file_digest(f, "sha256").hexdigest() == obj.name, "original object changed")
        print(
            json.dumps(
                {
                    "machine": platform.machine(),
                    "version": version,
                    "python": platform.python_version(),
                    "cpu_ids": cpus[: max(a.readers)],
                    "order_seed": 917,
                    "binary": {n: image_sha(a.bin / n) for n in ("plan", "partial", "gather")},
                    "files": len(sources),
                    "rows": ref["rows"],
                    "size": sum(f.stat().st_size for f in sources),
                    "batch": a.batch,
                    "runs": a.runs,
                }
            ),
            flush=True,
        )
        for name in a.cases:
            expected = ref["cases"][name]["answer"].copy()
            expected.pop("preview")
            check(ref["cases"][name]["sql"] == CASES[name].sql, "changed SQL")
            # A fresh child bounds the peak RSS sample to one coordinator.
            # Host interpreter and VM startup are outside all timed queries.
            for repeat in range(a.runs):
                order = [(w, method) for w in a.readers for method in a.methods]
                rng.shuffle(order)
                for readers, method in order:
                    require_space(a.source, root, trial_bytes)
                    cmd = [
                        "taskset",
                        "-c",
                        ",".join(map(str, cpus[:readers])),
                        sys.executable,
                        "-B",
                        "-S",
                        __file__,
                        str(root),
                        "--single",
                        method,
                        "--bin",
                        str(a.bin),
                        "--db",
                        a.db,
                        "--cases",
                        name,
                        "--readers",
                        str(readers),
                        "--batch",
                        str(a.batch),
                    ]
                    row = json.loads(subprocess.check_output(cmd, timeout=480))
                    check(row["answer"] == expected, "wrong answer")
                    row.update(case=name, repeat=repeat, method=method, readers=readers)
                    print(json.dumps(row, separators=(",", ":")), flush=True)
                    print(
                        name,
                        repeat,
                        readers,
                        method,
                        f"{row['ns'] / 1e6:.1f} ms",
                        file=sys.stderr,
                        flush=True,
                    )


if __name__ == "__main__":
    main()
