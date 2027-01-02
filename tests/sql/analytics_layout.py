"""Audit only. No code generation and no claim of whole-program proof."""

import re
import subprocess
import sys
from pathlib import Path
from struct import unpack_from

from capstone import CS_ARCH_ARM64, CS_GRP_CALL, CS_GRP_JUMP, Cs
from capstone.arm64_const import ARM64_OP_IMM
from qa_native import verify
from qa_wire import ACTIVE_FIELDS, DISCOVERY, MAX_ITEMS, NAME_BYTES, ROW_BYTES, SCALAR_BYTES, STATEMENT_BYTES, field_bytes

MIB = 1 << 20


def imm(pc, arg=-1):
    value = code[pc].operands[arg]
    assert value.type == ARM64_OP_IMM, (pc, code[pc].op_str)
    return value.imm << value.shift.value

if not __debug__:
    raise RuntimeError("assertions required")
base = Path(sys.argv[1])
verify(base)
arm = Cs(CS_ARCH_ARM64, 0)
arm.detail = True


def body(src):
    return bytes.fromhex(" ".join(line.split(";", 1)[0] for line in src.splitlines()))


# Reader instruction numbers, exclusive end, executor instruction number.
DECODER = ((3176, 3762, 2588), (3766, 4010, 3178), (4623, 4635, 3422),
           (4068, 4196, 3434), (4259, 4332, 3562))
INLINE = set(range(3516, 3528)) | set(range(3712, 3746))
RELOCATE = {i: at + i - lo for lo, hi, at in DECODER for i in range(lo, hi)}


def check_decoder(words, code):
    """Every constant, register and control transfer comes from the direct reader."""
    original = body(subprocess.check_output(["bash", "engine/sql/join/source.sh", "--text"], text=True))[176:]
    locations = {**RELOCATE, 73: 16}  # bad input goes to exit(2)
    assert len(set(RELOCATE.values())) == len(RELOCATE) == 1043
    for src, dst in RELOCATE.items():
        a, b = original[4 * src:4 * src + 4], words[4 * dst:4 * dst + 4]
        if src in INLINE:
            assert a == b and dst not in code
            continue
        (before,) = arm.disasm(a, src * 4)
        after = code[dst]
        if before.group(CS_GRP_CALL) or before.group(CS_GRP_JUMP) or before.mnemonic == "adr":
            assert before.mnemonic == after.mnemonic
            assert before.op_str.rsplit("#", 1)[0] == after.op_str.rsplit("#", 1)[0]
            target = before.operands[-1].imm
            assert target % 4 == 0 and after.operands[-1].imm == 4 * locations[target // 4], (src, dst, before, after)
        else:
            assert a == b
        if before.mnemonic not in ("b", "ret"):
            assert RELOCATE[src + 1] == dst + 1 and dst + 1 in code
    # Decoder inputs must pass the width, input extent and heap bounds checks.
    assert code[501].op_str == "x4, #2" and code[502].mnemonic == "b.hi"
    assert code[508].operands[0].imm == 440 * 4
    assert code[513].operands[0].imm == 432 * 4
    assert code[515].mnemonic == "bl" and code[515].operands[0].imm == 3174 * 4
    assert code[3174].op_str == "x4, #1" and code[3175].mnemonic == "b.ne"
    assert code[3175].operands[0].imm == 2588 * 4
    assert code[3176].mnemonic == "b" and code[3176].operands[0].imm == 170 * 4


def check_keys(code):
    """Pin the arena layout, slot widths and nonlocal representation changes."""
    mib = 1 << 20
    codes = code[593].operands[1].imm
    labels = code[3692].operands[1].imm
    buckets = code[3690].operands[1].imm
    memo = code[3643].operands[1].imm
    assert code[596].operands[1].imm == codes == 105 * mib
    assert codes + mib * 4 == labels == code[3759].operands[1].imm
    cap = code[3713].operands[1]
    limit = cap.imm << cap.shift.value
    slots = code[3696].operands[2].imm + 1
    assert 32768 == limit == slots // 2
    assert labels + limit * 64 == buckets
    assert buckets + slots * 4 <= memo
    assert code[3642].op_str == "x4, x0, #2, #0xe"
    assert code[3645].op_str == "x6, x6, x4, lsl #5"
    assert memo + (1 << 14) * 32 == code[3949].operands[1].imm == 112 * mib
    assert code[3697].op_str == "w1, [x10, x3, lsl #2]"
    assert code[3717].op_str == "w1, [x10, x3, lsl #2]"
    for pc in (3699, 3718, 3773):
        assert code[pc].mnemonic == "add" and code[pc].operands[2].shift.value == 6
    # Dictionary ID comes from a checked physical code. One generation per
    # complete frame. Cache hit requires the full address and the generation.
    assert code[609].op_str == "x2, x16"
    assert code[629].op_str == "x0, x0, #1"
    assert all(code[pc].operands[1].mem.disp == 120 for pc in (628, 630, 3646))
    assert code[3648].op_str == "x0, x4" and code[3650].op_str == "x7, x5"
    assert code[1197].op_str == "x3, #0x39" and code[3767].op_str == "x9, #0x40"
    # One mode byte per output key. Positions start at one.
    assert code[3640].op_str == "x4, x18, #0x200, lsl #12"
    assert code[3844].op_str == code[3856].op_str == "w5, [x4, x24]"
    assert imm(3640) + MAX_ITEMS < imm(475)
    for pc, kind, dest in (
        (444, "cbz", 333), (455, "b", 3672), (536, "b", 3677), (610, "b.hs", 332),
        (631, "b", 444), (843, "b", 3635), (983, "b", 3792), (1000, "b", 3820),
        (1007, "b.ne", 1012), (1010, "b.lo", 1001), (1011, "b", 1016),
        (1198, "b.hi", 4080), (1199, "b", 3736), (1205, "bl", 3752), (1399, "bl", 3752),
        (3649, "b.ne", 3656), (3651, "b.ne", 3656), (3714, "b.hs", 3733),
        (3678, "b.hi", 517), (3679, "b", 3836),
        (3770, "cbz", 900), (3772, "b.hi", 900), (3837, "b.hi", 517), (3846, "tbz", 3642),
        (642, "b", 3872), (3873, "b.lo", 3880), (3880, "cbz", 649), (3885, "b", 650),
        (3889, "cbnz", 3748), (3892, "b.eq", 3748), (3893, "b", 3740),
        (732, "b.eq", 3896), (3897, "b.ne", 740), (3902, "b.ne", 3914),
        (3906, "b.hi", 3917), (3913, "b.eq", 701), (3915, "b.ne", 3900),
        (3916, "b", 2240), (3919, "bl", 3872), (3921, "b.eq", 701), (3922, "b", 3914),
    ):
        assert code[pc].mnemonic == kind and code[pc].operands[-1].imm == 4 * dest, pc


for name, size, syscalls in [
    ("bind", 9936, [7, 14, 22, 42, 46, 52]),
    ("route", 752, [7, 14, 99, 122]),
    ("exec", 19440, [8, 18, 26, 50, 105, 1278, 1310, 2394, 4199, 4356, 4389, 4546]),
]:
    src = (subprocess.check_output(["bash", "engine/sql/analytics/executor-source.sh"], text=True)
           if name == "exec" else Path(f"engine/sql/analytics/{name}.hex").read_text())
    raw = (base / f"qa-{name}").read_bytes()
    assert body(src) == raw and len(raw) == size
    n = -44
    for line in src.splitlines():
        if m := re.match(r"; @(\d+)\b", line):
            assert n == int(m[1]), (name, n, line)
        n += len(body(line)) // 4
    assert raw[:7] == b"\x7fELF\x02\x01\x01"
    assert unpack_from("<HHIQQ", raw, 16) == (2, 183, 1, 0x4000B0, 64)
    assert unpack_from("<II6Q", raw, 64) == (1, 5, 0, 0x400000, 0x400000, size, size, 4096)
    assert unpack_from("<II6Q", raw, 120) == (0x6474E551, 6, 0, 0, 0, 0, 0, 16)
    words = raw[176:]
    code = {}
    excluded = {RELOCATE[d] for d in INLINE} if name == "exec" else set()
    for i in range(n):
        if i in excluded:
            continue
        if name == "bind" and (
            64 <= i < 168 or 996 <= i < 1008 or 1080 <= i < 1088 or 1588 <= i < 1604
            or 2132 <= i < 2140
        ):
            continue
        (ins,) = arm.disasm(words[i * 4 : i * 4 + 4], i * 4)
        assert ins.size == 4
        code[i] = ins
    for pc, ins in code.items():
        if ins.group(CS_GRP_CALL) or ins.group(CS_GRP_JUMP):
            dst = ins.operands[-1]
            assert (
                dst.type == ARM64_OP_IMM
                and not dst.imm % 4
                and dst.imm // 4 in code
                and dst.imm // 4 != pc
            ), (pc, ins)
    assert [pc for pc, ins in code.items() if ins.mnemonic == "svc"] == syscalls
    if name == "bind":
        for pc, dst in ((626,492),(627,492),(630,632),(1393,2232),(1394,2232),
                        (1395,2232),(1397,2232),(2233,2236),(2236,636)):
            assert code[pc].operands[-1].imm == dst * 4, (pc, code[pc].op_str)
        assert imm(520) == MAX_ITEMS == 32768 and imm(1) == 20*MIB
        assert code[2280].operands[1].imm == 12 and 256 + 12 * 64 == 1024
        # A full packet, lexer output, CASE scratch, aliases and plan
        # serialization must all fit at once. Check the actual instructions.
        assert imm(29) == imm(2248) == 960 << 10
        for pc in (892, 1300, 1918):
            assert imm(pc) == imm(29) + SCALAR_BYTES <= 2*MIB
        for pc in (168,359,551,692,2116,2396,2404):
            assert imm(pc) == 2*MIB
        assert imm(2296) == imm(2404) + 4096 and imm(2288) == imm(2404) + 20480
        assert imm(2288) + imm(2373) <= imm(25)
        assert imm(25) + 2*STATEMENT_BYTES <= imm(28)
        assert imm(28) + 2048 + imm(1781)*16 <= imm(2274) == 7*MIB
        assert imm(2274) + MAX_ITEMS*8 <= imm(2274)+imm(177)
        assert imm(177) == imm(383) == imm(2347) == MAX_ITEMS*8
        assert imm(2435) == field_bytes(ACTIVE_FIELDS) == 9*4096
        assert imm(177)+imm(2435) == imm(896) and imm(896)+imm(2435) == imm(2329)
        assert imm(2274) + imm(2329) + imm(2435) < imm(519)
        assert all(imm(i) == 8*MIB for i in (519,675,1409,2278))
        assert imm(519)+MAX_ITEMS*64 == imm(1432) == imm(1436) == imm(2178)
        assert imm(1432)+MAX_ITEMS*64 == imm(715) == imm(848) == imm(2186)
        assert imm(715)+MAX_ITEMS*16 + MIB <= imm(2272) == imm(2416) == 14*MIB
        assert imm(2174) == imm(2416) + 8192
        assert imm(2174) + MAX_ITEMS*(64+64+16) + SCALAR_BYTES + 3*imm(2435) <= imm(1)
        for pc, dst in ((20,2240),(30,2272),(1514,2264),(2191,2248),
                        (2243,40),(2244,2288),(2246,21),(2259,2196),(2261,2192),
                        (2265,203),(2270,1515),(2275,2304),(2260,2276),(2285,2196),(2287,2192),
                        (2293,40),(2299,2377),(2308,2384),(2286,2344),(2349,2428),(2353,2192),
                        (10,2404),(2406,11),(2291,2408),(2411,40),(2413,2292),(2192,2416),
                        (2419,2336),(2423,2196),(2425,50),(2434,2196),(2437,2432),(2439,2352),
                        (2378,2369),(2375,12),(2374,40),(2387,40),(2388,168),(2367,896),(2368,40),
                        (367,2392),(697,2392),(2156,2392),(2399,40),(2402,40),(2403,192),
                        (2141,2356),(2357,40),(2358,2144),(376,2328),(2332,381)):
            assert code[pc].operands[-1].imm == dst * 4, (pc, code[pc].op_str)
        assert all(code[pc].operands[1].imm == 1024 for pc in (1268,1492,1657,1761))
        # Private binder exits. A capacity stop emits no partial plan.
        for rc, exit_pc, branches in (
            (3, 201, [521]), (4, 203, [745,1453,2265]), (5, 205, [707,712,1540]),
            (6, 35, [1269,1493,1658,1762]), (7, 37, [726,1303,1775,1795,1819,1921]),
            (8, 2218, [2208,2214,2224,2226,2227,2229]),
        ):
            assert code[exit_pc].mnemonic == "mov" and code[exit_pc].operands[1].imm == rc
            assert code[exit_pc+1].mnemonic == "b" and code[exit_pc+1].operands[0].imm == 41*4
            for test in branches:
                assert code[test].operands[-1].imm == exit_pc*4, (test,code[test].op_str)
        assert code[2242].operands[1].imm << 12 == 49152
        assert imm(171) == imm(2292) == ACTIVE_FIELDS
        assert code[2409].mnemonic == "nop"
        assert imm(2410) == NAME_BYTES == 3 * STATEMENT_BYTES
        assert imm(2410) + ACTIVE_FIELDS * 64 + imm(2242) == imm(2373)
        assert all(code[pc].operands[1].imm == 4 for pc in (2205, 2213, 2221))
        assert imm(2431) == 3
        assert 8192 <= code[2306].operands[1].mem.disp < imm(29)
        assert code[2254].operands[1].imm + 3072 == 8112
        assert imm(1781) * 16 == MAX_ITEMS * 64
        assert all(imm(i) == MAX_ITEMS for i in (706, 711, 1539, 744, 1452, 2264))
        for pc, target in ((48,2172),(1913,1910),(2182,2196),(2190,2196),(2193,50)):
            assert code[pc].operands[-1].imm == target * 4
        assert code[844].operands[1].imm == 16 and code[845].operands[0].imm == 868 * 4
        assert code[845].mnemonic == "b.hi" and code[846].mnemonic == "str"
        for pc, dest in ((755,2204),(1577,2212),(1625,2220),(2209,1532),(2231,1283)):
            assert code[pc].operands[-1].imm == 4 * dest
    if name == "exec":
        assert imm(4466) == SCALAR_BYTES and 0xf0000 + SCALAR_BYTES < 2*MIB
        assert code[4470].operands[2].imm << 12 == 0xf0000
        assert code[4471].operands[1].imm + 3072 == 8112
        assert code[2195].op_str == code[2336].op_str == "x17, x18, #0xf80, lsl #12"
        for pc, dest in ((585,4292),(1927,4264),(1949,4268),(4265,1930),(4269,1952),
                         (4264,4708),(4273,4716),(4709,4265),(4713,1942),(4717,4280),(4719,4286),
                         (4271,332),(4281,332),(4287,332),(4294,332),(4302,619)):
            assert code[pc].operands[-1].imm == 4 * dest
        assert imm(4233) == imm(4247) == imm(4493) == MAX_ITEMS
        assert imm(759) == imm(2196) == imm(4236) == 12*MIB
        assert imm(2238) == imm(4250) == imm(759) + MAX_ITEMS*64
        assert imm(2238) + MAX_ITEMS*16 == imm(1981)
        for pc, target in ((63,4232),(2199,2208),(2230,2198),(2231,4481),(4234,900),(4240,24),
                           (4244,948),(4248,900),(4254,24),(4258,948),(4260,4464),(4465,4479),(4467,900),
                           (4469,900),(4473,4477),(4475,948),(4476,4479),(4478,24),
                           (4480,64),(4484,900),(4487,2232)):
            assert code[pc].operands[-1].imm == target * 4
        check_decoder(words, code)
        check_keys(code)
        assert code[1964].op_str == "x14, #0x20" and code[1965].mnemonic == "b.ne"
        assert code[1966].mnemonic == "b" and code[1966].operands[0].imm == 385 * 4
        assert code[400].mnemonic == "cbz" and code[400].operands[-1].imm == 403 * 4
        snappy = subprocess.check_output(["bash", "engine/index/snappy-source.sh"], text=True)
        assert words[156 * 4 : 309 * 4] == body(snappy)[176 + 156 * 4 :]
        assert imm(2) == 162*MIB and imm(3975) == 144*MIB
        assert code[4339].operands[1].imm == code[3992].operands[1].imm == 113 << 20
        assert code[3949].operands[1].imm + 65536 * 8 <= code[4339].operands[1].imm
        assert code[4337].operands[-1].mem.disp == 432
        assert code[4345].operands[-1].mem.disp + 8 <= 512
        assert code[4355].op_str == "x8, #0xde" and code[4388].op_str == "x8, #0x2f"
        assert code[4367].op_str == "x4, [x20, #0x18]"
        assert code[4368].op_str == "x5, [x20, #0x68]"
        assert code[4380].op_str == "x4, [x20, #0x18]"
        assert code[4064].operands[1].imm == code[4099].operands[1].imm == 29 << 20
        assert code[4060].operands[1].imm + code[4064].operands[1].imm == 93 << 20
        assert imm(12) == 146*MIB and imm(12) + 16*MIB == imm(2)
        assert code[47].mnemonic == code[138].mnemonic == "sub"
        assert imm(47) == imm(138) == imm(12)-imm(3975) == ROW_BYTES
        assert imm(4496) == 12 and imm(3640) == 64*MAX_ITEMS
        assert all(imm(i) == 149*MIB for i in (956,977,1038,1206))
        assert imm(12) + imm(821) == imm(956)+MIB
        for pc, offset in ((821,4),(872,4),(921,4),(1421,6),(1453,6),
                           (3997,8),(4003,10),(4036,8),(1274,8),(1363,8),(4610,8),(4635,8)):
            assert "x18," in code[pc].op_str and imm(pc) == offset*MIB, pc
        # Rows, emitted text records and one whole run buffer share
        # space only in mutually exclusive phases. The 16 MiB resident
        # table budget and the 16 MiB spill cursor budget are unchanged.
        assert imm(821)+ROW_BYTES == imm(1421) and imm(1421)+ROW_BYTES == imm(3997)
        assert imm(3997)+ROW_BYTES == imm(4003) and imm(4003)+ROW_BYTES == imm(759)
        assert imm(1890) == imm(1917) == imm(4152) == imm(4155) == imm(4792) == imm(4797)
        for pc in (827,1074,1147,1520,1628,1895,2068):
            assert code[pc].op_str.endswith(", x18"), pc
        assert code[4083].op_str == "x5, x18, #0x30"
        assert code[2594].op_str.startswith("x17, x18,") and code[2692].op_str == code[2594].op_str
        for pc, dst in ((4479,4488),(4492,900),(4494,900),(4495,900),(4498,4504),
                        (4501,948),(4502,4506),(4505,24),(4507,64),(78,4508),
                        (4511,900),(4513,79)):
            assert code[pc].operands[-1].imm == dst * 4, (pc, code[pc].op_str)
        for pc, target in ((82,3924),(320,4124),(839,3928),(889,3992),
                           (1130,4040),(1163,4128),(1202,4112),(1405,3992),
                           (1517,3992),(1650,4128),(1862,4144),(2563,3992),
                           (3953,3972),(3977,4412),(4042,1131),(4045,4052),
                           (4026,4032),(4027,4800),(4028,4012),(4035,4808),
                           (4805,120),(4813,4811),(4814,4800),(4815,4036),
                           (3924,4336),(4338,4400),(4340,3925),(4348,4456),(4349,4360),
                           (4351,4456),(4357,4456),(4364,4456),(4366,4392),
                           (4372,4456),(4390,4456),(4410,4339),(4415,4344),(4419,3978),
                           (1712,4420),(1717,4424),(1766,4420),(4421,4423),
                           (4426,4444),(4428,4430),(4431,4344),(4434,4443),(4439,4436),
                           (4448,4452),(4450,1718),(4453,4344),(4455,1721),(4458,3936),(4460,17),
                           (4047,1131),(4048,4076),(4053,900),(4057,900),
                           (4062,900),(4077,900),(4096,4116),(4102,3940)):
            assert code[pc].operands[-1].imm == target * 4, (pc, target, code[pc].op_str)
        assert code[0].op_str == "sp, sp, #0x230"
        assert code[4412].operands[1].mem.disp + 8 == 560
        for pc, start in ((4413,432), (4430,520), (4452,488)):
            assert code[pc].operands[2].imm == start
        assert code[4424].operands[1].imm == 32768
        assert 256 * 1024 + 32768 * 8 == 512 * 1024
        assert (code[4447].operands[1].imm << 12) + code[4449].operands[1].imm == 20 << 20
        # Largest possible key/measure state, hash table and sort arrays.
        assert code[4509].operands[1].imm == 16 << 20
        assert imm(66) == ROW_BYTES == 2*MIB
        assert 8 * ROW_BYTES == 16 << 20
        assert 2 * 32768 * 4 + 2 * 32768 * 8 <= 1 << 20
        assert (4 * 64 + 8 * 32) * 4096 == 2 << 20
        assert 256 * 65536 <= 64 << 20
        # Cursor ring wraps only when the EOF path rebuilds the cursor
        # table from the full file. At most 64 new runs in dead vectors.
        assert code[1332].op_str == "x6, x0, #0xff"
        assert code[1345].op_str == "x1, x1, x6, lsl #5"
        assert imm(4763) == 256 and imm(4765) == 8
        assert imm(4763)*imm(4748) == imm(4765)*ROW_BYTES == 16*MIB
        assert code[1301].op_str == "x5, x22, x6, x5"
        assert imm(4748) == imm(4756) == imm(4761) == imm(4769) == imm(4777) == imm(4785) == 65536
        assert code[4182].operands[1].imm + code[4179].operands[1].imm == 93 << 20
        assert code[4189].operands[1].imm == 32768
        assert code[4179].operands[1].imm // (32 * 32768) == 64
        assert code[4198].op_str == "x8, #0x43"
        assert code[4516].operands[1].imm == 16 << 20
        assert code[4517].op_str == "x3, x3, x0"
        assert code[4519].op_str == "x2, x2, x3, lo"
        assert code[4545].op_str == "x8, #0x44"  # pwrite64, never extend the input cursor
        assert imm(4763) == 1 << code[4771].operands[1].shift.value
        assert imm(4765) == 1 << code[4773].operands[1].shift.value
        assert imm(4780) == 1 << imm(4787) == 16
        assert imm(4778) == 1 << imm(4789) == 8
        assert code[4565].op_str == "x4, [x20, #0x68]"
        assert code[4613].op_str == "x28, x28, x2"
        for pc, target in ((1447,4176),(4177,1448),(4190,4516),(4201,900),
                           (4205,4197),(4207,1204),(4214,948),(4227,4186),(4228,1453),
                           (4221,4524),(4521,4191),(4527,4532),(4529,4222),(4538,4544),
                           (4540,4224),(4548,902),(4564,902),(4594,1448),(4596,1288),
                           (4603,1456),(4615,948),(4616,1496),(4620,1504),(4632,4641),
                           (1474,4620),(1475,4604),(4637,4544),(1342,902),(45,58),
                           (1293,4748),(4752,1294),(1362,4756),(4759,1363),(4176,4760),
                           (4762,4765),(4764,4177),(4766,4177),(4558,4768),(4770,4773),
                           (4772,4559),(4774,4559),(4566,4776),(4779,4568),(4781,4568),
                           (4629,4784),(4786,4789),(4788,4630),(4790,4630),(1911,4792),
                           (4795,1912),(4796,120),(4798,1912)):
            assert code[pc].operands[-1].imm == target * 4, (pc, code[pc].op_str)
        for width in range(32, ROW_BYTES+1, 32):
            block = min(32768, (16 << 20) // width) * width
            assert (1 << 20) <= block <= (16 << 20)
            assert 64 * block >= (64 << 20)
        # Signed 128-bit digits, decimal point, 38 extra quotient digits
        # and up to 18 places of shifted scale fit even with escaped text.
        # Chunked CSV. Even an extended label sends chunks of at most
        # 1025 before returning to the ordinary per-field admission point.
        assert imm(4794)+max(114,40+1+38+18,imm(4157)+1)+2 <= 65536
        assert imm(12)+imm(1890)+65536 <= imm(2)
        assert imm(1981)+SCALAR_BYTES//16*16 <= imm(2195) == imm(4481)
        assert imm(2195)+MAX_ITEMS <= imm(1890)
        # Local join only. A separate anonymous mapping owns the 32-bit
        # head offsets and every saved value. NULL offset 0 is reserved.
        assert code[2376].operands[1].mem.disp == 8112
        assert imm(2377) == 65535 and imm(4645) == ACTIVE_FIELDS
        assert imm(4743) == imm(4702) == field_bytes(ACTIVE_FIELDS)
        assert imm(4739) == 3 and imm(4736) == imm(4738) == 12
        assert code[4720].operands[1].imm == 1
        # The last accepted body byte precedes the dictionary. The
        # decoded-vector cursor starts at max(+29, align_up(+20+body,16)).
        assert code[449].operands[1].imm == code[114].operands[1].imm == 20 << 20
        assert code[4722].operands[1].imm + code[449].operands[1].imm == 93 << 20
        assert code[4723].op_str == "x1, x0" and code[4724].mnemonic == "b.hi"
        assert code[453].operands[1].imm == 29 << 20
        assert code[4729].operands[2].imm == 15 and code[4730].operands[2].imm & 15 == 0
        assert code[4732].op_str == "x23, x23, x0, hs"
        assert code[432].operands[1].imm == code[517].operands[1].imm == 93 << 20
        assert code[434].op_str == "x23, x2" and code[435].mnemonic == "b.hi"
        for pc, dest in ((93,4720),(4721,20),(4724,20),(4725,95),(454,4728),(4733,455)):
            assert code[pc].operands[-1].imm == 4 * dest
        for pc, delta in ((459,0x222),(475,0x210),(482,0x240),(632,0x240),(710,0x210),
                          (905,0x210),(1930,0x219),(2463,0x2d0),(2475,0x210),(2528,0x240),
                          (2533,0x2d0),(2544,0x210),(4677,0x22b),(4678,0x2d0),(4710,0x219)):
            assert imm(pc) == delta * 4096
        assert imm(4650) == imm(4668) == imm(475)
        assert imm(4654) == imm(1930) == imm(4650)+imm(4743)
        assert imm(4659) == imm(459) == imm(4654)+imm(4743) == imm(4676) == imm(4700)
        assert imm(4701) == imm(4677) == imm(4659)+imm(4743)
        assert imm(4701)+imm(4702) <= imm(482)
        assert imm(482)+(ACTIVE_FIELDS+1)*16 <= imm(2463)
        assert imm(12)+imm(2463)+(ACTIVE_FIELDS+1)*2 <= imm(956)
        for pc, target in ((4506,4644),(4646,900),(4647,900),(4649,4668),(4669,4736),(4673,64),
                           (4742,24),(4745,4740),(4746,4672),
                           (2400,4676),(4694,4682),(4697,2413),(2432,4700),(4704,2434),
                           (2465,2502),(2537,2556)):
            assert code[pc].operands[-1].imm == 4 * target
        assert code[2384].operands[1].imm == 64 << 20
        assert code[2393].operands[1].imm == 222
        for pc in (2387, 2398):
            block = code[pc].operands[2]
            assert block.imm << block.shift.value == 4 * (1 << 20)
        assert code[2457].operands[2].imm == code[2518].operands[2].imm == (1 << 20) - 1
        assert (4 + 64) << 20 < 1 << 32
        assert code[2442].operands[1].mem.disp == 256
        for pc in (2446, 4309, 4322):
            assert code[pc].operands[-1].mem.disp == 416
        assert code[2430].op_str == "x0, #5"
        for pc, dst in ((88,4308),(4311,4325),(4326,900),(4327,89),(4314,900),(4319,900),(4321,900),
                        (4324,89),(2455,2430),(2472,2430),(2481,2430),(2488,2430),
                        (2431,17),(2419,4328),(4329,2428),(4331,2428),(4334,48),(4335,2432)):
            assert code[pc].operands[-1].imm == dst * 4
        assert code[4328].operands[1].imm == 0xA11 and code[4333].operands[1].imm == 8
        assert code[2527].operands[1].mem.disp + 8 <= 512
        assert code[635].op_str == "x1, #1" and code[636].mnemonic == "b.ls"
    if name == "bind":
        # Schema discovery reuses the lexer and compares IDs 1..63 only.
        assert imm(2140) == DISCOVERY > ACTIVE_FIELDS
        assert imm(2078) == 1 << imm(2105,1) == 65536 > ACTIVE_FIELDS
        for pc, dest in ((173, 2140), (2143, 174), (2148, 208), (2156, 2392),
                         (2160, 2148), (2164, 2148), (2169, 2336)):
            assert code[pc].operands[-1].imm == dest * 4
        assert code[2168].op_str == "x17, [x19]"
        assert words[996 * 4:1008 * 4].startswith(b"date\0\0\0\0cast\0")
        assert unpack_from("<13H", words, 1080 * 4) == (
            0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334, 365
        )
        assert words[1588 * 4:1604 * 4].endswith(b"end\0")
        assert words[2132 * 4:].startswith(b"inner\0")
        # Scalar stores stop before the schema and lexer areas.
        assert code[1301].operands[2].imm == 16
        assert code[2049].operands[1].mem.disp == 8192 - 80
        assert code[2097].operands[1].mem.disp + 4 == 8192 - 64
    print(
        name,
        size,
        "ELF bytes,",
        len(code),
        "instruction slots, branch targets and syscalls checked",
    )
