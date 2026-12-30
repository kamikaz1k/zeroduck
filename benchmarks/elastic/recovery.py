"""Live, bounded R2 failures. Only disposable query objects and guests.

Use two synthetic R2 pins behind a private test pointer. This is a real
conditional pointer change, independent of the Iceberg catalog.
"""

import argparse
import io
import json
import select
import signal
import subprocess
import sys
from pathlib import Path
from secrets import token_hex
from tempfile import TemporaryDirectory
from time import monotonic_ns
from types import SimpleNamespace

from cases import Case
from fleet import WORK, Fleet, disk, staged
from journal import Journal, document
from objects import Conflict, Store, binding
from query_job import definition
from query_job import execute_logged as execute_query
from r2_pages import check, digest, encode, read_ticket, write_ticket

PROFILE = Case(7, True, 1)


def checkpoint_child():
    # Only the private Mac coordinator receives an ephemeral binding.
    config = json.loads(sys.stdin.buffer.readline(65536))
    store = Store(SimpleNamespace(**config["endpoint"]), config["run"], max_mib=128, ranges_only=False)
    first = document(store.get(config["pointer"], "head")[1])
    sp = definition(first, PROFILE.sql, readers=2, batch=2)
    start = monotonic_ns()
    with Fleet(Path(config["app"]), 2) as fleet:

        def hook(stage, j, *args):
            if stage == "receipts" and j.head["accepted"] == 4:
                # A complete new wave is uploaded but remains uncommitted.
                ready = {
                    "job": j.job,
                    "epoch": j.head["epoch"],
                    "committed": 4,
                    "active": len(j.head["active"]),
                    "tag": j.tag,
                    "traffic": store.stats(),
                    "ns": monotonic_ns() - start,
                }
                print(json.dumps(ready), flush=True)
                sys.stdin.buffer.read(1)
                raise AssertionError("expected SIGKILL")

        execute_query(store, fleet, spec=sp, hook=hook, output=sys.stdout.buffer, scratch=config["scratch"])
        raise AssertionError("early publication")


def interrupt(ep, run, pointer, app):
    with TemporaryDirectory(dir=WORK, prefix="supervised-") as tmp:
        config = {
            "endpoint": {"mode": ep.mode, "port": ep.port, "headers": ep.headers},
            "run": run,
            "pointer": pointer,
            "app": str(app),
            "scratch": tmp,
        }
        p = subprocess.Popen(
            [sys.executable, "-B", "-S", __file__, "--coordinator"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
        )
        with p:
            try:
                p.stdin.write(encode(config) + b"\n")
                p.stdin.flush()
                check(select.select([p.stdout], [], [], 180)[0], "checkpoint timeout")
                raw = p.stdout.readline(65536)
                check(raw, "coordinator exited before the crash point")
                info = json.loads(raw)
                check(info["active"] == 2 and info["epoch"] == 1, "wrong crash boundary")
            finally:
                if p.poll() is None:
                    p.kill()
                p.wait(timeout=15)
            check(
                p.returncode == -signal.SIGKILL and not p.stdout.read(1), "coordinator survived or published"
            )
            return info


def verified(store, fleet, expected, **kw):
    out = io.BytesIO()
    result = execute_query(store, fleet, output=out, **kw)
    answer = result["answer"]
    check(answer == expected and digest(out.getvalue()) == answer["sha"], "wrong CSV after recovery")
    return result


def take_before_seal(fresh, fleet, pin, expected):
    """Fence a *live* coordinator after every row has been merged privately."""
    first, replacement = fresh(), fresh()
    spec = definition(pin, PROFILE.sql, readers=2, batch=2, codec="zlib1")
    job = digest(encode(spec))
    output = io.BytesIO()

    def interrupt_close(stage, journal, *_):
        if stage == "before_close":
            owner = Journal(replacement, job, journal.opts, journal.pool)
            owner.take()
            check(owner.head["accepted"] == 6 and owner.head["epoch"] == 2, "early handover")

    try:
        execute_query(first, fleet, spec=spec, hook=interrupt_close, output=output)
    except Conflict:
        check(
            not output.getvalue() and first.stats()["head"]["conflicts"] == 1,
            "late coordinator published a result",
        )
    else:
        raise ValueError("old coordinator retained its write access")
    # Even the intervening owner can disappear. A third takes over and
    # reaches a complete answer without access to either private SQL process.
    last = verified(fresh(), fleet, expected, resume=job)
    check(
        last["epoch"] == 3
        and last["restored"] == 6
        and last["launched"] == 0
        and "data" not in last["traffic"],
        "handover recomputed accepted work",
    )
    return {
        "stale": first.stats(),
        "owner": replacement.stats(),
        "published": last,
        "stale_output": output.tell(),
    }


def damage(fresh, fleet, job, kind):
    bad = fresh()
    original = bad.get

    def damaged(job, name, key=None):
        tag, raw = original(job, name, key)
        return (tag, raw[:-1]) if name == kind else (tag, raw)

    bad.get = damaged
    output = io.BytesIO()
    try:
        execute_query(bad, fleet, resume=job, output=output)
    except ValueError as exc:
        why = {"part": "invalid result object", "page": "checkpoint digest"}[kind]
        check(why in str(exc) and not output.getvalue(), "published after damaged state")
    else:
        raise ValueError("damaged result accepted")
    return bad.stats()


def failures(ep, run, samples, app, dest):
    old = read_ticket(samples / "first/pin")
    new = read_ticket(samples / "second/pin")

    def winner(name):
        return json.loads((samples / name / "reference.json").read_bytes())["cases"]["winner"]["answer"]

    a, b = winner("first"), winner("second")
    check(
        a["preview"] == "42,48\n" and b["preview"] == "11,200\n" and old["run"] == new["run"] == run,
        "wrong recovery dataset",
    )

    def fresh():
        return Store(ep, run, max_mib=256, max_calls=512, ranges_only=False)

    control = fresh()
    ticket = encode(["synthetic current pointer", token_hex(32)])
    pointer = digest(ticket)
    control.put(pointer, "job", ticket)
    tag = control.put(pointer, "head", encode(old))
    failed = interrupt(ep, run, pointer, app)
    job = failed.pop("job")
    stale_tag = failed.pop("tag")
    print("Coordinator killed after 4 committed batches, 2 pending. No CSV.", flush=True)
    # Simulate a publisher change while the first query is still open.
    control.put(pointer, "head", encode(new), match=tag)
    latest = document(control.get(pointer, "head")[1])
    check(latest == new, "head did not change")
    stale = []

    def probe(stage, j, *args):
        if stage == "started":
            check(j.head["epoch"] == 2, "missing takeover")
            try:
                control.put(job, "head", encode(dict(j.head, epoch=1)), match=stale_tag)
            except Conflict:
                stale.append(True)
            else:
                raise ValueError("superseded owner advanced job")

    with Fleet(app, 2) as fleet:
        recovered = verified(fresh(), fleet, a, resume=job, hook=probe)
        check(
            stale == [True]
            and recovered["restored"] == 4
            and recovered["launched"] == 2
            and recovered["retries"] == 2
            and recovered["epoch"] == 2,
            "unexpected recovery work",
        )
        print(
            "Replacement reused 4 batches, recomputed 2, rejected the stale writer and returned 42,48.",
            flush=True,
        )
        replay = verified(fresh(), fleet, a, resume=job)
        check(
            replay["launched"] == 0
            and replay["restored"] == 6
            and "data" not in replay["traffic"]
            and all(v["put"] == 0 for v in replay["traffic"].values()),
            "closed replay rewrote the job",
        )
        other = verified(fresh(), fleet, b, spec=definition(latest, PROFILE.sql, readers=2, batch=2))
        print("Replay read no Parquet. Latest query returned 11,200.", flush=True)

        # Worker loss at three different boundaries.
        def inject(stage, j, *args):
            if stage == "issue":
                return {(1, 1): "lost", (4, 1): "kill", (5, 1): "stall"}.get(tuple(args))

        retry = verified(
            fresh(), fleet, a, spec=definition(old, PROFILE.sql, readers=2, batch=2), hook=inject
        )
        check(
            retry["retries"] == 3 and retry["launched"] == 9 and retry["traffic"]["part"]["put"] == 7,
            "fault injection did not reach every boundary",
        )
        print("Lost reply, killed VM, stalled range all retried. No double counting.", flush=True)
        bad = damage(fresh, fleet, job, "part")
        damaged_log = damage(fresh, fleet, job, "page")
        print("Truncated result and checkpoint each stopped with zero CSV bytes.", flush=True)
        late = take_before_seal(fresh, fleet, old, a)
        print(
            "A live owner lost its final write. The third owner replayed six compressed results.", flush=True
        )
        write_ticket(
            dest,
            {
                "mode": "R2",
                "crash": failed,
                "recovered": recovered,
                "replay": replay,
                "latest": other,
                "retry": retry,
                "control": control.stats(),
                "rejected": bad,
                "rejected_page": damaged_log,
                "late": late,
                "no_leak": True,
                "stale_rejected": True,
                "launches": len(fleet.launches),
            },
        )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--coordinator", action="store_true", help=argparse.SUPPRESS)
    p.add_argument("--samples", type=Path, default=WORK / "samples")
    p.add_argument("--out", type=Path, default=WORK / "recovery.json")
    args = p.parse_args()
    if args.coordinator:
        checkpoint_child()
    else:
        disk()
        check(not args.out.exists(), "select a fresh output path")
        run = read_ticket(args.samples / "first/pin")["run"]
        with binding(run, ranges_only=False) as ep, staged() as app:
            failures(ep, run, args.samples, app, args.out)
        print("Mac free", round(disk() / 2**30, 1), "GiB")
