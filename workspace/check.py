"""Run named ZeroDuck checks from any directory. No network or R2 data required."""

import argparse
import fcntl
import hashlib
import json
import os
import re
import shlex
import subprocess
import sys
import tempfile
import time
from datetime import UTC, datetime
from pathlib import Path

from suites import CHANNEL_TESTS, CHECKS, GROUPS

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
RUNS = ROOT / ".build/workspace"
RECORD = HERE / "record.json"


def stamp():
    return datetime.now(UTC).isoformat(timespec="seconds")


def save(path, obj):
    with tempfile.NamedTemporaryFile("w", dir=path.parent, delete=False) as f:
        json.dump(obj, f, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False)
        f.write("\n")
    os.replace(f.name, path)


def git(*args):
    p = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=False)
    return p.stdout.strip() if p.returncode == 0 else None


def select(requested, *others):
    chosen = {}
    for item in CHECKS:
        if item.key in chosen or not set(item.needs).issubset(chosen):
            raise ValueError("duplicate or out-of-order check " + item.key)
        chosen[item.key] = item
    names = {requested, *others}
    unknown = names.difference(chosen, GROUPS, {"full"})
    if unknown:
        raise ValueError("unknown check " + ", ".join(sorted(unknown)))
    if "full" in names and others:
        raise ValueError("run full on its own")
    # Share prerequisites across checks, even when callers list them out of order.
    keys = {x.key for x in CHECKS if x.key in names or x.group in names or "full" in names}
    for x in reversed(CHECKS):
        if x.key in keys:
            keys.update(x.needs)
    return [x for x in CHECKS if x.key in keys]


def env_for(item):
    env = os.environ.copy()
    for key in (
        "PYTHONHOME",
        "PYTHONPATH",
        "PYTHONOPTIMIZE",
        "ZD_GUEST_TEST",
        "ZD_TEST_CHANNELS",
        "ZD_TEST_CHANNEL_LOG",
        "ZEROLANG_READER",
        "ZERODUCK_TEST_NODE",
        "CENSUS_RESULTS",
        "ZERODUCK_SQL_READER",
        "ZERODUCK_R2_BUCKET",
        "ZD_REMOTE_CPU",
        "ZERODUCK_STREAM_RUNTIME",
        "ML_RESULTS",
        "ML_TEST_LOCAL_BINDING",
        "BASH_ENV",
    ):
        env.pop(key, None)
    env.update(PYTHONDONTWRITEBYTECODE="1", PYTHONNOUSERSITE="1", WRANGLER_SEND_METRICS="false")
    if item.key in CHANNEL_TESTS:
        env.update(ZD_GUEST_TEST="1", ZD_TEST_CHANNELS="1", ML_TEST_LOCAL_BINDING="1")
    if item.key in CHANNEL_TESTS or item.key == "mirror-generation":
        env.update(
            PYICEBERG_MAX_WORKERS="4",
            CENSUS_SILENT="1",
            PYTHONPATH=os.pathsep.join(
                str(ROOT / part)
                for part in (
                    ".build/census/iceberg-site",
                    ".build/census/python",
                    "benchmarks/movielens",
                    "benchmarks/census",
                    "benchmarks/remote_stream",
                )
            ),
        )
    if item.key == "mirror-generation":
        env["PYTHONPATH"] += os.pathsep + os.pathsep.join(
            str(ROOT / "benchmarks" / name) for name in ("elastic", "scatter")
        )
    if item.key == "stream-cli":
        env["ZERODUCK_STREAM_RUNTIME"] = "apple"
    if item.key == "retirement" or "verification/scatter/check_protocol.py" in shlex.split(item.command):
        # A stock macOS /usr/bin/java can be an unconfigured launcher.
        jdk = Path("/opt/homebrew/opt/openjdk@21/bin")
        if (jdk / "java").is_file():
            env["PATH"] = str(jdk) + os.pathsep + env["PATH"]
    return env


def run_check(item, out, results):
    result = {"key": item.key, "group": item.group, "what": item.what, "command": item.command}
    missing = [k for k in item.needs if results[k]["state"] != "pass"]
    if missing:
        return dict(result, state="blocked", reason="requires " + ", ".join(missing))
    args = [a.replace("{out}", str(out.relative_to(ROOT))) for a in shlex.split(item.command)]
    log = out / (item.key + ".log")
    started = time.monotonic()
    try:
        env = env_for(item)
        if env.get("ZD_TEST_CHANNELS") == "1":
            meter = out / (item.key + ".channels")
            meter.touch(mode=0o600, exist_ok=False)
            env["ZD_TEST_CHANNEL_LOG"] = str(meter.resolve())
        with log.open("wb") as fh:
            proc = subprocess.run(
                args,
                cwd=ROOT,
                env=env,
                stdin=subprocess.DEVNULL,
                stdout=fh,
                stderr=subprocess.STDOUT,
                check=False,
                timeout=1200,
            )
        result.update(code=proc.returncode, seconds=round(time.monotonic() - started, 2))
        if proc.returncode:
            if (
                item.key == "stream-cli"
                and b"no runtime client exists: container is stopped" in log.read_bytes()
            ):
                return dict(
                    result, state="blocked", reason="Apple container stopped before status was available"
                )
            kind = "blocked" if item.key in ("tools", "vm") else "failed"
            return dict(result, state=kind, reason=f"exit {proc.returncode}")
        if item.key in (
            "ice-publication",
            "peer-protocol",
            "rounds-protocol",
            "capacity-protocol",
            "capacity-report",
            "mirror-storage",
            "spill-protocol",
            "remote-protocol",
            "remote-physical",
            "roadmap",
            "workspace",
            "sql-conformance",
            "native-argv",
            "external-audit-tests",
            "report-controls",
            "scatter-controls",
            "elastic-controls",
            "elastic-protocol",
            "pool-protocol",
            "pool-sharing",
            "pool-budget",
            "pool-controls",
            "scatter-guest",
            "peer-guest",
            "index-tests",
        ):
            text = log.read_text()
            runs = [int(n) for n in re.findall(r"Ran (\d+) tests? in", text)]
            if not runs or "skipped=" in text or not min(runs):
                return dict(result, state="failed", reason="unconfirmed or skipped tests")
            if item.key == "peer-guest" and runs != [2, 15, 5, 8]:
                return dict(result, state="failed", reason="peer operator coverage changed")
            if item.key == "scatter-guest":
                result["reference"] = "scatter/qualification.json"
                expected = json.loads((ROOT / "benchmarks/results" / result["reference"]).read_text())
                metrics, = [json.loads(line) for line in text.splitlines() if '"comparisons":' in line]
                if {"suites": runs, **metrics} != expected:
                    return dict(result, state="failed", reason="local worker coverage changed")
                result["examples"] = metrics
            result["cases"] = sum(runs)
        if item.key == "adaptive-boundaries":
            result["reference"] = "adaptive/check.jsonl"
            data = [json.loads(line) for line in log.read_text().splitlines() if line.startswith("{")]
            reference = ROOT / "benchmarks/results" / result["reference"]
            expected = [json.loads(line) for line in reference.read_text().splitlines()]
            if data and data[0].get("references") == ["duck"]:
                # Offline guests can lack the release archive. Do not credit an
                # Iceblood comparison unless the guest actually ran it.
                expected[0]["references"] = ["duck"]
                for suite in expected[1:-1]:
                    del suite["answers"]["ice"]
            if data != expected:
                return dict(result, state="failed", reason="incomplete adaptive SQL coverage")
            counts = {r["suite"]: r["answers"]["adaptive"]["matched"] for r in data[1:-1]}
            queries = sum(counts.values())
            guards = sum(data[-1]["guards"].values())
            result["cases"] = queries + guards
            result["examples"] = dict(counts, guards=guards,
                                      iceblood_cases=queries if "ice" in data[0]["references"] else 0)
        if item.key == "join-transforms":
            begin, end = [json.loads(line) for line in log.read_text().splitlines() if line.startswith("{")]
            engines = set(begin["engines"])
            if (begin["event"] != "begin" or begin["mode"] != "check"
                    or engines - {"ice"} != {"zero", "new", "duck"}
                    or end != {"event": "end", "failed": 0, "passed": {"transforms": 180, "limit": 4}}):
                return dict(result, state="failed", reason="incomplete join transformation checks")
            result["cases"] = sum(end["passed"].values())
            result["examples"] = dict(end["passed"], iceblood_cases=result["cases"] if "ice" in engines else 0)
        if env.get("ZD_TEST_CHANNELS") == "1":
            counts = [tuple(map(int, line.split())) for line in meter.read_text().splitlines()]
            if not counts or any(
                len(row) != 2 or not 1 <= row[0] <= min(16, row[1]) for row in counts
            ):
                return dict(result, state="failed", reason="invalid interactive guest counts")
            result["apple_channels"] = sum(n for n, _ in counts)
            result["apple_invocations"] = sum(n for _, n in counts)
        if item.key == "replay":
            rows = [json.loads(line) for line in log.read_text().splitlines()]
            expected = ROOT / "verification/retirement/replay-results.jsonl"
            if rows != [json.loads(line) for line in expected.read_text().splitlines()]:
                return dict(result, state="failed", reason="cleanup replay differs")
            result["cases"] = len(rows)
        if item.key == "external-boundaries":
            result["reference"] = "external/check.json"
            data = [json.loads(line) for line in log.read_text().splitlines() if line.startswith("{")]
            expected = json.loads((ROOT / "benchmarks/results" / result["reference"]).read_text())
            if data != [expected]:
                return dict(result, state="failed", reason="incomplete DISTINCT spill checks")
            result["cases"] = expected["checks"] + expected["cli_checks"]
            result["examples"] = {k: expected["cases"] - len(v) for k, v in expected["probes"].items()}
        differential = item.key.removeprefix("text-").removeprefix("sparse-").removeprefix("adaptive-").removeprefix("external-")
        if differential in ("sql-fuzz", "join-fuzz", "join-codec"):
            data = json.loads(log.read_text())
            ref = {"sql-fuzz": "sql-918284", "join-fuzz": "join-93811", "join-codec": "codec"}[differential]
            result["reference"] = "sql-compact/checks/shared-" + ref + ".json"
            expected = json.loads((ROOT / "benchmarks/results" / result["reference"]).read_text())
            if item.key.startswith(("text-", "sparse-", "adaptive-", "external-")):
                # Require the same coverage and answers. Each reader
                # has its own pinned hash in the layout audit.
                image = ROOT / ".build" / ("zeroduck-" + item.key.split("-")[0])
                expected["reader_sha256"] = hashlib.sha256(image.read_bytes()).hexdigest()
            if item.key in ("adaptive-join-fuzz", "external-join-fuzz"):
                # Four former capacity rejections are ordinary queries here.
                expected.update(duckdb_queries=405, joins=404, expected_rejections=83)
            if data != expected:
                return dict(result, state="failed", reason="SQL differential result differs")
            result["examples"] = {k: v for k, v in data.items() if type(v) is int}
        if item.receipt:
            # Compare parsed JSON, not whitespace or output ordering. Never
            # update a reference in response to a failing comparison.
            new = out / (item.key + ".json")
            old = ROOT / "benchmarks/results" / item.receipt
            result["reference"] = item.receipt
            if json.loads(new.read_text()) != json.loads(old.read_text()):
                return dict(result, state="failed", reason="receipt differs from recorded reference")
        return dict(result, state="pass")
    except (OSError, subprocess.TimeoutExpired, ValueError, KeyError) as e:
        with log.open("a") as fh:
            print(type(e).__name__, str(e), file=fh)
        state = "blocked" if isinstance(e, FileNotFoundError) and "code" not in result else "failed"
        return dict(result, state=state, reason=type(e).__name__)


def run(group, record, *others, fail_fast=False):
    if record and (group != "full" or others):
        raise ValueError("only a full run can replace the record")
    jobs = select(group, *others)
    profile = "+".join(dict.fromkeys((group, *others)))
    RUNS.mkdir(parents=True, exist_ok=True)
    # Layout and guest checks use common binary paths. Avoid mixing two runs.
    with (RUNS / "lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            print("Another workspace check is still running.", file=sys.stderr)
            return 2
        return execute(jobs, profile, record, fail_fast=fail_fast)


def execute(jobs, group, record, *, fail_fast=False):
    import facts

    before = facts.fingerprints() if record else None
    tag = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ-")
    out = Path(tempfile.mkdtemp(prefix=tag, dir=RUNS))
    print("Run directory", out.relative_to(ROOT), flush=True)
    status = git("status", "--porcelain", "--untracked-files=all")
    report = {
        "started": stamp(),
        "run": out.name,
        "profile": group,
        "base": git("rev-parse", "HEAD"),
        "dirty": None if status is None else bool(status),
        "checks": [],
        "complete": False,
        "total": len(jobs),
    }
    results = {}
    save(out / "run.json", report)
    for i, item in enumerate(jobs, 1):
        report["active"] = item.key
        save(out / "run.json", report)
        print(f"{i:02d}/{len(jobs)} {item.key:<20}", end=" ", flush=True)
        result = results[item.key] = run_check(item, out, results)
        report["checks"].append(result)
        report.pop("active")
        suffix = " " + result.get("reason", "") if result["state"] != "pass" else f" {result['seconds']:.2f}s"
        print(result["state"] + suffix, flush=True)
        if fail_fast and result["state"] != "pass" and i < len(jobs):
            # Keep this attempt visible, but it can never replace the record.
            report.update(stopped_after=item.key, finished=stamp())
            save(out / "run.json", report)
            print(f"Stopped after {item.key}. {len(jobs) - i} checks unrun.", file=sys.stderr)
            return 1
        save(out / "run.json", report)
    report["complete"] = True
    report["finished"] = stamp()
    failed = [x["key"] for x in results.values() if x["state"] != "pass"]
    if record and not failed:
        try:
            report["facts"] = facts.audit(images=True)
            report["tools"] = json.loads((out / "tools.log").read_text())
            report["guest"] = json.loads((out / "vm.log").read_text())
            report["inputs"] = facts.fingerprints()
            if before != report["inputs"]:
                raise ValueError("inputs changed during checks")
            facts.public_summary(report)
        except (OSError, KeyError, ValueError, AssertionError, TypeError) as e:
            report["record_error"] = f"{type(e).__name__} {e}"
            print("Record refused", report["record_error"], file=sys.stderr)
            failed.append("record")
    save(out / "run.json", report)
    save(RUNS / "latest.json", report)
    if failed:
        print("Investigate", ", ".join(failed), "in", out.relative_to(ROOT), file=sys.stderr)
        return 1
    if record:
        save(RECORD, report)
        print("Wrote workspace/record.json using only reviewed fields")
    print(f"{len(jobs)} checks passed")
    return 0


def main():
    if not __debug__:
        sys.exit("Run with Python assertions enabled.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "groups", nargs="*", metavar="CHECK",
        help="Check names or groups (audit by default, build, proofs, guest). Use list, status, history or full alone.",
    )
    parser.add_argument(
        "--record", action="store_true", help="Refresh the portable evidence after a passing full run"
    )
    parser.add_argument(
        "--fail-fast", action="store_true", help="Stop on a failed or blocked check and preserve the partial run"
    )
    args = parser.parse_args()
    group, *others = args.groups or ["audit"]
    if args.fail_fast and group in ("list", "history", "status"):
        parser.error("--fail-fast requires checks to run")
    if args.record and (group != "full" or others):
        parser.error("--record requires full")
    if others and {"list", "full", "status", "history"}.intersection(args.groups):
        parser.error("list, full, status and history must each run alone")
    if group == "list":
        for item in CHECKS:
            print(f"{item.group:6} {item.key:20} {item.what}\n       {item.command}")
        return 0
    if group in ("status", "history"):
        import facts

        if group == "history":
            return facts.history(RUNS)
        return facts.status(RECORD, RUNS)
    try:
        return run(group, args.record, *others, fail_fast=args.fail_fast)
    except ValueError as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    sys.exit(main())
