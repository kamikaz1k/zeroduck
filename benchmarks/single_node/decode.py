"""Check every local pipe result, including discarded warm-ups. No timed decoding."""
import argparse
import base64
import csv
import io
import json
from pathlib import Path

from cases import digest, require, validate


def checked_rows(rows, requests=2):
    import pyarrow as pa

    ipc = {}
    warmed = set()
    seen = set()
    for r in rows:
        kind = r["event"]
        if kind=="sample":
            require(r["engine"] in ("zero","duck"), "missing raw Arrow evidence")
        if kind == "checked":
            c = r
        elif kind == "ipc":
            body = base64.b64decode(r["body"], validate=True)
            f = r["fingerprint"]
            require(digest(body) == f and f not in ipc, "invalid IPC digest")
            raw = pa.BufferReader(body)
            t = pa.ipc.open_stream(raw).read_all()
            require(raw.tell() == len(body) and 0 < len(t) <= 200, "unexpected Arrow response")
            result = io.StringIO(newline="")
            writer = csv.writer(result, lineterminator="\n")
            # By position. An aggregate can produce duplicate output names.
            for row in zip(*(col.to_pylist() for col in t.columns), strict=True):
                writer.writerow("NULL" if x is None else x for x in row)
            ipc[f] = result.getvalue().encode()
            continue
        elif kind == "arrow":
            # Decoding also runs before archiving. Keep both original responses
            # intact so offline replays recheck the warm-up and the scored IPC.
            r = r.copy()
            k = (r["key"], r["repeat"], r["seat"])
            require(r["key"] == c["key"] and r["engine"] == "ice", "wrong IPC case")
            sha, n = validate(c, ipc[r["fingerprint"]], "pipe")
            require(c["rows"] == n and k not in seen, "extra result")
            if requests == 4:
                require(r.pop("warmup") == (r["request"] == 1), "wrong IPC request")
                if r["request"] == 1:
                    warmed.add(k)
                if r["request"] == 4:
                    seen.add(k)
            else:
                if r.pop("warmup"):
                    require(k not in warmed, "duplicate warmup")
                    warmed.add(k)
                    continue
                require(k in warmed, "missing warmup")
                seen.add(k)
            r.update(event="sample", rows=n, sha=sha)
        yield r
    require(seen == warmed and seen, "incomplete IPC trial")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    a = parser.parse_args()
    rows = list(checked_rows(map(json.loads, a.file.read_bytes().splitlines())))
    require(rows[-1]["event"] == "end", "incomplete")
    for r in rows:
        print(json.dumps(r, separators=(",", ":")))


if __name__ == "__main__":
    main()
