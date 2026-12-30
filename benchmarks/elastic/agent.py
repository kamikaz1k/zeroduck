"""Isolated ARM64 guest. No dataset mounts, Wrangler, bucket name or secrets."""

import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory

from entry import invoke
from envelope import pack
from exchange_wire import DUCK_SHA, Link
from native import Partial
from r2_pages import check, hexword, integer
from worker import execute

HERE = Path(__file__).resolve().parent
TMP = Path("/dev/shm")


class Relay:
    def __init__(self, pipe, codec):
        self.pipe = pipe
        self.codec = codec
        self.state = None

    def rpc(self, op, raw=b"", **fields):
        self.pipe.send(dict(op=op, **fields), raw)
        meta, data = self.pipe.receive()
        check(meta == {"op": "ok"}, "bad relay reply")
        return data

    def fetch(self, key):
        return self.rpc("fetch", key=key)

    def span(self, obj, a, b, kind):
        check(kind == "data", "worker tried to read an index")
        return self.rpc("read", obj=obj.ref(), lo=a, hi=b)

    def put(self, path, receipt, guard):
        guard()
        body = pack(path.read_bytes(), receipt, self.codec)
        self.state = hexword(self.rpc("result", body, receipt=receipt).decode())
        guard()


def control(db, store, event):
    key = event["key"]
    payload = store.fetch(key)
    with TemporaryDirectory(dir=TMP) as d:
        out = Path(d) / "result"
        receipt = json.loads(execute(db, store, payload, key, event["attempt"], out))
        store.put(out, receipt, lambda: None)
        return receipt


def main():
    pipe = Link(0, 1)
    os.environ["TMPDIR"] = str(TMP)
    engine = Partial(HERE)
    db = None
    if (HERE / "duckdb").is_file():
        from cases import Case
        from duck_control import Duck

        db = Duck(HERE, HERE / "duckdb", None)
        check(db.image == DUCK_SHA, "wrong DuckDB build")
    fs = os.statvfs(TMP)
    check(os.statvfs("/").f_flag & os.ST_RDONLY, "worker requires a read-only root")
    check(not any(TMP.iterdir()) and not Path("/inputs").exists(), "unexpected guest inputs")
    pipe.send(
        {
            "op": "ready",
            "zero": engine.image,
            "duck": db.image if db else None,
            "space": fs.f_frsize * fs.f_bavail,
            "pid": os.getpid(),
        }
    )
    while True:
        message, body = pipe.receive()
        check(not body, "unexpected inline payload")
        if message == {"op": "stop"}:
            return
        check(message["op"] == "run", "unexpected event")
        store = Relay(pipe, message["codec"])
        event = message["event"]
        try:
            if message["case"] is None:
                # The exact same entry point used by the package handler.
                receipt = invoke(event, store, HERE, scratch=TMP)
            else:
                check(db is not None, "no DuckDB reference available")
                k, by, limit = message["case"]
                integer(k, -(1 << 31), (1 << 31) - 1)
                check(type(by) is bool, "wrong DuckDB control class")
                db.case = Case(k, by, integer(limit, 0, 1000000))
                receipt = control(db, store, event)
            check(store.state is not None and not any(TMP.iterdir()), "attempt leaked scratch")
            pipe.send({"op": "done", "receipt": receipt, "state": store.state})
        except (ValueError, RuntimeError, OSError, KeyError, AssertionError) as exc:
            pipe.send({"op": "failed", "reason": str(exc)[:200]})
            return


if __name__ == "__main__":
    try:
        main()
    except EOFError:
        pass
