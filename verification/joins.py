"""Prove local properties of the SQL join reader's actual AArch64 bytes."""
from argparse import ArgumentParser
from dataclasses import replace
from hashlib import sha256
from itertools import product
from pathlib import Path
import subprocess
import sys
from tempfile import mkdtemp

from cases import Case, I64_MIN, I64_MAX, U64, poison, words
from images import digest, invoke, require, write
from proofs import command, evaluate, stage
from receipts import check_receipt
from sql import elf_probe
from specs import (obligation, integer, buf, param, result, load, band, eq, le, lt, all_of, signed_key,
                   choose, add, sub, shl, shr, mul)
from toolchain import ROOT, ZERO_VERSION, zero, proof_env
sys.path.append(str(ROOT/"tests/sql"))
from kernel_offsets import Kernel

PLAN, KERNEL = 57008, 61104
BUILD, WORKER = 4 << 20, 16 << 20


def fragment(name, start, end, bindings, outputs, ensures, requires=(), base=KERNEL):
    args = [(integer(label) if isinstance(label, str) else label, reg) for label, reg in bindings]
    return obligation(name, args, outputs, ensures, requires=requires, bounds=(start, end),
                      exits=(end,), image="plan" if base == PLAN else "kernel")


def argv():
    # Includes the argc word, ten fixed pointers, file list and NULL.
    n, argc, slots = param("files"), result("argc"), result("slots")
    allocated, used = shl(slots, 4), shl(add(n, 12), 3)
    return fragment("argv", 760, 763, [("files", "x11")], {"argc": "x0", "slots": "x1"},
                    [eq(argc, add(n, 10)), le(used, allocated), le(allocated, add(used, 8))],
                    [le(1, n), lt(n, 65536)], PLAN)


def projection():
    return fragment("projection", 792, 796, [(buf("context", 80), "x19")], {"skip": "x0"},
                    [eq(result("skip"), choose(eq(load("context", 72, 64), 0), 16, 0))], base=PLAN)


def default_limit(pc):
    # The distinct-key cap excludes the extra NULL slot. Both defaults
    # must leave room for all 131,073 output pointers after the sort.
    return fragment("default_"+str(pc), pc, pc+1, [], {"bound": "x13"},
                    [eq(result("bound"), U64), lt(131073, result("bound"))])


def output_count(old=False):
    # This is the kernel cap. SQL LIMIT is evaluated separately during
    # projection. Repeat the old precondition to reproduce truncation.
    total, limit = param("total"), param("limit")
    return fragment("output_count", 2163, 2165, [("total", "x20"), ("limit", "x25")],
                    {"out": "x20"}, [eq(result("out"), total)],
                    [le(total, 131073), eq(limit, 131072 if old else U64)])


def probe(wrap=True, *, attribute=False, sparse=None):
    # A 16-byte build slot, at most 262,144 slots, base+4 MiB representable.
    first, cursor, after = param("first"), param("cursor"), result("after")
    offset = sub(cursor, first)
    expected = add(cursor, 16)
    if wrap:
        expected = choose(eq(offset, BUILD-16), first, expected)
    name, start, base, slot = ("attribute_probe", 5232, "x15", "x5") if attribute else ("probe", 4864, "x17", "x2")
    if sparse:
        name, start = sparse+"_probe", {"generic":5400, "defined":5435}[sparse]
        base, slot = "x3", "x1"
    return fragment(name, start, start+4, [("first", base), ("cursor", slot)], {"after": slot},
                    [eq(after, expected), lt(sub(after, first), BUILD), eq(band(sub(after, first), 15), 0)],
                    [le(first, U64-BUILD), lt(offset, BUILD), eq(band(offset, 15), 0)])


def sparse_index():
    # After uniqueness is checked, a record's low word is a biased
    # build-slot offset. Its validity bit must not affect the store.
    off = band(param("record"), 0xffffffff)
    index = result("index")
    return fragment("sparse_index", 5375, 5376, [("record","x1")], {"index":"x3"},
                    [eq(mul(index,4),sub(off,1)), lt(add(mul(index,4),11),BUILD)],
                    [eq(band(off,15),1), lt(off,BUILD)])


def mirror(inverse):
    # Same ordinal in a 16-byte build table and a 64-byte private table.
    source, target, ptr, after = param("source"), param("target"), param("ptr"), result("after")
    width, span = (64, WORKER) if inverse else (16, BUILD)
    dest = BUILD if inverse else WORKER
    a, b, reg, out = ("x30", "x17", "x1", "x2") if inverse else ("x17", "x30", "x2", "x1")
    start = 4858 if inverse else 4817
    i, j = (6, 4) if inverse else (4, 6)
    offset, new = sub(ptr, source), sub(after, target)
    return fragment("to_build" if inverse else "to_worker", start, start+2,
                    [("ptr", reg), ("source", a), ("target", b)], {"after": out},
                    [eq(shr(offset, i), shr(new, j)), lt(new, dest), eq(band(new, (1 << j)-1), 0)],
                    [le(source, U64-span), le(target, U64-dest), lt(offset, span),
                     eq(band(offset, width-1), 0)])


def counts():
    # The unsigned overflow guards run separately. These are low-word identities.
    rows, times, total = map(param, ("rows", "times", "total"))
    for defined in (False, True):
        start, end, acc, value = (4835, 4836, "x9", "x1") if defined else (4832, 4834, "x7", "x0")
        yield fragment("defined" if defined else "rows", start, end,
                       [("rows", value), ("times", "x4"), ("total", acc)], {"updated": acc},
                       [eq(result("updated"), add(total, mul(rows, times)))])


def carry(include=True):
    lo, hi, a, b = map(param, ("lo", "hi", "a", "b"))
    low = add(lo, a)
    high = add(hi, b)
    if include:
        high = add(high, choose(lt(low, lo), 1, 0))
    return fragment("carry", 4840, 4842, [("lo", "x8"), ("hi", "x10"), ("a", "x0"), ("b", "x5")],
                    {"low": "x8", "high": "x10"}, [eq(result("low"), low), eq(result("high"), high)])


def extrema():
    a, b = load("bucket", 40, 64), load("bucket", 48, 64)
    low, high = param("low"), param("high")
    return fragment("extrema", 4842, 4847, [(buf("bucket", 56), "x21"), ("low", "x11"), ("high", "x12")],
                    {"minimum": "x11", "maximum": "x12"},
                    [eq(result("minimum"), choose(lt(signed_key(a), signed_key(low)), a, low)),
                     eq(result("maximum"), choose(lt(signed_key(high), signed_key(b)), b, high))])


def endpoints():
    key, lo, hi = map(param, ("key", "first", "last"))
    return fragment("endpoints", 5034, 5038, [("key", "x2"), ("first", "x14"), ("last", "x16")],
                    {"minimum": "x14", "maximum": "x16"},
                    [eq(result("minimum"), choose(lt(signed_key(key), signed_key(lo)), key, lo)),
                     eq(result("maximum"), choose(lt(signed_key(hi), signed_key(key)), key, hi))])


def membership(filtered=False):
    # Map signed values to their monotone unsigned ranks. The interval is
    # known to be nonempty and its last key must exist in the signed domain.
    # The expected test uses separate comparisons, independent of the
    # machine's wrapping subtraction and one unsigned comparison.
    key, first, count = map(param, ("key", "first", "count"))
    a, x = signed_key(first), signed_key(key)
    last = add(a, sub(count, 1))
    bounds = [le(1, count), le(count, 131072), le(a, last)]
    inside = all_of(le(a, x), le(x, last))
    args = [("key", "x15"), ("first", "x3"), ("count", "x17")]
    if filtered:
        mask, cutoff = map(param, ("mask", "cutoff"))
        args += [("mask", "x10"), ("cutoff", "x16")]
        bit = choose(lt(x, signed_key(cutoff)), 2, choose(eq(key, cutoff), 1, 0))
        hit = band(shr(mask, bit), 1)
        return fragment("filtered_membership", 5085, 5093, args, {"hit": "x4"},
                        [eq(result("hit"), choose(inside, hit, 0))], bounds)
    return fragment("membership", 5101, 5104, args, {"hit": "x4"},
                    [eq(result("hit"), choose(inside, 1, 0))], bounds)


def resume():
    # A private slot is reused when a worker claims a second shard.
    # Once the first row matched, no byte of the slot should change here.
    rows = load("slot", 8, 64)
    empty = eq(rows, 0)
    initial = (I64_MAX, 1 << 63, load("plan", 304, 64))
    # The sole writable buffer is exactly 64 bytes. Checking its five
    # unaffected words explicitly keeps both branch conditions eligible
    # for Bitwuzla's quantifier-free cross-check.
    frame = [eq(load("slot", i, 64, "post"), load("slot", i, 64)) for i in range(0, 40, 8)]
    fields = [eq(load("slot", i, 64, "post"), choose(empty, value, load("slot", i, 64)))
              for i, value in zip((40, 48, 56), initial)]
    return obligation("resume", [(buf("slot", 64, "readwrite"), "x10"), (buf("plan", 312), "x1")],
                      {"state": "x2"}, [*frame, *fields, eq(result("state"), choose(empty, 1 << 63, rows))],
                      readonly=False, bounds=(5052, 5059), exits=(5059,), image="kernel")


def accumulate():
    # Only a Boolean reference that has been intersected with the measure
    # validity bit enters this fragment. The count and sum are modular.
    hit, value, count, low, high, a, b = map(param, ("hit","value","count","low","high","a","b"))
    use = eq(hit,1)
    term = choose(use,value,0)
    updated = add(low,term)
    sign = choose(lt(signed_key(term),signed_key(0)),U64,0)
    return fragment("accumulate", 5153, 5165,
                    [("hit","x2"),("value","x16"),("count","x1"),("low","x4"),("high","x5"),
                     ("a","x10"),("b","x15")],
                    {"defined":"x1","lo":"x4","hi":"x5","minimum":"x10","maximum":"x15"},
                    [eq(result("defined"),add(count,hit)), eq(result("lo"),updated),
                     eq(result("hi"),add(add(high,sign),choose(lt(updated,low),1,0))),
                     eq(result("minimum"),choose(all_of(use,lt(signed_key(value),signed_key(a))),value,a)),
                     eq(result("maximum"),choose(all_of(use,lt(signed_key(b),signed_key(value))),value,b))],
                    [le(hit,1)])


def attribute_refs():
    # Group g is represented twice. The dimension output has a biased
    # 16-byte offset in the low word and its validity bit above it. The
    # fact stream needs a biased 64-byte worker offset in one 32-bit word.
    g, valid = param("group"), param("valid")
    compact = add(mul(g,16), 1)
    packed = add(compact, shl(valid,32))
    yield fragment("compact", 5242, 5245, [("group","x10"),("valid","x4")],
                   {"offset":"x6","record":"x1"},
                   [eq(result("offset"),compact),eq(result("record"),packed),
                    eq(shr(result("record"),32),valid)], [lt(g,131072),le(valid,1)])
    old = param("old")
    yield fragment("measure_ref", 5252, 5254, [("old","x6")], {"ref":"x6"},
                   [eq(result("ref"),add(mul(shr(old,4),64),1)),
                    le(1,result("ref")),lt(result("ref"),8 << 20)],
                   [eq(band(old,15),1),lt(old,2 << 20)])
    base, record = param("base"), param("record")
    off = band(record, (1 << 32)-1)
    yield fragment("group_slot", 4945, 4947, [("base","x25"),("record","x2")], {"slot":"x26"},
                   [eq(result("slot"),add(base,mul(shr(off,4),64))),
                    lt(sub(result("slot"),base),8 << 20)],
                   [le(base,U64-WORKER),eq(band(off,15),1),lt(off,2 << 20)])


def bounded_map():
    # Inclusive length is calculated on raw signed bit patterns. Prove
    # equivalence to subtracting monotone ranks, including a 2^64 span.
    first, last = param("first"), param("last")
    a, b, width = signed_key(first), signed_key(last), result("width")
    full = all_of(eq(a,0),eq(b,U64))
    yield fragment("span", 5040, 5042, [("first","x14"),("last","x16")], {"width":"x16"},
                   [eq(width,add(sub(b,a),1)), eq(eq(width,0),full),
                    eq(all_of(le(1,width),le(width,131072)),lt(sub(b,a),131072))],
                   [le(a,b)])
    # Occupied pointers are eight bytes wide and only these n positions
    # were consumed by the endpoint scan. The mark is a 32-bit reference.
    end, count = param("end"), param("count")
    yield fragment("restart", 5349, 5351, [("end","x13"),("count","x12")],
                   {"base":"x13","mark":"x6"},
                   [eq(result("base"),sub(end,mul(count,8))), eq(result("mark"),1),
                    le(sub(end,result("base")),1<<20)],
                   [le(1,count),le(count,131072),le(mul(count,8),end)])
    # The record comes from an occupied build slot. With a representable
    # signed interval, the computed offset selects the correct 32-bit entry.
    key = signed_key(load("slot",0,64))
    off = result("index")
    yield fragment("map_index", 5352, 5354, [(buf("slot",8),"x1"),("first","x14")],
                   {"index":"x3"},
                   [eq(off,sub(key,a)),lt(add(shl(off,2),3),512 << 10)],
                   [le(a,key),lt(sub(key,a),131072)])


def adaptive_slices():
    """Direct SQL only. One radix setup and the cold join reduction."""
    # The key list may include the NULL pointer during the second sort.
    # The largest referenced byte must be below aggregate base + 20 MiB.
    base, shadow, bins = param("primary"), result("shadow"), result("bins")
    extent = 8*131073
    yield replace(fragment("radix_buffers",2109,2113,[("primary","x19")],
                           {"shadow":"x21","bins":"x23"},
                           [le(add(base,extent),shadow), le(add(shadow,extent),bins),
                            le(add(bins,2048),add(base,3<<20))],
                           [le(base,U64-(3<<20))]), image="reader")
    tail = 6221
    # x25 advances by the number consumed, only after a complete batch.
    n, width, after = param("ordinal"),param("width"),result("after")
    yield fragment("advance",tail+176,tail+177,[("ordinal","x25"),("width","x1")],
                   {"after":"x25"},[eq(after,add(n,width)),lt(n,after)],
                   [le(1,width),le(width,1<<20),le(n,sub(U64,width))])
    size, rows = param("bytes"),result("records")
    yield fragment("merged_records",tail+200,tail+201,[("bytes","x20")],{"records":"x20"},
                   [eq(shl(rows,6),size),lt(rows,1<<57)],
                   [eq(band(size,63),0),le(size,I64_MAX)])
    # Row overflow is rejected by the preceding guard. Defined counts
    # are bounded by row counts. The low half of the sum can still wrap.
    left,right,lo,hi,a,b = map(param,("left","right","lo","hi","a","b"))
    low = add(lo,a)
    high = add(add(hi,b),choose(lt(low,lo),1,0))
    yield fragment("merge_sum",tail+306,tail+309,
                   [("left","x3"),("right","x9"),("lo","x4"),("hi","x5"),("a","x10"),("b","x11")],
                   {"defined":"x3","low":"x4","high":"x5"},
                   [eq(result("defined"),add(left,right)),le(left,result("defined")),
                    eq(result("low"),low),eq(result("high"),high)],[le(left,sub(U64,right))])
    yield fragment("merge_extrema",tail+309,tail+313,
                   [("lo","x6"),("hi","x7"),("a","x12"),("b","x13")],
                   {"minimum":"x6","maximum":"x7"},
                   [eq(result("minimum"),choose(lt(signed_key(a),signed_key(lo)),a,lo)),
                    eq(result("maximum"),choose(lt(signed_key(hi),signed_key(b)),b,hi))])


def external_slices():
    """Direct external SQL. Bounded runs, fan-in and NULL membership."""
    tail=6621
    n,head,limit=param("slots"),param("head"),result("limit")
    yield fragment("run_directory",tail+289,tail+290,
                   [("slots","x11"),("head","x9")],{"limit":"x19"},
                   [eq(limit,add(head,shl(n,6))),lt(head,limit),le(limit,add(head,16384))],
                   [le(1,n),le(n,256),le(head,U64-16384)])
    width=param("width")
    yield fragment("fan_step",tail+1385,tail+1387,
                   [("width","x13"),("slots","x11")],{"stride":"x13","after":"x11"},
                   [eq(result("stride"),shl(width,1)),eq(shl(result("after"),1),n),
                    le(result("stride"),2<<20),le(8,result("after"))],
                   [le(65536,width),le(width,1<<20),le(16,n),le(n,256),eq(band(n,1),0)])
    ptr=param("ptr")
    parent=result("ancestor")
    leaf=add(n,shr(sub(ptr,head),6))
    yield fragment("winner_parent",tail+1416,tail+1419,
                   [("ptr","x20"),("head","x9"),("slots","x13")],{"ancestor":"x14"},
                   [eq(parent,shr(leaf,1)),le(1,parent),lt(parent,n),
                    le(add(shl(parent,4),15),4095)],
                   [le(9,n),le(n,256),le(head,ptr),lt(sub(ptr,head),shl(n,6)),
                    eq(band(sub(ptr,head),63),0)])
    high=param("high")
    maximum=result("maximum")
    yield fragment("record_width",tail+1455,tail+1457,
                   [("width","x23"),("high","x3")],{"maximum":"x3"},
                   [eq(maximum,choose(lt(high,width),width,high)),
                    le(high,maximum),le(width,maximum),le(maximum,(1<<20)+32)],
                   [le(high,(1<<20)+32),le(32,width),le(width,(1<<20)+32)])
    flags=param("flags")
    yield fragment("first_member",tail+429,tail+431,[("flags","x2")],{"members":"x3"},
                   [eq(result("members"),choose(eq(band(flags,2),0),1,0))],[le(flags,3)])
    left,right,count=param("left"),param("right"),result("count")
    yield fragment("combine_count",tail+448,tail+449,[("left","x3"),("right","x2")],
                   {"count":"x3"},[eq(count,add(left,right)),le(left,count),le(right,count)],
                   [le(left,sub(U64,right))])


def examples(name):
    if name == "argv":
        for n in (1, 2, 3, 8, 9, 255, 256, 65534, 65535):
            yield Case(dict(files=n), dict(argc=n+10, slots=(n+13)//2))
    elif name == "projection":
        for ptr in (0, 1, 4096, 1 << 32, U64):
            yield Case(dict(context=words(*range(9), ptr)), dict(skip=0 if ptr else 16))
    elif name.startswith("default_"):
        yield Case({}, dict(bound=U64))
    elif name == "output_count":
        for total in (0, 1, 131071, 131072, 131073):
            yield Case(dict(total=total, limit=U64), dict(out=total))
    elif name=="run_directory":
        for head,n in product((0,8192,U64-16384),(1,8,9,255,256)):
            yield Case(dict(head=head,slots=n),dict(limit=head+n*64))
    elif name=="fan_step":
        for n in (16,32,64,128,256):
            width=(16<<20)//n
            yield Case(dict(width=width,slots=n),dict(stride=width*2,after=n//2))
    elif name=="winner_parent":
        for head,n in product((0,8192,U64-16384),(9,10,17,33,255,256)):
            for i in (0,1,n//2,n-1):
                yield Case(dict(head=head,slots=n,ptr=head+i*64),dict(ancestor=(n+i)//2))
    elif name=="record_width":
        for high,width in product((0,32,65536,1<<20,(1<<20)+32),(32,65536,65537,(1<<20)+32)):
            yield Case(dict(width=width,high=high),dict(maximum=max(width,high)))
    elif name=="first_member":
        for flags in range(4):
            yield Case(dict(flags=flags),dict(members=int(flags&2==0)))
    elif name=="combine_count":
        for left,right in product((0,1,2,1<<63,U64-1,U64),repeat=2):
            if left+right<=U64:
                yield Case(dict(left=left,right=right),dict(count=left+right))
    elif name == "radix_buffers":
        for addr in (0,17<<20,1<<40,U64-(3<<20)):
            yield Case(dict(primary=addr),dict(shadow=addr+0x110000,bins=addr+0x220000))
    elif name == "advance":
        for step in (1,7,131072,1<<20):
            for n in (0,7,131072,U64-step):
                yield Case(dict(ordinal=n,width=step),dict(after=n+step))
    elif name == "merged_records":
        for n in (0,1,1024,131072,131073,I64_MAX>>6):
            yield Case(dict(bytes=n*64),dict(records=n))
    elif name == "merge_sum":
        for left,right in [(0,0),(1,2),(U64-1,1)]:
            for lo,hi,a,b in product((0,1,U64),repeat=4):
                x = (hi<<64)+lo+(b<<64)+a
                yield Case(dict(left=left,right=right,lo=lo,hi=hi,a=a,b=b),
                           dict(defined=left+right,low=x&U64,high=(x>>64)&U64))
    elif name == "merge_extrema":
        for x,y,a,b in product((I64_MIN,-1,0,I64_MAX),repeat=4):
            yield Case(dict(lo=x,hi=y,a=a,b=b),dict(minimum=min(x,a),maximum=max(y,b)))
    elif name in ("span", "map_index"):
        for a in (I64_MIN, I64_MIN+1, -131071, -3, 0, 1, I64_MAX-131071, I64_MAX):
            for b in sorted({a, min(I64_MAX,a+1), min(I64_MAX,a+131070),
                             min(I64_MAX,a+131071), min(I64_MAX,a+131072), I64_MAX}):
                if name == "span":
                    yield Case(dict(first=a,last=b),dict(width=(b-a+1)&U64))
                elif b-a < 131072:
                    yield Case(dict(first=a,slot=words(b)),dict(index=b-a))
    elif name == "restart":
        for n, last in product((1,2,3,65535,131071,131072), (0, 0x40000000, U64)):
            end = last or 8*n
            yield Case(dict(end=end,count=n),dict(base=end-8*n,mark=1))
    elif name in ("compact", "measure_ref", "group_slot"):
        for g in (0, 1, 2, 65535, 65536, 131070, 131071):
            offset = 16*g + 1
            if name == "measure_ref":
                yield Case(dict(old=offset),dict(ref=64*g+1))
                continue
            for valid in (0,1):
                record = offset + (valid << 32)
                if name == "compact":
                    yield Case(dict(group=g,valid=valid),dict(offset=offset,record=record))
                else:
                    for base in (0, 0x40000000, U64-WORKER):
                        yield Case(dict(base=base,record=record),dict(slot=base+64*g))
    elif name == "sparse_index":
        for i, high in product((0,1,131071,131072,262142,262143), (0,1,0xffffffff)):
            yield Case(dict(record=(high<<32)+i*16+1),dict(index=i*4))
    elif name in ("to_worker", "to_build", "probe", "attribute_probe", "generic_probe", "defined_probe"):
        for i, base in product((0, 1, 2, 131072, 262142, 262143), (0, 0x40000000, U64-WORKER)):
            if name.endswith("probe"):
                yield Case(dict(first=base, cursor=base+16*i), dict(after=base+16*((i+1) % 262144)))
            else:
                a, b = (16, 64) if name == "to_worker" else (64, 16)
                for dest in (0x12340000, U64-WORKER):
                    yield Case(dict(source=base, target=dest, ptr=base+a*i), dict(after=dest+b*i))
    elif name in ("rows", "defined"):
        for x, y, z in product((0, 1, 2, 70000, U64), (1, 2, 70000, U64), (0, 3, 1 << 63, U64)):
            yield Case(dict(rows=x, times=y, total=z), dict(updated=(z+x*y) & U64))
    elif name == "carry":
        for x, y in product((0, -1, 1, U64, 1 << 64, I64_MIN, 1 << 127, (1 << 127)-1), repeat=2):
            yield Case(dict(lo=x & U64, hi=(x >> 64) & U64, a=y & U64, b=(y >> 64) & U64),
                       dict(low=(x+y) & U64, high=((x+y) >> 64) & U64))
    elif name == "accumulate":
        for hit, value, total, (a,b) in product((0,1), (I64_MIN,-1,0,1,I64_MAX),
                       (0, -1, U64, 1<<64, 1<<127), ((I64_MAX,I64_MIN),(-8,9),(I64_MIN,I64_MAX))):
            updated = total+value*hit
            yield Case(dict(hit=hit,value=value,count=U64,low=total & U64,high=(total>>64)&U64,a=a,b=b),
                       dict(defined=(U64+hit)&U64,lo=updated&U64,hi=(updated>>64)&U64,
                            minimum=min(a,value) if hit else a,maximum=max(b,value) if hit else b))
    elif name == "resume":
        for rows, weight in product((0, 1, 3, 1<<32, U64), (1, 2, 70000, U64)):
            before = words(7, rows, 1, 5, 6, -99, 103, 3)
            after = before if rows else before[:40]+words(I64_MAX, I64_MIN, weight)
            yield Case(dict(slot=before, plan=bytes(304)+words(weight)),
                       dict(state=rows or 1<<63), post=dict(slot=after))
    elif name == "endpoints":
        for x, a, b in product((I64_MIN, -1, 0, 1, I64_MAX), repeat=3):
            yield Case(dict(key=x, first=a, last=b), dict(minimum=min(a,x), maximum=max(b,x)))
    elif name in ("membership", "filtered_membership"):
        for a, n in [(I64_MIN, 1), (I64_MIN, 131072), (-2, 4), (0, 131072),
                     (I64_MAX-131071, 131072), (I64_MAX, 1)]:
            for x in sorted({I64_MIN, I64_MAX, -1, 0, a, a+n-1, max(a-1,I64_MIN),min(a+n,I64_MAX)}):
                inside = a <= x <= a+n-1
                inputs = dict(key=x, first=a, count=n)
                if name == "membership":
                    yield Case(inputs, dict(hit=int(inside)))
                    continue
                for cutoff, mask in product((I64_MIN, 0, I64_MAX), (0, 1, 2, 4, 5, 7, 8, 15, U64)):
                    selected = mask & (1 if x > cutoff else 2 if x == cutoff else 4)
                    yield Case(dict(inputs, cutoff=cutoff, mask=mask), dict(hit=int(inside and bool(selected))))
    else:
        assert name == "extrema"
        for x, y, a, b in product((I64_MIN, -1, 0, I64_MAX), repeat=4):
            yield Case(dict(bucket=words(0, 1, 2, 3, 4, a, b), low=x, high=y),
                       dict(minimum=min(x, a), maximum=max(y, b)))


def emulate_fragment(o, code, cases):
    from emulate import Emulator, REGS, STACK, arm, check, pc_address

    class TableAddressEmulator(Emulator):
        # The two inlined conversions use x30 as the worker table base.
        # They fall through without a return address or any data access.
        # Keep the original leaf harness pinned to its published checksum.
        def execute(self, case, index):
            m = self.machine
            self.ranges = []
            src, dst = ("x2", "x1") if o.name == "to_worker" else ("x1", "x2")
            build, worker = ("source", "target") if o.name == "to_worker" else ("target", "source")
            state = {name: poison(i) for i, name in enumerate(REGS)}
            state.update(x17=case.inputs[build], x30=case.inputs[worker])
            state[src] = case.inputs["ptr"]
            for name, value in state.items():
                m.reg_write(REGS[name], value)
            m.reg_write(arm.UC_ARM64_REG_SP, STACK)
            flags = (index & 15) << 28
            m.reg_write(arm.UC_ARM64_REG_NZCV, flags)
            stop = pc_address(case.exit_pc)
            m.emu_start(self.start, stop, count=2)
            check(m.reg_read(arm.UC_ARM64_REG_PC) == stop, "did not fall through")
            check(m.reg_read(arm.UC_ARM64_REG_SP) == STACK, "stack pointer changed")
            check(m.reg_read(arm.UC_ARM64_REG_NZCV) == flags, "flags changed")
            state[dst] = case.expected["after"]
            for name, value in state.items():
                check(m.reg_read(REGS[name]) == value, f"unexpected {name}")

    runner = TableAddressEmulator if o.name in ("to_worker", "to_build") else Emulator
    return runner(o, code).run([replace(c, exit_pc=o.end) for c in cases])


def prove(z, folder, source, raw, env, o, *, reject=False, emulate=False, kernel=None):
    sub = folder / (o.name+("-wrong" if reject else ""))
    stage(sub, o)
    start = (PLAN if o.image == "plan" else KERNEL) + 4*o.start
    if o.image == "reader":
        start = 176+4*o.start
    if kernel and kernel.name and o.image == "kernel":
        # Specifications keep their published source PCs. Bind each
        # contiguous fragment to its actual offset in this packed image.
        start = kernel.offset(o.start)
        require(all(kernel.offset(i) == start+4*(i-o.start) for i in range(o.start,o.end)),
                "proof fragment is no longer contiguous")
    code = raw[start:start+4*(o.end-o.start)]
    args = command(z, "prove", sub) + [
        "--hex", source, "--offset", hex(start), "--length", str(len(code)),
        "--hints", sub/"hints.json", "--no-cache", "--jobs", "1", "--solver", "z3",
        "--smt-only", "--timeout-ms", "60000", "--crosscheck-solver",
        f"--fragment-exit={len(code)}", "--emit-smt2", sub/"smt2"]
    cases = list(examples(o.name))
    if not reject:
        evaluate(z, sub, cases)
    (sub/"smt2").mkdir()
    r = invoke(args, sub, env=env, output=sub/"receipt.json", ok=not reject)
    print(sub.name, r["verdict"], len(code), "bytes", flush=True)
    if reject:
        require(r["verdict"] == "REFUTED" and r["code_sha256"] == digest(code),
                "a broken specification must produce a counterexample")
        model = r["counterexample"]
        require(model["source"] == "original" and model["unweakened"], "expected an original counterexample")
        registers = {"output_count": (20, 25), "carry": (8, 10, 0, 5), "probe": (17, 2)}[o.name]
        values = {entry["name"]: entry["value"] for entry in model["assignments"]}
        def parsed(reg):
            literal = values[f"s0_x{reg}"]
            return int(literal[2:], {"#x": 16, "#b": 2}[literal[:2]])
        return dict(name=o.name, verdict=r["verdict"], code_sha256=r["code_sha256"],
                    inputs={f"x{reg}": parsed(reg) for reg in registers})
    checked = check_receipt(r, code, sub, "smt-only", True)
    record = dict(name=o.name, verdict=r["verdict"], cases=len(cases), file_offset=start,
                  part=o.image, pc=[o.start, o.end], solver=r["solver_version"],
                  secondary=r["secondary_solver_version"], **checked)
    if emulate:
        record["emulation"] = emulate_fragment(o, code, cases)
    return record


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--with-emulation", action="store_true")
    variants = parser.add_mutually_exclusive_group()
    for flag in ("hash", "dense", "reduce", "attribute", "bounded", "buffered", "shared", "decoder", "text", "sparse", "adaptive", "external"):
        variants.add_argument("--"+flag, action="store_const", const=flag, dest="build",
                              help="Check this isolated stage of the join reader")
    parser.set_defaults(build="shared")
    args = parser.parse_args()
    z, env = zero(), proof_env(True)
    folder = Path(mkdtemp(prefix="proof-joins-", dir=ROOT/".build"))
    print(folder, flush=True)
    name = "fixed" if args.build == "hash" else args.build
    compact = name in ("shared","decoder","text","sparse","adaptive","external")
    filename = "zeroduck-"+name if compact else "join-"+name
    image = ROOT/".build"/("zeroduck-joins" if name=="buffered" else filename)
    layout = "compact_layout" if compact else "join_layout"
    if name in ("text", "sparse", "adaptive", "external"):
        layout = name+"_layout"
    subprocess.run([ROOT/".venv/bin/python", f"tests/sql/{layout}.py", image], cwd=ROOT, check=True)
    kernel = Kernel(image)
    raw = image.read_bytes()
    source = folder/"reader.hex"
    source.write_bytes(subprocess.check_output(["bash", "engine/sql/join/source.sh", "--"+args.build], cwd=ROOT))
    require(bytes.fromhex(" ".join(line.partition(";")[0] for line in source.read_text().splitlines())) == raw,
            "different source and packed reader")
    todo = (argv(), projection(), probe(), *counts(), carry(), extrema(), mirror(False), mirror(True),
            default_limit(1950), default_limit(2963), output_count())
    if kernel.words >= 5136:
        todo += (endpoints(), membership(), membership(True), resume())
    if kernel.words >= 5192:
        todo += (accumulate(),)
    if kernel.words >= 5340:
        todo += (probe(attribute=True), *attribute_refs())
    if kernel.words >= 5368:
        todo += tuple(bounded_map())
    if kernel.sparse:
        todo += (probe(sparse="generic"), probe(sparse="defined"), sparse_index())
    if name in ("adaptive","external"):
        todo += tuple(adaptive_slices())
    if name=="external":
        todo += tuple(external_slices())
    results = [prove(z, folder, source, raw, env, o, emulate=args.with_emulation, kernel=kernel) for o in todo]
    controls = [prove(z, folder, source, raw, env, o, reject=True, kernel=kernel)
                for o in (probe(False), carry(False), output_count(True))]
    report = dict(zerolang=ZERO_VERSION, sha256=sha256(raw).hexdigest(), elf=elf_probe(z, folder, raw), proofs=results,
                  refuted_specifications=controls)
    write(folder/"results.json", report)
    if args.out:
        write(args.out, report)


if __name__ == "__main__":
    main()
