"""Audit existing ARM64 bytes. Only the ZeroLang packer writes program images."""
from collections import Counter
from struct import unpack_from

import capstone

from images import digest, invoke, require, write
from specs import TARGET
from toolchain import ROOT

ABI = "zerolang-neon-arm64-v1"
RELEASE = "sha256:4de0bc974a0ce1ee0512e68441bd04331fee748b6222476e6bde294371e7d8ca"
SEPARATED = "sha256:055be9165249bc1cbef21b092320453447d3964b0df2fab6d0f598bf7cf9ad60"
COUNTS = "sha256:739281163a9c32b2d56e5fb5b0f94cf9ed883d46ac6caf0fd8b25fa905e4c19f"
RX = 0x10000
BASE = 176
SQL = 12160
END = 14208
# Half-open word intervals in the release body, including the SQL suffix.
# The separated image keeps a byte-identical copy of each at 4*lo in R.
LITERALS = ((200,210), (424,429), (544,571), (624,626), (872,888), (922,931),
            (989,995), (2945,2957), (3516,3528), (3712,3744), (4774,4780),
            (4890,4892), (5051,5055), (5494,5498), (6682,6684), (8714,8778),
            (9392,9394), (SQL+64,SQL+256), (SQL+1816,SQL+1824))
DATA = frozenset(pc for lo,hi in LITERALS for pc in range(lo,hi))
# A Linux syscall inventory, not a claim about register flow at runtime.
SYSCALLS = {56:"openat", 57:"close", 62:"lseek", 64:"write", 80:"fstat", 93:"exit",
            101:"nanosleep", 215:"munmap", 220:"clone", 222:"mmap", 223:"fadvise64",
            226:"mprotect", 233:"madvise", 260:"wait4"}
FOLDER = ROOT/"verification/reader"
EXPERIMENT = ROOT/"experiments/sql-separated.hex"


def spans():
    lo = 0
    for a,b in LITERALS:
        if lo < SQL < a:
            yield lo, SQL
            lo = SQL
        yield lo, a
        lo = b
    yield lo, END


def pack(z, source, out):
    out.parent.mkdir(parents=True, exist_ok=True)
    result = invoke([z, "pack", "--file", source, "--out", out], out.parent)
    raw = out.read_bytes()
    require(result["sha256"] == digest(raw) and len(raw) == result["bytes"], "packer mismatch")
    return raw


def audit(release, separated):
    require(digest(release) == RELEASE and digest(separated) == SEPARATED, "review executable change")
    require(separated[:16] == release[:16] and
            unpack_from("<HHIQQ", separated, 16) == (2,183,1,0x410000+4*SQL,64) and
            unpack_from("<HH", separated, 54) == (56,3), "wrong entry, target or program header table")
    headers = [unpack_from("<IIQQQQQQ", separated, 64+56*i) for i in range(3)]
    require(headers == [(1,4,0,0x400000,0x400000,0xe000,0xe000,4096),
                        (1,5,RX,0x410000,0x410000,4*END,4*END,4096),
                        (0x6474e551,6,0,0,0,0,0,16)], "wrong R, RX or RW stack mapping")
    old, new = release[BASE:], separated[RX:]
    require(len(old) == len(new) == 4*END, "truncated program")
    previous = 232
    for a,b in LITERALS:
        require(previous <= 4*a < 4*b <= 0xe000 and not any(separated[previous:4*a]),
                f"unexpected data before PC {a}")
        require(separated[4*a:4*b] == old[4*a:4*b], f"literal mismatch at PC {a}")
        require(all(new[4*i:4*i+4].hex() == "000020d4" for i in range(a,b)),
                f"expected brk #0 in RX at PC {a}")
        previous = 4*b
    require(not any(separated[previous:RX]), "unexpected data before RX")
    cs = capstone.Cs(capstone.CS_ARCH_ARM64, 0)
    cs.detail = True
    instructions = {}
    constants, targets, calls, syscalls = {}, {}, {}, []
    for a,b in spans():
        for op in cs.disasm(old[a*4:b*4], a*4):
            pc = op.address//4
            instructions[pc] = op
            m = op.mnemonic
            require(m not in ("adrp","br","blr","udf","brk","hvc","smc"), f"review {m} at {pc}")
            if m in ("b","bl","cbnz","cbz","tbz","tbnz") or m.startswith("b."):
                target = op.operands[-1].imm
                require(target%4 == 0, f"unaligned edge from {pc}")
                targets[pc] = target//4
                if m == "bl":
                    calls[pc] = pc+1
            if m == "svc":
                require(op.op_str == "#0", f"check SVC at {pc}")
                syscalls.append(pc)
            after = new[pc*4:pc*4+4]
            if m == "adr" or (m.startswith(("ldr","prfm")) and len(op.operands) > 1
                              and op.operands[1].type == capstone.arm64.ARM64_OP_IMM):
                where = op.operands[1].imm
                if pc == 10349:
                    require(m == "adr" and where == 525*4 and op.op_str.startswith("x30,"),
                            "review manual return address")
                else:
                    require(where%4 == 0 and where//4 in DATA, f"undeclared literal at {pc}")
                    if m == "ldr":
                        require(op.op_str.startswith("d") and where//4+1 in DATA, f"bad load at {pc}")
                    relocated, = cs.disasm(after, RX+4*pc)
                    require(relocated.mnemonic == m and relocated.op_str == op.op_str,
                            f"different destination at {pc}")
                    constants[pc] = where//4
                    continue
            require(old[pc*4:pc*4+4] == after, f"unexplained change at {pc}")
    code = set(instructions)
    require(code == set(range(END))-DATA and len(constants) == 30, "incomplete code or literal map")
    landings = set(targets.values()) | set(calls.values()) | {SQL,525}
    require(landings <= code, "control transfer into padding or outside image")
    # Most calls use the immediately preceding MOV. The file read-ahead loop
    # has a branch between MOV and SVC. The stale site at 2589 is preceded
    # by a jump away. Do not pretend to know its number.
    known = Counter()
    for pc in syscalls:
        if pc == 2589:
            require(targets[pc-1] == 8891 and pc not in landings, "check orphan SVC")
            continue
        p = instructions[9996 if pc == 10001 else pc-1]
        require(p.mnemonic == "mov" and p.op_str.startswith("x8, #"), f"check x8 at {pc}")
        known[SYSCALLS[p.operands[1].imm]] += 1
    require(set(known) == set(SYSCALLS.values()), "check syscall list")
    counts = dict(code_words=len(code), literal_regions=len(LITERALS), literal_bytes=4*len(DATA),
                  references=len(constants), direct_edges=len(targets), calls=len(calls),
                  returns=sum(op.mnemonic == "ret" for op in instructions.values()),
                  svc_words=len(syscalls), apparent_numbers=dict(known), orphan_svc=[2589])
    return instructions, landings, counts


def ranges(landings):
    """Cover every instruction, including old code. Nothing in RX is trusted."""
    out = []
    for a,b in spans():
        for start in range(a,b,64):
            stop = min(b,start+64)
            size = 4*(stop-start)
            edges = [4*(i-start) for i in range(start,stop) if i in landings]
            out.append(dict(range_id=f"pc_{start}", file_offset=RX+4*start,
                            capacity=size, used_length=size, allowed_edges=edges))
    require(sum(r["capacity"] for r in out) == 4*(END-len(DATA)), "incomplete ELF coverage")
    return out


def elf(z, project, raw, regions, syscalls, ok=False):
    (project/"tests").mkdir(parents=True)
    (project/"intent.md").write_text("Verify all code and the declared Linux syscall policy.\n")
    write(project/"tests/public.json", dict(cases=[]))
    spec = dict(schema="zerolang-project-v1", target=TARGET, abi=ABI, ranges=regions)
    if syscalls is not None:
        spec["allowed_syscalls"] = syscalls
    write(project/"project.json",spec)
    (project/"app").write_bytes(raw)
    r = invoke([z,"verify-elf","--elf",project/"app","--project",project,
                "--layout","standalone","--json"], project, ok=ok, output=project/"report.json")
    if "elf" in r:
        require(r["elf"]["sha256"] == digest(raw), "ELF report bound to wrong image")
        hardening = r["elf"]["hardening"]
        require(hardening["nx_stack"] and hardening["wx"], "unexpected stack or W+X")
    return {key:r[key] for key in ("ok","code","message","offset","violatedInvariant") if key in r}
