"""Benchmarks only. Read one ephemeral lab setup and bounded requests over stdin."""

import io
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Event
from time import monotonic_ns, sleep

from endpoints import Indexed, PoolClient
from query_job import Installed, execute_query
from r2_pages import check, encode
from shared import SharedPool
from sizing import Profile, Sizer


def read():
    line = sys.stdin.buffer.readline(1 << 18)
    if not line:
        return None
    check(line.endswith(b"\n"), "oversized experiment")
    return json.loads(line)


def send(msg):
    sys.stdout.buffer.write(encode(msg) + b"\n")
    sys.stdout.buffer.flush()


def mix(cfg, code, work, command):
    pool = SharedPool(cfg, **command["limits"])
    start = Event()
    origin = monotonic_ns()

    def job(i):
        def hook(phase, *args):
            if i == 0 and phase == "issue":
                start.set()

        if i:
            check(start.wait(10), "first query has no assignments")
            sleep(0.003 * i)
        arrival = monotonic_ns() - origin
        data = command["mix"][i]
        row = pool.execute(
            data["spec"],
            installed=code,
            scratch=work,
            schedule=data["schedule"],
            profile=Profile(**command["profile"]),
            hook=hook,
        )
        row["arrival_ns"] = arrival
        return row

    with ThreadPoolExecutor(4) as threads:
        rows = list(threads.map(job, range(4)))
    return {"summary": pool.summary(), "rows": rows, "elapsed_ns": monotonic_ns() - origin}


def uncertain(cfg, code, work, spec):
    pool = SharedPool(cfg, hold_uncertain=True)

    def drop_first(phase, _journal, *args):
        if phase == "issue" and args == (1, 1):
            return "drop-reply"

    result = pool.execute(spec, installed=code, scratch=work, hook=drop_first)
    one = pool.summary()
    check(
        result["retries"] == 1 and one["held_slots"] == 1 and one["held_bytes"] > 0,
        "missing reservation",
    )
    buf = io.BytesIO()
    try:
        pool.execute(spec, installed=code, scratch=work, hook=drop_first, output=buf)
    except ValueError as exc:
        check(str(exc) == "capacity held for unconfirmed attempts", "wrong failure")
    else:
        raise RuntimeError("all uncertain slots were reused")
    two = pool.summary()
    check(two["held_slots"] == 2 and not buf.getvalue() and not two["running"], "unsafe loss")
    return {
        "one": one,
        "two": two,
        "answer": result["answer"],
        "writes": sum(x["put"] for x in result["traffic"].values()),
    }


def session(work):
    start = monotonic_ns()
    setup = read()
    check(setup["origin"]["mode"] == "emulator", "testing only")
    for kind in ("reader", "token", "ca"):
        (work / kind).write_text(setup[kind])
    settings = {
        "origin": setup["origin"],
        "key_file": str(work / "reader"),
        "ca_file": str(work / "ca"),
    }
    runtimes = setup["workers"]
    for endpoint in runtimes["pod"]:
        endpoint["token_file"] = str(work / "token")
    code = Installed(Path(__file__).parent, controls=True)
    # The setup is deliberately outside the timings. The container stays
    # up while new planner/merger processes execute every statement.
    send({"boot_ns": monotonic_ns() - start, "image": code.zero.image})
    while (command := read()) is not None:
        if "budget_mix" in command:
            from lab_budget import concurrent

            cfg = dict(settings, workers=runtimes[command["runtime"]][:2])
            send(concurrent(cfg, code, work, command["budget_mix"]))
            continue
        if "budget" in command:
            from lab_budget import trial

            cfg = dict(settings, workers=runtimes[command["runtime"]][:2])
            send(
                trial(
                    cfg,
                    code,
                    work,
                    command["budget"],
                    command["answer"],
                    command["repeat"],
                    serial=command.get("serial", False),
                )
            )
            continue
        if "nodes" in command:
            cfg = dict(
                settings,
                workers=[dict(runtimes["pod"][0], route=[ip, 30130]) for ip in command["nodes"]],
            )
            pool = SharedPool(
                cfg,
                hold_uncertain=True,
                max_inflight_bytes=4 << 20,
                max_bytes=8 << 20,
                max_calls=64,
            )
            result = pool.execute(command["spec"], installed=code, scratch=work, attempt_timeout=10)
            result["reservations"] = pool.summary()
            send(result)
            continue
        if "uncertain" in command:
            cfg = dict(settings, workers=runtimes[command["runtime"]][:2])
            send(uncertain(cfg, code, work, command["uncertain"]))
            continue
        if "mix" in command:
            cfg = dict(settings, workers=runtimes[command["runtime"]][:4])
            send(mix(cfg, code, work, command))
            continue
        spec = command["spec"]
        cfg = dict(settings, workers=runtimes[command["runtime"]][: spec["pool"]["readers"]])
        begin = monotonic_ns()
        store = Indexed(cfg, spec["pin"]["run"])
        client = PoolClient(cfg, controls=True)
        sizing = None
        if command.get("schedule"):
            sizing = Sizer(Profile(**command["profile"]), **command["schedule"])
        prepared = monotonic_ns() - begin
        row = execute_query(store, client, spec=spec, installed=code, sizing=sizing, scratch=work)
        row["sdk_ns"] = prepared
        row["rpc"] = client.summary()
        send(row)


if __name__ == "__main__":
    os.umask(0o077)
    with TemporaryDirectory(dir="/tmp") as tmp:
        os.chdir(tmp)
        session(Path(tmp))
