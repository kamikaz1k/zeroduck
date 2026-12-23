"""Initial composite counts must survive only observed, published keys."""
import sys

from packed_image import Image
from check_fingerprint import check_path

_, v47, first, both, race, lost, zero, rank, must, part, fail = sys.argv
base = Image(v47,12155)
v = Image(first,12180,base)
assert v.diff(base) == {5575,11254,11263,11646,11719,11725}
check_path(v)
v.targets({5575:12155,12159:5576,11245:5975,11247:5975,11251:11255,
           11253:11249,11254:12082,11256:5975,11258:7832,11262:6136,
           11263:12160,12160:12165,12164:5602,12165:5614,11646:12166,
           12168:11647,11675:11716,11719:12169,12171:11720,11724:11746,
           11725:12172,12172:12178,12173:12178,12177:11746,12179:11726})
v.expect({5574:'add x5, x15, #0x10',12155:'ldr x2, [sp, #0x788]',
          12156:'cmp x2, #0',12157:'cset x2, ne',12158:'stp x5, x2, [x15]',
          11246:'cmp x16, x14',11249:'ldxr x10, [x4]',11250:'cmp x10, x14',
          11252:'stxr w10, x16, [x4]',11255:'cmp x10, x16',
          11261:'ldr x5, [sp, #0x788]',12161:'ldr x5, [x2]',
          12162:'sub x5, x5, x2',12163:'cmp x5, #0x10',
          12166:'ldr x6, [sp, #0x788]',12167:'mov x9, x0',12169:'mov x12, x6',
          12170:'mov x20, #0',11723:'cmp x3, x4',12178:'mov x5, x20'})
assert v.op(12160).op_str.startswith('x4, ') and v.op(12160).mnemonic=='cbnz'
assert v.op(12172).op_str.startswith('x12, ') and v.op(12172).mnemonic=='cbz'
assert v.op(11724).mnemonic=='b.ls' and v.op(12164).mnemonic=='b.eq'
assert v.op(12177).mnemonic=='b.eq'
for j in range(4):
    assert v.op(12160+j).bytes==v.op(12173+j).bytes
# The child has a new SP and can only use the inherited mode register.
for a,b,register in ((11647,11681,'x6'),(11716,11719,'x6'),(11720,11754,'x12')):
    for pc in range(a,b):
        op = v.op(pc)
        assert register not in [op.reg_name(x) for x in op.regs_access()[1]],pc
for pc in range(12169,12180):
    assert 'sp' not in v.op(pc).op_str
w = Image(both,12188,v)
assert w.diff(v)=={5910,6017,7830}
w.targets({5910:12180,12184:5911,5914:6016,6017:12185,6019:6016,6020:7828,
           7829:6124,7830:12082,12187:5982})
w.expect({12180:'ldr x12, [sp, #0x788]',12181:'cmp x12, #0',12182:'cset x12, ne',
          12183:'stp x16, x12, [x10, #0x10]',5911:'sub x10, x10, x1',
          5912:'lsl x10, x10, #0x20',5913:'bfxil x10, x16, #0, #0x20',
          6016:'ldaxr x12, [x5]',6018:'stlxr w12, x10, [x5]',
          12185:'add x12, x1, x10, lsr #32',12186:'str xzr, [x12, #0x18]'})
assert w.op(6017).mnemonic=='cbnz' and w.op(6017).op_str.startswith('x12, ')
# Failed publications cannot be seen by another worker and cannot win
# at rank time. Their nonzero offset is independent of all measure bits.
for off in (260<<20,(260<<20)+32,(1<<30)-32):
    for value in (-1<<63,-1,0,1,(1<<63)-1):
        assert ((off<<32)|(value&0xffffffff))>>32==off
        assert off+24+8<=1<<30
for cutoff in range(8):
    for count in range(1,8):
        for used in (False,True):
            if not used and count>1:
                continue
            assert ((cutoff!=0 or used) and count>cutoff)==(used and count>cutoff)
r = Image(race,12191,w)
assert r.diff(w)=={6016}
r.targets({6016:12188,12188:12185,12190:6017})
assert r.op(12188).op_str.startswith('x10, #0x25, ')
r.expect({12189:'ldaxr x12, [x5]'})
t = Image(lost,12191,r)
assert t.diff(r)=={12186}
t.targets({12186:73})
z = Image(zero,12191,w)
assert z.diff(w)=={11246,11250,12158,12162,12163,12175,12176}
z.targets({12158:12188,12190:5576})
z.expect({11246:'cmp x16, #0',11250:'cmp x10, #0',12162:'cmp x5, #0',
          12175:'cmp x5, #0',12188:'csel x5, xzr, x5, ne',12189:'stp x5, x2, [x15]'})
for pc in (12163,12176):
    assert z.op(pc).mnemonic=='nop'
u = Image(rank,12188,w)
assert u.diff(w)=={11637,11638,11641}
u.expect({11637:'cmp x5, #0',11641:'mov x5, #0x8400000'})
assert u.op(11638).mnemonic=='b.eq'
u.targets({11638:11644})
m = Image(must,12188,u)
assert m.diff(u)=={11644,11698}
m.targets({11644:11703,11698:11703,11703:73})
for name,pc,op in ((part,11679,'cmp x14, #3'),(fail,11674,'mov x0, #-1')):
    fallback = Image(name,12188,u)
    assert fallback.diff(u)=={pc}
    fallback.expect({pc:op})
    fallback.targets({11676:11681,11698:11644})
print('Verified initial counts, unclaimed groups, losing reservations and rank fallback')
