"""Additional checks on ZeroLang v2 proof receipts and emitted solver inputs."""
from collections import Counter
from hashlib import sha256

from images import digest, require
from specs import TARGET


def queries_digest(records):
    # ZeroLang 0.17.0 src/experimental/prove/solver.ts computeQuerySetDigest.
    rows = []
    for q in records:
        part = "" if q["part_index"] is None else str(q["part_index"])
        rows.append("\0".join([q["vc_name"], q["role"], part, q["query_sha256"], q["solver"],
                               q["status"], str(int(q["reduction_checked"])), q["callee_target"] or ""]))
    return digest(("".join(row+"\n" for row in rows)).encode())


def check_receipt(r, code, folder, profile, crosscheck):
    require(r["ok"] is True and r["verdict"] == "PROVED" and r["code"] == "ok",
            "expected a solved, non-vacuous proof")
    require(r["schema"] == "zerolang-proof-receipt-v2" and r["target"] == TARGET
            and r["lowering"] == "arm64-v1" and r["proof_mode"] == "full"
            and r["profile"] == profile, "wrong receipt metadata")
    require(r["solver"] == "z3" and bool(r["solver_version"])
            and not r["cache"]["enabled"] and not r["cache"]["hit"], "expected fresh Z3 results")
    require(r["code_sha256"] == digest(code) and r["code_bytes"] == len(code)
            and r["insn_count"]*4 == len(code), "receipt applies to different bytes")
    for name in ("spec", "hints"):
        require(r[name+"_sha256"] == digest((folder/(name+".json")).read_bytes()),
                f"{name} digest mismatch")

    vcs = r["vcs"]
    names = {vc["name"] for vc in vcs}
    require(len(names) == len(vcs) > 1 and vcs[0]["kind"] == "non_vacuity"
            and vcs[0]["name"] == "vc_non_vacuity"
            and all(v["kind"] == "proof" for v in vcs[1:]), "missing or duplicate conditions")
    require(names == {f.stem for f in (folder/"smt2").glob("*.smt2")}, "solver files differ")
    queries = r["solved_queries"]
    require(queries_digest(queries) == r["solved_query_set_sha256"]
            and names == {q["vc_name"] for q in queries}, "query log mismatch")
    combined = sha256()
    for vc in vcs:
        name = vc["name"]
        expected = "sat" if vc["kind"] == "non_vacuity" else "unsat"
        require(vc["status"] == expected, f"{name} did not discharge")
        raw = (folder/"smt2"/(name+".smt2")).read_bytes()
        require(vc["sha256"] == digest(raw), f"{name} digest mismatch")
        combined.update(name.encode()+b"\n"+raw+b"\n---\n")
        answers = [q for q in queries if q["vc_name"] == name]
        require([q["query_sha256"] for q in answers] == vc["solved_query_digests"],
                f"{name} missing query")
        # A reduced SAT result can be spurious. Only an UNSAT result on
        # the original or a checked reduction is sufficient for a proof.
        if vc["reduction_status"] == "checked":
            require(vc["reduction_checked"] and any(q["solver"] == "z3" for q in answers)
                    and all(q["reduction_checked"] and q["status"] == expected for q in answers),
                    f"{name} unconfirmed reduction")
        else:
            require(any(q["solver"] == "z3" and q["query_sha256"] == vc["sha256"]
                        and q["status"] == expected for q in answers), f"{name} no original result")
    require(r["vc_set_sha256"] == "sha256:"+combined.hexdigest(), "condition set digest mismatch")
    summary = r["crosscheck"]
    require(summary["enabled"] is crosscheck and summary["disagreed"] == 0, "solver disagreement")
    if crosscheck:
        require(r["secondary_solver"] == "bitwuzla" and bool(r["secondary_solver_version"]),
                "missing second solver")
        def key(q):
            return (q["vc_name"], q["query_sha256"], q["status"])
        primary = Counter(key(q) for q in queries if q["solver"] == "z3")
        secondary = Counter(key(q) for q in queries if q["solver"] == "bitwuzla")
        require(secondary <= primary and 0 < secondary.total() == summary["agreed"],
                "unmatched secondary solver results")
    return dict(profile=profile, conditions=len(vcs), code_sha256=r["code_sha256"],
                spec_sha256=r["spec_sha256"], hints_sha256=r["hints_sha256"],
                vc_set_sha256=r["vc_set_sha256"], solved_query_set_sha256=r["solved_query_set_sha256"],
                second_solver_agreed=summary["agreed"], second_solver_ineligible=summary["ineligible"])
