"""Exercise transfer, staging, spill and output boundaries through the CLI."""

import json
import re
import subprocess
import sys
from argparse import ArgumentParser
from hashlib import file_digest, sha256
from pathlib import Path
from tempfile import TemporaryFile

from model import CASES
from r2_pages import MIB, check, read_ticket


def check_distinct(area):
    """Check for partial output on late failures of a million-row query."""
    pin = area / "pin"
    ref = json.loads((area / "reference.json").read_text())
    check(read_ticket(pin)["mode"] == "disk" and ref["files"] == 4097, "expected local distinct fixture")
    q = ref["cases"]["distinct"]
    cli = [
        sys.executable,
        "-B",
        "-S",
        str(Path(__file__).with_name("cli.py")),
        "--pin",
        str(pin),
        "--prefetch-files",
        "--groups",
        "128",
        "--stats",
        "-q",
        q["sql"],
    ]
    for name, opts, expected in [
        ("direct staging", ["--engine", "duckdb"], "projection staging budget"),
        ("merge", ["--scratch-mib", "32"], "SQL stopped after 4097 confirmed files"),
        ("CSV", ["--result-mib", "8"], "result byte budget"),
    ]:
        with TemporaryFile() as out:
            proc = subprocess.run([*cli, *opts], stdout=out, stderr=subprocess.PIPE, timeout=300)
            check(
                proc.returncode == 2 and not out.tell() and expected.encode() in proc.stderr,
                f"unexpected {name} failure or leaked output",
            )
            print(name, "explicit refusal, no CSV bytes", flush=True)
    with TemporaryFile() as out:
        opts = ["--stage-mib", "1", "--scratch-mib", "33", "--result-mib", "9"]
        proc = subprocess.run([*cli, *opts], stdout=out, stderr=subprocess.PIPE, timeout=300)
        check(proc.returncode == 0, "distinct query failed within disk limits")
        m = json.loads(proc.stderr)
        out.seek(0)
        check(
            m["peak_slots"] == 2
            and m["peak_stage"] <= MIB
            and m["stats"]["consumed"] == ref["files"]
            and 32 * MIB < m["stats"]["peak_scratch"] <= 33 * MIB
            and 8 * MIB < m["answer"]["bytes"] <= 9 * MIB
            and m["answer"] == q["answer"]
            and file_digest(out, "sha256").hexdigest() == q["answer"]["sha"],
            "incorrect staged output or peak resource count",
        )
        print("verified 4097 files with 1 MiB staging, 33 MiB scratch and 9 MiB output", flush=True)


def check_snapshot(pin, reference):
    """Run the README query at its exact allowance, then one range short."""
    ref = json.loads(reference.read_text())
    check(read_ticket(pin)["mode"] == "R2" and ref["files"] == 45, "expected the compacted Census pin")
    # ZeroDuck also accepts the count alias used in the README.
    query = ref["cases"]["selective"]
    sql = query["sql"].replace("ORDER BY 2 DESC", "ORDER BY n DESC")
    cli = Path(__file__).resolve().parents[2] / "zeroduck"
    plan_sha = None
    for limit, preview in ((38, True), (38, False), (37, True), (37, False)):
        proc = subprocess.run(
            [
                str(cli),
                "--r2-pin",
                str(pin),
                *(["--plan-only"] if preview else []),
                "--stats",
                "--groups-in-memory",
                "8",
                "--reads",
                str(limit),
                "--data-mib",
                "97",
                "--index-gets",
                "10",
                "--index-mib",
                "1",
                "--result-mib",
                "1",
                "-q",
                sql,
            ],
            capture_output=True,
            timeout=300,
        )
        if limit == 38:
            check(proc.returncode == 0, "read exactly at the cap failed")
            m = json.loads(proc.stderr)
            if preview:
                quote = json.loads(proc.stdout)
                check(
                    quote
                    == dict(
                        mode="plan",
                        files=23,
                        row_groups=40,
                        index_gets=m["http"]["index_gets"],
                        index_bytes=m["http"]["index_bytes"],
                        planned_data_gets=38,
                        planned_data_bytes=101013714,
                        fetched_data_gets=0,
                        fetched_data_bytes=0,
                    )
                    and m["engine"] == "plan"
                    and not m["http"].get("data_gets", 0)
                    and "answer" not in m
                    and "sql" not in m,
                    "plan failed to isolate Parquet",
                )
                plan_sha = m["plan_sha"]
                print("R2 preview", quote, flush=True)
                continue
            check(
                m["options"]["prefetch_files"]
                and m["plan_sha"] == plan_sha
                and m["data_bytes"] == quote["planned_data_bytes"]
                and m["peak_slots"] == 2
                and m["index_gets"] == 10
                and m["planned_gets"] == m["data_gets"] == 38
                and m["stats"]["peak_keys"] == 8
                and m["stats"]["runs"] > 1
                and m["answer"] == query["answer"]
                and sha256(proc.stdout).hexdigest() == m["answer"]["sha"],
                "incomplete public CLI result",
            )
            print("R2 public CLI matched at the exact limit of 38 data ranges and 10 pages", flush=True)
        else:
            diag = re.search(rb"Range planning stopped after (\d+) of 37 reads", proc.stderr)
            check(
                proc.returncode == 2 and not proc.stdout and diag and 0 < int(diag[1]) <= 37,
                "missing late refusal or leaked CSV",
            )
            print(
                "R2",
                "preview" if preview else "SQL",
                "stopped after",
                int(diag[1]),
                "ranges with no output",
                flush=True,
            )


def main():
    p = ArgumentParser(description=__doc__)
    src = p.add_mutually_exclusive_group(required=True)
    src.add_argument("--area", type=Path)
    src.add_argument("--distinct", type=Path, help="local 4097-file fixture")
    src.add_argument("--pin", type=Path, help="use the 45-file Census study snapshot")
    p.add_argument("--oracle", type=Path)
    a = p.parse_args()
    if a.distinct:
        return check_distinct(a.distinct)
    if a.pin:
        if not a.oracle:
            p.error("the study pin needs --oracle")
        return check_snapshot(a.pin, a.oracle)
    pin = a.area / "pin"
    mode = read_ticket(pin)["mode"]
    reader = Path(__file__).with_name("cli.py")
    tests = [
        ("reads", ["--reads", "10"], "dense", "10 of 10 reads"),
        ("scratch", ["--groups", "1", "--scratch-mib", "0"], "dense-groups", "0 MiB spill limit"),
        ("pages", ["--index-gets", "1"], "dense", "Index transfer budget"),
    ]
    for name, opts, case, message in tests:
        proc = subprocess.run(
            [
                sys.executable,
                "-B",
                "-S",
                str(reader),
                "--pin",
                str(pin),
                "--frame",
                "1",
                *opts,
                "-q",
                CASES[case].sql,
            ],
            capture_output=True,
            timeout=300,
        )
        check(
            proc.returncode == 2 and not proc.stdout and message.encode() in proc.stderr,
            f"unexpected {name} outcome or leaked output",
        )
        print(mode, name, "explicit refusal, no CSV bytes", flush=True)


if __name__ == "__main__":
    main()
