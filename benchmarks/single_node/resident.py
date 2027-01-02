"""Time a client-visible statement on an existing local CLI connection.

One process at a time. Iceblood pipe returns Arrow, checked independently
on the host. No CLI self-reported timing enters the measurements.
"""
import argparse
import base64
from contextlib import contextmanager
import json
import os
import signal
import struct
import subprocess
import sys
import time

from cases import EN, cases, digest, duck_args, ice_args, require, validate
from collect import ENV, SEED, WORK, event, read_env, schedule

U64 = struct.Struct("<Q")
clock = time.monotonic_ns


def frame(data):
    return U64.pack(len(data)) + data


def read_frame(stream):
    n, = U64.unpack(stream.read(U64.size))
    require(n < 16 << 20, "unexpected frame size")
    data = stream.read(n)
    require(len(data) == n, "short IPC frame")
    return data


def timeout(*_):
    raise TimeoutError("session response deadline")


@contextmanager
def connection(c, engine, cpus):
    if engine == "ice":
        args = ice_args(WORK, cpus)
        args.insert(1, "pipe")
    elif engine == "duck":
        args = duck_args(WORK, cpus)
    else:
        # These are the real REPL loop and native query image. File paths
        # were already resolved, as they are for both other connections.
        args = ["/bin/bash", str(WORK/"engine/repl.sh"), "--native",
                str(WORK/"bin/zeroduck"), c.get("dimension",""), *c["paths"]]
    with open(WORK/"stderr","wb") as err:
        p = subprocess.Popen(args, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=err, env=ENV,
                             start_new_session=True)
        try:
            signal.alarm(120)
            if engine == "ice":
                hello = json.loads(read_frame(p.stdout))
                require(hello["protocol"] == 1 and "error" not in hello, hello)
            signal.alarm(0)
            yield p
            p.stdin.close()
            signal.alarm(20)
            require(not p.stdout.read(), "trailing rows")
            require(p.wait(timeout=10) == 0, "session refused")
        except BaseException:
            if p.poll() is None:
                os.killpg(p.pid, signal.SIGKILL)
            p.wait()
            print((WORK/"stderr").read_bytes()[:500], file=sys.stderr)
            raise
        finally:
            signal.alarm(0)
            p.stdin.close()
            p.stdout.close()


def query(p, c, engine, n, seq):
    sql = c["template"] if engine == "zero" and c["suite"] == "join" else c["sql"]
    if engine == "ice":
        packet = frame(json.dumps(dict(id=seq,sql=sql,stop=0)).encode()) + frame(b"")
    else:
        packet = sql.encode() + b"\n"
    signal.alarm(120)
    start = clock()
    p.stdin.write(packet)
    p.stdin.flush()
    if engine == "ice":
        head = json.loads(read_frame(p.stdout))
        require("types" in head and "error" not in head, head)
        parts = []
        while part := read_frame(p.stdout):
            parts.append(part)
        tail = json.loads(read_frame(p.stdout))
        elapsed = clock() - start
        require(tail.get("done") is True and "error" not in tail, tail)
    else:
        parts = [p.stdout.readline() for _ in range(n)]
        elapsed = clock() - start
        require(all(part.endswith(b"\n") for part in parts), "missing result")
    signal.alarm(0)
    return elapsed, b"".join(parts)


def main(opts):
    signal.signal(signal.SIGALRM, timeout)
    cpu = opts.cpus
    os.sched_setaffinity(0, set(range(cpu)))
    sizes = json.loads((WORK/"rows.json").read_bytes())
    selected = [c for c in cases(WORK) if not opts.only or c["key"] in opts.only]
    require(selected and all(c["key"] in sizes for c in selected), "missing preflight")
    env = read_env()
    event("begin", policy=env, start=int(time.time()), cpus=cpu, engines=EN, mode="resident",
          count=len(selected), rounds=opts.rounds)
    seen = set()
    for i, c in enumerate(selected):
        key = c["key"]
        n = sizes[key]
        require(0 < n <= 200, (key,n))
        event("checked", key=key, sha=c["sha"], suite=c["suite"], rows=n)
        for rep, order in enumerate(schedule(EN, opts.rounds, SEED+i)):
            for seat, e in enumerate(order):
                with connection(c, e, cpu) as p:
                    # Never pool requests at different depths of cache reuse.
                    for seq in range(1, opts.requests + 1):
                        elapsed, body = query(p, c, e, n, seq)
                        order = {"request":seq} if opts.requests == 4 else {}
                        if e == "ice":
                            fingerprint = digest(body)
                            if fingerprint not in seen:
                                event("ipc", body=base64.b64encode(body).decode(), fingerprint=fingerprint)
                                seen.add(fingerprint)
                            event("arrow", key=key, engine=e, repeat=rep, seat=seat, mode="resident",
                                  warmup=seq==1, fingerprint=fingerprint, wall_ns=elapsed, **order)
                        else:
                            sha, rows = validate(c, body, e)
                            require(rows == n, "row count")
                            if seq == 2 or opts.requests == 4:
                                event("sample", key=key, engine=e, repeat=rep, seat=seat, mode="resident",
                                      wall_ns=elapsed, sha=sha, rows=rows, **order)
        print(key, "OK", file=sys.stderr, flush=True)
    require(env == read_env(), "session images changed")
    event("end", end=int(time.time()))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--rounds", type=int, default=6)
    p.add_argument("--cpus", type=int, choices=(1,4,8), default=8)
    p.add_argument("--requests", type=int, choices=(2,4), default=2)
    p.add_argument("--only", nargs="+")
    main(p.parse_args())
