"""Run the bounded TLA+ comparison and validate each expected failure.

Uses local Java and the official TLA+ 1.8.0 tools. All temporary state lives
in a fresh directory. No package installation, service, credentials or VM.
"""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
JAR_SHA256 = "660e7b331afbf57249801377f8352d12d953c838bf94e1dedd6b4c42bc6766c8"
# Only the first two negative publication cases omit the stricter check
# of drafts. Otherwise TLC would stop before reaching the public failure.
CASES = {
    "after_confirmation": (dict(Policy="check", Duplicate=False), "NewReadable"),
    "serialized": (dict(Policy="hold", Duplicate=False), None),
    "delayed_retry": (dict(Policy="hold"), "NewReadable"),
    "reserve_name": ({}, None),
    "ignore_reader": (dict(RespectPins=False), "OldReadable"),
    "forget_seal": (dict(ProtectSeal=False), "DraftReadable"),
    "no_fair_recovery": (dict(FairRecovery=False), "Progress"),
    "witness_retry": ({}, "NoOverlap"),
    "witness_two_pins": ({}, "NoOldReaders"),
}
# The two destructive schedules are replayed only on a fresh dictionary
# in replay.py. A different failure is not a passing negative control.
REPLAY = {
    "after_confirmation": ["Expire", "Mark", "Confirm", "Stage", "Seal", "Publish", "Delete"],
    "delayed_retry": ["Expire", "Mark", "Confirm", "Delete", "Stage", "Seal", "Publish", "DeliverRetry"],
}


def configuration(options, expected):
    constants = dict(Policy="retire", Duplicate=True, RespectPins=True,
                     ProtectSeal=True, FairRecovery=True)
    constants.update(options)
    clauses = ["TypeOK", "OldReadable", "NewReadable"]
    if expected != "NewReadable":
        clauses.append("DraftReadable")
    if expected in ("NoOverlap", "NoOldReaders"):
        clauses.append(expected)
    lines = ["SPECIFICATION Spec", "CONSTANTS"]
    for key, value in constants.items():
        v = str(value).upper() if isinstance(value, bool) else json.dumps(value)
        lines.append(f"    {key} = {v}")
    lines.extend(["INVARIANTS " + " ".join(clauses), "PROPERTY Progress"])
    return "\n".join(lines) + "\n"


def collect(text, code, name, expected):
    count = re.search(r"^(\d+) states generated, (\d+) distinct states found, (\d+) states left on queue\.", text, re.M)
    if not count:
        raise ValueError(f"No search statistics for {name}\n{text}")
    generated, distinct, left = map(int, count.groups())
    row = dict(generated=generated, distinct=distinct, remaining=left)
    errors = re.findall(r"^Error: (.+)$", text, re.M)
    if expected is None:
        if (code or errors or left or not distinct or
                "Checking temporal properties for the complete state space" not in text or
                "Model checking completed. No error has been found." not in text):
            raise ValueError(f"Expected a complete check for {name}\n{text}")
        return dict(row, result="completed")
    if expected == "Progress":
        want = "Temporal property Progress was violated."
        rc = 13
    else:
        want = f"Invariant {expected} is violated."
        rc = 12
    if code != rc or not errors or errors[0] != want:
        raise ValueError(f"Unexpected result for {name}\n{text}")
    steps = re.findall(r"^State \d+: <([A-Za-z]+)(?:\(| line )", text, re.M)
    if not steps or (name in REPLAY and steps != REPLAY[name]):
        raise ValueError(f"Unexpected counterexample for {name}\n{text}")
    if expected == "Progress":
        if "Stuttering" not in text or 'writer = "uncertain"' not in text:
            raise ValueError(f"Different liveness failure for {name}\n{text}")
        steps.append("Stuttering")
    return dict(row, result="witness" if name.startswith("witness") else "counterexample",
                property=expected, steps=steps)


def run(java, jar):
    module = (HERE / "Retirement.tla").read_bytes()
    jar = jar.resolve()
    if sha256(jar.read_bytes()).hexdigest() != JAR_SHA256:
        raise ValueError("Use the published v1.8.0 tla2tools.jar specified in the notes")
    summary = {"jar_sha256": JAR_SHA256, "model_sha256": sha256(module).hexdigest(),
               "checks": {}}
    for name, (options, expected) in CASES.items():
        with TemporaryDirectory(prefix="zd-tlc-") as temp:
            path = Path(temp)
            (path / "Retirement.tla").write_bytes(module)
            config = configuration(options, expected)
            (path / "Retirement.cfg").write_text(config)
            cmd = [java, "-Xmx256m", "-XX:+UseParallelGC", "-cp", str(jar), "tlc2.TLC",
                   "-workers", "1", "-fp", "0", "-seed", "1", "-noGenerateSpecTE", "Retirement.tla"]
            p = subprocess.run(cmd, cwd=temp, text=True, stdout=subprocess.PIPE,
                               stderr=subprocess.STDOUT, timeout=45)
            row = collect(p.stdout, p.returncode, name, expected)
            row["configuration"] = config.splitlines()
            summary["checks"][name] = row
    return summary


if __name__ == "__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("--java", default="java")
    cli.add_argument("--jar", required=True, type=Path)
    cli.add_argument("--check", type=Path, help="compare with a saved summary")
    args = cli.parse_args()
    result = run(args.java, args.jar)
    if args.check and json.loads(args.check.read_text()) != result:
        raise ValueError("Summary differs")
    print(json.dumps(result, indent=2, sort_keys=True))
