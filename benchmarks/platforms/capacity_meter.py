"""Only packaged in the isolated Linux comparison. No deployment credentials."""

import os
from pathlib import Path
from threading import Lock, Thread
from time import monotonic_ns as clock

from r2_pages import check, digest, encode


def measure(*, compute=True):
    # Read counters inside the existing process instead of starting a shell
    # for each sample on each node. Never put interface names in saved results.
    sample = {"interfaces": Path("/proc/net/dev").read_text()}
    if compute:
        root = Path("/sys/fs/cgroup")

        def read(name):
            return (root / name).read_text().strip()

        quota, period = map(int, read("cpu.max").split())
        events = dict(x.split() for x in read("memory.events").splitlines())
        tmp = os.statvfs("/tmp")
        sample.update(
            limit=dict(
                cpu=quota / period,
                ram=int(read("memory.max")),
                swap=int(read("memory.swap.max")),
                oom=int(events["oom_kill"]),
                tmp=tmp.f_blocks * tmp.f_frsize,
                control=digest(Path("/var/task/duck_control.py").read_bytes()),
            ),
            peak_kib=int(read("memory.peak")) // 1024,
            cpu_us=int(dict(x.split() for x in read("cpu.stat").splitlines())["usage_usec"]),
        )
        if os.environ.get("ZERODUCK_PEER_DIR"):
            (part,) = [
                row.split()[2]
                for row in Path("/proc/self/mountinfo").read_text().splitlines()
                if row.split()[4] == "/retained"
            ]
            path = Path("/sys/dev/block") / part
            if (path / "partition").exists():
                part = (path / ".." / "dev").read_text().strip()
            sample.update(part=part, io=read("io.stat"))
    return sample


def worker_meter(send, receive):
    def read():
        from pod import drain

        profile = None
        try:
            while cmd := receive():
                if cmd == {"profile": True} and profile is None:
                    from qa_profile import Profile

                    profile = Profile()
                    send({"sampling": True})
                    continue
                if cmd == {"profile": False} and profile is not None:
                    send(profile.finish())
                    profile = None
                    continue
                check(cmd == {"measure": True}, "unknown measurement")
                send(measure())
        finally:
            drain()

    Thread(target=read, daemon=True).start()


class RangeMeter:
    """Constant-space independent totals and order-insensitive range fingerprint."""

    def __init__(self):
        self.lock = Lock()
        self.totals = {}
        self.tag = 0
        self.non_get = 0

    def unexpected_method(self):
        with self.lock:
            self.non_get += 1

    def read(self, path, lo, hi):
        value = int(digest(encode([path, lo, hi])), 16)
        with self.lock:
            k = "index" if path.endswith(".idx") else "data"
            counter = self.totals.setdefault(k, dict(gets=0, size=0))
            counter["gets"] += 1
            counter["size"] += hi - lo
            self.tag = (self.tag + value) % (1 << 256)

    def finish(self):
        with self.lock:
            result = dict(**measure(compute=False), totals=self.totals, ranges=f"{self.tag:064x}",
                          non_get=self.non_get)
            self.non_get = 0
            self.totals, self.tag = {}, 0
            return result


class Script:
    """Replay a fixed schedule in the coordinator. No engine-specific decisions.

    In cold trials ask the host to launch additional containers in parallel
    with the first maps. Check readiness while the first worker continues
    to read. A final test boundary reserves work for all three arrivals.
    """

    def __init__(self, send, receive, spec, link_mib_s):
        self.send, self.receive = send, receive
        self.spec = spec
        self.link_mib_s = link_mib_s
        self.instances = dict(spec["workers"])
        self.width = spec["initial"]
        self.rev = 1
        self.timeline = []
        self.starting = self.stopping = self.started = self.stopped = False
        self.wait_ns = self.pipe_bytes = 0
        self.closed = False
        self.lost = {}
        self.last = None

    def host(self, op, **kw):
        start = clock()
        msg = {"capacity": dict(op=op, **kw)}
        self.send(msg)
        answer = self.receive()
        self.wait_ns += clock() - start
        self.pipe_bytes += len(encode(msg)) + len(encode(answer)) + 2
        check(answer and answer["ok"], "host action failed")
        return answer

    def __call__(self, signal):
        s = self.spec
        phase = signal["phase"]
        n = signal["completed"]
        if s.get("loss") and phase == "queued" and n == s["loss"] and not self.lost:
            check(
                3 in signal["held"] and not signal["inflight"] and 3 not in signal["owners"],
                "expected a confirmed idle reader with held partitions",
            )
            self.host("loss", slot=3, instance=self.instances["3"])
            self.lost = {"3": self.instances["3"]}
            self.width = 3
            self.rev += 1
        if s["cold"] and not self.starting and phase == "reading":
            self.host("launch")
            self.starting = True
        if not self.started and s.get("grow") and phase == "queued" and n >= s["grow"]:
            ready = not s["cold"]
            if s["cold"] and (n >= 52 or (n - s["grow"]) % 4 == 0):
                # A real operator updates the ready list asynchronously.
                # Only the controlled cold-start test waits at task 52
                # to exercise retirement even on unusually slow launches.
                result = self.host("admit", completed=n)
                if "workers" in result:
                    self.instances.update(result["workers"])
                    ready = True
            if ready:
                self.width = 4
                self.rev += 1
                self.started = True
        if self.started and not self.stopping and phase == s.get("retire") and n >= s["withdraw"]:
            check(self.width == len(signal["ready"]) == 4, "start before retiring")
            self.width = 1
            self.rev += 1
            self.stopping = True
        if self.stopping and not self.stopped:
            ack = {str(i): self.instances[str(i)] for i in range(1, 4)}
            if all(signal["released"].get(k) == v for k, v in ack.items()):
                check(
                    not (set(signal["inflight"] + signal["held"]) & {1, 2, 3}), "premature release"
                )
                if s["cold"]:
                    self.host("stop", released=ack)
                self.stopped = True
        key = (
            self.rev,
            len(signal["ready"]),
            len(signal["draining"]),
            len(signal["released"]),
            phase == "closed",
        )
        if key != self.last:
            self.last = key
            self.timeline.append(
                {
                    k: signal[k]
                    for k in (
                        "elapsed_ns",
                        "ready",
                        "draining",
                        "held",
                        "inflight",
                        "completed",
                        "runnable",
                        "oldest_ns",
                        "read_bytes",
                        "link_permille",
                        "phase",
                        "round",
                        "revision",
                    )
                }
            )
        if phase == "closed":
            self.closed = True
            return None
        result = dict(
            revision=self.rev, workers={str(i): self.instances[str(i)] for i in range(self.width)}
        )
        if self.lost:
            result["lost"] = self.lost
        return result

    def receipt(self):
        check(bool(self.lost) == bool(self.spec.get("loss")), "missing reader fault")
        check(
            self.closed and (not self.spec.get("grow") or (self.started and self.stopped)),
            "incomplete membership schedule",
        )
        return dict(
            transitions=self.timeline, pipe_bytes=self.pipe_bytes, host_wait_ns=self.wait_ns
        )
