"""Bind local ZeroLang proofs to the actual SQL ELF. Never assembles instructions."""
from argparse import ArgumentParser
from dataclasses import replace
from hashlib import sha256
import json
from pathlib import Path
import subprocess
from tempfile import mkdtemp

from cases import Case, words, U64
from images import LEAF_ABI, digest, invoke, require, write
from proofs import command, evaluate, stage
from receipts import check_receipt
from specs import (TARGET, obligation, buf, integer, param, result, eq, lt, le, band, bor, shr, add, sub, signed_key,
                   choose, all_of, any_of, load)
from toolchain import ROOT, ZERO_VERSION, zero, proof_env

SOURCE = ROOT / "engine/sql/frontend.hex"
SQL_START = 48816


def neutral(pc, register, allow_null=False):
    """Classify the suffix, then relate the machine result to SQL three-valued inputs."""
    mask, first, which = map(param, ("mask", "first", "which"))
    accepted = result("accepted")
    passes = band(shr(mask, which), 1)
    # v47 represents enabled truth values by GT/EQ/LT/NULL bits and OR
    # by bit 4. A conjunction has bit 5 set. No premise on the mask.
    combined = choose(eq(band(mask, 16), 16), bor(first, passes), band(first, passes))
    neutral = any_of(eq(mask, 0x10 | 8), eq(mask, 0x20 | 7))
    return obligation("neutral_"+register,
        [(integer("mask"), register), (integer("first"), "x15"), (integer("which"), "x12")],
        {"accepted": register},
        [eq(accepted, choose(neutral, 1, 0)),
         eq(choose(eq(accepted, 1), combined, first), first)],
        requires=[le(first, 1), le(which, 3 if allow_null else 2)],
        bounds=(pc,pc+3), exits=(pc+3,), image="sql")


def classify():
    ch = param("ch")
    def in_range(low, high):
        return all_of(le(ord(low), ch), le(ch, ord(high)))
    letter = any_of(in_range("a","z"), in_range("A","Z"), eq(ch, 95))
    kind = choose(letter, 1, choose(in_range("0","9"), 2, 0))
    return obligation("ascii_class", [(integer("ch"), "x0")], {"kind":"x1"},
                      [eq(result("kind"), kind)], requires=[le(ch,255)],
                      bounds=(352,366), image="sql")


def token():
    record = load("cursor",0,64)
    matches = eq(band(record,0xffffffff), band(param("wanted"),0xffffffff))
    return obligation("token_step", [(buf("cursor",16),"x20"), (integer("wanted"),"x0")],
                      {"kind":"x2","text":"x1","moved":{"reg":"x20","minus_param":"cursor"}},
                      [eq(result("kind"),record), eq(result("text"),load("cursor",8,64)),
                       eq(result("moved"),choose(matches,16,0))],
                      bounds=(464,469), image="sql")


def worker_gate():
    """The copy is eligible exactly at one of 16 possible array endpoints."""
    end, first = param("end"), param("first")
    allowed = any_of(*(eq(end,add(first,i*16)) for i in range(16)))
    return obligation("worker_gate",[(integer("end"),"x9"),(integer("first"),"x10")],
                      {"eligible":"x9"},[eq(result("eligible"),choose(allowed,1,0))],
                      bounds=(2001,2006), exits=(2006,), image="sql")


def relocate():
    """The worker will see the same complete prefix at its own stack address."""
    old,new,end=map(param,("old","new","end"))
    src,dst=sub(old,2048),sub(new,2048)
    actual=result("copied")
    offset=sub(end,src)
    return obligation("relocate",[(integer("old"),"x10"),(integer("new"),"x9"),(integer("end"),"x11")],
                      {"copied":"x10"},
                      [eq(sub(actual,dst),offset),le(add(dst,0x290),actual),le(actual,add(dst,0x380)),
                       eq(band(sub(actual,dst),15),0)],
                      requires=[le(2048,old),le(2048,new),le(0x290,offset),le(offset,0x380),
                                eq(band(offset,15),0)],
                      bounds=(1985,1987),exits=(1987,),image="sql")


def distinct_step():
    """One complete mask update on a defined integer, independent of hash state."""
    value, previous=param("value"),param("previous")
    threshold,mask=load("term",0,64),load("term",8,64)
    relation=choose(eq(value,threshold),1,choose(lt(signed_key(value),signed_key(threshold)),2,0))
    shifted=shr(mask,relation)
    expected=choose(eq(band(mask,16),16),bor(previous,shifted),band(previous,shifted))
    return obligation("distinct_step",[(integer("value"),"x15"),(integer("previous"),"x4"),
                                       (buf("term",16),"x1")],
                      {"combined":"x4","advanced":{"reg":"x1","minus_param":"term"}},
                      [eq(result("combined"),expected),eq(result("advanced"),16)],
                      bounds=(2024,2033),exits=(2033,),image="sql")


def examples(name):
    if name == "ascii_class":
        for ch in range(256):
            kind = 1 if ch in b"abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ_" else 2 if 48<=ch<=57 else 0
            yield Case(dict(ch=ch), dict(kind=kind))
    elif name == "token_step":
        for tag in (0,1,59,64,94,0x100000001,U64):
            for wanted in (tag,1,94,U64):
                text = U64-tag
                yield Case(dict(cursor=words(tag,text),wanted=wanted),
                           dict(kind=tag,text=text,moved=int((tag^wanted)&0xffffffff == 0)*16))
    elif name == "distinct_step":
        for value in (-(1<<63),-1,0,1,(1<<63)-1):
            for cutoff in (-(1<<63),0,(1<<63)-1):
                for previous in (0,1,0x26,U64):
                    for mask in (1,2,3,4,5,6,7,8,0x12,0x18,0x26,0x27,U64):
                        shifted=mask>>(2 if value<cutoff else 1 if value==cutoff else 0)
                        combined=previous|shifted if mask&16 else previous&shifted
                        yield Case(dict(value=value,previous=previous,term=words(cutoff,mask)),
                                   dict(combined=combined,advanced=16))
    elif name == "worker_gate":
        for first in (0,0x290,0x100290,U64-15):
            for d in (-1,0,1,15,16,17,32,128,239,240,241,256):
                yield Case(dict(first=first,end=(first+d)&U64),
                           dict(eligible=int(d in range(0,241,16))))
    elif name == "relocate":
        for old,new in ((2048,4096),(0x100000,2048),(0x800000,U64-15),(U64-15,0x8000)):
            for offset in range(0x290,0x381,16):
                yield Case(dict(old=old,new=new,end=old-2048+offset),
                           dict(copied=new-2048+offset))
    else:
        assert name in ("neutral_x4","neutral_x2")
        for mask in (0,7,8,16,23,24,32,39,40,0x100000018,U64):
            for first in (0,1):
                for which in range(3):
                    yield Case(dict(mask=mask, first=first, which=which),
                               dict(accepted=int(mask in (24,39))))


def prove(z, folder, raw, env, o, reject=False):
    sub = folder / (o.name+("-null" if reject else ""))
    stage(sub, o)
    args = command(z, "prove", sub) + [
        "--hex", SOURCE, "--offset", hex(o.start*4), "--length", str(4*(o.end-o.start)),
        "--hints", sub/"hints.json", "--no-cache", "--jobs", "1", "--solver", "z3",
        "--smt-only", "--timeout-ms", "60000", "--crosscheck-solver",
        *(f"--fragment-exit={4*(pc-o.start)}" for pc in o.exits)]
    code = raw[SQL_START+4*o.start:SQL_START+4*o.end]
    cases = list(examples(o.name))
    if not reject:
        evaluate(z, sub, cases)
    (sub/"smt2").mkdir()
    r = invoke(args + ["--emit-smt2",sub/"smt2"],sub,env=env,output=sub/"receipt.json",ok=not reject)
    if reject:
        require(r["verdict"] == "REFUTED" and r["code_sha256"] == digest(code),
                "the missing all-defined premise must produce a counterexample")
        return dict(name=o.name,verdict=r["verdict"],code_sha256=r["code_sha256"])
    checked = check_receipt(r,code,sub,"smt-only",True)
    print(o.name,r["verdict"],len(code),"bytes",len(cases),"cases",flush=True)
    return dict(name=o.name,verdict=r["verdict"],cases=len(cases),pc=[o.start,o.end],
                solver=r["solver_version"],secondary=r["secondary_solver_version"],**checked)


def elf_probe(z, folder, raw):
    # Standalone coverage probe. Use the profile's maximum slot size.
    # Do not certify arbitrary ranges as leaves or mark inline constants as code.
    p=folder/"elf"
    (p/"tests").mkdir(parents=True)
    write(p/"tests/public.json",dict(cases=[]))
    (p/"intent.md").write_text("Check initial ELF invariants and scan for inline data.\n")
    (p/"app").write_bytes(raw)
    ranges = [dict(range_id=f"{name}_{i}",file_offset=i,capacity=min(256,b-i),
                   used_length=min(256,b-i),allowed_edges=[])
              for name,a,b in (("reader",176,SQL_START),("sql",SQL_START,len(raw)))
              for i in range(a,b,256)]
    write(p/"project.json", dict(schema="zerolang-project-v1",target=TARGET,abi=LEAF_ABI,ranges=ranges))
    r = invoke([z,"verify-elf","--elf",p/"app","--project",p,"--layout","standalone","--json"],
               p,ok=False,output=p/"report.json")
    require(r["elf"]["sha256"]==digest(raw) and r["elf"]["hardening"]["nx_stack"]
            and r["elf"]["hardening"]["wx"],"bad ELF or stack permissions")
    require(r["code"]=="elf-inline-data" and r["offset"] == 176+4*200,
            "review standalone verifier outcome")
    print("Standalone ELF", r["code"], "at", r["offset"])
    return dict(ok=r["ok"],code=r["code"],offset=r["offset"],message=r["message"],
                hardening=r["elf"]["hardening"])


def emulate(raw, obligations):
    from emulate import Emulator
    out={}
    for o in obligations:
        code=raw[SQL_START+4*o.start:SQL_START+4*o.end]
        cases=list(examples(o.name))
        if o.exits:
            assert o.exits==(o.end,)
            cases=[replace(c,exit_pc=o.end) for c in cases]
        out[o.name]=Emulator(o,code).run(cases)
        print(o.name, out[o.name]["executions"],"bounded emulator executions")
    return out


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path)
    parser.add_argument("--with-emulation",action="store_true",
                        help="Run the very same slices and known answers in Unicorn")
    opts=parser.parse_args()
    z=zero()
    env=proof_env(True)
    folder=Path(mkdtemp(prefix="proof-sql-",dir=ROOT/".build"))
    print(folder,flush=True)
    image=ROOT/".build/zeroduck-sql"
    subprocess.run([ROOT/".venv/bin/python", "tests/sql/layout.py",image],cwd=ROOT,check=True)
    raw=image.read_bytes()
    probe=elf_probe(z,folder,raw)
    obligations=(neutral(1977,"x4"),neutral(1995,"x2"),classify(),token(),
                 worker_gate(),relocate(),distinct_step())
    records = [prove(z,folder,raw,env,o) for o in obligations]
    negatives = [prove(z,folder,raw,env,neutral(pc,reg,True),reject=True)
                 for pc,reg in ((1977,"x4"),(1995,"x2"))]
    report=dict(zerolang=ZERO_VERSION,sha256=sha256(raw).hexdigest(),elf=probe,proofs=records,
                missing_all_defined_premise=negatives)
    if opts.with_emulation:
        report["emulation"]=emulate(raw,obligations)
    write(folder/"results.json",report)
    if opts.out:
        write(opts.out,report)


if __name__=="__main__":
    main()
