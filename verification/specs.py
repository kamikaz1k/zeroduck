"""Portable ZeroLang proof specifications and Linux AArch64 register bindings.

This file describes arithmetic, memory contracts and loop invariants only. It
does not read the images or encode instructions. PCs count from ELF entry.
"""
from dataclasses import dataclass
from functools import reduce

TARGET = "linux-aarch64"
SIGN = 1 << 63
MASK = (1 << 64) - 1
READ_ONLY = {"op": "mem_unchanged_all"}


def lit(v, sort="u64"):
    return dict(op="lit", sort=sort, v=str(v) if v > 2**53 - 1 else v)


def expr(v):
    return lit(v) if isinstance(v, int) else v


def param(name):
    return dict(op="param", name=name)


def result(name):
    return dict(op="result", name=name)


def let(name):
    return dict(op="let", name=name)


def reg(name):
    return dict(op="reg", name=name, sort="u64")


def op(name, a, b):
    return dict(op=name, a=expr(a), b=expr(b))


def add(a, b): return op("add", a, b)
def sub(a, b): return op("sub", a, b)
def mul(a, b): return op("mul", a, b)
def shl(a, b): return op("shl", a, b)
def shr(a, b): return op("lshr", a, b)
def band(a, b): return op("bitand", a, b)
def bor(a, b): return op("bitor", a, b)
def signed_key(a): return op("bitxor", a, SIGN)
def eq(a, b): return op("eq", a, b)
def ne(a, b): return op("ne", a, b)
def lt(a, b): return op("ult", a, b)
def le(a, b): return op("ule", a, b)
def all_of(*args): return dict(op="and", args=list(args))
def any_of(*args): return dict(op="or", args=list(args))
def choose(cond, a, b): return {"op": "ite", "cond": cond, "then": expr(a), "else": expr(b)}
def wide(a): return dict(op="zext", target="u64", x=a)


def buf(name, span, access="read"):
    p = dict(name=name, kind="ptr", elem="u8", access=access)
    p["fixed_span" if isinstance(span, int) else "span_param"] = span
    return p


def integer(name):
    return dict(name=name, kind="int", sort="u64")


def load(name, offset, width=8, mem="pre"):
    return dict(op=f"load_u{width}", ptr=name, mem=mem, off=expr(offset))


def byte(name, offset):
    return wide(load(name, offset))


def little_endian(name, start, count):
    return reduce(bor, (shl(byte(name, add(start, i)), 8*i) for i in range(count)))


def inv(label, offset, ranking, *conditions):
    return dict(label=label, offset=hex(offset), ranking=ranking, expr=all_of(*conditions))


@dataclass(frozen=True)
class Obligation:
    name: str
    spec: dict
    hints: dict
    # A leaf has a complete source file. An embedded fragment has a
    # half-open PC range and optionally declared boundary PCs.
    start: int | None = None
    end: int | None = None
    exits: tuple = ()
    image: str = "v47"


def obligation(name, inputs, outputs, ensures, *, requires=(), lets=None,
               folds=None, invariants=(), bounds=None, exits=(), readonly=True, image="v47"):
    spec = {
        "schema": "zerolang-spec-v1",
        "params": [p for p, _ in inputs],
        "returns": [dict(name=k, sort="u64") for k in outputs],
        "requires": list(requires),
        "ensures": ([READ_ONLY] if readonly else []) + ensures,
    }
    if lets:
        spec["lets"] = lets
    if folds:
        spec["folds"] = folds
    hints = {
        "schema": "zerolang-proof-hints-v1", "target": TARGET,
        "reg_bindings": {p["name"]: r for p, r in inputs},
        "ret_bindings": outputs, "invariants": list(invariants),
    }
    if invariants:
        hints["auto_frame"] = True
    return Obligation(name, spec, hints, *(bounds or (None, None)), exits, image)


def footer():
    # Recognize PAR1 at both ends, then check the unsigned LE length.
    # Guard all spec reads, including on the zero-byte input.
    n = param("size")
    def magic(offset):
        return all_of(*(eq(byte("file", add(offset, i)), b)
                        for i, b in enumerate(b"PAR1")))
    large = le(12, n)
    length = little_endian("file", sub(n, 8), 4)
    ok = all_of(magic(0), magic(sub(n, 4)), le(length, sub(n, 12)))
    return obligation("footer", [(buf("file", "size"), "x0"), (integer("size"), "x1")],
                      {"length": "x0"},
                      [eq(result("length"), choose(large, choose(ok, length, 0), 0))],
                      requires=[le(n, 4096)])


def count_ge():
    # A record starts with an i64 cut-off. The fold includes word zero,
    # which always counts itself, so subtract one for nonempty records.
    n = param("size")
    words = shr(n, 3)
    limit = load("record", 0, 64)
    at_least = le(signed_key(limit), signed_key({"op": "elem"}))
    # The fold schema requires a parameter name, so use the entry value
    # of x2 for the complete-word count. Instruction zero clears x2.
    fold = dict(name="hits", ptr="record", elem="u64le", count="words", init=lit(0),
                step=add({"op": "acc"}, choose(at_least, 1, 0)))
    def hits(index):
        return dict(op="fold_at", name="hits", index=index)
    pos = reg("x3")
    i = shr(pos, 3)
    loop = inv("next_word", 24, sub(shl(words, 3), pos),
               READ_ONLY, eq(reg("x0"), param("record")), eq(reg("x1"), shl(words, 3)),
               eq(band(pos, 7), 0), le(8, pos), lt(pos, shl(words, 3)),
               eq(reg("x5"), limit), eq(add(reg("x2"), 1), hits(i)),
               lt(reg("x2"), i))
    return obligation("count_ge", [(buf("record", "size"), "x0"), (integer("size"), "x1"),
                                   (integer("words"), "x2")],
                      {"count": "x0"},
                      [eq(result("count"), choose(eq(words, 0), 0, sub(hits(words), 1))),
                       le(result("count"), choose(eq(words, 0), 0, sub(words, 1)))],
                      requires=[le(n, 4096), eq(param("words"), words)],
                      folds=[fold], invariants=[loop])


def reader_footer():
    # Entry after the lseek size guard and mov w3, #0x4150. Include the
    # actual nonzero-length rule that differs from the stand-alone probe.
    n, p = param("size"), param("file")
    words = {"first": little_endian("file", 0, 4),
             "last": little_endian("file", sub(n, 4), 4),
             "length": little_endian("file", sub(n, 8), 4)}
    first, last, length = map(let, words)
    head = eq(first, int.from_bytes(b"PAR1", "little"))
    tail = eq(last, int.from_bytes(b"PAR1", "little"))
    valid = all_of(tail, ne(length, 0), le(length, sub(n, 12)))
    start = sub(sub(n, 8), length)
    return obligation("reader_footer",
                      [(buf("file", "size"), "x0"), (integer("size"), "x19"),
                       (integer("marker"), "x3"), (integer("initial"), "x6")],
                      {"last_word": "x4", "offset": dict(reg="x6", minus_param="file")},
                      [eq(result("last_word"), choose(head, choose(tail, length, last), first)),
                       eq(result("offset"), choose(head, choose(valid, start, n),
                                                   sub(param("initial"), p)))],
                      requires=[le(12, n), eq(param("marker"), 0x4150)],
                      lets=words, bounds=(18, 34), exits=(73, 9974))


def predicate(nullable):
    # Relation-mask bits in order are greater (1), equal (2), less (4).
    x, y, mask = map(param, ("value", "cutoff", "mask"))
    relation = choose(eq(x, y), 2, choose(lt(signed_key(x), signed_key(y)), 4, 1))
    passes = ne(band(mask, relation), 0)
    args = [(integer("value"), "x15"), (integer("cutoff"), "x9"), (integer("mask"), "x17")]
    restrictions = []
    if nullable:
        args.append((integer("valid"), "x14"))
        restrictions.append(le(param("valid"), 1))
        passes = all_of(eq(param("valid"), 1), passes)
    pc = 961 if nullable else 967
    return obligation("nullable_predicate" if nullable else "predicate", args,
                      {"selected": "x14"}, [eq(result("selected"), choose(passes, 1, 0))],
                      requires=restrictions, bounds=(pc, pc+5), exits=(pc+5,))


def signed_aggregate():
    # One selected and defined row. Signed min/max and sign-extended
    # addition into the high and low words of a two's-complement sum.
    inputs = {"value": "x16", "low": "x8", "high": "x2", "count": "x9",
              "minimum": "x3", "maximum": "x4"}
    x, lo, hi, count, minimum, maximum = map(param, inputs)
    low = add(lo, x)
    carry = choose(lt(low, lo), 1, 0)
    high = sub(add(hi, carry), choose(lt(x, SIGN), 0, 1))
    return obligation("signed_aggregate", [(integer(k), v) for k, v in inputs.items()],
                      {k: v for k, v in inputs.items() if k != "value"},
                      [eq(result("low"), low), eq(result("high"), high),
                       eq(result("count"), add(count, 1)),
                       eq(result("minimum"), choose(lt(signed_key(x), signed_key(minimum)), x, minimum)),
                       eq(result("maximum"), choose(lt(signed_key(maximum), signed_key(x)), x, maximum))],
                      bounds=(1718, 1726), exits=(1726,))


def merge():
    inputs = {"lo": "x4", "hi": "x5", "minimum": "x6", "maximum": "x7",
              "add_lo": "x10", "add_hi": "x11", "other_min": "x12", "other_max": "x13"}
    lo, hi, minimum, maximum, a, b, m, n = map(param, inputs)
    low = add(lo, a)
    return obligation("merge", [(integer(k), v) for k, v in inputs.items()],
                      {"low": "x4", "high": "x5", "least": "x6", "greatest": "x7"},
                      [eq(result("low"), low),
                       eq(result("high"), add(add(hi, b), choose(lt(low, lo), 1, 0))),
                       eq(result("least"), choose(lt(signed_key(m), signed_key(minimum)), m, minimum)),
                       eq(result("greatest"), choose(lt(signed_key(maximum), signed_key(n)), n, maximum))],
                      bounds=(3069, 3075), exits=(3075,))


def validity_skip():
    # Eight unselected logical rows can still consume physical values.
    cursor = param("cursor")
    flags = [byte("valid", i) for i in range(8)]
    count = reduce(add, flags)
    return obligation("validity_skip", [(buf("valid", 8), "x17"), (integer("cursor"), "x0")],
                      {"used": dict(reg="x17", minus_param="valid"), "population": "x14",
                       "after": "x0"},
                      [eq(result("population"), count), eq(result("used"), 8),
                       eq(result("after"), add(cursor, mul(count, 8)))],
                      requires=[le(cursor, MASK-64), *(le(f, 1) for f in flags)],
                      bounds=(6887, 6894), exits=(1726,))


def merge_partials():
    # Recombine unsigned lower-32 and signed upper-32 subtotals from
    # the vector loop. Prove the two carries and arithmetic sign fill.
    inputs = {"lo": "x8", "hi": "x2", "count": "x9", "lower": "x14",
              "upper": "x15", "hits": "x16"}
    lo, hi, count, lower, upper, hits = map(param, inputs)
    shifted = shl(upper, 32)
    middle = add(lower, shifted)
    low = add(lo, middle)
    extension = choose(lt(upper, SIGN), shr(upper, 32), bor(shr(upper, 32), 0xffffffff00000000))
    high = add(add(hi, extension),
               add(choose(lt(middle, lower), 1, 0), choose(lt(low, lo), 1, 0)))
    return obligation("merge_partials", [(integer(k), v) for k, v in inputs.items()],
                      {"low": "x8", "high": "x2", "total": "x9"},
                      [eq(result("low"), low), eq(result("high"), high),
                       eq(result("total"), add(count, hits))],
                      bounds=(9480, 9486), exits=(9486,))


def direct_slot():
    # The reducer stores a one-based 20-bit distance from the partition
    # end plus a 12-bit tag. x0 is already 16 bytes past the record.
    cursor, end, tag = map(param, ("cursor", "end", "tag"))
    gap, slot = sub(end, cursor), result("slot")
    distance = band(slot, 0xfffff)
    return obligation("direct_slot",
                      [(integer("cursor"), "x0"), (integer("end"), "x11"), (integer("tag"), "x9")],
                      {"slot": "x9"},
                      [ne(distance, 0), eq(sub(end, mul(16, distance)), sub(cursor, 16)),
                       eq(shr(slot, 20), band(shr(tag, 20), 0xfff))],
                      requires=[le(16, cursor), le(cursor, end), eq(band(gap, 15), 0),
                                lt(gap, 0xfffff*16)],
                      bounds=(12192, 12196), exits=(12196,), image="direct-index-next")


def direct_reload():
    # x12 is overwritten before use. Bind the initial register to the
    # base of the immutable log as a proof-only witness of its span.
    distance, size = band(param("slot"), 0xfffff), param("size")
    offset = sub(size, mul(16, distance))
    return obligation("direct_reload",
                      [(buf("log", "size"), "x12"), (integer("size"), dict(reg="x11", minus_reg="x12")),
                       (integer("slot"), "x10")],
                      {"key": "x10", "value": "x12"},
                      [eq(result("key"), load("log", offset, 64)),
                       eq(result("value"), load("log", add(offset, 8), 64))],
                      requires=[ne(distance, 0), le(mul(16, distance), size)],
                      bounds=(12185, 12188), exits=(12188,), image="direct-index-next")


def name_equal():
    # PC 973 clears x10 before use. Its initial value is a proof-only
    # witness for the available bytes of the NUL-terminated argument.
    n, cap, pos = param("size"), param("capacity"), reg("x10")
    def prefix(length):
        i = dict(op="var", name="i")
        return dict(op="forall_u64", var="i", lo=lit(0), hi=length,
                    body=all_of(ne(byte("argument", i), 0),
                                eq(byte("argument", i), byte("field", i))))
    loop = inv("matching_prefix", 4, sub(n, pos), READ_ONLY,
               eq(reg("x0"), param("field")), eq(reg("x1"), n),
               eq(reg("x9"), param("argument")), le(pos, n), lt(pos, cap), prefix(pos))
    same = all_of(prefix(n), eq(byte("argument", n), 0))
    return obligation("name_equal",
                      [(buf("field", "size"), "x0"), (integer("size"), "x1"),
                       (buf("argument", "capacity"), "x9"), (integer("capacity"), "x10")],
                      {"equal": "x4"},
                      [eq(result("equal"), choose(lt(n, cap), choose(same, 1, 0), 0))],
                      requires=[ne(cap, 0), le(n, 0xffffffff), le(cap, 0xffffffff),
                                eq(byte("argument", sub(cap, 1)), 0)],
                      invariants=[loop], bounds=(973, 989))


def short_string():
    # The dispatch below eight bytes enters the scalar tail at index 0.
    n, span, pos = param("length"), param("span"), reg("x14")

    def prefix(length):
        i = dict(op="var", name="i")
        return dict(op="forall_u64", var="i", lo=lit(0), hi=length,
                    body=eq(byte("key", i), byte("candidate", add(i, 4))))

    loop = inv("tail", 0, sub(n, pos), READ_ONLY,
               eq(reg("x0"), param("key")), eq(reg("x9"), n),
               eq(reg("x15"), param("candidate")), le(pos, n), prefix(pos))
    at = result("position")
    return obligation("short_string",
                      [(buf("key", "length"), "x0"), (integer("length"), "x9"),
                       (buf("candidate", "span"), "x15"), (integer("span"), "x5"),
                       (integer("start"), "x14")],
                      {"position": "x14"},
                      [le(at, n), prefix(at), eq(eq(at, n), prefix(n)),
                       choose(lt(at, n), ne(byte("key", at), byte("candidate", add(at, 4))),
                              eq(at, n))],
                      requires=[lt(n, 8), eq(span, add(n, 4)), eq(param("start"), 0)],
                      invariants=[loop], bounds=(5413, 5422), exits=(5452, 5422))


def long_string():
    # x2 is overwritten at entry. x3 is unused. They witness the record
    # span and an arbitrary block start without affecting execution.
    n, span, pos, point = param("length"), param("span"), reg("x14"), param("index")

    def equal_block(at):
        return all_of(*(eq(load("key", add(at, j), 64), load("candidate", add(at, j+4), 64))
                        for j in (0, 8)))

    def aligned(at):
        # Starts 0, n-16, n-32, ... cover every byte, including the
        # overlapping first block when n is not a multiple of 16.
        return any_of(eq(at, 0), eq(band(sub(n, at), 15), 0))

    loop = inv("block", 20, pos, READ_ONLY, le(16, n),
               eq(reg("x0"), param("key")), eq(reg("x5"), add(param("candidate"), 4)),
               le(pos, sub(n, 16)), aligned(pos), any_of(le(point, pos), equal_block(point)))
    at, diff = result("position"), result("diff")
    # Equality implies every such block matches. Inequality provides
    # a concrete mismatching block at the final position.
    different = any_of(*(ne(load("key", add(at, j), 64), load("candidate", add(at, j+4), 64))
                         for j in (0, 8)))
    complete = all_of(le(at, sub(n, 16)), choose(eq(diff, 0),
                                                all_of(eq(at, 0), equal_block(point)), different))
    shorter = all_of(eq(at, 0), eq(diff, sub(n, 16)))
    return obligation("long_string",
                      [(buf("key", "length"), "x0"), (integer("length"), "x9"),
                       (buf("candidate", "span"), "x15"), (integer("span"), "x2"),
                       (integer("index"), "x3")],
                      {"diff": "x2", "position": "x14"}, [choose(lt(n, 16), shorter, complete)],
                      requires=[le(n, 1<<20), eq(span, add(n, 4)),
                                any_of(lt(n, 16), all_of(le(point, sub(n, 16)), aligned(point)))],
                      invariants=[loop], bounds=(10143, 10158), exits=(10561, 5422, 5452))


def string_words(n):
    # The candidate record has a four-byte prefix. Exact spans keep
    # the verifier from assuming a padded tail on either string.
    same = all_of(*(eq(byte("key", i), byte("candidate", 4+i)) for i in range(n)))
    return obligation(f"string_{n}", [(buf("key", n), "x0"), (integer("length"), "x9"),
                                      (buf("candidate", n+4), "x15")],
                      {"diff": "x2"}, [eq(eq(result("diff"), 0), same)],
                      requires=[eq(param("length"), n)],
                      bounds=(10563, 10574), exits=(5452, 5422))


def dictionary():
    # No requirement that mask bytes be binary. The byte-wise algebra
    # and the unsigned addition also imply the binary mask case.
    i, n, mode, before = map(param, ("index", "size", "mode", "count"))
    valid = lt(i, n)
    flag, old = byte("flags", i), byte("out", 0)
    combined = choose(eq(mode, 0), flag,
                      choose(eq(mode, 1), band(flag, old), bor(flag, old)))
    after = wide(load("out", 0, mem="post"))
    frame = dict(op="frame_outside", ptr="out", off=lit(0), len=lit(1))
    o = obligation("dictionary",
                   [(integer("index"), "x4"), (integer("size"), "x11"),
                    (integer("mode"), "x10"), (integer("count"), "x7"),
                    (buf("flags", "size"), "x12"), (buf("out", 1, "readwrite"), "x13")],
                   {"advanced": dict(reg="x13", minus_param="out"), "total": "x7"},
                   [frame, eq(after, choose(valid, combined, old)),
                    eq(result("advanced"), choose(valid, 1, 0)),
                    eq(result("total"), choose(valid, add(before, combined), before))],
                   readonly=False, requires=[le(mode, 2)],
                   bounds=(9342, 9353), exits=(9353, 9359))
    return o


def bounded_cursor():
    return [(buf("data", "size"), "x0"), (integer("size"), dict(reg="x6", minus_reg="x0"))]


def varint():
    # Compact Protocol reader. At most eight seven-bit groups. After a
    # terminal byte shift = 7 * (used - 1). On error shift = 7 * used.
    p, n = map(param, ("data", "size"))
    groups = {f"b{i}": choose(lt(i, n), byte("data", i), 0) for i in range(8)}
    def payload(length):
        return reduce(add, (choose(lt(i, length), shl(band(let(f"b{i}"), 127), 7*i), 0)
                            for i in range(8)))

    def continuations(length, shift):
        return all_of(*(eq(lt(7*i, shift), all_of(lt(i, length), le(128, let(f"b{i}"))))
                        for i in range(8)))

    pos = sub(reg("x0"), p)
    loop = inv("more", 8, sub(56, reg("x2")), READ_ONLY, eq(reg("x6"), add(p, n)),
               le(pos, n), lt(pos, 8), eq(reg("x2"), mul(7, pos)),
               continuations(pos, reg("x2")), eq(reg("x1"), payload(pos)))
    used, shift = result("used"), result("shift")
    success = all_of(ne(used, 0), eq(add(shift, 7), mul(7, used)))
    error = all_of(any_of(eq(used, n), eq(used, 8)), eq(shift, mul(7, used)))
    return obligation("varint", bounded_cursor(),
                      {"used": dict(reg="x0", minus_param="data"), "shift": "x2", "value": "x1"},
                      [le(used, n), le(used, 8), any_of(success, error),
                       continuations(used, shift), eq(result("value"), payload(used))],
                      lets=groups, invariants=[loop], bounds=(76, 90), exits=(73,))


def snappy():
    n, w, p = map(param, ("size", "width", "data"))
    enough = le(w, n)
    value = lit(0)
    for i in range(4):
        value = add(value, choose(lt(i, w), shl(byte("data", i), i*8), 0))
    left = reg("x10")
    cases = []
    for i in range(4):
        cases.append(all_of(lt(i, w), eq(left, sub(w, i)), eq(reg("x0"), add(p, i)),
                            eq(reg("x5"), 8*i),
                            eq(reg("x17"), little_endian("data", 0, i) if i else 0)))
    loop = inv("read_byte", 20, left, READ_ONLY, enough, any_of(*cases))
    return obligation("snappy", bounded_cursor()+[(integer("width"), "x10")],
                      {"used": dict(reg="x0", minus_param="data"), "left": "x10", "value": "x17"},
                      [eq(result("used"), choose(enough, w, 0)),
                       eq(result("left"), choose(enough, 0, w)),
                       any_of(lt(n, w), eq(result("value"), choose(enough, value, 0)))],
                      requires=[le(1, w), le(w, 4)], invariants=[loop],
                      bounds=(1339, 1351), exits=(1243,))


def obligations():
    return [footer(), count_ge(), reader_footer(), predicate(False), predicate(True),
            signed_aggregate(), merge(), validity_skip(), merge_partials(), direct_slot(),
            direct_reload(), dictionary(), snappy(), varint(), name_equal(), short_string(), long_string(),
            *(string_words(n) for n in range(8, 16))]
