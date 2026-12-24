"""Count witnesses for five diagnostic replacements. No compiler or assembler."""
from dataclasses import replace
from functools import reduce
from random import Random

from cases import Case, U64
from images import HEADER, digest, invoke, require
from proofs import command, evaluate, stage
from receipts import check_receipt
from reader.layout import BASE, COUNTS, FOLDER, SQL, elf, pack
from specs import add, band, bor, choose, eq, integer, le, obligation, param, result, shr
from toolchain import ROOT

U32 = 0xffffffff
# reader first and last changed word, ADDP, extract, witness start and return register
SITES = ((4526,4527,4660,4661,0,"x14"), (4568,4571,4669,4670,8,"x4"),
         (9328,9329,9366,9367,18,"x14"), (9380,9381,9366,9367,26,"x14"),
         (9409,9410,9476,9479,34,"x16"))


def spec(name, output, snapshot=True):
    mask,state = param("mask"),param("state")
    low,high = band(state,U32), shr(state,32)
    # Mathematical specification of the original UADDLP / UADALP / ADDP.
    # Two bytes sum to <=510, so their 16-bit widened sum is exact.
    values = [band(shr(mask,8*i),255) for i in range(8)]
    pairs = [add(values[i],values[i+1]) for i in range(0,8,2)]
    left = band(add(low,add(pairs[0],pairs[1])),U32)
    right = band(add(high,add(pairs[2],pairs[3])),U32)
    total = result("total")
    post = [eq(total,band(add(left,right),U32))]
    flat = reduce(add,values)
    full = add(add(low,high),flat)
    # The full sum is well below 2^64 even for arbitrary mask bytes.
    post.append(eq(total,band(full,U32)))
    post.append(eq(choose(le(full,U32),total,full),full))
    bindings = {"total":output}
    if snapshot:
        # Only the sum of lanes is invariant between old and new methods.
        # UADDLV+ADD puts the increment entirely in the low lane.
        bindings["next"] = "x8"
        post += [eq(result("next"),bor(band(state,U64^U32),band(add(low,flat),U32)))]
    return obligation(name,[(integer("mask"),"x14"),(integer("state"),"x9")],bindings,post)


def examples(snapshot=True):
    rng = Random(4217)
    masks = [bytes((i >> j)&1 for j in range(8)) for i in range(256)]
    masks += [bytes([255])*8, bytes(range(248,256))] + [rng.randbytes(8) for _ in range(30)]
    for i,mask in enumerate(masks):
        state = [0,U32,U32<<32,U64,rng.getrandbits(64)][i%5]
        lo = (state & U32) + sum(mask)
        expected = dict(total=(lo+(state>>32)) & U32)
        if snapshot:
            expected["next"] = (state & (U64^U32)) | (lo & U32)
        yield Case(dict(mask=int.from_bytes(mask,"little"),state=state),expected)


def solve(z, env, work, o, path, raw, offset, size, fixtures, *, fallthrough=False,
          refusal=None, emulate=False):
    sub = work/o.name
    stage(sub,o)
    code = raw[offset:offset+size]
    require(len(code) == size, "truncated proof witness")
    args = command(z,"prove",sub)+[
        "--hex",path,"--offset",hex(offset),"--length",str(size),"--hints",sub/"hints.json",
        "--no-cache","--jobs","1","--solver","z3","--crosscheck-solver","--smt-only",
        "--timeout-ms","60000"]
    if fallthrough:
        args.append(f"--fragment-exit={size}")
    (sub/"smt2").mkdir()
    if refusal is None:
        evaluate(z,sub,fixtures)
    r = invoke(args+["--emit-smt2",sub/"smt2"],sub,env=env,output=sub/"receipt.json",
               ok=refusal is None,timeout=600)
    if refusal:
        error,where=refusal
        require(r["verdict"]=="VERIFY_FAILED" and r["verify_code"]==error and r["offset"]==where,
                f"unexpected refusal for {o.name}")
        return dict(verdict=r["verdict"],verify_code=error,offset=where,message=r["message"])
    proof = check_receipt(r,code,sub,"smt-only",True)
    require(proof["second_solver_agreed"] == proof["conditions"], "partial solver cross-check")
    proof.update(verdict=r["verdict"],cases=len(fixtures),solver=r["solver_version"],
                 secondary=r["secondary_solver_version"])
    if emulate:
        from emulate import Emulator
        if fallthrough:
            o = replace(o,exits=(size//4,))
            fixtures = [replace(f,exit_pc=size//4) for f in fixtures]
        proof["emulated"] = Emulator(o,code).run(fixtures)
    print(o.name,proof["verdict"],"conditions",proof["conditions"],"examples",len(fixtures),flush=True)
    return proof


def controls(z, env, work, emulate):
    # These entire files differ in one instruction. Both have a valid
    # entry, no inline data, one declared syscall and a non-executable stack.
    a,b = [pack(z,FOLDER/(name+".hex"),work/name) for name in ("exit","pair")]
    require(a[:4104]==b[:4104] and a[4108:]==b[4108:] and
            a[4104:4108].hex()=="8538302e" and b[4104:4108].hex()=="8528202e",
            "two control ELFs should differ only by the reduction form")
    regions = [dict(range_id="main",file_offset=4096,capacity=24,used_length=24,allowed_edges=[])]
    yes = elf(z,work/"accepted",a,regions,["exit"],ok=True)
    no = elf(z,work/"refused",b,regions,["exit"])
    require(yes["code"]=="verified" and no["code"]=="elf-inline-data" and no["offset"]==4104,
            "review standalone decoder behavior")
    def status(name):
        return obligation(name,[],{"status":"x0","number":"x8"},
                          [eq(result("status"),1),eq(result("number"),93)])
    f = [Case({},dict(status=1,number=93))]
    path=FOLDER/"exit.hex"
    prefix = solve(z,env,work,status("before_exit"),path,a,4096,20,f,fallthrough=True,emulate=emulate)
    svc = solve(z,env,work,status("through_exit"),path,a,4096,24,f,fallthrough=True,
                refusal=("opcode-not-allowed",20))
    one = solve(z,env,work,status("pair_prefix"),FOLDER/"pair.hex",b,4096,20,f,fallthrough=True,
                refusal=("decode-error",8))
    require("svc" in svc["message"], "expected the exit syscall to be refused")
    return dict(across=dict(sha256=digest(a),elf=yes,prefix=prefix,through_exit=svc),
                pair=dict(sha256=digest(b),elf=no,prefix=one))


def test_counts(z, env, work, release, emulate):
    # All instruction bytes are supplied literally in .hex files. Check the
    # packed file boundaries by comparing the two unchanged input spans.
    reader = ROOT/"experiments/sql-counts.hex"
    variant = pack(z,reader,work/"counts-reader")
    frontend = pack(z,ROOT/"engine/sql/frontend.hex",work/"frontend")
    require(len(variant)==BASE+4*SQL and release[len(variant):]==frontend and
            digest(variant+frontend)==COUNTS and variant[:BASE]==release[:BASE], "different count build")
    before,after = release[BASE:],variant[BASE:]
    def word(image,i):
        return image[4*i:4*i+4]
    require({pc for pc in range(SQL) if word(before,pc)!=word(after,pc)}
            == {pc for a,b,*_ in SITES for pc in (a,b)}, "unexpected modified site")
    source = FOLDER/"reductions.hex"
    code = pack(z,source,work/"witnesses")
    require(len(code)==42*4,"unexpected count witness size")
    records = {}
    for a,b,addp,extract,pc,output in SITES:
        end = pc+6+(b-a+1)
        require(code[(pc+2)*4:(end-4)*4] == after[a*4:(b+1)*4] and
                word(code,end-3)==word(after,addp) and word(code,end-2)==word(after,extract),
                f"witness does not match the actual count at {a}")
        o = spec(f"count_{a}",output)
        records[str(a)] = solve(z,env,work,o,source,code,pc*4,(end-pc)*4,
                                list(examples()),emulate=emulate)
    positive = pack(z,FOLDER/"count-across.hex",work/"across")
    negative = pack(z,FOLDER/"count-pair.hex",work/"pair")
    require(positive[:8]==negative[:8] and positive[16:]==negative[16:] and
            negative[8:16]==before[9409*4:9411*4] and positive[8:16]==after[9409*4:9411*4],
            "unmatched count control")
    fixtures=list(examples(False))
    accepted = solve(z,env,work,spec("positive","x16",False),FOLDER/"count-across.hex",
                     positive,0,len(positive),fixtures,emulate=emulate)
    rejected = solve(z,env,work,spec("negative","x16",False),FOLDER/"count-pair.hex",
                     negative,0,len(negative),fixtures,refusal=("decode-error",8))
    if emulate:
        from emulate import Emulator, vector_aggregate
        rejected["emulated"] = Emulator(spec("negative","x16",False),negative).run(fixtures)
        for label,image in (("release",release),("trial",variant)):
            # The frozen v47 harness indexes from a 120-byte header. Skip
            # the extra SQL header space without touching any instructions.
            records[label+"_vector"] = vector_aggregate(image[BASE-HEADER:])
    overflow = reject_exact(z,env,work,positive,fixtures)
    return dict(sha256=COUNTS,witnesses=records,positive=accepted,negative=rejected,
                unbounded_count=overflow)


def reject_exact(z, env, work, raw, fixtures):
    # Disallow any proof that silently generalizes a 32-bit count to an
    # exact 64-bit count. This particular input is also an execution case.
    witness = fixtures[1]
    require(witness.inputs == dict(mask=1,state=U32) and witness.expected == dict(total=0),
            "lost wraparound regression case")
    o = obligation("overflow",[(integer("mask"),"x14"),(integer("state"),"x9")],
                   {"total":"x16"}, [eq(result("total"),add(param("state"),1))],
                   requires=[eq(param("mask"),1),eq(param("state"),U32)])
    sub = work/o.name
    stage(sub,o)
    args = command(z,"prove",sub)+[
        "--hex",FOLDER/"count-across.hex","--hints",sub/"hints.json",
        "--no-cache","--jobs","1","--solver","z3","--crosscheck-solver","--smt-only"]
    r = invoke(args,sub,env=env,output=sub/"receipt.json",ok=False)
    require(r["verdict"] == "REFUTED" and r["code_sha256"] == digest(raw)
            and r["counterexample"]["unweakened"] and r["crosscheck"]["disagreed"] == 0
            and r["crosscheck"]["agreed"] == len(r["vcs"]), "lost wraparound counterexample")
    return dict(verdict=r["verdict"],code_sha256=r["code_sha256"],inputs=witness.inputs,
                actual=witness.expected["total"],incorrect_claim=U32+1)
