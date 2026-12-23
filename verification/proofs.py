"""Check, evaluate and prove a specification against its unchanged source."""
import subprocess

from cases import cases
from images import HEADER, LEAF_ABI, code_for, digest, invoke, require, source, write
from receipts import check_receipt
from specs import TARGET


def command(zero, verb, folder):
    return [zero, "--experimental=prove", verb, "--target", TARGET, "--spec", folder/"spec.json"]


def prove_command(zero, o, folder, *, smt_only, solver="z3", crosscheck=False):
    args = command(zero, "prove", folder) + [
        "--hex", source(o), "--hints", folder/"hints.json", "--no-cache",
        "--jobs", "2", "--solver", solver, "--timeout-ms", "60000",
    ]
    if crosscheck:
        args.append("--crosscheck-solver")
    if smt_only:
        args.append("--smt-only")
    if o.start is not None:
        args += ["--offset", hex(HEADER+4*o.start), "--length", str(4*(o.end-o.start))]
        args += [f"--fragment-exit={4*(pc-o.start)}" for pc in o.exits]
    return args


def stage(folder, o):
    folder.mkdir(parents=True)
    write(folder/"spec.json", o.spec)
    write(folder/"hints.json", o.hints)


def verify_leaf(zero, folder, o, code, fixtures):
    report = invoke([zero, "verify-leaf", "--file", source(o), "--target", TARGET, "--json"],
                    folder, output=folder/"verify-leaf.json")
    require(report["leaf"]["sha256"] == digest(code) and report["leaf"]["profile"] == LEAF_ABI
            and report["facts"]["calls"] == 0 and report["facts"]["stackBytes"] == 0,
            "leaf bytes or ABI changed")
    infer = invoke([zero, "infer-contract", "--file", source(o), "--target", TARGET, "--json"],
                   folder, ok=o.name == "footer", output=folder/"infer-contract.json")
    if o.name == "count_ge":
        require(infer["code"] == "contract-inference-failed" and infer["offset"] == 24,
                "unexpected inference diagnostic")
    for i, example in enumerate(fixtures):
        data, = [b for _, _, b in example.buffers()]
        expected, = example.expected.values()
        result = invoke([zero, "run-leaf", "--target", TARGET, "--code-hex", code.hex(),
                         "--stdin-hex", data.hex()], folder)
        require(result["outcome"] == "returned" and result["resultDec"] == str(expected),
                f"run-leaf disagreed on {o.name} case {i}")
    return dict(verified=True, inferred=infer["ok"], executions=len(fixtures))


def evaluate(zero, folder, fixtures):
    invoke(command(zero, "spec-check", folder), folder, output=folder/"spec-check.json")
    rendered = subprocess.check_output(command(zero, "spec-fmt", folder), cwd=folder, timeout=20)
    (folder/"spec.txt").write_bytes(rendered)
    examples = folder/"cases.json"
    write(examples, {"cases": [f.json(i) for i, f in enumerate(fixtures)]})
    report = invoke(command(zero, "spec-eval", folder) +
                    ["--cases", examples, "--max-iters", "250000"], folder,
                    output=folder/"spec-eval.json")
    require(report["total"] == report["passed"] == len(fixtures) > 0 and not report["failed"],
            "spec-eval did not check all cases")
    return digest(examples.read_bytes())


def prove_one(zero, o, directory, env, crosscheck):
    code = code_for(o, directory)
    folder = directory/o.name
    stage(folder, o)
    fixtures = list(cases(o.name))
    record = dict(name=o.name, source=source(o).name, pc=[o.start, o.end] if o.start is not None else None,
                  exits=o.exits, bytes=len(code), cases=len(fixtures),
                  cases_sha256=evaluate(zero, folder, fixtures), proofs=[])
    if o.start is None:
        record["leaf"] = verify_leaf(zero, folder, o, code, fixtures)
    for smt in ([False, True] if o.start is None else [True]):
        profile = "smt-only" if smt else LEAF_ABI
        sub = folder
        if not smt:
            sub = folder/"leaf"
            stage(sub, o)
        (sub/"smt2").mkdir()
        args = prove_command(zero, o, sub, smt_only=smt, crosscheck=crosscheck)
        report = invoke(args + ["--emit-smt2", sub/"smt2"], sub, env=env,
                        output=sub/"receipt.json", timeout=420)
        proof = check_receipt(report, code, sub, profile, crosscheck)
        record["proofs"].append(proof)
        print(f"{o.name:20} PROVED  {profile:23} {proof['conditions']:2} conditions  "
              f"{len(fixtures):3} cases", flush=True)
    return record
