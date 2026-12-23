"""Contracts for run counting and substring search on the original reader bytes."""
from specs import (obligation, integer, buf, lit, param, result, le, lt, eq, ne,
                   load, byte, shl, shr, band, sub, add, mul, choose, all_of, inv, reg, READ_ONLY)


def run_update(grouped):
    """One varint has been decoded. The next byte, when needed, is an ID."""
    header, size, left, entries = map(param, ("header", "size", "left", "entries"))
    n = shr(header, 1)
    valid_run = all_of(ne(n, 0), eq(band(header, 1), 0), le(n, left), ne(size, 0))
    index = byte("stream", 0)
    params = [(buf("stream", "size"), "x0"), (integer("size"), dict(reg="x6", minus_reg="x0")),
              (integer("header"), "x1"), (integer("left"), "x13" if grouped else "x24"),
              (integer("entries"), "x11")]
    returns = {"used": dict(reg="x0", minus_param="stream"), "run": "x15"}
    conditions = [eq(result("used"), choose(valid_run, 1, 0)), eq(result("run"), n)]
    bounds = [le(left, 1 << 24), le(entries, 256)]
    if grouped:
        # The subsequent store enters a separate three-instruction fragment.
        params.extend([(buf("bins", 2048), "x12"), (integer("old_index"), "x4"),
                       (integer("old_count"), "x5")])
        returns.update(index="x4", count="x5")
        value = add(load("bins", shl(index, 3), 64), n)
        conditions.extend([
            eq(result("index"), choose(valid_run, index, param("old_index"))),
            eq(result("count"), choose(valid_run, choose(lt(index, entries), value, param("old_count")),
                                        param("old_count")))])
        return obligation("group_run", params, returns, conditions, requires=bounds,
                          bounds=(9039, 9052), exits=(9084, 9052, 9081))

    params.extend([(buf("flags", 256), "x12"), (integer("mode"), "x10"),
                   (integer("before"), "x7")])
    returns.update(count="x7", remaining="x24")
    before = param("before")
    value = add(before, mul(n, byte("flags", index)))
    conditions.extend([
        eq(result("remaining"), choose(valid_run, choose(lt(index, entries), sub(left, n), left), left)),
        eq(result("count"), choose(valid_run, choose(all_of(lt(index, entries), eq(param("mode"), 0)),
                                                    value, before), before))])
    return obligation("filter_run", params, returns, conditions, requires=bounds,
                      bounds=(9255, 9270), exits=(9359, 9290, 9372, 9270))


def store_bin():
    index, left, n = param("index"), param("left"), param("run")
    offset = mul(index, 8)
    frame = dict(op="frame_outside", ptr="bins", off=offset, len=lit(8))
    return obligation("store_bin", [(buf("bins", 2048, "readwrite"), "x12"),
                                    (integer("index"), "x4"), (integer("updated"), "x5"),
                                    (integer("left"), "x13"), (integer("run"), "x15")],
                      {"remaining": "x13"}, [frame, eq(load("bins", offset, 64, "post"), param("updated")),
                                             eq(result("remaining"), sub(left, n))],
                      readonly=False, requires=[lt(index, 256), ne(n, 0), le(n, left)],
                      bounds=(9081, 9084), exits=(9037,))


def first_candidate():
    # One four-bit group per candidate. Even partial nibbles are covered.
    mask = param("mask")
    end = lit(16)
    for k in reversed(range(16)):
        end = choose(ne(band(mask, 15 << (4*k)), 0), k+1, end)
    return obligation("first_candidate", [(integer("mask"), "x9"), (integer("base"), "x0")],
                      {"next": "x0"}, [eq(result("next"), add(param("base"), end))],
                      requires=[ne(mask, 0), le(param("base"), (1 << 64) - 17)],
                      bounds=(9507, 9512), exits=(4811,))


def advance(width):
    start = {16: 11869, 32: 11894}[width]
    cur, last = param("cursor"), param("last")
    # Subtract before adding so the reference and implementation use
    # different ways to select the last legal window.
    nxt = choose(le(sub(last, cur), width), last, add(cur, width))
    return obligation(f"advance_{width}", [(integer("cursor"), "x0"), (integer("last"), "x13")],
                      {"next": "x0"}, [eq(result("next"), nxt)],
                      requires=[le(cur, last), le(last, (1 << 64) - 1 - width)],
                      bounds=(start, start+6), exits=(9516, 11861 if width == 16 else 11881))


def suffix():
    # PC 4811 saves the candidate + 1 in x9. x13 is literal + 1.
    # x14 is overwritten before use, so it can witness the argument span.
    data, n, term, cap = map(param, ("data", "size", "term", "capacity"))
    # An arbitrary byte position, held in the unused incoming x15. Only
    # the proof observes it, so the result holds for every prefix byte.
    def prefix(length):
        q = param("probe")
        return choose(lt(q, length), all_of(ne(byte("term", q), 0),
                                            eq(byte("term", q), byte("data", q))), le(length, q))
    i = sub(reg("x0"), data)
    j = sub(reg("x13"), term)
    loop = inv("matched_bytes", 0, sub(cap, j), READ_ONLY,
               eq(j, i), eq(reg("x10"), add(data, n)),
               le(i, n), lt(j, cap), prefix(i))
    at = sub(result("read"), 1)
    used, ch = result("used"), result("byte")
    ended = eq(ch, 0)
    # The byte before the advanced literal pointer is either its terminator,
    # the byte that would overrun the input, or the exact mismatch.
    result_ok = choose(ended, eq(used, at),
                       choose(eq(at, n), eq(used, at),
                              all_of(eq(used, add(at, 1)), ne(byte("data", at), ch))))
    return obligation("suffix", [(buf("data", "size"), "x0"),
                                 (integer("size"), dict(reg="x10", minus_reg="x0")),
                                 (buf("term", "capacity"), "x13"), (integer("capacity"), "x14"),
                                 (integer("probe"), "x15")],
                      {"used": dict(reg="x0", minus_param="data"),
                       "read": dict(reg="x13", minus_param="term"), "byte": "x14"},
                      [lt(at, cap), le(at, n), prefix(at), eq(ch, byte("term", at)), result_ok],
                      requires=[ne(cap, 0), le(n, 0xffffffff), le(cap, 0xffffffff),
                                eq(byte("term", sub(cap, 1)), 0)],
                      invariants=[loop], bounds=(4846, 4854), exits=(4818, 4820, 11928))


def items():
    return [run_update(True), store_bin(), run_update(False), first_candidate(), advance(16), advance(32), suffix()]
