"""Check more v47 ranges independently of the original proof run."""
from argparse import ArgumentParser
from pathlib import Path
from tempfile import mkdtemp
from hashlib import sha256
import json
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from images import IMAGES, code_for, digest, invoke, prepare, require, write
from proofs import evaluate, prove_command, stage
from receipts import check_receipt, queries_digest
from specs import add, eq, lit, param, result
from toolchain import ROOT, ZERO_VERSION, zero, proof_env
from contracts import advance, first_candidate, items, run_update, store_bin
from examples import cases, connected_group, connected_search


def wrong():
    o = run_update(True)
    # Count a run of length N as one observation.
    o.spec["ensures"][-1]["b"]["then"]["then"]["b"] = lit(1)
    yield "add_one", o
    o = store_bin()
    o.spec["requires"][0]["op"] = "ule"
    yield "allow_slot_256", o
    o = run_update(False)
    o.spec["ensures"][-1] = eq(result("count"), param("before"))
    yield "ignore_accepted_run", o
    o = first_candidate()
    o.spec["ensures"][-1] = eq(result("next"), add(param("base"), 1))
    yield "always_first", o
    o = advance(32)
    o.spec["ensures"][-1] = eq(result("next"), add(param("cursor"), 32))
    yield "unclamped_window", o


def check_suffix(r, code, sub):
    # ZeroLang 0.17 caps its built-in solver calls at 60 seconds. Bitwuzla
    # solves the loop within that cap. Check ALL original emitted queries
    # again with Z3 directly. Never accept a reduction or a timeout here.
    require(r["schema"] == "zerolang-proof-receipt-v2" and r["ok"] and r["verdict"] == "PROVED"
            and r["code"] == "ok" and r["target"] == "linux-aarch64" and r["profile"] == "smt-only"
            and r["proof_mode"] == "full" and r["lowering"] == "arm64-v1"
            and r["solver"] == "bitwuzla" and r["solver_version"] == "0.11.1"
            and not r["cache"]["enabled"] and not r["cache"]["hit"], "unexpected loop receipt")
    require(r["code_sha256"] == digest(code) and r["code_bytes"] == len(code) == r["insn_count"]*4
            and r["spec_sha256"] == digest((sub/"spec.json").read_bytes())
            and r["hints_sha256"] == digest((sub/"hints.json").read_bytes()), "loop digest mismatch")
    vcs, logs = r["vcs"], r["solved_queries"]
    names = {v["name"] for v in vcs}
    require(len(names) == len(vcs) == len(logs) == 21 and vcs[0]["name"] == "vc_non_vacuity"
            and names == {p.stem for p in (sub/"smt2").glob("*.smt2")}
            and names == {q["vc_name"] for q in logs}
            and queries_digest(logs) == r["solved_query_set_sha256"], "incomplete loop query set")
    combined = sha256()
    replay = []
    for i, v in enumerate(vcs):
        name = v["name"]
        path = sub/"smt2"/(name+".smt2")
        raw = path.read_bytes()
        combined.update(name.encode()+b"\n"+raw+b"\n---\n")
        expected = "sat" if i == 0 else "unsat"
        q = next(q for q in logs if q["vc_name"] == name)
        require(v["kind"] == ("non_vacuity" if i == 0 else "proof")
                and q["solver"] == "bitwuzla" and q["status"] == v["status"] == expected
                and digest(raw) == v["sha256"] == q["query_sha256"]
                and v["solved_query_digests"] == [digest(raw)]
                and v["reduction_status"] == "none", f"unexpected result for {name}")
        actual = subprocess.check_output(["z3", "-smt2", "-t:240000", path], text=True, timeout=270).strip()
        require(actual == expected, f"Z3 returned {actual} on {name}")
        replay.append(dict(name=name, status=actual, sha256=digest(raw)))
    require("sha256:"+combined.hexdigest() == r["vc_set_sha256"], "loop condition set mismatch")
    ids = {k: r[k] for k in ("profile", "code_sha256", "spec_sha256", "hints_sha256",
                              "vc_set_sha256", "solved_query_set_sha256")}
    return dict(**ids, conditions=len(vcs), second_solver_agreed=len(replay),
                second_solver_ineligible=0, independent_z3=replay,
                z3_version=subprocess.check_output(["z3", "--version"], text=True).strip())


def prove(z, folder, env):
    proofs = {}
    for o in items():
        code = code_for(o, folder)
        sub = folder/o.name
        stage(sub, o)
        fixtures = list(cases(o.name))
        # ZeroLang limits case bytes and evaluation steps per batch. Keep every example,
        # including the full 2 KiB buffers, in individually hashed batches.
        case_digests = []
        for start in range(0, len(fixtures), 96):
            case_digests.append(evaluate(z, sub, fixtures[start:start+96]))
            for filename in ("cases", "spec-eval"):
                (sub/f"{filename}.json").rename(sub/f"{filename}-{start}.json")
        (sub/"smt2").mkdir()
        loop = o.name == "suffix"
        cmd = prove_command(z, o, sub, smt_only=True, solver="bitwuzla" if loop else "z3", crosscheck=not loop)
        r = invoke(cmd + ["--emit-smt2", sub/"smt2"], sub, env=env, output=sub/"receipt.json", timeout=420)
        report = check_suffix(r, code, sub) if loop else check_receipt(r, code, sub, "smt-only", True)
        proofs[o.name] = dict(pc=[o.start, o.end], exits=o.exits, cases=len(fixtures),
                              cases_sha256=case_digests, **report)
        print(o.name, r["verdict"], len(r["vcs"])-1, "conditions", flush=True)
    controls = {}
    for name, o in wrong():
        sub = folder/"negative"/name
        stage(sub, o)
        r = invoke(prove_command(z, o, sub, smt_only=True), sub, env=env,
                   ok=False, output=sub/"receipt.json", timeout=240)
        require(r["verdict"] == "REFUTED" and r["code"] == "prove-refuted"
                and r["code_sha256"] == digest(code_for(o, folder))
                and r["spec_sha256"] == digest((sub/"spec.json").read_bytes())
                and r["hints_sha256"] == digest((sub/"hints.json").read_bytes())
                and any(v["status"] == "sat" and v["kind"] == "proof" for v in r["vcs"]),
                f"expected a counterexample for {name}")
        print(name, r["verdict"], flush=True)
        controls[name] = r["verdict"]
    return dict(proofs=proofs, controls=controls)


def emulate(folder):
    from emulate import Emulator, SCRATCH, uc
    # These two registers are overwritten by the loop before they are read.
    SCRATCH["suffix"] = ("x14", "x15")
    results = {o.name: Emulator(o, code_for(o, folder)).run(list(cases(o.name))) for o in items()}
    results["connected_search"] = connected_search((folder/"v47").read_bytes())
    results["connected_group"] = connected_group((folder/"v47").read_bytes())
    print("Unicorn", uc.__version__, sum(v["executions"] for v in results.values()), "executions")
    return dict(version=uc.__version__, results=results)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--with-emulation", action="store_true")
    args = parser.parse_args()
    z = zero()
    parent = ROOT/".build/proofs"
    parent.mkdir(parents=True, exist_ok=True)
    folder = Path(mkdtemp(dir=parent, prefix="fastpaths-"))
    print("Artifacts", folder, flush=True)
    images = prepare(z, folder)
    scripts = [p for d in [Path(__file__).parent, Path(__file__).parents[1]] for p in sorted(d.glob("*.py"))]
    data = dict(zero=ZERO_VERSION, zero_sha256=digest(z.read_bytes()),
                images={name: images[name]["sha256"] for name in IMAGES},
                harness={str(p.relative_to(ROOT)): digest(p.read_bytes()) for p in scripts})
    data.update(prove(z, folder, proof_env(True)))
    if args.with_emulation:
        data["emulation"] = emulate(folder)
    write(folder/"results.json", data)
    files = [(k, folder/k/"receipt.json") for k in data["proofs"]]
    files += [(k, folder/"negative"/k/"receipt.json") for k in data["controls"]]
    with (folder/"receipts.jsonl").open("w") as out:
        for key, path in files:
            print(json.dumps(dict(name=key, report=json.loads(path.read_text()))), file=out)
    with (folder/"specifications.txt").open("w") as out:
        for k, r in data["proofs"].items():
            print(k, f"PC [{r['pc'][0]}, {r['pc'][1]})", file=out)
            print((folder/k/"spec.txt").read_text(), file=out)
    print("Checked instruction ranges only. Whole-ELF status remains refused.")


if __name__ == "__main__":
    main()
