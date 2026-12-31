"""Linux-only lab instrumentation. Never installed in the regular coordinator."""

from hashlib import sha256
import json
import os
from pathlib import Path
import signal
import stat
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import monotonic_ns

from attached import Attached
from direct_node import receive, send
from endpoints import Indexed, PoolClient
from query_job import execute_query
from r2_pages import check, digest, encode
from supervise import emit, execute, read_line, supervise


class Output:
    """Independent digest of bytes actually delivered to the client."""

    def __init__(self):
        self.hasher = sha256()
        self.size = 0

    def write(self, buf):
        self.hasher.update(buf)
        self.size += len(buf)
        return len(buf)


def fault(attempt, store, fleet, disk):
    import endpoints
    import query_job

    check(store.origin.emulator, "local only")
    if attempt["ordinal"]:
        return {}
    original = endpoints.verify
    delayed, duplicate = [], []

    def record(raw, t, a, *args):
        reply, body, decoded = original(raw, t, a, *args)
        if t.number == 1 and a == 1:
            delayed.append(encode(dict(reply["receipt"], state=digest(body))))
        return reply, body, decoded

    class Delivery(query_job.Window):
        def deliver(self, n, a, raw):
            if n == 1:
                check(a == 2 and len(delayed) == 1, "loss injection failed")
                check(not super().deliver(n, 1, delayed[0]), "late receipt changed answer")
            accepted = super().deliver(n, a, raw)
            check(not super().deliver(n, a, raw), "duplicate accepted")
            duplicate.append(n)
            return accepted

    endpoints.verify = record
    query_job.Window = Delivery

    def hook(event, journal, *info):
        if event == "issue" and info == (1, 1):
            return "drop-reply"
        if event != "before_checkpoint" or journal.head["accepted"] != journal.width:
            return
        h = journal.head
        check(len(duplicate) == 2 * journal.width and h["retries"] == 1, "missing injection")
        # Run files can be unlinked immediately after open. Count regular
        # files still held by our own gather process, not pathnames.
        scratch = spill_bytes(attempt)
        event = dict(
            accepted=h["accepted"],
            active=len(h["active"]),
            reads=h["reads"],
            bytes=h["data"],
            retries=h["retries"],
            duplicate=len(duplicate),
            late=len(delayed),
            scratch=scratch,
            peak_kib=peak(),
            traffic=store.stats(),
            rpc=fleet.summary(),
            interrupted_ns=monotonic_ns(),
            local_io=disk.stats(),
            checkpoint_bytes=disk.used,
        )
        emit(sys.stdout.buffer, {"event": event})
        check(read_line(sys.stdin.buffer) == {"proceed": True}, "rewrite failed")
        os.kill(os.getpid(), signal.SIGKILL)

    return {"hook": hook}


def spill_bytes(attempt):
    root = Path("/proc")
    children = (root / "self/task" / str(os.getpid()) / "children").read_text().split()
    gather = Path(attempt["native"]) / "gather"
    sizes = {}
    for pid in children:
        dest = root / pid
        if not (dest / "exe").exists() or not (dest / "exe").samefile(gather):
            continue
        for fd in (dest / "fd").iterdir():
            try:
                path = os.readlink(fd)
                info = fd.stat()
            except FileNotFoundError:
                continue
            if (
                path.startswith(attempt["scratch"] + "/")
                and stat.S_ISREG(info.st_mode)
                and " (deleted)" in path
            ):
                sizes[info.st_dev, info.st_ino] = info.st_size
    return sum(sizes.values())


def peak():
    return int(Path("/sys/fs/cgroup/memory.peak").read_text()) // 1024


def drill(cfg, code, work, spec):
    capture = Output()
    with TemporaryDirectory(dir="/retained") as stage:
        checkpoint = Path(stage) / "job"
        prior = {}

        def on_crash(event):
            check(not prior and capture.size == 0, "premature output")
            try:
                with Attached(checkpoint, resume=True):
                    raise ValueError("multiple checkpoint writers")
            except BlockingIOError:
                event["exclusive"] = True
            send(dict(paused=event))
            answer = receive()
            check(answer == dict(proceed=True), "unconfirmed rewrite")
            event["pause_ns"] = monotonic_ns() - event.pop("interrupted_ns")
            prior.update(event)
            return answer

        r = supervise(
            cfg,
            spec,
            checkpoint,
            code.binaries,
            work,
            1,
            capture,
            program=Path(__file__).resolve(),
            notify=on_crash,
        )
        check(prior and r["restarts"] == 1, "missing restart")
        r["interrupted"] = prior
        r["csv_sha"] = capture.hasher.hexdigest()
        r["csv_bytes"] = capture.size
        r["peak_kib"] = peak()
        # A stale disk, changed page and lost index counter must not
        # authorize a new plan. Mutations stay in this disposable job.
        with Attached(checkpoint, resume=True) as disk:
            _, job = disk.identity()
            disk.get(job, "index")
            disk.get(job, "head")
            for kind in ("index", "head"):
                p = checkpoint / kind
                raw = p.read_bytes()
                p.write_bytes(raw[:-1] + bytes([raw[-1] ^ 1]))
                try:
                    disk.get(job, kind)
                except ValueError:
                    r[kind + "_corruption_rejected"] = True
                else:
                    raise ValueError("corrupt state accepted")
                p.write_bytes(raw)
        return r


def cli_test(cfg, code, work, spec):
    """Run the installed user entry point against a small emulator pin."""
    with TemporaryDirectory(dir="/retained") as tmp:
        root = Path(tmp)
        checkpoint = root / "trial"
        config, pin = root / "pool", root / "pin"
        config.write_bytes(encode(cfg))
        pin.write_bytes(encode(spec["pin"]))
        base = [
            sys.executable,
            "-B",
            str(code.binaries / "pool_cli.py"),
            "--native-dir",
            str(code.binaries),
            "--worker-pool",
            str(config),
            "--stats",
        ]

        def query(flags, fail=False):
            proc = subprocess.run(base + flags, capture_output=True, timeout=90, check=False)
            if fail:
                check(proc.returncode and not proc.stdout, "published a failed query")
                return True
            check(not proc.returncode and proc.stdout, "unexpected CLI failure")
            r = json.loads(proc.stderr)
            check(digest(proc.stdout) == r["answer"]["sha"], "CLI output digest mismatch")
            return r

        new = [
            "--pin",
            str(pin),
            "-q",
            spec["sql"],
            "--readers",
            "2",
            "--batch-files",
            "1",
            "--checkpoint-dir",
            str(checkpoint),
            "--restart-limit",
            "1",
        ]
        resume = ["--resume", str(checkpoint)]
        first = query(new)
        replay = query(resume)
        duplicate = query(new, fail=True)
        (checkpoint / "index").unlink()
        invalid = query(resume, fail=True)
        return dict(first=first, replay=replay, duplicate=duplicate, missing=invalid)


def scenario(action, cfg, code, work, cmd):
    check(cfg["origin"]["mode"] == "emulator", "lab only")
    spec = cmd.get("spec")
    if action == "drill":
        return drill(cfg, code, work, spec)
    if action == "boundary":
        from boundary_cases import exercise

        return exercise(cfg, code, work, cmd)
    if action == "cli":
        return cli_test(cfg, code, work, spec)
    if action == "control":
        store = Indexed(cfg, spec["pin"]["run"])
        pool = PoolClient(cfg, controls=True)
        pool.limit(spec["pool"]["readers"])
        r = execute_query(store, pool, spec=spec, installed=code, scratch=work)
        r.update(rpc=pool.summary(), peak_kib=peak())
        return r
    if action == "mix":
        from shared_trials import mixed

        return mixed(cfg, code, work, cmd)
    if action == "confirm":
        from shared_trials import confirm

        return confirm(cfg, code, work, cmd)
    raise ValueError("unexpected scenario")


if __name__ == "__main__":
    try:
        execute(read_line(sys.stdin.buffer), fault)
    except Exception as e:
        msg = (
            str(e)
            if type(e) is ValueError and str(e).replace(" ", "").isalpha()
            else type(e).__name__
        )
        sys.exit("Trial coordinator stopped (" + msg + ").")
