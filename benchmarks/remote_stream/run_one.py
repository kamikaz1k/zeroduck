"""One fresh, measurable host process per trial. No Iceberg or Arrow import.
Binding details arrive on stdin and are never included in a result.
"""

import json
import sys
from hashlib import sha256
from tempfile import TemporaryFile
from types import SimpleNamespace

from query import Options, run
from r2_pages import Local, check, read_ticket
from r2_stream_store import IndexOnly, Remote


def main():
    payload = sys.stdin.buffer.read(32769)
    check(len(payload) <= 32768, "oversized configuration")
    cfg = json.loads(payload)
    opts = Options(**cfg["options"])
    pin = read_ticket(cfg["pin"])
    if pin["mode"] == "R2":
        run_id = pin["run"]
        from r2_pages import hexword

        hexword(run_id, 16)
        ep = SimpleNamespace(**cfg["endpoint"])
        check(ep.mode == "R2", "wrong remote mode")
        transport = IndexOnly if opts.engine == "plan" else Remote
        wire = transport(SimpleNamespace(ep=ep, prefix="iceberg-a1/" + run_id + "/"))
    else:
        wire = Local(cfg["folder"], cfg.get("data"))

    def emit(row):
        print(json.dumps({"progress": row}), flush=True)

    report = emit if cfg.get("trace") else None
    if cfg.get("spool"):
        with TemporaryFile() as spool:
            out = run(wire, pin, cfg["sql"], opts, spool, report=report)
            check(spool.tell() == out["answer"]["bytes"], "incomplete output spool")
            spool.seek(0)
            h = sha256()
            while block := spool.read(65536):
                h.update(block)
            check(h.hexdigest() == out["answer"]["sha"], "spooled CSV changed")
            out["spool_verified"] = True
    else:
        out = run(wire, pin, cfg["sql"], opts, report=report)
    if pin["mode"] == "R2":
        out["http"] = dict(wire.metrics)
    print(json.dumps(out, allow_nan=False))


if __name__ == "__main__":
    main()
