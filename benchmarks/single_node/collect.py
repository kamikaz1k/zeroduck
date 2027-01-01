"""Linux ARM64 only. Run engines serially with the same inherited CPU set."""
import argparse
import ctypes
import itertools
import json
import mmap
import os
from pathlib import Path
import platform
import random
import signal
import subprocess
import sys
import time

from cases import EN, additional, cases, command, file_hash, require, validate

PROBES = (*EN, "launcher")
KEYS = "wall_ns open_ns cpu_us maxrss_kib minor major inblocks outblocks exit".split()
SEED = 348795
CAP = Path("/sys/fs/cgroup")
if not (CAP / "memory.max").exists():
    # On a native Linux host our transient service has its own cgroup.
    CAP = CAP / Path("/proc/self/cgroup").read_text().strip().split("0::/")[-1]
WORK = Path(os.environ["W"]).resolve()
ENV = dict(PATH="/usr/bin:/bin", HOME=str(WORK / "home"), LC_ALL="C", TMPDIR=str(WORK / "tmp"),
           OPENBLAS_NUM_THREADS="1", TZ="UTC")


def event(kind, **values):
    print(json.dumps(dict(event=kind, **values), separators=(",", ":")), flush=True)


def set_pages(path, cold):
    """Only touch private copies. Check actual residency, never trust fadvise alone."""
    path = Path(path)
    require(path.resolve().is_relative_to(WORK) and path.stat().st_nlink == 1, "not a private copy")
    for attempt in range(100):
        with open(path, "rb") as f:
            if cold:
                os.fsync(f.fileno())
                os.posix_fadvise(f.fileno(), 0, 0, os.POSIX_FADV_DONTNEED)
            else:
                buf = bytearray(256 * 1024)
                while f.readinto(buf):
                    pass
            with mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_COPY) as data:
                pages = (len(data) + mmap.PAGESIZE - 1) // mmap.PAGESIZE
                vec = ctypes.create_string_buffer(pages)
                ptr = ctypes.c_void_p(ctypes.addressof(ctypes.c_char.from_buffer(data)))
                require(ctypes.CDLL(None).mincore(ptr, ctypes.c_size_t(len(data)), vec) == 0, "mincore")
                resident = sum(x & 1 for x in vec.raw)
                if resident == (0 if cold else pages):
                    return [pages, resident, attempt]
        time.sleep(.025)
    raise ValueError(f"{path.name} cache target cold={cold} missed: {resident}/{pages}")


def binaries(work):
    return dict(zero=work / ".build/zeroduck-text", duck=work / "duckdb", ice=work / "iceblood")


def read_env():
    b = binaries(WORK)
    return dict(os=platform.system(), arch=platform.machine(), kernel=platform.release(), page=mmap.PAGESIZE,
                cpu_max=(CAP / "cpu.max").read_text().split(), memory=int((CAP / "memory.max").read_text()),
                stamp={e:file_hash(p) for e,p in b.items()},
                versions={e:subprocess.check_output([p, "--version"], env=ENV, text=True).strip()
                          for e,p in b.items() if e != "zero"})


def one(argv):
    p = subprocess.Popen(argv, stdout=subprocess.PIPE, stderr=subprocess.PIPE, stdin=subprocess.DEVNULL,
                         env=ENV, start_new_session=True)
    try:
        out, err = p.communicate(timeout=150)
    except BaseException:
        os.killpg(p.pid, signal.SIGKILL)
        p.wait()
        raise
    require(p.returncode == 0, (p.returncode, err[:300]))
    return out


def sample(case, engine, cpus, mode):
    cmd = command(WORK, case, engine, cpus)
    observed = case["paths"][0] if case["suite"] == "probe" else "-"
    resident = {}
    if observed != "-":
        observed_bin = binaries(WORK)[engine if engine != "launcher" else "zero"]
        for key, path in (("code", observed_bin), ("data", observed)):
            resident[key] = set_pages(path, mode == "cold")
        if engine == "launcher":
            for key in ("zeroduck","table","engine/repl.sh"):
                resident[key] = set_pages(WORK / key, mode == "cold")
    out, err = WORK / "stdout", WORK / "stderr"
    metrics = one([WORK / "measure", str(cpus), observed, out, err, *cmd])
    stats = dict(zip(KEYS, map(int, metrics.split()), strict=True))
    require(stats["exit"] == 0, f"{case['key']} {engine} exit {stats['exit']}: {err.read_bytes()[:215]!r}")
    require(0 <= stats["open_ns"] < stats["wall_ns"] and (observed == "-") == (not stats["open_ns"]),
            "startup timing")
    sha, rows = validate(case, out.read_bytes(), engine)
    return dict(stats, sha=sha, rows=rows, resident=resident)


def schedule(engines, n, seed):
    orders = list(itertools.permutations(engines))
    require(n > 0 and n % len(orders) == 0, "use complete permutations")
    rng = random.Random(seed)
    for _ in range(n // len(orders)):
        rng.shuffle(orders)
        yield from orders


def run(args):
    env = read_env()
    require(env["arch"] == "aarch64" and env["os"] == "Linux", "run in Linux ARM64 guest")
    probe = args.mode == "startup"
    engines = PROBES if probe else EN
    cpu = args.cpus
    require(not probe or cpu == 1, "use one CPU for startup")
    source = additional() if args.mode == "extra" else cases(WORK)
    if probe:
        # The five-row launch check can run before any large download.
        source = itertools.islice(source, 1)
    selected = [c for c in source if (c["suite"] == "probe") == probe
                and (not args.only or c["key"] in args.only)]
    require(selected and (not args.only or set(args.only) == {x["key"] for x in selected}), "missing cases")
    event("begin", policy=env, start=int(time.time()), cpus=cpu, engines=engines, mode=args.mode,
          count=len(selected), rounds=args.rounds)
    for i, case in enumerate(selected):
        label = case["key"]
        # Warmups verify equivalence before scoring a single sample. Recheck every repetition.
        expected = []
        for e in engines:
            warm = sample(case, e, cpu, "fresh")
            expected.append((warm["sha"], warm["rows"]))
        require(len(set(expected)) == 1, "non-equivalent preflight")
        event("checked", key=label, sha=case["sha"], suite=case["suite"], rows=warm["rows"])
        modes = ["fresh","cold"] if probe else ["fresh"]
        for rep, order in enumerate(schedule(engines, args.rounds, SEED + i)):
            for seat, e in enumerate(order):
                for mode in modes if (rep + seat) % 2 == 0 else reversed(modes):
                    event("sample", key=label, engine=e, repeat=rep, seat=seat, mode=mode,
                          **sample(case, e, cpu, mode))
        print(label, "OK", file=sys.stderr, flush=True)
    require(env == read_env(), "environment changed")
    event("end", end=int(time.time()))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode", choices=["startup", "queries", "extra"])
    p.add_argument("--cpus", type=int, choices=(1,4,8), default=8)
    p.add_argument("--rounds", type=int, required=True)
    p.add_argument("--only", nargs="+")
    run(p.parse_args())
