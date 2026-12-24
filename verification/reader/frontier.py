"""Probe ZeroLang's decoder and admission checks, never count these as proofs."""
from collections import Counter, defaultdict
import json
import subprocess

from images import require, write
from proofs import command, stage
from reader.layout import BASE, END, SQL, RX, SYSCALLS, elf, ranges, spans
from specs import eq, integer, obligation, param, result
from toolchain import ROOT

READER = ROOT/"engine/sql/reader.hex"
FRONTEND = ROOT/"engine/sql/frontend.hex"


def check_elf(z, work, raw, landings, instructions):
    regions = ranges(landings)
    # Trying the real policy and the most restrictive default are different
    # experiments. No declaration means *no* authored syscalls are allowed.
    full = elf(z,work/"linux",raw,regions,sorted(SYSCALLS.values()))
    strict = elf(z,work/"no-syscalls",raw,regions,None)
    require(full["code"] == "project-invalid" and '"fadvise64"' in full["message"],
            f"check syscall policy: {full}")
    position = strict.get("offset")
    require(strict["code"] == "elf-inline-data" and position == RX+4*4526 and
            instructions[4526].mnemonic == "uaddlp", f"check ELF result: {strict}")
    print(f"Standalone image, {len(regions)} ranges. {full['message']}. "
          f"With syscalls forbidden, decoder stops at {position} (PC 4526).", flush=True)
    return dict(ranges=len(regions), full_policy=full, forbid_all_syscalls=strict)


def diagnostic(z, work, lo, hi):
    """Ask the official CLI to admit an unchanged contiguous range without solving."""
    require(0 <= lo < hi <= END and not lo < SQL < hi, f"invalid range {lo}-{hi}")
    path,offset = (READER,BASE+lo*4) if lo < SQL else (FRONTEND,4*(lo-SQL))
    size = 4*(hi-lo)
    args = command(z,"prove",work) + [
        "--hex",path,"--hints",work/"hints.json","--offset",hex(offset),"--length",str(size),
        f"--fragment-exit={size}","--no-cache","--jobs","1","--solver","none","--smt-only"]
    run = subprocess.run(args,cwd=work,capture_output=True,timeout=30)
    body = run.stdout or run.stderr
    r = json.loads(body)
    require(run.returncode in (0,1,2) and (run.returncode == 0) == r.get("ok")
            and r.get("verdict") in ("VERIFY_FAILED","UNMODELED","EMITTED","ERROR"),
            f"unexpected diagnostic at PC {lo}: {body[:350]!r}")
    if r["verdict"] == "VERIFY_FAILED":
        require(r["code"] == "prove-verify-failed" and
                r["verify_code"] in ("decode-error","opcode-not-allowed") and
                0 <= r["offset"] < size and r["offset"]%4 == 0,
                f"unexpected admission failure: {body[:350]!r}")
    if r["verdict"] == "ERROR":
        # Only post-decode failures can terminate a diagnostic range.
        require(r["code"] in ("prove-missing-invariant","prove-missing-ranking",
                              "prove-invalid-target","prove-invalid-exit-offset"),
                f"unknown range outcome: {body[:350]!r}")
    return {k:r[k] for k in ("verdict","code","verify_code","offset","message") if k in r}


def admission(z, work, ins):
    # This spec only gets the range to the verifier. Its postcondition is
    # irrelevant to the admission checks. No solver, no proof result.
    stage(work,obligation("probe",[(integer("initial"),"x9")],{"after":"x9"},
                          [eq(result("after"),param("initial"))]))
    todo = list(spans())
    scanned, blocked, trace = set(), defaultdict(list), []
    while todo:
        start,stop = todo.pop()
        r = diagnostic(z, work, start, stop)
        trace.append(dict(start=start,end=stop,**r))
        if r["verdict"] != "VERIFY_FAILED":
            scanned.update(range(start,stop))
            continue
        pc = start+r["offset"]//4
        stage_name = r["verify_code"]
        if stage_name == "decode-error":
            # The decoder checks all words before the policy loop. Retry
            # the prefix as well, so a policy refusal there stays visible.
            if pc > start:
                todo.append((start,pc))
        else:
            # The policy walks in order after successful decoding.
            scanned.update(range(start,pc))
        if pc+1 < stop:
            todo.append((pc+1,stop))
        require(pc not in scanned, "duplicated PC")
        scanned.add(pc)
        instruction = ins[pc]
        category = "x18" if "platform register x18" in r["message"] else instruction.mnemonic
        blocked[stage_name].append(dict(pc=pc,bytes=instruction.bytes.hex(),
                                        instruction=instruction.mnemonic+" "+instruction.op_str,
                                        category=category,message=r["message"]))
    require(scanned == set(ins), "did not account for every instruction")
    write(work/"scan.json",trace)
    # An actual call in the SQL entry reaches a different gate, the SMT
    # model. Keep this distinct from opcode admission.
    entry = diagnostic(z,work,SQL,SQL+64)
    require(entry.get("verify_code") == "opcode-not-allowed" and entry.get("offset") == 16
            and ins[SQL+4].mnemonic == "adr" and "adr" in entry["message"], "check SQL entry")
    call = diagnostic(z,work,SQL+7,SQL+8)
    require(ins[SQL+7].mnemonic == "bl" and call["code"] == "prove-unmodeled-insn"
            and "interprocedural" in call["message"], "check interprocedural support")
    svc = diagnostic(z,work,SQL+16,SQL+17)
    require(svc.get("verify_code") == "opcode-not-allowed" and svc.get("offset") == 0
            and ins[SQL+16].mnemonic == "svc" and "svc" in svc["message"], "check SQL syscall")
    parts = {}
    for stage_name in ("decode-error","opcode-not-allowed"):
        rows = sorted(blocked[stage_name],key=lambda x:x["pc"])
        require(len({x["pc"] for x in rows}) == len(rows), "duplicate failure")
        counts = dict(sorted(Counter(x["category"] for x in rows).items()))
        parts[stage_name] = dict(count=len(rows), by_operation=counts, sites=rows)
        print(stage_name, len(rows), counts, flush=True)
    require(parts["decode-error"]["count"] == 37 and
            parts["opcode-not-allowed"]["count"] == 210, "review any change in verifier coverage")
    return dict(instruction_words=len(scanned), range_probes=len(trace), **parts,
                sql_entry=entry, sql_call=call, sql_syscall=svc)
