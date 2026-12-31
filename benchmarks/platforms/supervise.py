"""Opt-in Linux driver restart on the same private, retained filesystem.

Only SIGKILL is retryable. A changed job, resource refusal, normal error
or malformed output is terminal. The parent never forwards an attempt's
CSV until the child exited successfully and the full output verified.
"""

import json
import os
from hashlib import file_digest
from pathlib import Path
import signal
import subprocess
import sys
from tempfile import TemporaryDirectory, TemporaryFile
from time import monotonic_ns

from attached import Attached, RESERVE
from r2_pages import MIB, check, digest, encode, integer


def read_line(stream):
    buf = stream.readline(1 << 19)
    check(buf.endswith(b"\n"), "missing supervisor message")
    return json.loads(buf)


def emit(stream, obj):
    stream.write(encode(obj) + b"\n")
    stream.flush()


def transfer(spool, out, answer):
    n = integer(answer["bytes"], 0, 64 * MIB)
    spool.seek(0)
    check(
        file_digest(spool, "sha256").hexdigest() == answer["sha"] and spool.tell() == n,
        "staged CSV changed",
    )
    spool.seek(0)
    while raw := spool.read(65536):
        check(out.write(raw) == len(raw), "short CSV output")


def run_child(args, attempt, notify):
    # Keep the leader waitable until its whole private process group is
    # signalled. This prevents accidentally targeting a reused pid and
    # leaves no old planner or merger doing work after a driver kill.
    with subprocess.Popen(
        [sys.executable, "-B", str(args)],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        start_new_session=True,
        pass_fds=(attempt["fd"],),
    ) as child:
        result = None
        try:
            emit(child.stdin, attempt)
            while line := child.stdout.readline(1 << 19):
                check(line.endswith(b"\n") and result is None, "unexpected supervisor message")
                msg = json.loads(line)
                if "event" in msg:
                    check(notify is not None, "unexpected trial event")
                    emit(child.stdin, notify(msg["event"]))
                else:
                    result = msg["result"]
            os.waitid(os.P_PID, child.pid, os.WEXITED | os.WNOWAIT)
        finally:
            try:
                os.killpg(child.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
        return child.wait(), result


def supervise(cfg, spec, path, native, scratch, limit, output, *, program=None, notify=None):
    limit = integer(limit, 1, 3)
    check(sys.platform == "linux" and native is not None, "automatic restart requires Linux ARM64")
    path = Path(path).absolute()
    check(not path.exists() and not path.is_symlink(), "a new checkpoint is required")
    start = monotonic_ns()
    cap = integer(spec["options"]["result_mib"], 1, 64) * MIB
    spec = dict(spec, persist_index=True)
    job = digest(encode(spec))
    for index in range(limit + 1):
        # The extra output copy is deliberately local and anonymous. No
        # caller-visible file can contain an unsuccessful prefix.
        fs = os.statvfs(path.parent)
        check(fs.f_bavail * fs.f_frsize >= RESERVE + cap, "insufficient result staging space")
        with TemporaryDirectory(dir=scratch) as work, TemporaryFile(dir=path.parent) as spool:
            attempt = dict(
                cfg=cfg,
                spec=spec,
                job=job,
                path=str(path),
                ordinal=index,
                native=str(native),
                scratch=work,
                fd=spool.fileno(),
            )
            rc, result = run_child(program or Path(__file__).resolve(), attempt, notify)
            if rc == -signal.SIGKILL and index < limit:
                with Attached(path, resume=True) as disk:
                    check(disk.identity() == (spec["pin"]["run"], job), "wrong restart identity")
                    disk.get(job, "head")
                continue
            check(
                rc == 0 and result and result["handoff"] == "disk",
                "coordinator failed before confirmed delivery",
            )
            check(result["answer"]["bytes"] <= cap, "oversize staged output")
            transfer(spool, output, result["answer"])
            result.update(restarts=index, supervised_ns=monotonic_ns() - start)
            return result
    raise ValueError("coordinator restart limit")


def execute(attempt, instrument=None):
    from endpoints import Indexed, PoolClient
    from query_job import execute_query

    cfg, spec, job = attempt["cfg"], attempt["spec"], attempt["job"]
    check(job == digest(encode(spec)), "wrong job")
    resume = bool(attempt["ordinal"])
    store = Indexed(cfg, spec["pin"]["run"])
    fleet = PoolClient(cfg, controls=instrument is not None)
    fleet.limit(spec["pool"]["readers"])
    with Attached(attempt["path"], resume=resume) as disk, os.fdopen(attempt["fd"], "wb") as out:
        if resume:
            check(disk.identity() == (store.run, job), "changed checkpoint")
        kwargs = instrument(attempt, store, fleet, disk) if instrument else {}
        result = execute_query(
            store,
            fleet,
            spec=None if resume else spec,
            resume=job if resume else None,
            checkpoint=disk,
            native_dir=Path(attempt["native"]),
            scratch=Path(attempt["scratch"]),
            output=out,
            **kwargs,
        )
        out.flush()
        result["rpc"] = fleet.summary()
        result["storage_mode"] = store.mode
        result["checkpoint_bytes"] = disk.used
    emit(sys.stdout.buffer, dict(result=result))


if __name__ == "__main__":
    try:
        execute(read_line(sys.stdin.buffer))
    except Exception:
        # Provider exceptions can include grants.
        sys.exit("Coordinator stopped before verified delivery.")
