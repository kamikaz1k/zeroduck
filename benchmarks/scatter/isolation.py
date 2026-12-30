"""Capture synthetic task descriptors, then replay them in an isolated ARM64 container.

Only capture needs the project and coordinator modules. Replay needs this
script, the extracted package, the captured tasks and the synthetic data.
"""

import argparse
import base64
import hashlib
import json
import os
import platform
import subprocess
import sys
import tempfile
from pathlib import Path

CASES = ("winner", "nullable", "high", "all-null", "limits")
HANDLER = (
    "import entry,json,sys,types; "
    "ctx=types.SimpleNamespace(get_remaining_time_in_millis=lambda:60000); "
    "print(json.dumps(entry.lambda_handler(json.load(sys.stdin),ctx)))"
)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def capture(root, binaries):
    from coordinator import Options, Pool, run
    from native import Zero
    from r2_pages import Local, read_ticket
    from worker import execute

    engine = Zero(binaries)
    store = Local(root / "objects", root / "data")
    cases = json.loads((root / "reference.json").read_bytes())["cases"]
    records = []

    def remember(engine, store, payload, key, attempt, destination):
        raw = execute(engine, store, payload, key, attempt, destination)
        r = json.loads(raw)
        records.append(
            {
                "query": name,
                "body": base64.b64encode(payload).decode(),
                "key": key,
                "number": r["number"],
                "size": r["size"],
                "sha": r["sha"],
                "stats": r["stats"],
            }
        )
        return raw

    for name in CASES:
        ref = cases[name]
        row = run(
            engine,
            store,
            read_ticket(root / "pin"),
            ref["sql"],
            Options(groups=127),
            Pool(2, 4),
            worker=remember,
        )
        require(row["answer"] == ref["answer"], "synthetic DuckDB reference changed")
    require(len(records) == 13, "unexpected task count")
    return sorted(records, key=lambda r: (r["query"], r["number"]))


def replay(program, data, manifest):
    require(platform.machine() == "aarch64" and os.getuid() != 0, "use a non-root Linux ARM64 guest")
    for line in (program / "SHA256SUMS").read_text().splitlines():
        expected, name = line.split()
        require(digest((program / name).read_bytes()) == expected, "changed package")
    image = digest((program / "partial").read_bytes())
    records = json.loads(manifest.read_bytes())
    tasks = {(r["query"], r["number"]) for r in records}
    require(len(tasks) == len(records) == 13 and {k for k, _ in tasks} == set(CASES), "test set")
    checks = []
    with tempfile.TemporaryDirectory() as tmp:
        pending = Path(tmp) / "tasks"
        pending.mkdir()
        env = {"PATH": "/usr/bin:/bin", "ZD_TASKS": str(pending), "ZD_DATA": str(data.resolve())}
        for r in sorted(records, key=lambda r: (r["query"], r["number"])):
            raw = base64.b64decode(r["body"], validate=True)
            require(digest(raw) == r["key"] and json.loads(raw)["image"] == image, "task mismatch")
            (pending / r["key"]).write_bytes(raw)
            event = {"version": "ZDS1", "key": r["key"], "attempt": 1}
            for mode, cmd in [("cli", ["entry.py"]), ("handler", ["-c", HANDLER])]:
                with (
                    tempfile.TemporaryDirectory(dir=tmp) as out,
                    tempfile.TemporaryDirectory(dir=tmp) as scratch,
                ):
                    proc = subprocess.run(
                        [sys.executable, "-B", "-S", *cmd],
                        cwd=program,
                        env=dict(env, ZD_RESULTS=out, TMPDIR=scratch),
                        input=json.dumps(event).encode(),
                        capture_output=True,
                        check=False,
                        timeout=30,
                    )
                    require(proc.returncode == 0, (r["query"], r["number"], mode, proc.stderr[:512]))
                    receipt = json.loads(proc.stdout)
                    require(all(receipt[k] == v for k, v in event.items()), "wrong delivery")
                    require(
                        all(receipt[k] == r[k] for k in ("number", "sha", "size", "stats")), "receipt"
                    )
                    (obj,) = Path(out).iterdir()
                    require(obj.name == r["sha"] == digest(obj.read_bytes()), "partial body changed")
                    require(
                        obj.stat().st_size == r["size"] and not list(Path(scratch).iterdir()),
                        "size or cleanup",
                    )
                    checks.append([r["query"], r["number"], mode, r["size"], r["sha"]])
    total = int(Path("/proc/meminfo").read_text().split("MemTotal:")[1].split()[0])
    return {
        "architecture": platform.machine(),
        "python": platform.python_version(),
        "uid": os.getuid(),
        "guest_kib": total,
        "image": image,
        "manifest_sha": digest((program / "SHA256SUMS").read_bytes()),
        "checks": checks,
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    commands = p.add_subparsers(dest="mode", required=True)
    source = commands.add_parser("capture")
    source.add_argument("root", type=Path)
    source.add_argument("--bin", type=Path, default=Path("/inputs/remote"))
    target = commands.add_parser("replay")
    target.add_argument("program", type=Path)
    target.add_argument("data", type=Path)
    target.add_argument("tasks", type=Path)
    opts = p.parse_args()
    if opts.mode == "capture":
        print(json.dumps(capture(opts.root, opts.bin)))
    else:
        print(json.dumps(replay(opts.program, opts.data, opts.tasks), indent=2))
