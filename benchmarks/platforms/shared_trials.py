"""Open-loop requests into one real four-slot pool on the native Linux coordinator."""

import json
import os
import signal
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Barrier
from time import monotonic_ns, sleep

from native import LostWorker
from r2_pages import check, encode
from shared import SharedPool
from sizing import Profile


def mixed(cfg, code, work, cmd):
    check(cfg["origin"]["mode"] == "emulator", "local workloads only")
    pool = SharedPool(cfg, **cmd["limits"])
    profile = Profile(**cmd["profile"])
    requests = cmd["jobs"]
    check(1 <= len(requests) <= 8, "bounded query count")
    start = Barrier(len(requests) + 1, timeout=10)

    def submit(job):
        start.wait()
        due = origin + job["at"] * 1_000_000
        while (delay := due - monotonic_ns()) > 0:
            sleep(delay / 1e9)
        arrive = monotonic_ns()
        schedule = dict(job["schedule"], queue_ms=(arrive - due) // 1_000_000)
        r = pool.execute(
            job["spec"],
            installed=code,
            scratch=work,
            profile=profile,
            schedule=schedule,
            balance=cmd["balance"],
        )
        finish = monotonic_ns()
        r.update(arrival_ns=arrive - origin, due_ns=due - origin, finish_at=finish - origin)
        return r

    with ThreadPoolExecutor(len(requests)) as queue:
        jobs = [queue.submit(submit, job) for job in requests]
        origin = monotonic_ns()
        start.wait()
        rows = [job.result() for job in jobs]
    return dict(pool=pool.summary(), elapsed_ns=max(r["finish_at"] for r in rows), rows=rows)


def confirm(cfg, code, work, cmd):
    """Drop one reply before checking it. Reopen on two fresh processes."""
    check(cfg["origin"]["mode"] == "emulator", "local confirmation only")
    with TemporaryDirectory(dir="/retained") as tmp:
        args = dict(
            cfg=cfg,
            spec=cmd["spec"],
            native=str(code.binaries),
            scratch=str(work),
            ledger=str(Path(tmp) / "ledger"),
        )
        reports = []
        for stage in ("lost", "probe", "again"):
            p = subprocess.run(
                [sys.executable, "-B", str(Path(__file__).resolve())],
                input=encode(dict(args, stage=stage)),
                stdout=subprocess.PIPE,
                timeout=60,
                check=False,
            )
            check(p.returncode == (-signal.SIGKILL if stage != "again" else 0), "wrong worker exit")
            reports.append(json.loads(p.stdout))
        check(len({r.pop("pid") for r in reports}) == 3, "missing new owner")
        return dict(stages=reports, owners=3, kills=2)


def stage_driver(req):
    from query_job import Installed

    stage = req["stage"]
    check(req["cfg"]["origin"]["mode"] == "emulator", "local owner only")
    with SharedPool.retained(
        req["cfg"],
        Path(req["ledger"]),
        resume=stage != "lost",
        confirm_finished=True,
        max_calls=32,
        max_gets=96,
        max_bytes=1 << 24,
    ) as p:
        report = dict(before=p.summary(), pid=os.getpid())
        if stage == "probe":
            report["first"] = p.reconcile()
            report["second"] = p.reconcile()
        else:
            if stage == "lost":
                ep = p.channels[0]
                tracked = ep.tracked

                def discard(*args):
                    buf = tracked(*args)
                    ep.tracked = tracked
                    report["lost_bytes"] = len(buf)
                    raise LostWorker("response dropped before acceptance")

                ep.tracked = discard
            code = Installed(Path(req["native"]), controls=True)
            r = p.execute(req["spec"], installed=code, scratch=Path(req["scratch"]))
            check(r["retries"] == (stage == "lost"), "wrong loss count")
            report["result"] = r
        report["after"] = p.summary()
        sys.stdout.buffer.write(encode(report))
        sys.stdout.buffer.flush()
        if stage in ("lost", "probe"):
            # Simulated process loss while holding the exclusive volume.
            os.kill(os.getpid(), signal.SIGKILL)


if __name__ == "__main__":
    try:
        stage_driver(json.loads(sys.stdin.buffer.read(1 << 18)))
    except Exception as e:
        sys.exit("Status drill failed (" + type(e).__name__ + ").")
