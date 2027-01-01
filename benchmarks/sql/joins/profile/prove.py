"""Small, independent ZeroLang proof obligations against the benchmark candidate."""
from hashlib import sha256
from itertools import product
from pathlib import Path
from tempfile import mkdtemp
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT/"verification"))
from cases import Case, U64, words
from images import invoke, write
from joins import PLAN, KERNEL, accumulate, examples, fragment
from proofs import command, evaluate, stage
from receipts import check_receipt
from specs import add, band, buf, choose, eq, integer, le, load, lt, mul, obligation, param, result, shr, sub
from toolchain import ZERO_VERSION, proof_env, zero
sys.path.append(str(ROOT/"tests/sql"))
from kernel_offsets import Kernel


def jobs():
    # j1018 reads the existing whole-file mode from the SQL constant pool.
    n = param("files")
    mode = fragment("schedule",1018,1022, [(buf("constants",192),"x21"),("files","x11")],
                    {"mode":"x0"}, [eq(result("mode"),choose(le(n,16),0x235e,load("constants",184,64)))],
                    [le(1,n), le(n,65535)], PLAN)
    tests = [Case(dict(files=i,constants=bytes(184)+words(value)),dict(mode=0x235e if i<=16 else value))
             for i,value in product((1,8,10,15,16,17,100,65535),(0,0x232b,U64))]
    yield "buffered-policy", PLAN, mode, tests

    # j877..878 form the starting pointer. The prefix length invariant
    # and 32 KiB maximum projected row size are explicit preconditions.
    prefix, start, cursor = load("context",2040,64), param("start"), result("cursor")
    append = fragment("append",877,879,[(buf("context",2048),"x9"),("start","x11")],
                      {"cursor":"x12"},[eq(cursor,add(start,prefix)), le(start,cursor),
                      le(add(cursor,32768),add(start,65536))],
                      [lt(prefix,32768),le(start,U64-65536)], PLAN)
    tests = [Case(dict(context=bytes(2040)+words(i),start=a),dict(cursor=a+i))
             for i,a in product((0,1,32766,32767),(0,0x10400000,U64-65536))]
    yield "buffered-policy", PLAN, append, tests

    # r9782 computes the next tag pointer, given the first tag's address
    # plus two. The guard has required at least 18 input bytes, a literal
    # tag, and a tag value below 32. Even the next two-byte distance read
    # starting one byte after that tag then remains inside the input.
    tag, anchor, next_tag = param("tag"),param("anchor"),result("next_tag")
    step = obligation("literal_step",[(integer("tag"),"x15"),(integer("anchor"),"x1")],
                      {"next_tag":"x1"},[eq(next_tag,add(anchor,shr(tag,2))),le(anchor,next_tag),
                       le(add(next_tag,3),add(anchor,16))],
                      requires=[eq(band(tag,3),0),lt(tag,32),le(anchor,U64-16)],
                      bounds=(9782,9783),exits=(9783,),image="reader")
    tests = [Case(dict(tag=i,anchor=a),dict(next_tag=a+i//4))
             for i,a in product(range(0,32,4),(2,0x110000,U64-16))]
    yield "buffered-policy", 176, step, tests

    # The selectivity experiment is a separate binary. Prove that even
    # a nonmember's unsigned offset maps to a valid physical index.
    off, length = sub(param("key"),param("first")),param("length")
    clamp = fragment("clamp",5381,5384,[("key","x15"),("first","x3"),("length","x17")],
                     {"index":"x2"},[eq(result("index"),choose(lt(off,length),off,0)),
                     lt(result("index"),length)], [le(1,length),le(length,131072)])
    tests = [Case(dict(key=x,first=a,length=n),dict(index=d if d<n else 0))
             for a,n,x in product((0,1,1<<63,U64),(1,2,131072),(0,1,131071,1<<63,U64))
             for d in [(x-a)&U64]]
    yield "masked", KERNEL, clamp, tests

    # Same specification as the previous accumulator, bound to new bytes.
    yield "compare", KERNEL, accumulate(), list(examples("accumulate"))

    # k5400. On the sampling path the last of 64 stride reads and
    # its 8-byte scaled index stay inside the page. This is the stride
    # arithmetic only. The loop and input mapping are separate checks.
    rows, stride = param("rows"), result("stride")
    step = fragment("stride",5400,5401,[("rows","x11")],{"stride":"x14"},
                    [eq(stride,shr(rows,6)),le(16,stride),lt(mul(stride,63),rows),
                     lt(mul(stride,63*8),mul(rows,8))],
                    [le(1024,rows),le(rows,(1<<32)-1)])
    tests = [Case(dict(rows=n),dict(stride=n//64))
             for n in (1024,1025,1087,1088,2047,2048,65535,1<<20,(1<<32)-1)]
    yield "sampled", KERNEL, step, tests


def run(images, out):
    z, env = zero(), proof_env(True)
    folder = Path(mkdtemp(prefix="proof-profile-",dir=ROOT/".build"))
    compact = None
    if images.is_file():
        compact = Kernel(images).source
        assert compact
        source = folder/"reader.hex"
        source.write_bytes(subprocess.check_output(["bash",ROOT/"engine/sql/join/source.sh","--"+compact]))
        raw = images.read_bytes()
    results = []
    for name, base, o, cases in jobs():
        if compact and name != "buffered-policy":
            continue
        sub = folder/o.name
        if not compact:
            source = (images/(name+".hex")).resolve()
            raw = (images/name).read_bytes()
        assert raw == bytes.fromhex(" ".join(line.partition(";")[0] for line in source.read_text().splitlines()))
        start = base+4*o.start
        code = raw[start:base+4*o.end]
        stage(sub, o)
        evaluate(z, sub, cases)
        (sub/"smt2").mkdir()
        args = command(z,"prove",sub)+[
            "--hex",source,"--offset",hex(start),"--length",str(len(code)),
            "--hints",sub/"hints.json","--no-cache","--jobs","1","--solver","z3",
            "--smt-only","--timeout-ms","60000","--crosscheck-solver",
            f"--fragment-exit={len(code)}","--emit-smt2",sub/"smt2"]
        receipt = invoke(args,sub,env=env,output=sub/"receipt.json")
        checked = check_receipt(receipt,code,sub,"smt-only",True)
        results.append(dict(name=o.name,reader=compact or name,sha256=sha256(raw).hexdigest(),file_offset=start,
                            bytes=len(code),examples=len(cases),verdict=receipt["verdict"],
                            solver=receipt["solver_version"],secondary=receipt["secondary_solver_version"],
                            **checked))
        print(o.name, receipt["verdict"], len(code), "bytes", flush=True)
    write(out,dict(zerolang=ZERO_VERSION,proofs=results))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    run(Path(sys.argv[1]),Path(sys.argv[2]))
