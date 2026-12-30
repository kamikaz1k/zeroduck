"""Disposable S12/S16 fault tests on the isolated replicas. No live services."""

import io
import json
import os
import signal
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory

from endpoints import Indexed, PoolClient
from lab import LAB, kubectl, workers
from lab_kube import scale
from query_job import execute_query
from r2_pages import check, encode, read_ticket
from trials import once, save, scenario


def restart(path, first, other):
    # Kill only this test coordinator after the first wave reaches the
    # attached directory. Launching the next process requires no bucket log.
    spec, answer = scenario("pin1", "winner", "zero", 2)
    proc = subprocess.run(
        [sys.executable, "-B", __file__, "--child", str(path), first],
        input=encode(spec),
        stdout=subprocess.PIPE,
        check=False,  # The expected outcome is a specific signal.
        timeout=45,
    )
    check(proc.returncode == -signal.SIGKILL and proc.stdout == b"", "incomplete answer exposed")
    disk = sum(f.stat().st_size for f in path.iterdir())
    check(all(b"X-Amz-" not in f.read_bytes() for f in path.iterdir()), "persisted read grant")
    resumed = once(other, "pin1", "winner", spec, answer, checkpoint=path, resume=True)
    closed = once(first, "pin1", "winner", spec, answer, checkpoint=path, resume=True)
    check(
        resumed["restored"] == 4
        and resumed["launched"] == 2
        and closed["restored"] == 6
        and not closed["launched"]
        and not closed["storage"]["known_bytes"],
        "invalid restart",
    )
    check(resumed["partial_sha"] == closed["partial_sha"], "changed partials")
    return {"origin": first, "disk_at_crash": disk, "resumed": resumed, "closed": closed}


def child():
    spec = json.loads(sys.stdin.buffer.read())
    path, first = Path(sys.argv[2]), sys.argv[3]

    def fault(stage, journal, *args):
        if stage == "checkpoint":
            check(journal.head["accepted"] == 4, "wrong fault point")
            os.kill(os.getpid(), signal.SIGKILL)

    once(first, "pin1", "winner", spec, None, checkpoint=path, hook=fault, output=sys.stdout.buffer)
    raise RuntimeError("expected injected crash")


def lost_reply(kind):
    spec, answer = scenario("pin1", "complete", "zero", 2)
    clean = once(kind, "pin1", "complete", spec, answer)

    def fault(stage, _, *args):
        if stage == "issue" and args == (1, 1):
            return "drop-reply"

    replay = once(kind, "pin1", "complete", spec, answer, hook=fault)
    check(
        replay["retries"] == 1
        and replay["partial_sha"] == clean["partial_sha"]
        and replay["storage"]["known_bytes"] == replay["charged_bytes"],
        "unsafe retry",
    )
    return {"clean": clean, "replay": replay}


def refuse(kind):
    # This counterexample edits a received message in the coordinator, not
    # the network, pod or data. No speculative answer may reach the caller.
    spec, _ = scenario("pin1", "winner", "zero", 1)
    cfg = workers(kind, 1)
    pool = PoolClient(cfg)
    channel = pool.free.get_nowait()
    original = channel.send

    def damage(payload, end):
        response = json.loads(original(payload, end))
        response["receipt"]["attempt"] += 1
        return encode(response)

    channel.send = damage
    pool.free.put(channel)
    out = io.BytesIO()
    try:
        execute_query(Indexed(cfg, spec["pin"]["run"]), pool, spec=spec, output=out)
    except ValueError as err:
        check(str(err) == "worker receipt identity" and not out.getvalue(), "wrong refusal")
        return {
            "runtime": kind,
            "fault": "stale receipt",
            "output_bytes": 0,
            "calls": pool.summary()["calls"],
        }
    raise RuntimeError("accepted stale reply")


def exercise_scale(engine, root):
    (pod,), _ = scale(1)
    # Wait for the local service to stop routing new requests to old pods.
    kubectl("wait", "--for=condition=Ready", "pod/" + pod, "--timeout=30s")
    kubectl(
        "exec",
        pod,
        "--",
        "/var/lang/bin/python",
        "-c",
        "from pathlib import Path; Path('/tmp/hold-test-reply').touch()",
    )
    parent = root / engine
    parent.mkdir()
    pointer = parent / "current"
    spec, answer = scenario("pin1", "winner", engine, 4, batch=1)
    current, other_answer = scenario("pin2", "winner", engine, 4, batch=1)
    pointer.write_bytes(encode(spec["pin"]))
    spec["pin"] = read_ticket(pointer)
    check(answer != other_answer, "snapshot test needs two answers")
    spec["pool"]["attempts"] = 4
    started = time.monotonic_ns()
    events = {}

    def mark(label):
        events[label] = time.monotonic_ns() - started

    def callback(stage, journal, *args):
        if stage == "issue" and args[1] > 1 and "retry" not in events:
            mark("retry")
        if stage == "receipts" and "first_wave" not in events:
            mark("first_wave")
            (remaining,), _ = scale(1)
            check(remaining != pod, "lost pod still in service")
            mark("one_ready")

    with ThreadPoolExecutor(1) as pool:
        result = pool.submit(once, "pod", "pin1", "winner", spec, answer, hook=callback, timeout=45)
        status = kubectl(
            "exec",
            pod,
            "--",
            "/var/lang/bin/python",
            "-c",
            "from pathlib import Path\nimport time\nfor i in range(100):\n"
            " if Path('/tmp/finished-test-task').exists():print('held');break\n time.sleep(0.1)",
        )
        check(status == "held", "no in-flight result")
        mark("held")
        # This is a synthetic catalog switch, not a live Iceberg rewrite.
        nxt = parent / "next"
        nxt.write_bytes(encode(current["pin"]))
        os.replace(nxt, pointer)
        mark("pin_changed")
        members, up = scale(4)
        check(pod in members, "lost original pod before fault")
        mark("four_ready")
        mark("delete")
        kubectl("delete", "pod", pod, "--grace-period=1", "--wait=false")
        mark("requested")
        row = result.result(timeout=100)
    mark("done")
    check(
        row["retries"] > 0 and row["rpc"]["lost"] == row["retries"] and row["tasks"] == 12,
        "fault was not observed",
    )
    check(
        events["delete"]
        < events["retry"]
        < events["first_wave"]
        < events["one_ready"]
        < events["done"],
        "unexpected event order",
    )
    read_pin = read_ticket(pointer)
    check(read_pin == current["pin"] and read_pin != spec["pin"], "pointer unchanged")
    next_row = once("pod", "pin2", "winner", current, other_answer)
    return {"events_ns": events, "scale_up_ns": up, "query": row, "subsequent": next_row}


def run():
    with TemporaryDirectory(dir=LAB) as tmp:
        root = Path(tmp)
        tests = {"loss": [], "crash": [], "stale": [], "scale": []}
        for a, b in (("lambda", "pod"), ("pod", "lambda")):
            tests["loss"].append(lost_reply(a))
            tests["stale"].append(refuse(a))
            tests["crash"].append(restart(root / a, a, b))
            print(a, "reply loss, rejection and restart passed", flush=True)
        for engine in ("zero", "duckdb"):
            row = exercise_scale(engine, root)
            print(engine, "lost", row["query"]["retries"], "events", row["events_ns"], flush=True)
            tests["scale"].append(row)
        save("disruption", tests)


if __name__ == "__main__":
    if sys.argv[1:2] == ["--child"]:
        child()
    else:
        run()
