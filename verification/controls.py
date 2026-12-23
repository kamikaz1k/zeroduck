"""Deliberate errors in specifications or proof inputs. Code always stays fixed."""
from copy import deepcopy
import json

from images import LEAF_ABI, code_for, digest, invoke, require, write
from proofs import prove_command, stage
from receipts import check_receipt
from specs import (buf, count_ge, direct_slot, eq, footer, integer, lit, obligation, param,
                   predicate, result, signed_aggregate, string_words, varint)


def mutants():
    o = footer()
    o.spec["ensures"][1]["b"]["then"]["cond"]["args"][2]["op"] = "ult"
    yield "exclude_exact_fit", o

    o = count_ge()
    # One complete word is just the cutoff. Counting it is an error.
    o.spec["requires"].append(eq(param("size"), 8))
    o.spec["ensures"][1] = eq(result("count"), 1)
    yield "include_cutoff", o

    o = predicate(False)
    o.spec["ensures"][1]["b"]["cond"]["a"]["b"]["then"] = lit(1)
    yield "wrong_equality_bit", o

    o = predicate(True)
    condition = o.spec["ensures"][1]["b"]
    condition["cond"] = condition["cond"]["args"][1]
    yield "ignore_null", o

    o = signed_aggregate()
    o.spec["ensures"][2]["b"]["a"]["b"] = lit(0)
    yield "omit_carry", o

    o = string_words(15)
    o.spec["ensures"][1]["b"]["args"].pop()
    yield "ignore_final_byte", o

    o = direct_slot()
    o.spec["requires"][-1]["op"] = "ule"
    yield "allow_distance_1048576", o

    o = varint()
    o.spec["ensures"][2]["b"] = lit(7)
    yield "seven_byte_limit", o


def controls(zero, directory, env):
    root = directory/"controls"
    outcomes = {}
    def trial(label, o, verdict, code, solver="z3"):
        sub = root/label
        stage(sub, o)
        cmd = prove_command(zero, o, sub, smt_only=o.start is not None, solver=solver)
        report = invoke(cmd, sub, env=env, ok=(verdict == "EMITTED"),
                        output=sub/"receipt.json", timeout=240)
        require(report.get("verdict") == verdict and report["code"] == code,
                f"{label} expected {verdict}, got {report.get('verdict')}")
        outcomes[label] = dict(verdict=verdict, code=code)
        if verdict == "REFUTED":
            require(report["code_sha256"] == digest(code_for(o, directory)) and
                    report["spec_sha256"] == digest((sub/"spec.json").read_bytes()) and
                    any(vc["kind"] == "proof" and vc["status"] == "sat" for vc in report["vcs"]),
                    f"{label} missing refutation of original code")
            outcomes[label]["model_exported"] = bool(report["counterexample"])
        print(f"control  {label:24} {verdict}", flush=True)
        return report

    for label, o in mutants():
        trial(label, o, "REFUTED", "prove-refuted")
    o = footer()
    o.spec["requires"].append(eq(0, 1))
    trial("inconsistent_input", o, "VACUOUS", "prove-vacuous")
    o = count_ge()
    o.hints["invariants"] = []
    trial("missing_loop_invariant", o, "ERROR", "prove-missing-invariant")
    o = count_ge()
    del o.hints["invariants"][0]["ranking"]
    trial("missing_loop_ranking", o, "ERROR", "prove-missing-ranking")
    emitted = trial("no_solver", footer(), "EMITTED", "ok", solver="none")
    # Exercise acceptance checks using damaged copies of one valid receipt.
    # Neither the original receipt nor the SMT files are edited.
    good = directory/"footer"/"leaf"
    ref = json.loads((good/"receipt.json").read_text())
    forged = [emitted]
    for key, value in (("verdict", "UNKNOWN"), ("code_sha256", digest(b"")),
                       ("spec_sha256", digest(b"")), ("vc_set_sha256", digest(b""))):
        forged.append(dict(ref, **{key: value}))
    missing = deepcopy(ref)
    missing["vcs"].pop()
    forged.append(missing)
    for r in forged:
        try:
            check_receipt(r, code_for(footer(), directory), good, LEAF_ABI,
                          ref["crosscheck"]["enabled"])
        except ValueError:
            continue
        raise ValueError("accepted non-proof or damaged receipt")
    write(root/"results.json", outcomes)
    return outcomes


def vector_probe(zero, directory):
    # A decoder capability check. Never add this result to proof counts.
    o = obligation("vector_probe", [(buf("data", 64), "x0"), (buf("mask", 8), "x13"),
                                   (integer("rows"), "x11")],
                   {"after": "x11"}, [eq(result("after"), 0)], requires=[eq(param("rows"), 8)],
                   bounds=(9397, 9486), exits=(9486,))
    sub = directory/o.name
    stage(sub, o)
    report = invoke(prove_command(zero, o, sub, smt_only=True, solver="none"), sub,
                    ok=False, output=sub/"diagnostic.json")
    require(report["verdict"] == "VERIFY_FAILED" and report["verify_code"] == "decode-error"
            and report["offset"] == 4*(9409-o.start), "SIMD decoder result changed")
    print("vector aggregate  UNPROVED  decoder stops at PC 9409 (uaddlp)", flush=True)
    return report
