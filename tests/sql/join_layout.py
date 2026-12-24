"""Read-only ELF, code reuse, control flow and workspace checks for SQL joins."""
import csv
from hashlib import sha256
from pathlib import Path
import re
from struct import unpack_from
import sys

import capstone
from layout import ROOT, ENTRY, TO_READER, WORDS, read_source, validate

DIR = ROOT / "engine/sql/join"
PLAN, KERNEL = 57008, 61104
HASH_END = KERNEL + 5016*4
DENSE_END = KERNEL + 5136*4
REDUCE_END = KERNEL + 5192*4
ATTRIBUTE_END = KERNEL + 5340*4
BOUNDED_END = KERNEL + 5368*4
SINGLE = "4de0bc974a0ce1ee0512e68441bd04331fee748b6222476e6bde294371e7d8ca"
GROUPED = "b14b6fb83c5a019a239db13912302e9f62e03fc1534e88afe78fd985feae6f67"
S_CHANGES = {46, 47, 48, 49, 50, 416, 442, 443, 539, *range(545, 550), 1168}
K_CHANGES = {1506, *range(2968, 2976), 2985, 2986, *range(2996, 3000),
             *range(4750, 4774), 4785, 4791, *range(4821, 4827), 4854,
             *range(4880, 4891), 4894}
DATA = {
    "s": [(64, 256), (1816, 1824)],
    "j": [(80, 160)],
    "k": [(200, 210), (424, 429), (544, 571), (624, 626), (872, 888),
          (922, 931), (989, 995), (2945, 2957), (3516, 3528), (3712, 3746), (4775, 4776)],
}


def changed(a, b):
    assert len(a) == len(b) and len(a) % 4 == 0
    return {i//4 for i in range(0, len(a), 4) if a[i:i+4] != b[i:i+4]}


def sources(raw, single, buffered):
    # Validate direct source block boundaries independently of source.sh.
    headers = {HASH_END: "header.hex", DENSE_END: "header-dense.hex", REDUCE_END: "header-reduce.hex",
               ATTRIBUTE_END: "header-attribute.hex", BOUNDED_END: "header-bounded.hex"}
    assert len(raw) in headers
    dense, reduced, grouped = len(raw) >= DENSE_END, len(raw) >= REDUCE_END, len(raw) >= ATTRIBUTE_END
    bounded = len(raw) >= BOUNDED_END
    assert sha256(single).hexdigest() == SINGLE and len(single) == PLAN
    positional = read_source(ROOT / "engine/join-by.hex")
    assert sha256(positional).hexdigest() == GROUPED
    assert raw[:176] == read_source(DIR / headers[len(raw)])
    assert raw[:96] == single[:96] and raw[112:ENTRY] == single[112:ENTRY]
    assert unpack_from("<Q", raw, 24) == (0x400000 + ENTRY,)
    assert unpack_from("<IIQQQQQQ", raw, 64) == (1, 5, 0, 0x400000, 0x400000, len(raw), len(raw), 4096)
    assert unpack_from("<IIQQQQQQ", raw, 120) == (0x6474e551, 6, 0, 0, 0, 0, 0, 16)
    assert changed(raw[ENTRY:PLAN], single[ENTRY:]) == S_CHANGES
    more = {123, 1153, 1190, 1974, 1976, 4792} if dense else set()
    if buffered:
        assert bounded
        more.add(1251)
    if reduced:
        more.add(4895)
    assert changed(raw[KERNEL:HASH_END], positional[120:]) == K_CHANGES | more
    pieces = [
        ("s", "hooks", ENTRY, [(32, 52), (416, 448), (532, 556), (1168, 1200)]),
        ("j", "plan", PLAN, [(0, 1024)]),
        ("k", "kernel", KERNEL, [(1506, 1520), (2968, 3001), (4750, 4896)]),
    ]
    if buffered:
        pieces.append(("j", "buffered", PLAN, [(776,780),(876,896),(924,928),(956,964),(1016,1024)]))
        pieces.append(("k", "buffered", KERNEL, [(1251,1253)]))
    if dense:
        pieces.append(("k", "dense", KERNEL, [(119, 128), (1968, 1980), (4789, 4804), (5016, 5120)]))
        pieces.append(("k", "empty", KERNEL, [(1150, 1159), (1187, 1191), (5120, 5136)]))
    if reduced:
        pieces.append(("k", "reduce", KERNEL, [(4893, 4896), (5016, 5047), (5136, 5192)]))
    if grouped:
        pieces.append(("k", "attribute", KERNEL, [(5016,5084), (5136,5144), (5192,5340)]))
    if bounded:
        pieces.append(("k", "bounded", KERNEL, [(5040,5047), (5200,5216), (5260,5368)]))
    for part, name, start, blocks in pieces:
        words = iter(i for a, b in blocks for i in range(a, b))
        pc = next(words)
        source = (DIR / (name + ".hex")).read_text()
        if name == "buffered":
            plan, marker, kernel = source.partition("; k1251.")
            assert marker and part in ("j", "k")
            source = plan if part == "j" else marker+kernel
        for line in source.splitlines():
            body, _, note = line.partition(";")
            if match := re.match(r" " + part + r"(\d+)\.", note):
                assert pc == int(match[1]), (part, pc, line)
            chunk = bytes.fromhex(body)
            assert not len(chunk) % 4
            for j in range(0, len(chunk), 4):
                addr = start + pc*4
                replaced = ((name == "plan" and buffered and
                             pc in {778, *range(877,892), 927, 957, *range(1018,1023)}) or
                            (name == "kernel" and dense and pc == 4792) or
                            (name == "kernel" and reduced and pc == 4895) or
                            (name == "dense" and reduced and pc in (5019,5033,5043)) or
                            (bounded and name in ("reduce","attribute") and pc in
                             (5043,5206,5261,5277,*range(5279,5284),5294,5295,5301,5304,*range(5306,5313),
                              *range(5325,5332))) or
                            (name in ("dense","reduce") and grouped and pc in (5018,5019,5045,5050,5070,5080,5137)))
                if not replaced:
                    assert raw[addr:addr+4] == chunk[j:j+4], (part, pc)
                pc = next(words, None)
        assert pc is None


def decode(raw, buffered):
    cs = capstone.Cs(capstone.CS_ARCH_ARM64, 0)
    cs.detail = True
    code, constants = {}, set()
    for name, start, end in (("s", ENTRY, PLAN), ("j", PLAN, KERNEL), ("k", KERNEL, len(raw))):
        for a, b in DATA[name]:
            constants.update(range(start + 4*a, start + 4*b, 4))
        for offset in range(start, end, 4):
            if offset not in constants:
                ins, = cs.disasm(raw[offset:offset+4], offset)
                code[offset] = ins
    calls, transfers, external = {}, {}, {}
    for pc, ins in code.items():
        op = ins.mnemonic
        assert op not in ("br", "blr", "adrp", "udf", "hvc", "smc", "brk"), pc
        if op == "adr":
            assert ins.operands[-1].imm in constants, pc
        elif op == "svc":
            prev = code[pc-4]
            assert ins.op_str == "#0" and prev.mnemonic == "mov" and prev.op_str.startswith("x8,")
            calls[pc] = prev.operands[1].imm
        elif op in ("b", "bl", "cbz", "cbnz", "tbz", "tbnz") or op.startswith("b."):
            dest = ins.operands[-1].imm
            if dest < ENTRY:
                external[(pc-ENTRY)//4] = WORDS + (dest-ENTRY)//4
            else:
                assert dest in code, (pc, op, dest)
                if (pc >= KERNEL) != (dest >= KERNEL):
                    transfers[pc] = dest
    expected_external = TO_READER.copy()
    expected_transfers = {PLAN+4*797: KERNEL+4*4776, KERNEL+4*1506: PLAN+4*896,
                          PLAN+4*965: KERNEL+4*1507, PLAN+4*1001: KERNEL+4*2192}
    if buffered:
        expected_external[(KERNEL-ENTRY)//4+1251] = 8778
        expected_transfers[PLAN+4*891] = KERNEL+4*2188
    assert external == expected_external
    assert transfers == expected_transfers
    assert {p: v for p, v in calls.items() if PLAN <= p < KERNEL} == {
        PLAN+4*751: 215, PLAN+4*756: 215}
    assert set(calls.values()) == {56, 57, 62, 64, 93, 215, 220, 222, 233, 260}
    return code


def workspace(code, buffered):
    def imm(index, base=PLAN):
        arg = code[base + 4*index].operands[-1]
        return arg.imm << arg.shift.value

    with (DIR / "memory.csv").open() as src:
        rows = list(csv.DictReader(src))
    tokens, text = 8192, 128 << 10
    sizes = dict(context=256, selectors=32, dense=40, spans=7*16, binding=48, dimension=768,
                 tokens=tokens*16, text=text+tokens, using=text, temporary=text+tokens*8,
                 pending=8, rows=64*1024, unquoted=tokens*16, fact_filter=text+tokens*8,
                 dimension_filter=text+tokens*8)
    starts = dict(context=0, selectors=imm(260), dense=288, spans=imm(902), binding=0x2d0,
                  dimension=imm(232), tokens=imm(49, ENTRY), text=imm(258, ENTRY),
                  using=imm(324), temporary=imm(547), rows=imm(926), pending=2040,
                  unquoted=imm(49, ENTRY)+imm(64), fact_filter=imm(561), dimension_filter=imm(562))
    assert len(rows) == len(starts) and {r["region"] for r in rows} == sizes.keys() == starts.keys()
    assert imm(64) == imm(23) and imm(10, ENTRY) == 2 << 20
    end = 0
    for row in rows:
        lo, hi, name = int(row["offset"]), int(row["end"]), row["region"]
        assert end <= lo == starts[name] and lo+sizes[name] <= hi <= 2 << 20, (row, starts[name])
        end = hi
    assert imm(368) == 32 and imm(899) == 1024 and imm(922) == 7*16
    if buffered:
        # Append only complete rows. At most 32 copies of a 1024-byte
        # numeric record (including its delimiter) can follow the prefix.
        assert imm(882) == 32768 and imm(882)-1+imm(368)*imm(899) < sizes["rows"]
        for index in (877,888,890):
            mem = code[PLAN+4*index].operands[1].mem
            assert mem.disp == starts["pending"] and code[PLAN+4*index].reg_name(mem.base) == "x9"
        for index, dest in ((778,1018),(879,928),(881,888),(883,888),(886,888),
                            (887,890),(889,964),(927,877),(957,880),(1022,779)):
            assert code[PLAN+4*index].operands[-1].imm == PLAN+4*dest
        for index,expected in {878:"add x12, x11, x12",882:"cmp x2, #8, lsl #12",
                               884:"cmp x20, #1",885:"ccmp x10, #1, #4, ne",
                               1018:"ldr x0, [x21, #0xb8]",1019:"mov x1, #0x235e",
                               1020:"cmp x11, #0x10",1021:"csel x0, x1, x0, ls"}.items():
            i = code[PLAN+4*index]
            assert i.mnemonic+" "+i.op_str == expected, index
    assert imm(758) == 65536 and imm(788)*16 == 1024+80
    for count in (1, 2, 65534, 65535):
        argc = count + imm(760)
        allocation = 16*((argc+imm(761))//2)
        assert 0 <= allocation-(imm(781)+8*(count+1)) <= 8
    for base, checks in (
        (ENTRY, {46: "ldr x9, [x19, #0x10]", 545: "ldr x1, [x19, #0x2f8]"}),
        (PLAN, {65: "strb w15, [x13]", 220: "add x2, sp, #0x28", 233: "str x25, [x19]",
                370: "strb w25, [x22, x23]", 546: "add x22, x19, #0xe0",
                564: "stp x0, x28, [x24, #8]", 764: "sub x2, x2, x1, lsl #4",
                767: "stp x0, x1, [sp]", 780: "str x19, [sp, #0x50]",
                786: "str xzr, [x9]", 789: "stp xzr, xzr, [x1, #-0x10]!",
                808: "str x20, [x19, #0x2f8]", 812: "str xzr, [x19, #0x2f8]",
                815: "str x20, [x19, #0x2f8]", 817: "str xzr, [x19, #0x2f8]",
                896: "ldr x9, [sp, #0x430]", 897: "ldr x10, [x9, #0x2d0]",
                904: "ldr x6, [x9, #0x98]", 917: "stp x5, x8, [x7]"}),
        (KERNEL, {888: "sub sp, sp, #0x400", 1327: "add sp, sp, #0x470",
                  1950: "mov x13, #-1", 2963: "mov x13, #-1",
                  2163: "cmp x20, x25", 2164: "csel x20, x20, x25, lo",
                  2968: "ldr x10, [sp, #0x430]", 2971: "mov x1, #0x10100000",
                  2974: "mov x1, #0x8000", 2996: "ldr x15, [sp, #0x430]",
                  4754: "ldr x11, [sp, #0x430]", 4762: "ldr x1, [sp, #0x430]",
                  4781: "sub sp, sp, #0x50", 4795: "stp x9, x22, [sp]",
                  4821: "ldr x17, [sp, #0x430]", 4824: "str x3, [x1, #0x38]",
                  4830: "umulh x5, x0, x4", 4833: "adds x7, x7, x0",
                  4885: "ldr x1, [sp, #0x458]", 4888: "ldr x6, [sp, #0x58]",
                  4890: "csel x6, x6, x2, ne", 4912: "cmp x5, #0x100, lsl #12"}),
    ):
        for index, expected in checks.items():
            i = code[base+index*4]
            assert i.mnemonic+" "+i.op_str == expected, (base, index, i.op_str)
    # Entry SP - 80 - 1024 + 1136 = entry SP + 32. The new fact
    # frame starts 1024 bytes below that. Its mode is entry SP + 80.
    assert 0x470-0x50-2*0x400+0x430 == 0x50
    assert 0x458-0x50-0x400 == 8
    if HASH_END in code:
        assert 0x4a0-0x50-0x400 == 0x50
        fallback = 5172 if DENSE_END in code else 1324
        grouped = REDUCE_END in code
        bounded = ATTRIBUTE_END in code
        for site, dest in [(123,5064), (1153,5120), (1190,5128), (1974,5047), (1976,5076), (4792,5016),
                           (5019,5192 if grouped else fallback), (5021,1324), (5033,fallback),
                           (5043,5340 if bounded else fallback),
                           (5048,1323), (5051,1312), (5053,5059), (5063,4802), (5069,4875),
                           (5072,2025), (5075,2004), (5078,4683), (5079,1936), (5116,2038),
                           (5120,1076), (5121,1076), (5122,1076), (5124,1154), (5129,2640),
                           (5133,1076), (5134,1241)]:
            assert code[KERNEL+site*4].operands[-1].imm == KERNEL+4*dest, site
        for site, expected in {
            5016: "ldr x11, [sp, #0x4a0]", 5017: "str xzr, [x11, #0x120]",
            5020: "ldr x12, [sp, #0x380]", 5022: "mov x13, #0x1100000",
            5044: "stp x12, x14, [x11, #0x120]", (5202 if grouped else 5045): "str x15, [x11, #0x130]",
            5049: "ldr x1, [sp, #0x430]", (5262 if grouped else 5050): "ldr x2, [x1, #0x120]",
            5052: "ldr x2, [x10, #8]", 5054: "ldr x2, [x1, #0x130]",
            5055: "str x2, [x10, #0x38]",
            5058: "stp x1, x2, [x10, #0x28]", 5059: "mov x2, #0x1100000",
            5060: "str x10, [x10, x2]", 5062: "str x2, [sp, #0x380]",
            5065: "ldp x2, x3, [x17, #0x120]", 5077: "ldp x17, x3, [x17, #0x120]",
            5093: "str w4, [x13], #4", 5104: "str w4, [x13], #4", 5115: "str x1, [x30, #8]",
            5123: "mov x9, x20", 5128: "ldr x9, [sp, #0x18]", 5130: "ldr x9, [sp, #0x138]",
            5131: "ldr x10, [sp, #0x178]",
        }.items():
            i = code[KERNEL+site*4]
            assert i.mnemonic+" "+i.op_str == expected, (site, i.op_str)
    if DENSE_END in code:
        for site, dest in [(4895,5136), (5138,2061), (5145,5152), (5150,5153), (5166,5144),
                           (5170,2090), (5173,1324), (5175,1324), (5179,1324), (5182,1324),
                           (5184,1324), (5188,1324)]:
            assert code[KERNEL+site*4].operands[-1].imm == KERNEL+4*dest, site
        for site, expected in {
            5137:"ldr x2, [x2, #0x130]" if grouped else "ldr x2, [x2, #0x120]", 5139:"add x30, x30, #1",
            5140:"ldp x1, x4, [x30, #0x10]", 5141:"ldp x5, x10, [x30, #0x20]",
            5142:"ldr x15, [x30, #0x30]", 5144:"ldr w2, [x3], #4",
            5149:"and x2, x2, x14", 5167:"stp x1, x4, [x30, #0x10]",
            5168:"stp x5, x10, [x30, #0x20]", 5169:"str x15, [x30, #0x30]",
            5172:"ldr x12, [x11, #0xb8]", 5174:"ldr x12, [x11, #0xd8]",
            5176:"ldr x12, [sp, #0x270]", 5177:"add x13, sp, #0x290",
            5180:"ldr x12, [sp, #0x288]", 5185:"ldp x12, x13, [x11, #0xc8]",
            5186:"str x12, [sp, #0x488]", 5187:"str x13, [sp, #0x490]",
        }.items():
            i = code[KERNEL+site*4]
            assert i.mnemonic+" "+i.op_str == expected, (site, i.op_str)
        assert [x-0x450 for x in (0x488, 0x490)] == [7*8, 8*8]
    if REDUCE_END in code:
        for site, dest in [(5018,5317), (5045,5200), (5050,5260), (5070,5276), (5080,5284),
                           (5193,1324), (5198,5172), (5199,5022), (5203,1324), (5205,4774),
                           (5221,4774), (5223,5237), (5229,5240), (5231,5252), (5236,5228),
                           (5238,5252), (5241,4774), (5247,5250), (5256,5216), (5259,1324),
                           (5261,5360 if bounded else 5264), (5263,5051), (5265,4802), (5273,5270), (5274,4802),
                           (5277,5364 if bounded else 5282), (5282 if bounded else 5281,5071),
                           (5288,5081), (5292,5320), (5293,5296), (5301,5294 if bounded else 5312),
                           (5304,5294 if bounded else 5312), (5315,5296), (5316,2038), (5319,5019), (5323,5332),
                           (5335,5320), (5336,2038)]:
            assert code[KERNEL+site*4].operands[-1].imm == KERNEL+4*dest, site
        # Never alias the immutable build, interning hash, direct lookup,
        # NULL slot, key list or attribute records within the 48 MiB tail.
        n = imm(2018, KERNEL)
        assert n == 131072 and imm(4912, KERNEL) == 1048576
        assert imm(5211, KERNEL) == 2*n*16 and imm(5212, KERNEL) == 2*imm(5211, KERNEL)
        assert imm(5212, KERNEL)+n*4 <= imm(1998, KERNEL) == 16<<20
        assert imm(1998, KERNEL)+64 <= imm(2020, KERNEL) == 17<<20
        assert imm(2020, KERNEL)+n*8 <= imm(5194, KERNEL) == 20<<20
        assert imm(5194, KERNEL)+16+16*imm(4912, KERNEL) <= 48<<20
        assert n*64 <= imm(1998, KERNEL)
        for site, expected in {
            5216:"ldp x1, x2, [x8], #0x10", 5218:"ldr x3, [x22, x3]",
            5226:"and x5, x5, #0x3ffff", 5234:"and x5, x5, #0x3fffff",
            5245:"stp x1, x2, [x9], #0x10", 5254:"str w6, [x16, x3, lsl #2]",
            5258:"stp x16, x10, [x11, #0x138]", 5260:"ldp x2, x3, [x1, #0x138]",
            5264:"ldr x2, [sp, #0x380]", 5266:"str x3, [sp, #0x380]",
            5270:"stp x4, x1, [x2, #0x28]", 5278:"ldr w2, [x2, x1, lsl #2]",
            5305:"ldr w4, [x1, x2, lsl #2]", (5310 if bounded else 5309):"stur x15, [x2, #7]",
            5317:"stp xzr, xzr, [x11, #0x130]", 5324:"ldr w4, [x1, x2, lsl #2]",
            (5329 if bounded else 5328):"stur x15, [x2, #7]",
        }.items():
            i = code[KERNEL+site*4]
            assert i.mnemonic+" "+i.op_str == expected, (site, i.op_str)
    if ATTRIBUTE_END in code:
        assert imm(5341, KERNEL) == 131072
        # Check the sense and width of each guard as well as its target.
        # An inverted condition can jump to exactly the same destination.
        for site, op in {5043:"b.ne", 5069:"b.hs", 5221:"b.hs", 5304:"b.hs",
                         5323:"b.hs", 5342:"b.hi", 5355:"b.hs"}.items():
            assert code[KERNEL+4*site].mnemonic == op, site
        for site, reg in {5279:"w2", 5306:"w4", 5325:"w4", 5340:"x16"}.items():
            i = code[KERNEL+4*site]
            assert i.mnemonic=="cbz" and i.op_str.split(",")[0]==reg, site
        for site, dest in [(5279,4875),(5295,5313),(5306,5313),(5325,5333),(5340,5172),
                           (5342,5172),(5345,5204),(5355,4774),(5358,5351),(5359,1324),
                           (5361,5052),(5362,5264),(5365,5071)]:
            assert code[KERNEL+site*4].operands[-1].imm == KERNEL+4*dest, site
        for site, expected in {
            5042:"cmp x16, x12", 5067:"sub x1, x15, x3", 5068:"cmp x1, x2",
            5206:"mov x17, x16", 5219:"sub x3, x3, x14", 5220:"cmp x3, x17",
            5302:"sub x2, x15, x3", 5303:"cmp x2, x17",
            5321:"sub x2, x15, x3", 5322:"cmp x2, x17",
            5341:"cmp x16, #0x20, lsl #12", 5343:"stp x16, x14, [x11, #0x120]",
            5347:"add x16, x22, #0x800, lsl #12", 5348:"stp x15, x16, [x11, #0x130]",
            5349:"sub x13, x13, x12, lsl #3", 5350:"mov w6, #1",
            5354:"cmp x3, x17",
            5356:"str w6, [x16, x3, lsl #2]", 5360:"ldr x2, [x1, #0x130]",
        }.items():
            i = code[KERNEL+site*4]
            assert i.mnemonic+" "+i.op_str == expected, (site, i.op_str)


def check(path):
    raw = path.read_bytes()
    buffered = raw[PLAN+4*778:PLAN+4*779] == bytes.fromhex("f0000014")
    sources(raw, (ROOT / ".build/zeroduck-sql").read_bytes(), buffered)
    validate(path, table=True, sql=True)
    validate(path, compact_join=True, embedded_join=KERNEL)
    code = decode(raw, buffered)
    workspace(code, buffered)
    print(f"Joined SQL {len(raw)} bytes, {len(code)} decoded frontend and join instructions, "
          f"15 disjoint workspace regions. SHA-256 {sha256(raw).hexdigest()}")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    check(Path(sys.argv[1]))
