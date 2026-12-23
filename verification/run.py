"""Prove pinned Linux AArch64 kernels and fragments. Whole ELFs are reported separately."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess
from tempfile import mkdtemp

from controls import controls, vector_probe
from images import IMAGES, code_for, digest, prepare, require, write
from proofs import prove_one
from specs import TARGET, obligations
from toolchain import ROOT, ZERO_VERSION, proof_env, zero


def emulation(directory, items):
    from cases import cases
    from emulate import Emulator, key_dispatch, vector_aggregate, uc
    reports = {o.name: Emulator(o, code_for(o, directory)).run(list(cases(o.name))) for o in items}
    raw = (directory/"v47").read_bytes()
    for name in IMAGES:
        other = (directory/name).read_bytes()
        for a, b in [(9394, 9488), (8989, 8993), (5704, 5705), (10143, 10158),
                     (10561, 10574), (5413, 5422)]:
            span = slice(120+4*a, 120+4*b)
            require(raw[span] == other[span], f"{name} emulated range changed")
    reports["key_dispatch"] = key_dispatch(raw)
    reports["vector_aggregate"] = vector_aggregate(raw)
    totals = {k: sum(r[k] for r in reports.values()) for k in ("cases", "executions", "steps", "reads", "writes")}
    print(f"Unicorn {uc.__version__}  {totals['executions']} executions passed, "
          f"{totals['reads']} reads and {totals['writes']} writes checked")
    return dict(unicorn=uc.__version__, totals=totals, sections=reports)


def proofs(z, directory, items, crosscheck):
    env = proof_env(crosscheck)
    records = [prove_one(z, o, directory, env, crosscheck) for o in items]
    tests = controls(z, directory, env)
    coverage = [p for r in records for p in r["proofs"]]
    receipts = [json.loads(p.read_text()) for p in sorted(directory.glob("**/receipt.json"))
                if "controls" not in p.parts]
    require(len(receipts) == len(coverage), "wrong receipt count")
    solvers = {(r["solver_version"], r["secondary_solver_version"]) for r in receipts}
    require(len(solvers) == 1, "solver versions changed during run")
    proofs = sum(p["conditions"]-1 for p in coverage)
    agreed = sum(p["second_solver_agreed"] for p in coverage)
    summary = dict(specifications=len(records), receipts=len(coverage),
                   non_vacuity=len(coverage), proof_conditions=proofs,
                   memory_conditions=sum(v["name"].startswith("vc_mem_") for r in receipts for v in r["vcs"]),
                   secondary_agreed=agreed,
                   secondary_ineligible=sum(p["second_solver_ineligible"] for p in coverage),
                   spec_cases=sum(r["cases"] for r in records),
                   run_leaf_cases=sum(r.get("leaf", {}).get("executions", 0) for r in records),
                   refuted=sum(c["verdict"] == "REFUTED" for c in tests.values()))
    print(f"{len(records)} specifications  {len(coverage)} PROVED receipts  {proofs} proof conditions  "
          f"{len(coverage)} satisfiable domains  {agreed} secondary solver agreements")
    return dict(summary=summary, solvers=next(iter(solvers)), checks=records, controls=tests)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--require-elf", action="store_true",
                        help="require the whole ELF header gate before running local proofs")
    parser.add_argument("--z3-only", action="store_true", help="omit Bitwuzla and label this in the result")
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--emulate-only", action="store_true", help="only run the separate Unicorn tests")
    modes.add_argument("--with-emulation", action="store_true", help="also run the separate Unicorn tests")
    args = parser.parse_args()
    if args.z3_only and args.emulate_only:
        parser.error("--z3-only requires proofs")
    z = zero()
    location = ROOT/".build"/"proofs"
    location.mkdir(parents=True, exist_ok=True)
    directory = Path(mkdtemp(dir=location, prefix="run-"))
    print("Artifacts", directory, flush=True)
    version = json.loads(subprocess.check_output([z, "--version", "--json"], cwd=directory, timeout=10))
    require(version["version"] == ZERO_VERSION, "unexpected ZeroLang version")
    data = dict(target=TARGET, zero=version["version"], host=version["platform"],
                zero_sha256=digest(z.read_bytes()), images=prepare(z, directory))
    if args.require_elf and not all(image["verify_elf"]["ok"] for image in data["images"].values()):
        raise SystemExit("Whole-ELF verification required. All three readers lack PT_GNU_STACK.")
    items = obligations()
    require(len(items) == len({o.name for o in items}), "duplicate obligation")
    data["harness_sha256"] = {p.name: digest(p.read_bytes()) for p in sorted(Path(__file__).parent.glob("*.py"))}
    if not args.emulate_only:
        data["vector_probe"] = vector_probe(z, directory)
        data["formal"] = proofs(z, directory, items, not args.z3_only)
        write(directory/"proofs.json", data)
    if args.emulate_only or args.with_emulation:
        data["emulation"] = emulation(directory, items)
    data["completed_utc"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    write(directory/"results.json", data)
    print("Whole-reader status remains REFUSED. Results", directory/"results.json")


if __name__ == "__main__":
    main()
