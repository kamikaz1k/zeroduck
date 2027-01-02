"""Cold-path overlay, registers and memory bounds of the direct SQL reader."""
import csv
from hashlib import sha256
from pathlib import Path
from struct import unpack_from
import sys

import capstone as cs

from kernel_offsets import ADAPTIVE, ADAPTIVE_SIZE, Kernel, ROOT, SPARSE, SPARSE_SIZE
from layout import validate
from stream_layout import CALLS, MIB

R, S, A, B = 44, 12204, 18668, 19404
G = 1 << 17
MULT = 0x9e3779b97f4a7c15
# Packed words, except for K (historical, after removing shared routines).
ENTRY_R = {1993:148,2019:26,2100:96,2132:130,2505:68,2509:74,3029:164,3054:30,
           4695:152,6049:102,9123:156,9142:28,12031:160}
ENTRY_S = {18:14,1220:11,1454:0,1634:6,1732:102}
ENTRY_K = {5064:1,2019:64,2101:144,2191:336,2566:152,2569:152,3054:208,
           3083:172,4423:344,4752:152,4913:17,5198:24}
RETURN_R = {36:74,68:2507,70:2506,71:2507,73:2507,95:888,97:5560,100:5560,102:2114,
            131:2156,133:2133,134:1991,136:9121,137:11067,151:1995,155:4697,
            159:9125,163:12032,167:3030,218:2114,577:5560,602:2114,679:2192,693:1520,698:1788}
RETURN_S = {3:1455,5:1455,10:1635,12:594,13:1221,47:60,103:1736,736+383:19}
RETURN_K = {7:4875,14:4875,15:1992,25:5172,49:5172,131:3015,140:4776,
            144:1480,147:2102,150:3084,154:1480,170:2587,172:2980,191:2167,
            195:2102,208:73,211:3019,336:2166,343:2167,351:4424}
GENERAL = {R+4698,R+9031,R+9162,18241}
SHARED = {18258}
TINY = {R+2018,R+3053,R+9141,A+122,16572,17400,18143,18206,
        B+18,B+24,B+43,B+52,B+331,B+333}


def changed(x, y):
    assert len(x) == len(y) and not len(x)%4
    return {p for p in range(len(x)//4) if x[4*p:4*p+4] != y[4*p:4*p+4]}


def verify(image):
    raw = image.read_bytes()
    assert len(raw) == ADAPTIVE_SIZE and sha256(raw).hexdigest() == ADAPTIVE
    old = (ROOT/".build/zeroduck-sparse").read_bytes()
    assert len(old) == SPARSE_SIZE == A*4 and sha256(old).hexdigest() == SPARSE
    assert unpack_from("<QQ",raw,96) == (len(raw),len(raw))
    kernel = Kernel(image)
    def k(pc):
        return kernel.offset(pc)//4
    assert k(5485) == A and k(6221) == B and k(kernel.words-1)+1 == len(raw)//4
    entry = {R+i:A+j for i,j in ENTRY_R.items()}
    entry.update({S+i:A+j for i,j in ENTRY_S.items()})
    entry.update({k(i):B+j for i,j in ENTRY_K.items()})
    fields = {R+p for p in (1991,1992,2109,2111,2159,3027,3028,4693,4694,9121,9122,12029,12030)}
    fields.add(k(1989))
    assert changed(raw[:len(old)],old) == {24,26,*entry,*fields}

    # Reuse exact stream reader instructions. Check all local departures,
    # including the second sort when the first returns its alternate buffer.
    stream = (ROOT/".build/zeroduck-stream").read_bytes()[57008:]
    assert changed(raw[4*(A+48):4*(A+68)],stream[48*4:68*4]) == {65-48}
    assert {176+i for i in changed(raw[4*(A+176):4*B],stream[176*4:736*4])} == {
        190,193,218,425,449,504,577,580,598,601,602,603,679,693,698}
    assert raw[4*(A+144):4*(A+146)] == b"/tmp\0\0\0\0"
    assert unpack_from("<Q",raw,4*(A+146)) == (MULT,)
    constants = set(range(A+144,A+148))
    decoder = cs.Cs(cs.CS_ARCH_ARM64,0)
    decoder.detail = True
    def op(pc):
        ins, = decoder.disasm(raw[pc*4:pc*4+4],pc*4)
        return ins
    def number(pc):
        arg = op(pc).operands[-1]
        assert arg.type == cs.CS_OP_IMM
        return arg.imm << arg.shift.value
    outside,syscalls,loads = {},{},{}
    for pc in (set(range(A,len(raw)//4)) - constants) | set(entry) | fields:
        i = op(pc)
        assert i.mnemonic not in ("br","blr","brk","udf","adrp")
        if i.group(cs.CS_GRP_JUMP) or i.mnemonic=="bl":
            assert number(pc)%4 == 0
            dest = number(pc)//4
            assert dest not in constants and op(dest).mnemonic != "nop", (pc,dest)
            if pc < A or dest < A:
                outside[pc] = dest
        if i.mnemonic == "svc":
            assert op(pc-1).mnemonic=="mov" and op(pc-1).op_str.startswith("x8, #")
            syscalls[pc] = number(pc-1)
        if i.mnemonic in ("adr","ldr") and i.operands[1].type == cs.CS_OP_IMM:
            loads[pc] = number(pc)
    exits = {A+i:R+j for i,j in RETURN_R.items()}
    exits.update({A+i:S+j for i,j in RETURN_S.items()})
    exits.update({B+i:k(j) for i,j in RETURN_K.items()})
    exits.update({B+i:R+j for i,j in zip((57,355,359,363,367,371),(74,1995,4697,9125,12032,3030),strict=True)})
    assert outside == entry | exits, outside.items()^(entry | exits).items()
    common = {A+i:n for i,n in CALLS.items() if 176<=i<736}
    assert syscalls == common | {A+88:215,A+119:222,B+76:222,B+94:222,B+110:220,B+119:260}
    assert loads == {A+126:4*(A+144),B+82:4*(A+144)} | {
        B+i:4*(A+146) for i in (32,352,356,360,364,368)}
    assert op(R+2159).mnemonic == "ret"
    assert number(k(1991))==4*k(5064) and op(k(5064)).mnemonic=="tbnz"
    assert op(k(5064)).op_str.startswith("x17, #0x3f,")
    assert number(B+346)==4*(B+398) and number(B+399)==4*(B+350)
    assert op(B+398).op_str=="x17, [sp, #0x430]"
    assert (op(B+350).mnemonic,op(k(1989)).mnemonic)==("str","ldr")
    assert op(B+350).op_str==op(k(1989)).op_str=="x17, [sp, #0x3d8]"
    assert op(A+131).mnemonic == "b.eq" and op(A+130).op_str == "x4, x20"
    assert op(B+125).mnemonic == "cbnz" and number(B+125)==4*(B+328)
    for start,end in [([A+37,*range(A+176,A+190)],A+211),(range(B+216,B+221),B+241)]:
        for i,pc in enumerate(start):
            x,y = op(pc),op(end-1-i)
            assert (x.mnemonic,y.mnemonic)==("stp","ldp")
            assert x.op_str.endswith("[sp, #-0x10]!") and y.op_str.endswith("[sp], #0x10")
            assert x.op_str.split("[")[0]==y.op_str.split("[")[0]

    # All intervals are half open. The NULL slot is separate in the
    # table, but its pointer can belong to EITHER stable-sort buffer.
    for p in (R+2018,R+3053,R+9141,k(2018),k(3053),k(4987),B+24,B+43,B+52,B+331,B+333,A+122):
        assert number(p)==G, p
    assert number(k(4912))==number(B+18)==MIB
    assert number(R+2105)==(2*G)*64==16*MIB
    primary = number(R+2105)+number(R+2107)
    shadow = primary+number(R+2109)
    bins = primary+number(R+2111)
    assert primary==number(A+212)==17*MIB
    assert primary+8*(G+1)<=shadow and shadow+8*(G+1)<=bins
    assert bins+256*8<=20*MIB
    # The separate join sort runs all eight passes on non-NULL keys
    # before appending NULL. Its last pointer can borrow the first word
    # of the now-dead second array. Never allow it in an earlier pass.
    assert number(k(2105))==16*MIB and number(k(2107))==MIB
    assert number(k(2109))==G*8 and number(k(2111))==2*G*8
    assert op(k(2157)).op_str=="x24, #8" and op(k(2158)).mnemonic=="b.lo"
    assert number(k(2114))==4*k(2159) and number(k(2158))==4*k(2115)
    assert op(k(2159)).op_str=="x0, [x22, #8]" and number(k(2160))==4*k(2163)
    assert op(k(2161)).mnemonic=="str" and op(k(2161)).op_str=="x22, [x19, x20, lsl #3]"
    # Sorted disk runs exclude NULL. They fit the original stream layout.
    assert number(A+214)==number(A+216)==G*8 and number(A+412)==8
    assert number(B+88)==24*MIB and bins+2048<=number(B+88)
    # Shared child publication. One reserved NULL and up to G rows.
    control = number(A+113)
    header = number(B+395)
    pointers = header+number(B+98)
    records = pointers+number(k(3087))
    assert control==header==MIB and number(B+70)==12*MIB
    assert header+64<=pointers and pointers+(G+1)*8<=records
    assert records+(G+1)*64<=number(B+70)
    assert number(B+26)==4*MIB and number(B+26)+G*2*16<=8*MIB
    assert number(B+276)==0x400 and number(B+244)==0x20000
    assert 0x400+64<=number(B+244) and number(B+251)==65536
    assert number(A+456)==65536 and number(A+619)+65536<=control
    assert number(A+17)==256 and number(A+20)==43 and number(A+22)==20
    rows = csv.DictReader((ROOT/"engine/sql/memory.csv").read_text().splitlines())
    assert all(int(row["end"])<=0x618 or int(row["offset"])>=0x650 for row in rows)
    for pc in (386,392):
        assert op(B+pc).mnemonic=="cbz" and op(B+pc).op_str.startswith("x2, ")
        assert number(B+pc)==4*(A+47)
    validate(image,table=True,sql=True)


def controls(folder, raw):
    for suffix, sites in {"general":GENERAL,"shared":SHARED,"tiny":TINY,
                          "tiny-general":TINY|GENERAL,"tiny-shared":TINY|SHARED}.items():
        data = (folder/suffix).read_bytes()
        assert changed(data,raw) == sites, suffix


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    path = Path(sys.argv[1])
    verify(path)
    if len(sys.argv)>2:
        controls(Path(sys.argv[2]),path.read_bytes())
    print(f"Adaptive SQL, {ADAPTIVE_SIZE:,} bytes. Verified transfers, syscall sites, buffers and capacities.")
