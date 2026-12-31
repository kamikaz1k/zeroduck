"""S19. Compare matched worker pools and isolate the Mac bridge as a diagnostic."""

import argparse
import gzip
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from contextlib import nullcontext
from pathlib import Path
from random import Random

from design import comparison
from duck_control import db_args
from fleet import disk
from lab import LAB, lab_id, run
from native_lab import coordinator
from r2_pages import check, digest, encode, hexword, integer
from trials import once, scenario

# Read only configuration/counters, outside timed queries. Require cgroup v2.
PROBE = """
import hashlib, json, os
from pathlib import Path
root = Path('/sys/fs/cgroup')
def get(name):
    return (root / name).read_text().strip()
quota, period = map(int, get('cpu.max').split())
events = dict(x.split() for x in get('memory.events').splitlines())
tmp = os.statvfs('/tmp')
print(json.dumps(dict(cpu=quota / period, ram=int(get('memory.max')),
                      swap=int(get('memory.swap.max')), oom=int(events['oom_kill']),
                      tmp=tmp.f_blocks * tmp.f_frsize,
                      control=hashlib.sha256(Path('/var/task/duck_control.py').read_bytes()).hexdigest())))
"""


def resources(driver):
    ids = [hexword((LAB / f"lambda-{i}.id").read_text().strip()) for i in range(4)]
    if driver:
        image = (LAB / "driver").read_text().strip()
        identity = run(
            "docker", "ps", "--no-trunc", "-q", "--filter", "ancestor=" + image,
            "--filter", "label=org.zeroduck.study=" + lab_id(),
        )
        ids.append(hexword(identity))
    check(len(set(ids)) == len(ids), "duplicate capacity")

    def inspect(ident):
        return json.loads(run("docker", "exec", ident, "/var/lang/bin/python", "-B", "-c", PROBE))

    with ThreadPoolExecutor(5) as pool:
        limits = list(pool.map(inspect, ids))
    return dict(ids=digest(encode(ids)), limits=limits)


def check_spill():
    """Out of band. Make this CLI exercise the configured cap, even if the query fits."""
    worker = hexword((LAB / "lambda-0.id").read_text().strip())
    # Digest of row order, cross-checked with an in-memory query on DuckDB 2.0.1.
    sql = (
        "SET memory_limit='14MiB'; SELECT sum(i::HUGEINT*n) FROM "
        "(SELECT i,row_number() OVER(ORDER BY hash(i),i) n FROM range(900000) t(i));"
    )
    for amount in (0, 48):
        args = db_args("/var/task/duckdb", sql, scratch=amount, work="/tmp")
        proc = subprocess.run(
            ["docker", "exec", worker, *args], capture_output=True, timeout=30, check=False
        )
        if amount == 0:
            check(
                proc.returncode == 1 and not proc.stdout and b"max_temp_directory_size" in proc.stderr,
                "unverified zero spill limit",
            )
        else:
            check(
                proc.returncode == 0 and proc.stdout == b"182265206105315800\n",
                "DuckDB spill result",
            )


def study(driver, count, out, *, uniform=False):
    from merge_evidence import CELLS, check_limits, check_row, report

    disk()
    check(not out.exists(), "use a fresh output path")
    rnd = Random(1904)
    target = "uniform" if uniform else ("linux" if driver else "bridge")
    cfg = coordinator(4, memory_mib=driver, uniform=uniform) if driver else nullcontext(once)
    archive = dict(target=target, driver=driver, blocks=[], repeats=count)
    with cfg as query:
        archive["before"] = resources(driver)
        check_limits(archive["before"], driver, uniform)
        common = None
        for block in range(count + 1):
            order = list(CELLS)
            rnd.shuffle(order)
            rows = []
            for engine, cap, codec in order:
                spec, answer = scenario("million", "distinct", engine, 4, batch=1)
                spec["options"]["groups"] = cap
                spec["codec"] = codec
                shared = comparison(spec, vary_merge=True)
                if common is None:
                    common = archive["shared"] = shared
                check(shared == common, "unmatched query specification")
                r = query("lambda", "million", "distinct", spec, answer)
                r.update(cap=cap, codec=codec)
                check_row(r)
                rows.append(r)
            if block:
                archive["blocks"].append(rows)
            print(target, driver, block or "warmup", " ".join(
                f'{r["engine"]}/{r["cap"]}/{r["codec"]} {r["ns"]/1e6:.0f}' for r in rows
            ), flush=True)
        archive["after"] = resources(driver)
    report(archive)
    with out.open("xb") as f:
        f.write(gzip.compress(encode(archive), mtime=0))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("out", type=Path, nargs="?")
    p.add_argument("--check-spill", action="store_true", help="Exercise the DuckDB spill limit only")
    mode = p.add_mutually_exclusive_group()
    mode.add_argument("--bridge", action="store_true", help="Diagnostic only, no cgroup on the Mac")
    mode.add_argument("--memory", type=int, choices=(256, 960), default=960)
    mode.add_argument("--uniform", action="store_true", help="1 CPU and 256 MiB at every stage")
    p.add_argument("--repeats", type=int, default=20)
    args = p.parse_args()
    if args.check_spill:
        check_spill()
        print("DuckDB rejected zero scratch and passed with 48 MiB")
        sys.exit(0)
    if args.out is None:
        p.error("choose an output file")
    memory = 256 if args.uniform else (0 if args.bridge else args.memory)
    study(memory, integer(args.repeats, 1, 100), args.out, uniform=args.uniform)
