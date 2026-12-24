"""Check archived reader probes and both solvers' results without launching either."""
from collections import Counter
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"benchmarks"))
from sizes import source_bytes
from sql.check_counts import builds
sys.path.insert(0,str(ROOT/"verification"))
from images import digest
from reader.layout import BASE, COUNTS, EXPERIMENT, FOLDER, RELEASE, SEPARATED, audit, ranges
from reader.reductions import SITES, spec
from receipts import queries_digest
from toolchain import ZERO

DATA = ROOT/"benchmarks/results/verification"


def check_inventory(r):
    builds()
    assert r["zerolang"]=="0.17.0" and r["whole_reader_proved"] is False
    assert r["tool_sha256"]=="sha256:"+ZERO["Darwin","arm64"][1]
    assert {f"verification/reader/{k}.py" for k in ("layout","frontier","reductions")} <= set(r["harness"])
    for p,expected in r["harness"].items():
        assert digest((ROOT/p).read_bytes())==expected
    assert r["release"]["sha256"]==RELEASE and r["separated"]["sha256"]==SEPARATED
    original=r["release"]["elf"]
    assert not original["ok"] and original["code"]=="elf-inline-data" and original["offset"]==976
    assert original["hardening"]["wx"] and original["hardening"]["nx_stack"]
    raw=source_bytes(ROOT/"engine/sql/reader.hex")+source_bytes(ROOT/"engine/sql/frontend.hex")
    ins,landings,counts=audit(raw,source_bytes(EXPERIMENT))
    assert counts==r["separated"]["audit"]
    detail=r["separated"]["elf"]
    assert detail["ranges"]==len(ranges(landings))==224
    assert detail["full_policy"]["code"]=="project-invalid" and "fadvise64" in detail["full_policy"]["message"]
    strict=detail["forbid_all_syscalls"]
    assert not strict["ok"] and strict["offset"]==83640 and strict["code"]=="elf-inline-data"
    scan=r["admission"]
    assert scan["instruction_words"]==len(ins)==13793 and scan["range_probes"]==290
    seen=set()
    for k,total in (("decode-error",37),("opcode-not-allowed",210)):
        row=scan[k]
        assert len(row["sites"])==row["count"]==total
        assert Counter(s["category"] for s in row["sites"])==row["by_operation"]
        for s in row["sites"]:
            pc=s["pc"]
            assert pc not in seen
            seen.add(pc)
            op=ins[pc]
            assert s["bytes"]==op.bytes.hex() and s["instruction"]==op.mnemonic+" "+op.op_str
            assert s["category"]==("x18" if "platform register x18" in s["message"] else op.mnemonic)
    assert scan["sql_entry"]["offset"]==16 and scan["sql_call"]["verdict"]=="UNMODELED"
    assert scan["sql_syscall"]["verify_code"]=="opcode-not-allowed"
    assert {x["pc"] for x in scan["decode-error"]["sites"] if x["category"]=="uaddlp"}=={s[0] for s in SITES}


def check_receipts(r):
    receipts=[json.loads(x) for x in (DATA/"reader-receipts.jsonl").read_text().splitlines()]
    assert Counter(x["verdict"] for x in receipts)=={"PROVED":7,"REFUTED":1}
    controls,counts=r["controls"],r["diagnostic_counts"]
    assert counts["sha256"]==COUNTS
    a,b=controls["across"],controls["pair"]
    assert a["elf"]["ok"] and a["through_exit"]["offset"]==20
    assert not b["elf"]["ok"] and b["elf"]["offset"]==4104 and b["prefix"]["offset"]==8
    assert counts["negative"]["verify_code"]=="decode-error" and counts["negative"]["offset"]==8
    for key,src in (("across","exit"),("pair","pair")):
        assert controls[key]["sha256"]==digest(source_bytes(FOLDER/(src+".hex")))
    compact=source_bytes(FOLDER/"count-across.hex")
    records=[(a["prefix"],source_bytes(FOLDER/"exit.hex")[4096:4116]),
             (counts["positive"],compact),(counts["unbounded_count"],compact)]
    w=counts["witnesses"]
    witness=source_bytes(FOLDER/"reductions.hex")
    trial=source_bytes(ROOT/"experiments/sql-counts.hex")[BASE:]
    for start,end,addp,extract,pc,out in SITES:
        code=witness[pc*4:(pc+7+end-start)*4]
        assert code[8:-16]==trial[start*4:(end+1)*4]
        assert code[-12:-8]==trial[4*addp:4*addp+4] and code[-8:-4]==trial[4*extract:4*extract+4]
        expected=w[str(start)]
        obligation=spec(f"count_{start}",out)
        for key in ("spec","hints"):
            body=json.dumps(getattr(obligation,key),indent=2)+"\n"
            assert expected[key+"_sha256"]==digest(body.encode())
        records.append((expected,code))
    for checked,code in records:
        receipt,=[q for q in receipts if q["code_sha256"]==digest(code) and q["verdict"]==checked["verdict"]]
        assert digest(code)==checked["code_sha256"] and receipt["code_bytes"]==len(code)
        assert receipt["profile"]=="smt-only" and receipt["target"]=="linux-aarch64"
        assert receipt["solver"]=="z3" and receipt["secondary_solver"]=="bitwuzla"
        conditions=receipt["vcs"]
        assert receipt["crosscheck"]==dict(enabled=True,agreed=len(conditions),disagreed=0,ineligible=0)
        assert receipt["solved_query_set_sha256"]==queries_digest(receipt["solved_queries"])
        assert len(receipt["solved_queries"])==2*len(conditions)
        statuses=["sat"]+["unsat"]*(len(conditions)-1)
        if receipt["verdict"]=="PROVED":
            assert receipt["ok"] and len(conditions)==checked["conditions"]==checked["second_solver_agreed"]
            for key in ("hints_sha256","spec_sha256","vc_set_sha256","solved_query_set_sha256"):
                assert receipt[key]==checked[key]
        else:
            assert receipt["counterexample"]["unweakened"] and not receipt["ok"]
            assert checked["incorrect_claim"]==2**32 and checked["actual"]==0
            statuses[-1]="sat"
        for vc,status in zip(conditions,statuses,strict=True):
            solved=[row for row in receipt["solved_queries"] if row["vc_name"]==vc["name"]]
            assert vc["status"]==status and vc["solved_query_digests"]==[vc["sha256"]]*2
            assert {row["solver"] for row in solved}=={"z3","bitwuzla"}
            assert all(row["status"]==status and row["query_sha256"]==vc["sha256"] for row in solved)
    emulated=[check["emulated"] for check,_ in records if check["verdict"]=="PROVED"]
    emulated.extend([w["release_vector"],w["trial_vector"],counts["negative"]["emulated"]])
    assert sum(x["executions"] for x in emulated)==2593


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Enable Python assertions")
    report=json.loads((DATA/"reader.json").read_text())
    check_inventory(report)
    check_receipts(report)
    print("Verified 13,793 instruction positions, 247 refusals, 7 local receipts, one refutation and 2,593 recorded executions.")
    print("Whole-reader proof remains blocked.")
