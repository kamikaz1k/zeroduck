"""Interrupt only a private, disposable coordinator in the Linux lab."""

import os
from pathlib import Path
import signal
import sys
from tempfile import TemporaryDirectory

from direct_cases import Output
from r2_pages import check
import supervise


def observe(attempt, store, fleet, disk):
    check(store.origin.emulator, "local only")
    stop = attempt["cfg"]["cuts"]
    i = attempt["ordinal"]
    if i >= len(stop):
        return {}
    point = stop[i]

    def interrupt(journal, staged=0):
        h = journal.head
        event = dict(
            at=point,
            accepted=h["accepted"],
            active=len(h["active"]),
            sealed=bool(h["closed"]),
            reads=h["reads"],
            data=h["data"],
            staged=staged,
            traffic=store.stats(),
            rpc=fleet.summary(),
        )
        supervise.emit(sys.stdout.buffer, dict(event=event))
        check(supervise.read_line(sys.stdin.buffer) == {"go": True}, "missing barrier")
        if point == "detached":
            # Hide this job's directory. No host volume is actually detached.
            disk.path.rename(disk.path.with_name("unavailable"))
        elif point == "corrupt":
            page = disk.path / "head"
            raw = page.read_bytes()
            page.write_bytes(raw[:-1] + bytes([raw[-1] ^ 1]))
        os.kill(os.getpid(), signal.SIGKILL)

    def hook(name, journal, *unused):
        if name == point or (name == "checkpoint" and point in ("detached", "corrupt")):
            interrupt(journal)
        if name == "closed" and point == "staged":
            # Cut the coordinator after writing its private CSV, before
            # the parent receives the success message. Keep the wire
            # format and supervisor identical to an ordinary invocation.
            emit = supervise.emit
            spool = os.dup(attempt["fd"])

            def stage(stream, message):
                supervise.emit = emit
                size = os.fstat(spool).st_size
                os.close(spool)
                check(size == message["result"]["answer"]["bytes"] > 0, "unflushed output")
                interrupt(journal, size)

            supervise.emit = stage

    return dict(hook=hook)


def exercise(cfg, code, work, cmd):
    check(cfg["origin"]["mode"] == "emulator", "local only")
    capture = Output()
    events = []

    def barrier(event):
        check(capture.size == 0, "unverified CSV emitted")
        events.append(event)
        return dict(go=True)

    with TemporaryDirectory(dir="/retained") as tmp:
        path = Path(tmp) / "run"
        result = None
        reason = ""
        try:
            result = supervise.supervise(
                dict(cfg, cuts=cmd["cuts"]),
                cmd["spec"],
                path,
                code.binaries,
                work,
                cmd["limit"],
                capture,
                program=Path(__file__).resolve(),
                notify=barrier,
            )
        except FileNotFoundError:
            check(
                not path.exists() and (path.parent / "unavailable").is_dir(),
                "unexpected missing job",
            )
            reason = "detached"
        except ValueError as e:
            errors = {
                "coordinator failed before confirmed delivery": "limit",
                "corrupt checkpoint": "corrupt",
            }
            if str(e) not in errors:
                raise
            reason = errors[str(e)]
        check([ev["at"] for ev in events] == cmd["cuts"], "missing interruption")
        if result:
            result["answer"].pop("preview", None)
        return dict(
            result=result,
            reason=reason,
            events=events,
            size=capture.size,
            sha=capture.hasher.hexdigest(),
        )


if __name__ == "__main__":
    try:
        supervise.execute(supervise.read_line(sys.stdin.buffer), observe)
    except Exception as exc:
        sys.exit("Checkpoint drill stopped (" + type(exc).__name__ + ").")
