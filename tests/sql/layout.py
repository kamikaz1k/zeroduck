"""Read-only checks over the actual packed SQL executable and the frozen reader."""
import csv
from hashlib import sha256
from pathlib import Path
import re
from struct import unpack_from
import sys

import capstone

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tests"))
from check_layout import validate

BASE, ENTRY = 176, 48816
WORDS = (ENTRY - BASE) // 4
V47 = "28edb8cf1e3c066f330be43dc1406c947771fa963993c51f03be1386b039bf0e"
# The only redirections allowed in the shared reader body. All are unconditional.
HOOKS = {1013: 32, 1506: 1648, 2045: 1988, 2159: 1736, 5310: 1728,
         5478: 1880, 5799: 2008, 9696: 2001, 9723: 1984, 10350: 2016, 11957: 1972}
TO_READER = {
    7: 973, 31: 1581, 34: 7463, 497: 76, 536: 8519, 1562: 76,
    1592: 8519, 1645: 888, 1717: 1507, 1732: 2114, 1733: 6028,
    1742: 6028, 1743: 5316, 1897: 5479, 1898: 5488, 1901: 7863,
    1982: 11958, 1983: 11981, 1987: 9724, 1999: 2046, 2000: 1907,
    2006: 11515, 2007: 9698,
    2012: 4886, 2013: 5803, 2019: 10158, 2042: 6536, 2046: 525,
}


def read_source(path):
    raw = bytearray()
    for line in path.read_text().splitlines():
        data, _, comment = line.partition(";")
        if m := re.match(r" s(\d+)\.", comment):
            assert len(raw) == 4*int(m[1]), line
        raw.extend(bytes.fromhex(data))
    return bytes(raw)


def layout(code):
    with (ROOT / "engine/sql/memory.csv").open() as file:
        regions = {v["region"]: (int(v["offset"]), int(v["end"])) for v in csv.DictReader(file)}
    # Required extents independently derived from the token, expression and output limits.
    tokens, text = 8192, 128 << 10
    sizes = dict(context=256, selectors=32, spans=6*16, tokens=tokens*16,
                 text=text+tokens, terms=(tokens//4)*32,
                 literals=2*(text + 8*tokens) + 65537, rows=32*1024)
    def span(pc, reg, instruction="add"):
        i = code[pc]
        assert i.mnemonic == instruction and i.op_str.split(",")[0] == reg, (pc, i.op_str)
        return i.operands[-1].imm << i.operands[-1].shift.value
    space = span(10, "x1", "mov")
    assert space == 2 << 20
    positions = dict(context=0, selectors=span(610,"x22"), spans=span(1654, "x4"),
                     tokens=span(47,"x20"), text=span(258,"x23"), terms=span(615,"x27"),
                     literals=span(846,"x28"), rows=span(1678,"x11"))
    assert sizes.keys() == regions.keys() == positions.keys()
    assert span(259, "x25") == regions["tokens"][1]
    assert span(261, "x7") == text
    assert span(25, "sp", "sub") == span(45, "sp") == 0x810
    assert span(768, "x23", "cmp") == 32 and span(1651, "x2", "cmp") == 1024
    end = 0
    for name, (lo, hi) in regions.items():
        assert lo == positions[name] and end <= lo < hi <= space
        assert hi-lo >= sizes[name] and lo%16 == 0, name
        end = hi
    for pc, line in {
        11:"mov x2, #3", 12:"mov x3, #0x22", 26:"add x3, sp, #0x800",
        27:"stp xzr, x19, [x3]", 32:"ldr x17, [sp, #0x800]",
        35:"ldr x19, [sp, #0x808]", 263:"cmp x6, x7", 266:"cmp x24, x25",
        290:"strb wzr, [x23], #1", 291:"stp x15, x14, [x24], #0x10",
        467:"add x20, x20, #0x10", 770:"strb w25, [x22, x23]",
        864:"add x22, x27, x26, lsl #5", 1606:"cmp x1, #0x10, lsl #12",
        1608:"add x0, x1, x26, lsl #2", 1609:"add x0, x0, #0x11",
        1610:"lsr x1, x0, #1", 1612:"sub x2, x2, x1, lsl #4",
        1614:"stp xzr, x19, [sp]", 1640:"str xzr, [x9]",
        1648:"ldr x9, [sp, #0x808]", 1674:"cmp x6, #0x60",
        1880:"ldr x2, [sp, #0x808]", 1911:"add x24, x27, x26, lsl #5",
        1976:"ldr x4, [sp, #0x298]", 1994:"ldr x2, [sp, #0x298]",
        1984:"ldr x11, [sp, #0x270]", 1985:"sub x10, x11, x10",
        1986:"add x10, x9, x10", 2001:"sub x9, x9, x10",
        2002:"and x10, x9, #0xf", 2003:"cmp x9, #0xf0",
        2004:"ccmp x10, #0, #0, ls", 2005:"cset x9, eq",
        2016:"ldr x4, [sp, #0x270]", 2017:"add x3, sp, #0x290",
        2020:"add x17, x0, x12, lsl #3", 2021:"ldr x15, [x0], #8",
        2022:"add x1, sp, #0x280", 2023:"mov x4, #1",
        2024:"ldp x2, x3, [x1], #0x10", 2033:"ldr x16, [sp, #0x270]",
        2034:"cmp x1, x16", 2041:"mov x12, #1", 2044:"cmp x0, x17",
    }.items():
        actual = code[pc].mnemonic + " " + code[pc].op_str
        assert line == actual, (pc, actual)
    for pc, dest in {2:60, 17:60, 33:35, 264:300, 267:300, 500:560, 520:560, 655:560,
                     769:560, 1174:820, 1260:1288, 1607:1288, 1652:1720, 1658:1720,
                     1972:1982, 1975:1983, 1980:1983, 1990:2000, 1993:2000, 1998:2000,
                     2035:2024,2036:2044,2045:2021}.items():
        assert code[pc].operands[-1].imm == dest*4, pc
    # 2 words for argc/argv[0], 2 for --by, 4 per extra predicate, 5 for
    # the primary, the original file list and a final NULL. The adjustment
    # rounds to a 16-byte AArch64 SP and leaves room in either parity.
    for files in (1, 2, 65534, 65535):
        for n in (1, 2, 2048):
            allocated = 16*((files+4*n+17)//2)
            needed = 8*(2+2+4*(n-1)+5+files+1)
            assert needed <= allocated <= 600000


def check(path):
    raw = path.read_bytes()
    v47 = read_source(ROOT/"engine/table.hex")
    assert sha256(v47).hexdigest() == V47
    assert raw[:ENTRY] == read_source(ROOT/"engine/sql/reader.hex")
    assert raw[ENTRY:] == read_source(ROOT/"engine/sql/frontend.hex")
    assert unpack_from("<HHIQQ", raw, 16) == (2, 183, 1, 0x400000+ENTRY, 64)
    assert unpack_from("<HH", raw, 54) == (56, 2)
    assert unpack_from("<IIQQQQQQ", raw, 64) == (1, 5, 0, 0x400000, 0x400000, len(raw), len(raw), 4096)
    assert unpack_from("<IIQQQQQQ", raw, 120) == (0x6474e551, 6, 0, 0, 0, 0, 0, 16)
    validate(path, table=True, sql=True)
    cs = capstone.Cs(capstone.CS_ARCH_ARM64, 0)
    cs.detail = True
    n = (len(v47)-120)//4
    assert n == 12155 and WORDS == 12160
    changed = {}
    for pc in range(n):
        word = raw[BASE+4*pc:BASE+4*pc+4]
        if word == v47[120+4*pc:124+4*pc]:
            continue
        instruction, = cs.disasm(word, 4*pc)
        assert instruction.mnemonic == "b"
        changed[pc] = instruction.operands[0].imm//4 - WORDS
    assert changed == HOOKS, changed
    # The proof fragments assume complete frame copies and matching end
    # addresses. The primary array and the saved end lie within this copy.
    for pc, expected in {
        9692:"ldr x9, [sp, #0x270]", 9693:"add x10, sp, #0x290",
        9694:"cmp x9, x10", 9716:"sub x1, x9, #0x800",
        9717:"mov x10, sp", 9718:"mov x11, x1", 9719:"ldp q0, q1, [x10], #0x20",
        9720:"stp q0, q1, [x11], #0x20", 9721:"cmp x11, x9",
        9724:"str x10, [x1, #0x270]",
    }.items():
        i, = cs.disasm(raw[BASE+4*pc:BASE+4*pc+4], 4*pc)
        assert i.mnemonic+" "+i.op_str == expected, pc
    for pc, (op,dest) in {9695:("b.eq",11515),9722:("b.ne",9719),9725:("b",10934)}.items():
        i, = cs.disasm(raw[BASE+4*pc:BASE+4*pc+4], 4*pc)
        assert i.mnemonic==op and i.operands[-1].imm==4*dest
    assert 0x270+8<=0x280 and 0x280+16*16==0x380<0x800 and 0x800%32==0
    assert [i.mnemonic for i in cs.disasm(raw[BASE+4*n:ENTRY], 0)] == ["nop"]*5
    instructions, syscalls, outbound, addresses = {}, {}, {}, {}
    for a, b in ((0, 64), (256, 1816), (1824, (len(raw)-ENTRY)//4)):
        for i in cs.disasm(raw[ENTRY+a*4:ENTRY+b*4], a*4):
            instructions[i.address//4] = i
        assert all(pc in instructions for pc in range(a, b))
    for pc, i in instructions.items():
        op = i.mnemonic
        assert op not in ("br","blr","adrp","udf","hvc","smc","brk"), pc
        if op in ("b","bl","cbz","cbnz","tbz","tbnz") or op.startswith("b."):
            dest = i.operands[-1].imm
            assert dest%4 == 0
            if dest < 0:
                outbound[pc] = WORDS+dest//4
            else:
                assert dest//4 in instructions, (pc,dest)
        elif op == "adr":
            addresses[pc] = i.operands[-1].imm//4
        elif op == "svc":
            before = instructions[pc-1]
            assert i.op_str == "#0" and before.mnemonic == "mov" and before.op_str.startswith("x8,")
            syscalls[pc] = before.operands[1].imm
    assert outbound == TO_READER, outbound
    assert all(instructions[2001+i].bytes==instructions[2008+i].bytes for i in range(4))
    assert instructions[2012].mnemonic=="b.ne" and instructions[2042].mnemonic=="bl"
    # The single-key insert must preserve the input limit, cursor, mapping
    # and scan continuation state. The loop alone advances the input.
    for a,b in ((6536,6547),(6562,6565),(5844,5868),(5868,5871),(6050,6058),(9640,9673)):
        for pc in range(a,b):
            i, = cs.disasm(raw[BASE+4*pc:BASE+4*pc+4],4*pc)
            writes={i.reg_name(r) for r in i.regs_access()[1]}
            assert not writes.intersection({f"{p}{r}" for p in "xw" for r in (0,5,13,17,30)}),pc
    assert addresses == {4:64, 46:64, 1781:1816}
    assert syscalls == {16:222, 44:57, 62:93, 1603:215}
    layout(instructions)
    print(f"SQL {len(raw)} bytes, {len(instructions)} decoded instructions, {len(changed)} reader redirects,"
          f" 8 workspace regions, RX load and RW stack. SHA-256 {sha256(raw).hexdigest()}")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable Python assertions")
    check(Path(sys.argv[1]))
