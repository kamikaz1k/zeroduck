"""Private timing worker. Each ZeroDuck version retains its exact image pins."""

import json
import subprocess
import sys
from pathlib import Path

from qa_join_once import limits, trial
from qa_oracle import witness
from r2_pages import check, digest, hexword


def main():
    check(__debug__, "assertions required")
    fixture = json.loads(Path("fixture.json").read_bytes())
    version = subprocess.check_output(
        ["./duckdb", "-version"], text=True, timeout=5
    ).strip()
    check(fixture["version"] in version, "unexpected reference")
    for files in fixture["tables"].values():
        for sha in files:
            check(
                digest((Path("objects") / hexword(sha)).read_bytes()) == sha,
                "Parquet changed",
            )
    readers = {
        p.name: digest((p / "qa-exec").read_bytes())
        for p in (Path("base"), Path("keys"), Path("equal"))
        if p.is_dir()
    }
    readers["duckdb"] = digest(Path("duckdb").read_bytes())
    print(
        json.dumps({"version": version, "readers": readers, "limits": limits()}),
        flush=True,
    )
    for line in sys.stdin:
        key, order = json.loads(line)
        trials = []
        for name in order:
            check(name in readers, "unknown reader")
            record = trial(
                fixture, key, name, 64, native=None if name == "duckdb" else name
            )
            record["answer"] = witness(record["answer"], fixture["oracle"][key])
            trials.append(record)
        print(json.dumps({"key": key, "trials": trials}), flush=True)


if __name__ == "__main__":
    main()
