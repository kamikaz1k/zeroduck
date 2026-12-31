"""Explore the scatter/gather models and check the expected negative controls."""

import argparse
import json
import re
import subprocess
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
JAR_SHA256 = "660e7b331afbf57249801377f8352d12d953c838bf94e1dedd6b4c42bc6766c8"
CASES = {
    "checked": None,
    "stale": "Current",
    "follow": "Pinned",
    "duplicate": "Prefix",
    "skip": "Prefix",
    "unsealed": "Complete",
    "missing": "Complete",
    "unbounded": "Bounded",
    "witness": "NoRecovery",
}


def run(jar, recovery=False, shared=False, ledger=False, confirmation=False,
        exchange=False, rounds=False, membership=False):
    name = (
        "Membership"
        if membership
        else "Rounds"
        if rounds
        else "Exchange"
        if exchange
        else "Confirm"
        if confirmation
        else "Ledger"
        if ledger
        else "Shared"
        if shared
        else "Recovery"
        if recovery
        else "Scatter"
    )
    model = (HERE / (name + ".tla")).read_bytes()
    jar = jar.resolve()
    if sha256(jar.read_bytes()).hexdigest() != JAR_SHA256:
        raise ValueError("Wrong TLA+ 1.8.0 jar")
    checks = {}
    cases = (
        {
            "checked": None,
            "unfenced": "Fenced",
            "late": "Current",
            "drift": "Pinned",
            "corrupt": "Intact",
            "duplicate": "Prefix",
            "omit": "Complete",
            "unverified": "Complete",
            "witness": "NoRecovery",
        }
        if recovery
        else CASES
    )
    if shared:
        cases = {
            "checked": None,
            "slots": "Slots",
            "live": "Live",
            "calls": "Calls",
            "bytes": "Bytes",
            "refund": "Accurate",
            "foreign": "Isolated",
            "stale": "Current",
            "partial": "Sealed",
            "witness": "NoRetrySuccess",
            "remote": "RemoteBound",
            "hold": None,
            "hold_witness": "NoRetrySuccess",
        }
    if ledger:
        cases = {
            "checked": None,
            "reset": "Accurate",
            "forget": "Covered",
            "late": "Covered",
            "timeout": "Covered",
            "index": "Accurate",
            "budget": "Bound",
            "witness": "NoHandoff",
        }
    if confirmation:
        cases = {
            "checked": None,
            "forget": "Protected",
            "absence": "Protected",
            "stale": "Protected",
            "reuse": "Protected",
            "refund": "Charged",
            "redeliver": "Protected",
            "witness": "NoReuse",
        }
    if exchange:
        cases = {
            "checked": None,
            "late_map": "MapCurrent",
            "follow": "Pinned",
            "late_owner": "OwnerCurrent",
            "swap": "Bags",
            "duplicate_piece": "Bags",
            "carry": "Bags",
            "omit_empty": "Coverage",
            "duplicate_owner": "Once",
            "early": "Complete",
            "witness": "NoRecovery",
        }
    if rounds:
        cases = {
            "checked": None, "early": "Barrier", "repeat": "Exact",
            "truncate": "Exact", "carry": "Exact", "late": "Occupancy",
            "refund": "Covered", "old": "Current", "follow": "Pinned",
            "partial": "Complete", "witness": "NoRecovery",
        }
    if membership:
        cases = {
            "checked": None, "inflight": "Preserved", "downloaded": "Preserved",
            "first": "Coverage", "assign": "NoLateWork", "stale": "Current",
            "address": "Identity", "reset": "Meter", "short": "Complete",
            "witness": "NoReuse",
        }
    for case, expect in cases.items():
        witness = case in ("witness", "remote", "hold_witness")
        policy = "hold" if case == "hold_witness" else "checked" if witness else case
        config = (
            "SPECIFICATION Spec\n"
            f'CONSTANTS N = 3 Window = 2 MaxAttempts = 2 Policy = "{policy}"\n'
            "INVARIANTS Prefix Complete Current Pinned Bounded"
            + (" NoRecovery" if case == "witness" else "")
            + "\n"
        )
        if recovery:
            config = (
                'SPECIFICATION Spec\nCONSTANT Policy = "' + policy + '"\n'
                "INVARIANTS Fenced Current Pinned Intact Prefix Complete"
                + (" NoRecovery" if case == "witness" else "")
                + "\n"
            )
        if shared:
            config = (
                'SPECIFICATION Spec\nCONSTANT Policy = "' + policy + '"\n'
                "INVARIANTS Slots Live Calls Bytes Accurate Isolated Current Sealed"
                + (" RemoteBound RemoteBytes Reserved" if policy == "hold" else "")
                + (" " + expect if witness else "")
                + "\n"
            )
        if ledger:
            config = (
                'SPECIFICATION Spec\nCONSTANT Policy = "' + policy + '"\n'
                "INVARIANTS Accurate Bound Covered Safe" + (" NoHandoff" if witness else "") + "\n"
            )
        if confirmation:
            config = (
                'SPECIFICATION Spec\nCONSTANT Policy = "' + policy + '"\n'
                "INVARIANTS Charged Protected" + (" NoReuse" if witness else "") + "\n"
            )
        if exchange:
            config = (
                'SPECIFICATION Spec\nCONSTANT Policy = "' + policy + '"\n'
                "INVARIANTS MapCurrent Pinned OwnerCurrent Coverage Bags Once Complete"
                + (" NoRecovery" if witness else "") + "\n"
            )
        if rounds:
            config = (
                'SPECIFICATION Spec\nCONSTANT Policy = "' + policy + '"\n'
                "INVARIANTS Barrier Covered Occupancy Pinned Current Exact Complete"
                + (" NoRecovery" if witness else "") + "\n"
            )
        if membership:
            config = (
                'SPECIFICATION Spec\nCONSTANT Policy = "' + policy + '"\n'
                "INVARIANTS NoLateWork Preserved Current Coverage Identity Meter Complete"
                + (" NoReuse" if witness else "") + "\n"
            )
        with TemporaryDirectory(prefix="zd-scatter-tlc-") as tmp:
            (Path(tmp) / (name + ".tla")).write_bytes(model)
            (Path(tmp) / (name + ".cfg")).write_text(config)
            proc = subprocess.run(
                [
                    "java",
                    "-Xmx256m",
                    "-XX:+UseParallelGC",
                    "-cp",
                    str(jar),
                    "tlc2.TLC",
                    "-workers",
                    "1",
                    "-fp",
                    "0",
                    "-seed",
                    "1",
                    "-noGenerateSpecTE",
                    name + ".tla",
                ],
                cwd=tmp,
                text=True,
                stdout=subprocess.PIPE,
                check=False,
                stderr=subprocess.STDOUT,
                timeout=60,
            )
        out = proc.stdout
        stats = re.search(
            r"^(\d+) states generated, (\d+) distinct states found, (\d+) states left on queue\.",
            out,
            re.MULTILINE,
        )
        if not stats:
            raise ValueError(out)
        generated, distinct, left = map(int, stats.groups())
        if not expect:
            if (
                proc.returncode
                or left
                or distinct < 100
                or "Model checking completed. No error" not in out
            ):
                raise ValueError(out)
            checks[case] = {
                "result": "checked",
                "generated": generated,
                "distinct": distinct,
                "remaining": left,
            }
        else:
            if not proc.returncode or f"Error: Invariant {expect} is violated." not in out:
                raise ValueError(out)
            trace = re.findall(r"^State \d+: <([A-Za-z]+)(?:\(| line)", out, re.MULTILINE)
            required = (
                {"Checkpoint", "Takeover", "NewSnapshot", "Seal", "Replay"}
                if recovery
                else {"Publish", "Retry", "MoveHead", "Seal"}
            )
            if shared:
                required = (
                    {"Start", "Timeout"}
                    if case == "remote"
                    else {"Start", "Receive", "Timeout", "Publish"}
                )
            if ledger:
                required = {"Reserve", "Send", "Crash", "Restart", "Receive"}
            if confirmation:
                required = {"Reserve", "Send", "Finish", "Crash", "Restart", "Probe", "Confirm"}
            if exchange:
                required = {"RetryMap", "Seal", "MoveHead", "Pull", "RetryOwner", "Accept", "Publish"}
            if rounds:
                required = {"Load", "Retry", "MoveHead", "Ack", "Trim", "Advance", "Lose", "Replay", "Publish"}
            if membership:
                required = {"Join", "Assign", "Withdraw", "Reply", "Ack", "Trim", "Release", "Publish"}
            if not trace or (witness and not required <= set(trace)):
                raise ValueError(out)
            checks[case] = {
                "result": "witness" if witness else "counterexample",
                "violation": expect,
                "steps": trace,
            }
        print(case, checks[case])
    if membership:
        return dict(jar_sha256=JAR_SHA256, model_sha256=sha256(model).hexdigest(),
                    owners=2, tasks=3, generations=2, checks=checks)
    if rounds:
        return dict(jar_sha256=JAR_SHA256, model_sha256=sha256(model).hexdigest(),
                    rounds=3, owners=2, sessions=2, checks=checks)
    if exchange:
        return {
            "jar_sha256": JAR_SHA256,
            "model_sha256": sha256(model).hexdigest(),
            "owners": 2,
            "tasks": 3,
            "attempts": 2,
            "pins": 2,
            "checks": checks,
        }
    if confirmation:
        return {
            "jar_sha256": JAR_SHA256,
            "model_sha256": sha256(model).hexdigest(),
            "slots": 1,
            "owners": 3,
            "max_calls": 3,
            "checks": checks,
        }
    if ledger:
        return {
            "jar_sha256": JAR_SHA256,
            "model_sha256": sha256(model).hexdigest(),
            "slots": 2,
            "owners": 2,
            "max_bytes": 7,
            "max_gets": 5,
            "max_calls": 3,
            "max_inflight": 4,
            "checks": checks,
        }
    return {
        "jar_sha256": JAR_SHA256,
        "model_sha256": sha256(model).hexdigest(),
        "tasks": 4 if recovery or shared else 3,
        "window": 2,
        "attempts": 2,
        "identities": 2,
        "checks": checks,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jar", type=Path, default=Path(".build/tla/tla2tools-1.8.0.jar"))
    parser.add_argument("--save", type=Path)
    parser.add_argument("--check", type=Path)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--recovery", action="store_true")
    group.add_argument("--shared", action="store_true")
    group.add_argument("--ledger", action="store_true")
    group.add_argument("--confirmation", action="store_true")
    group.add_argument("--exchange", action="store_true")
    group.add_argument("--rounds", action="store_true")
    group.add_argument("--membership", action="store_true")
    args = parser.parse_args()
    evidence = run(args.jar, args.recovery, args.shared, args.ledger, args.confirmation,
                   args.exchange, args.rounds, args.membership)
    if args.check and json.loads(args.check.read_text()) != evidence:
        raise ValueError("Scatter model receipt differs")
    if args.save:
        args.save.write_text(json.dumps(evidence, sort_keys=True, indent=2) + "\n")
