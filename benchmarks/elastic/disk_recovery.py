"""GET-only live R2 drill. Kill an open coordinator and keep only its local disk."""

import argparse
import io
import json
import os
import select
import signal
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace

from attached import HEADER, Attached
from cases import Case
from fleet import WORK, Fleet, disk, staged
from journal import document
from objects import Store, binding
from query_job import definition, execute_query
from r2_pages import check, digest, encode, read_ticket, write_ticket

PROFILE = Case(7, True, 1)
SAMPLE = WORK / "samples/first"


def query(pin):
    return definition(pin, PROFILE.sql, readers=2, batch=2, codec="zlib1")


def child():
    cfg = json.loads(sys.stdin.buffer.readline(65536))
    pin = read_ticket(SAMPLE / "pin")
    store = Store(SimpleNamespace(**cfg["endpoint"]), pin["run"], max_mib=16, max_calls=128)
    with Attached(cfg["path"]) as log, Fleet(Path(cfg["app"]), 2) as fleet:

        def hook(stage, j, *_):
            if stage == "receipts" and j.head["accepted"] == 4:
                report = encode(
                    {
                        "epoch": j.head["epoch"],
                        "confirmed": j.head["accepted"],
                        "active": len(j.head["active"]),
                        "traffic": store.stats(),
                        "local_io": log.stats(),
                    }
                )
                # Dedicated pipe keeps the SQL result stream totally independent.
                with os.fdopen(cfg["report"], "wb") as out:
                    out.write(report)
                sys.stdin.buffer.read(1)
                raise AssertionError("expected kill")

        execute_query(
            store,
            fleet,
            spec=query(pin),
            checkpoint=log,
            hook=hook,
            output=sys.stdout.buffer,
            scratch=cfg["scratch"],
        )
        raise AssertionError("early publication")


def interrupt(ep, app, path, scratch):
    r, w = os.pipe()
    config = {
        "endpoint": {"mode": ep.mode, "port": ep.port, "headers": ep.headers},
        "app": str(app),
        "path": str(path),
        "scratch": str(scratch),
        "report": w,
    }
    with (
        os.fdopen(r, "rb") as report,
        os.fdopen(w, "wb") as report_out,
        subprocess.Popen(
            [sys.executable, "-B", "-S", __file__, "--coordinator"],
            pass_fds=(w,),
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
        ) as p,
    ):
        report_out.close()
        try:
            p.stdin.write(encode(config) + b"\n")
            p.stdin.flush()
            check(select.select([r], [], [], 180)[0], "lost child before kill")
            ready = document(report.read(65536))
            check(
                ready["confirmed"] == 4 and ready["active"] == 2 and ready["local_io"]["part"]["puts"] == 6,
                "incorrect crash boundary",
            )
            try:
                with Attached(path, resume=True):
                    raise AssertionError("two active coordinators")
            except BlockingIOError:
                ready["lock_contended"] = True
        finally:
            if p.poll() is None:
                p.kill()
            p.wait(timeout=20)
        check(
            p.returncode == -signal.SIGKILL and not p.stdout.read(1), "coordinator survived or released CSV"
        )
        ready["csv_bytes"] = 0
        ready["signal"] = signal.SIGKILL
        return ready


def exercise(ep, pin, app, path):
    expected = json.loads((SAMPLE / "reference.json").read_bytes())["cases"]["winner"]["answer"]
    check(expected["preview"] == "42,48\n", "changed fixture")

    def fresh():
        return Store(ep, pin["run"], max_mib=16, max_calls=128)

    def verify(fleet, **args):
        buf = io.BytesIO()
        row = execute_query(fresh(), fleet, output=buf, **args)
        check(row["answer"] == expected and digest(buf.getvalue()) == expected["sha"], "wrong recovered CSV")
        return row

    with TemporaryDirectory(dir=WORK) as scratch:
        crashed = interrupt(ep, app, path, scratch)
    print(
        "The lock excluded a second coordinator. Killed with four confirmed and two staged replies. Zero CSV.",
        flush=True,
    )
    # All the first process's private merge state is now gone.
    with Attached(path, resume=True) as log, Fleet(app, 2) as fleet:
        run, job = log.identity()
        check(run == pin["run"], "different pin")
        recovered = verify(fleet, checkpoint=log, resume=job)
        check(
            (recovered["restored"], recovered["launched"], recovered["epoch"], recovered["retries"])
            == (4, 2, 2, 2),
            "wrong recovery coverage",
        )
        check(
            recovered["traffic"]["data"]["rx"] == 1440 and recovered["data_bytes"] == 78818,
            "wrong recovery traffic",
        )
        print(
            "Restart reused four batches and reread 1,440 of 78,818 Parquet bytes. Correct winner 42,48.",
            flush=True,
        )
    with Attached(path, resume=True) as log, Fleet(app, 2, lazy=True) as fleet:
        replay = verify(fleet, checkpoint=log, resume=job)
        check(
            not fleet.launches
            and replay["restored"] == 6
            and not replay["launched"]
            and "data" not in replay["traffic"]
            and not any(x.get("puts") for x in replay["local_io"].values()),
            "sealed replay changed job",
        )
        check(recovered["partial_sha"] == replay["partial_sha"], "different replay")
        replay["boot_ns"] = fleet.launches
        print("Replayed all six with no guest starts, Parquet reads or checkpoint writes.", flush=True)

    # Truncate real files from this disposable local job. Use the final
    # confirmed page, not a staged orphan from the killed process.
    tip = document((path / "head").read_bytes()[HEADER:])["tip"]
    page = path / ("page-" + tip)
    part = path / ("part-" + document(page.read_bytes()[HEADER:])["receipts"][0]["state"])
    failures = {}
    with Fleet(app, 2, lazy=True) as fleet:
        for name, obj in (("page", page), ("part", part), ("head", path / "head")):
            before = obj.read_bytes()
            output = io.BytesIO()
            store = fresh()
            try:
                obj.write_bytes(before[:-1])
                with Attached(path, resume=True) as log:
                    execute_query(store, fleet, output=output, checkpoint=log, resume=job)
            except ValueError as exc:
                check(
                    "corrupt checkpoint" in str(exc) and not output.tell() and not fleet.launches,
                    "did not stop on damaged local file",
                )
                failures[name] = {"csv_bytes": 0, "traffic": store.stats(), "rejected": True}
            else:
                raise AssertionError("corrupt checkpoint accepted")
            finally:
                obj.write_bytes(before)
        print("Truncated head, page and accepted result each released zero CSV bytes.", flush=True)

    def inject(stage, j, *args):
        if stage == "issue":
            return {(1, 1): "lost", (4, 1): "kill", (5, 1): "stall"}.get(tuple(args))

    with Fleet(app, 2) as fleet:
        retry = verify(fleet, spec=query(pin), hook=inject)
        check(
            retry["launched"] == 9
            and retry["retries"] == 3
            and retry["handoff"] == "direct"
            and not retry["local_io"]
            and retry["partial_sha"] == recovered["partial_sha"],
            "incorrect stateless retry",
        )
        print(
            "Plain read survived lost acknowledgement, killed VM and stalled request. Correct winner 42,48.",
            flush=True,
        )
    doc = {"crash": crashed, "recovered": recovered, "replay": replay, "retry": retry, "damaged": failures}
    for row in (crashed, recovered, replay, retry, *failures.values()):
        check(
            set(row["traffic"]) <= {"data", "index"}
            and all(x["tx"] == x["put"] == 0 for x in row["traffic"].values()),
            "unexpected remote write",
        )
    return doc


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--coordinator", action="store_true", help=argparse.SUPPRESS)
    p.add_argument("--out", type=Path, default=WORK / "attached-recovery.json")
    args = p.parse_args()
    if args.coordinator:
        child()
    else:
        disk()
        check(not args.out.exists(), "choose an unused path")
        pin = read_ticket(SAMPLE / "pin")
        with binding(pin["run"]) as ep, staged(controls=False) as app, TemporaryDirectory(dir=WORK) as tmp:
            write_ticket(args.out, exercise(ep, pin, app, Path(tmp) / "recovery"))
        print("Verified GET-only failure drill. Free space", round(disk() / 2**30, 1), "GiB")
