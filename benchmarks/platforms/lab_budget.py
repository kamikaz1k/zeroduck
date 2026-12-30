"""Linux-only lab driver for the optional per-pool disk budget."""

import io
import json
import os
import signal
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from itertools import permutations
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Barrier
from time import monotonic_ns

from query_job import Installed
from r2_pages import check, encode
from shared import SharedPool

RETAINED = Path("/retained")
LIMIT = 13


def counters(pool):
    return {k: pool.summary()[k] for k in ("calls", "bytes", "gets", "held_slots", "held_bytes")}


def interrupted(cfg, path, spec):
    check(cfg["origin"]["mode"] == "emulator" and path.is_relative_to(RETAINED), "local test only")
    code = Installed(Path(__file__).parent, controls=True)
    with SharedPool.retained(cfg, path, max_calls=LIMIT) as pool:
        first = pool.channels[0]
        request = first.send

        def lose_after_response(*args):
            result = json.loads(request(*args))
            check(
                "receipt" in result and result["receipt"]["attempt"] == 1,
                "missing real worker reply",
            )
            print(
                encode(
                    {
                        "charged": counters(pool),
                        "worker_bytes": result["rx"],
                        "worker_gets": result["gets"],
                    }
                ).decode(),
                flush=True,
            )
            # Only this disposable child process. The response is in memory
            # and has not reached PoolClient.verify or the result collector.
            os.kill(os.getpid(), signal.SIGKILL)

        first.send = lose_after_response
        pool.execute(spec, installed=code, scratch=Path.cwd(), schedule={"fixed": 1})
    raise AssertionError("no worker was interrupted")


def measure(p, code, work, spec, expected):
    stats = p.ledger.disk.stats if p.ledger else lambda: {"head": {"write": 0, "puts": 0}}
    old = stats()["head"]
    r = p.execute(spec, installed=code, scratch=work, schedule={"fixed": 2})
    new = stats()["head"]
    check(r["answer"] == expected and not r["scan"] and not r["retries"], "unexpected answer")
    check(not sum(t["put"] for t in r["traffic"].values()), "object write")
    check(r["tasks"] == r["launched"] == 12, "expected 12 tasks")
    return {
        "ns": r["elapsed_ns"],
        "handler_ns": r["rpc"]["worker_ns"],
        "local_writes": new["puts"] - old.get("puts", 0),
        "local_bytes": new["write"] - old.get("write", 0),
        "index_gets": r["index_gets"],
        "index_bytes": r["index_bytes"],
        "data_gets": r["data_gets"],
        "data_bytes": r["data_bytes"],
        "puts": sum(t["put"] for t in r["traffic"].values()),
        "peak": r["rpc"]["peak_calls"],
        "answer": r["answer"]["sha"],
        "traffic": r["index_bytes"]
        + r["data_bytes"]
        + r["rpc"]["request_bytes"]
        + r["rpc"]["response_bytes"],
    }


def trial(cfg, code, work, spec, expected, repeat, serial=False):
    check(cfg["origin"]["mode"] == "emulator" and os.path.ismount(RETAINED), "private test volume")
    with TemporaryDirectory(dir=RETAINED) as folder:
        directory = Path(folder)
        state = directory / "charges"
        child = subprocess.run(
            [sys.executable, "-B", __file__, "--child"],
            input=encode({"cfg": cfg, "path": str(state), "spec": spec}),
            stdout=subprocess.PIPE,
            timeout=45,
            check=False,
        )
        check(child.returncode == -signal.SIGKILL, "test child was not interrupted")
        old = json.loads(child.stdout)
        start = monotonic_ns()
        with SharedPool.retained(cfg, state, resume=True, max_calls=LIMIT) as p:
            restored = counters(p)
            reloaded = monotonic_ns() - start
            check(
                restored["held_slots"] == restored["calls"] == 1
                and restored["held_bytes"] == old["worker_bytes"],
                "unreserved slot",
            )
            recovery = measure(p, code, work, spec, expected)
            check(recovery["peak"] == 1, "reused uncertain worker")
            used = counters(p)
            check(used["calls"] == LIMIT, "missing call")
        with SharedPool.retained(cfg, state, resume=True, max_calls=LIMIT) as p:
            check(counters(p) == used, "lost budget on second restart")
            out = io.BytesIO()
            try:
                p.execute(spec, installed=code, scratch=work, output=out)
            except ValueError as exc:
                check(str(exc) == "shared read budget", "wrong budget exception")
            else:
                raise AssertionError("budget reset")
            check(not out.getvalue() and p.calls == LIMIT, "over-budget reply")
            blocked = counters(p)

        plain = SharedPool(cfg, hold_uncertain=True)
        rows = []
        with SharedPool.retained(cfg, directory / "paired") as disk:
            if serial:
                single_writes(disk.ledger)
            pools = {"memory": plain, "retained": disk}
            for i in range(repeat + 1):
                order = ("memory", "retained") if i % 2 else ("retained", "memory")
                pair = {k: measure(pools[k], code, work, spec, expected) for k in order}
                if i:
                    rows.append(dict(pair, first=order[0]))
            check(counters(plain) == counters(disk), "pool totals changed")
            footprint = disk.ledger.disk.used
        return {
            "before": old,
            "restored": restored,
            "reloaded_ns": reloaded,
            "recovery": recovery,
            "used": used,
            "blocked": blocked,
            "paired": rows,
            "footprint": footprint,
        }


def single_writes(ledger):
    """Local control. Sync every mark before releasing the admission lock."""
    mark, flush = ledger.mark, ledger.flush

    def serial(p, ep, size):
        seq = mark(p, ep, size)
        flush(p, seq)
        return seq

    ledger.mark = serial
    # This control has synchronously committed the requested generation.
    ledger.flush = lambda p, seq: check(ledger.committed >= seq, "missing synchronous update")


def concurrent(cfg, code, work, queries):
    check(cfg["origin"]["mode"] == "emulator" and os.path.ismount(RETAINED), "private test volume")
    check(len(queries) == 4, "four queries")
    with (
        TemporaryDirectory(dir=RETAINED) as root,
        SharedPool.retained(cfg, Path(root) / "serial") as serial,
        SharedPool.retained(cfg, Path(root) / "group") as group,
        ThreadPoolExecutor(4) as threads,
    ):
        single_writes(serial.ledger)
        pools = {"memory": SharedPool(cfg, hold_uncertain=True), "serial": serial, "group": group}

        def batch(name):
            pool = pools[name]
            start = Barrier(4, timeout=15)

            def ask(pair):
                spec, expected = pair
                start.wait()
                r = pool.execute(spec, installed=code, scratch=work, schedule={"fixed": 2})
                check(
                    r["answer"] == expected and not r["scan"] and not r["retries"],
                    "wrong concurrent answer",
                )
                return {
                    "hash": r["answer"]["sha"],
                    "ns": r["elapsed_ns"],
                    "tasks": r["tasks"],
                    "index": [r["index_gets"], r["index_bytes"]],
                    "data": [r["data_gets"], r["data_bytes"]],
                    "puts": sum(t["put"] for t in r["traffic"].values()),
                }

            def sync_count():
                return pool.ledger.disk.stats()["head"]["puts"] if pool.ledger else 0

            old = sync_count()
            before = monotonic_ns()
            rows = list(threads.map(ask, queries))
            return {
                "order": name,
                "rows": rows,
                "ns": monotonic_ns() - before,
                "updates": sync_count() - old,
            }

        for name in pools:
            batch(name)
        samples = [[batch(name) for name in order] for order in list(permutations(pools)) * 2]
        check(
            counters(serial) == counters(group) == counters(pools["memory"]),
            "different pool totals",
        )
        return {"samples": samples, "final": counters(group)}


if __name__ == "__main__":
    check(sys.argv[1:] == ["--child"], "expected test child")
    args = json.load(sys.stdin)
    interrupted(args["cfg"], Path(args["path"]), args["spec"])
