"""Check the archived upstream patch results offline, including the negative controls."""
from collections import Counter
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/"benchmarks"))
from sizes import source_bytes

sys.path.insert(0, str(ROOT/"verification"))
from images import digest
from pairwise import BASELINE, OPS, WITNESS, exit_spec, overflow_spec, witnesses
from reader.layout import BASE, EXPERIMENT, FOLDER, RELEASE, RX, SEPARATED, audit
from reader.reductions import spec
from receipts import queries_digest

REVISION = "c4c6503c08b3b81d2f3b129434b17905773535e2"
DATA = ROOT/"benchmarks/results/verification"


def inventory(report, reader):
    assert report["zerolang_commit"] == REVISION and report["whole_reader_proved"] is False
    assert report["release_sha256"] == RELEASE == digest(reader)
    files = {ROOT/p for p in report["harness"]}
    assert files == {ROOT/"verification/pairwise.py", WITNESS, FOLDER/"count-pair.hex",
                     FOLDER/"pair.hex", ROOT/"verification/controls.py", BASELINE}
    prior = json.loads(BASELINE.read_bytes())
    assert report["tool_sha256"] != prior["tool_sha256"]
    for path, expected in (prior["harness"] | report["harness"]).items():
        assert digest((ROOT/path).read_bytes()) == expected, path
    ins, _, counts = audit(reader, source_bytes(EXPERIMENT))
    assert report["layout"]["release"] == prior["release"]["elf"]
    agg = report["layout"]["aggregate"]
    assert (agg["start"], agg["end"]) == (9397, 9486)
    assert agg["sha256"] == digest(reader[BASE+4*9397:BASE+4*9486])
    assert agg["sha256"] == digest(source_bytes(ROOT/"engine/table.hex")[120+4*9397:120+4*9486])
    assert agg["baseline"] == json.loads((DATA/"results.json").read_bytes())["vector_probe"]
    assert agg["baseline"]["offset"] == 48 and ins[9409].mnemonic == "uaddlp"
    assert agg["patched"]["verify_code"] == "decode-error" and agg["patched"]["offset"] == 60
    assert ins[9412].mnemonic == "sshll"
    sep = report["layout"]["separated"]
    assert sep["sha256"] == SEPARATED and sep["audit"] == counts
    assert sep["full_policy"]["code"] == "project-invalid" and "fadvise64" in sep["full_policy"]["message"]
    assert sep["forbid_all_syscalls"]["offset"] == RX+4*4573 and ins[4573].mnemonic == "sshll"
    assert sep["forbid_all_syscalls"]["code"] == "elf-inline-data"
    scan = report["admission"]
    assert scan["instruction_words"] == len(ins) == 13793 and scan["range_probes"] == 500
    assert scan["sql_call"]["verdict"] == "UNMODELED" and "interprocedural" in scan["sql_call"]["message"]
    sites = sorted(i for i, inst in ins.items() if inst.mnemonic in OPS)
    assert len(sites) == 16 and sites == scan["newly_modeled"]
    assert sites == sorted(i for item in report["witnesses"].values() for i in item["pcs"])
    for kind, n in (("decode-error", 21), ("opcode-not-allowed", 210)):
        expected = Counter(s["category"] for s in prior["admission"][kind]["sites"] if s["pc"] not in sites)
        assert expected == scan["remaining"][kind] and expected.total() == n
    assert Counter(ins[i].mnemonic for i in sites) == {"uaddlp": 5, "uadalp": 7, "sadalp": 4}


def receipt(r, item, code, o, cases):
    proved = cases > 0
    assert r["verdict"] == item["verdict"] == ("PROVED" if proved else "REFUTED")
    assert r["ok"] is proved and r["target"] == "linux-aarch64" and r["profile"] == "smt-only"
    assert r["schema"] == "zerolang-proof-receipt-v2" and r["proof_mode"] == "full"
    assert r["code_sha256"] == item["code_sha256"] == digest(code)
    assert r["insn_count"]*4 == r["code_bytes"] == len(code) and not r["cache"]["enabled"]
    for name in ("spec", "hints"):
        blob = (json.dumps(getattr(o, name), indent=2)+"\n").encode()
        assert r[name+"_sha256"] == digest(blob)
    vcs = r["vcs"]
    n = 2 if o.name == "exit_prefix" else 3
    assert len(vcs) == n and vcs[0]["kind"] == "non_vacuity"
    assert all(v["kind"] == "proof" for v in vcs[1:])
    assert r["crosscheck"] == dict(enabled=True, agreed=n, disagreed=0, ineligible=0)
    assert r["solver"] == "z3" and r["secondary_solver"] == "bitwuzla"
    queries = r["solved_queries"]
    assert len(queries) == 2*n and queries_digest(queries) == r["solved_query_set_sha256"]
    statuses = ["sat"] + ["unsat"]*(n-1)
    if proved:
        for key in ("spec_sha256", "hints_sha256", "vc_set_sha256", "solved_query_set_sha256"):
            assert item[key] == r[key]
        assert item["conditions"] == n == item["second_solver_agreed"]
        assert item["cases"] == cases == item["emulated"]["executions"]
        assert item["emulated"]["reads"] == item["emulated"]["writes"] == 0
    else:
        statuses[-1] = "sat"
        bad = r["counterexample"]
        assert bad["unweakened"] and bad["query_sha256"] == vcs[-1]["sha256"]
        regs = {v["name"]: v["value"] for v in bad["assignments"]}
        assert int(regs["s0_x14"][2:], 16) == item["inputs"]["mask"] == 1
        assert int(regs["s0_x9"][2:], 16) == item["inputs"]["state"] == 2**32-1
        assert item["actual"] == 0 and item["incorrect_claim"] == 2**32
    for vc, expected in zip(vcs, statuses, strict=True):
        solved = [q for q in queries if q["vc_name"] == vc["name"]]
        assert vc["status"] == expected and vc["solved_query_digests"] == [vc["sha256"]]*2
        assert {q["solver"] for q in solved} == {"z3", "bitwuzla"}
        assert all(q["query_sha256"] == vc["sha256"] and q["status"] == expected for q in solved)


def check():
    report = json.loads((DATA/"pairwise.json").read_bytes())
    reader = source_bytes(ROOT/"engine/sql/reader.hex")+source_bytes(ROOT/"engine/sql/frontend.hex")
    inventory(report, reader)
    controls = report["controls"]
    image = source_bytes(FOLDER/"pair.hex")
    assert controls["elf_sha256"] == digest(image) and controls["elf"]["ok"]
    denied = controls["through_exit"]
    assert denied["offset"] == 20 and denied["verify_code"] == "opcode-not-allowed" and "svc" in denied["message"]
    count = source_bytes(FOLDER/"count-pair.hex")
    assert count[8:16] == reader[BASE+9409*4:BASE+9411*4]
    checks = [(controls["prefix"], image[4096:4116], exit_spec(), 1),
              (controls["count"], count, spec("count_pair", "x16", False), 288),
              (controls["overflow"], count, overflow_spec(), 0)]
    raw = source_bytes(WITNESS)
    for o, sites, start, length, cases in witnesses(reader, raw):
        item = report["witnesses"][o.name]
        assert item["pcs"] == list(sites) and len(cases) == 288
        checks.append((item, raw[start:start+length], o, len(cases)))
    receipts = [json.loads(line) for line in (DATA/"pairwise-receipts.jsonl").read_text().splitlines()]
    assert len(checks) == len(receipts) == 12
    for item, code, o, n in checks:
        r, = [v for v in receipts if v["code_sha256"] == digest(code) and v["verdict"] == item["verdict"]]
        receipt(r, item, code, o, n)
    live = [item for item, _, _, n in checks if n]
    assert report["totals"] == dict(proved=len(live), conditions=sum(v["conditions"] for v in live),
                                    emulator_executions=sum(v["emulated"]["executions"] for v in live))
    assert report["totals"] == dict(proved=11, conditions=32, emulator_executions=2881)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable Python assertions")
    check()
    print("Checked 16 modeled sites, 11 proofs, 32 conditions, one refutation and 2,881 recorded executions.")
    print("21 decode and 210 policy refusals remain. Whole-reader verification is still blocked.")
