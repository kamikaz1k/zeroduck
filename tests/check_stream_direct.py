"""Audit direct PLAIN group offsets, the side array, and optional empty runs."""
import sys

from check_fingerprint import check_path
from packed_image import Image

_, old, direct, multi, nonempty, empty = sys.argv
base = Image(old, 12155)
simple = Image(direct, 12183, base)
runs = Image(multi, 12196, simple)
assert simple.diff(base) == {10016, 10057, 10059, 10531, 10540, 10541,
                             10542, 10543, 10546, 10560}
assert runs.diff(simple) == {10056, 12173}
for name,pc in ((nonempty,12179), (empty,12194)):
    trial = Image(name, 12196, runs)
    assert trial.diff(runs) == {pc}
    trial.targets({pc:73})


def lifetime(v):
    # X1 zero and no partition pass select the immediate page consumer.
    # X3 is the per-row destination, X12 the per-match queue pointer.
    done=set()
    pending=[5392,12177]
    fixed={10533:10534,6549:6156,5578:5579}
    saved={1,3,4,6,7,8,11,12,16,17,18,19,22,24}
    writes={i:set() for i in saved}
    while pending:
        pc=pending.pop()
        if pc in done:
            continue
        done.add(pc)
        if pc in (10060, 12176, 12181, 4886):
            continue
        if pc in fixed:
            pending.append(fixed[pc])
            continue
        op=v.op(pc)
        assert op.mnemonic not in ('ret','svc','bl','br','blr')
        if op.mnemonic!='cmp':
            for reg in map(op.reg_name, op.regs_access()[1]):
                if reg[0] in 'wx' and reg[1:].isdigit() and int(reg[1:]) in saved:
                    writes[int(reg[1:])].add(pc)
        if op.mnemonic in ('b','tbz','tbnz','cbz','cbnz') or op.mnemonic.startswith('b.'):
            pending.append(op.operands[-1].imm//4)
        if op.mnemonic!='b':
            pending.append(pc+1)
    assert {pc for pc in done if pc in (10060,12176,12181,4886)}=={10060,12176,12181,4886}
    assert {k:v for k,v in writes.items() if v}=={
        3:{12169},12:{10538,10549,10550,10557}}


for v in simple,runs:
    lifetime(v)
    check_path(v)
    v.targets({9812:9841,9814:9841,9815:9841,9816:10009,10016:10019,
               **{i:10037 for i in (10010,10012,10014,10018,10020,10022,10024,10026)},
               10034:10043,10042:10037,10045:10527,10049:10065,10053:10065,
               10055:5392,10057:12171,10059:12176,10064:10544,10065:73,
               10531:12155,10533:11476,10540:12168,10543:10060,10546:12181,
               10553:6157,10556:10550,10559:10060,10560:12181,6549:6156,5578:11503,
               5579:10059,12156:10081,12167:10047,12170:10541,12171:12174,
               12175:5392,12176:10066,12180:10554,12181:9883,12182:10107})
    v.expect({9813:'cmp x11, x24',10009:'ldr x5, [sp, #0x608]',10011:'ldr x5, [sp, #0x680]',
              10013:'ldr x5, [sp, #0x460]',10015:'ldr x5, [sp, #0x648]',
              10017:'ldr x5, [sp, #0x788]',10019:'ldr x5, [sp, #0x438]',
              10021:'ldr x5, [sp, #0x7d8]',10029:'mov x17, #0',10041:'ldr x17, [sp, #0x640]',
              10043:'mov x1, #0',10044:'ldr x16, [sp, #0x640]',10061:'subs x4, x4, #1',
              10063:'cmp x0, x6',10528:'mov x2, #0x2000000',
              10537:'prfm pldl1keep, [x14]',10538:'stp x0, x13, [x12], #0x10',
              10539:'fmov x14, d24',10541:'sub x5, x12, x14',10542:'cmp x5, #0x100',
              10544:'fmov x14, d24',10545:'cmp x12, x14',
              10550:'ldp x0, x13, [x12], #0x10',
              12155:'ldr x5, [sp, #0x648]',12157:'mov x17, #1',12158:'ldr x16, [sp, #0x608]',
              12159:'add x16, x16, #0x10',12160:'ldr x3, [sp, #0x78]',
              12161:'mov x5, #0x3000000',12162:'add x3, x3, x5',12163:'ldr x5, [sp, #0x30]',
              12164:'ldr x2, [sp, #0x240]',12165:'sub x5, x5, x2',12166:'add x3, x3, x5, lsl #2',
              12168:'str x3, [x12, #0xf0]',12169:'add x3, x3, #4',
              12172:'str wzr, [x3], #4',12174:'mov x17, #0',
              12177:'ldr x2, [x12, #0xf0]',12178:'sub x5, x15, x16',12179:'str w5, [x2]'})
    for pc,op in ((10016,'cbnz'),(10543,'b.lo'),(10546,'b.eq'),(12156,'cbz')):
        assert v.op(pc).mnemonic==op
    for pc,op in ((10540,'tbnz'),(12171,'tbz'),(12176,'tbz'),(12181,'tbnz')):
        assert v.op(pc).mnemonic==op and v.op(pc).op_str.startswith('w17, #0, ')

simple.targets({10056:10060,12173:10060})
runs.targets({10056:12183,12173:12183,12184:10060,12187:10060,12190:10060,
              12193:12183,12195:12183})
runs.expect({12183:'cmp x4, #5',12185:'sub x2, x6, x10',12186:'cmp x2, #0x10',
             12188:'ldp x2, x5, [x10]',12189:'orr x2, x2, x5',
             12191:'add x10, x10, #0x10',12192:'sub x4, x4, #4',
             12194:'stp xzr, xzr, [x3], #0x10'})
assert [runs.op(i).mnemonic for i in (12184,12187,12190,12193)]==['b.lo','b.lo','cbnz','cbz']

# Either array is indexed *after* advancing by 16. No alias with
# references, input or the 256-byte hash queue, even on a full drain.
for n in range(1,17):
    start=n*16+0xf0
    assert 256<=start and start+8<=512
assert (32<<20)+512 <= (160<<20)
assert (544<<20)+(48<<20)+(1<<24)*4 == 656<<20
print('Verified direct offsets, register lifetimes, four-empty bounds, queue and route controls')
