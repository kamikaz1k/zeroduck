"""Verify the byte-key consumer, worker isolation and complete-word accesses."""
import sys
from packed_image import Image, cs

old = Image(sys.argv[1],10009)
v = Image(sys.argv[2],10158,old)
assert v.diff(old)=={5578,5579,5678,5692,5704,9674,9680,9816}
assert len(list(cs.disasm(v.body[10009*4:],10009*4)))==149
v.targets({5578:8353,5579:10059,5678:10119,5692:10133,5704:10143,9680:10115,
           9812:9841,9814:9841,9815:9841,9816:10009,
           **{i:10037 for i in range(10010,10027,2)},10031:10039,10034:10043,
           10035:10037,10038:9817,10040:10037,10042:10037,10045:10081,
           10049:10065,10053:10065,10055:5392,10056:10060,10058:5392,
           10059:10066,10062:10047,10064:10107,10065:73,10067:10094,
           10069:10060,10071:10060,10073:10070,10075:10060,10079:10076,
           10080:10060,10082:10047,10084:10047,10092:10090,10093:10047,
           10094:10076,10098:10104,10100:10076,10103:10060,10106:10060,
           10107:9883,10114:5748,10116:9698,10118:9681,10121:5679,10128:5402,
           10132:10122,10135:5693,10139:5432,10142:10137,10145:5705,
           10153:5422,10154:5452,10157:10148})

# Every PLAIN value is defined. No partition, other pass, pair table,
# composite key, second filter or incoming mask may use the fused loop.
for i,off in enumerate((0x608,0x680,0x460,0x648,0x788,0x438,0x7d8,0x3c8)):
    v.expect({10009+2*i:f'ldr x5, [sp, #{off:#x}]'})
    assert v.op(10010+2*i).mnemonic==('cbz' if i in (0,7) else 'cbnz')
v.expect({9813:'cmp x11, x24',10025:'ldrb w13, [x5]',10030:'cmp w14, #0x6e',
          10033:'cmp w14, #0x65',10039:'cmp w14, #0x73',10041:'ldr x17, [sp, #0x640]',
          10043:'mov x1, #0',10044:'ldr x16, [sp, #0x640]',10047:'sub x9, x6, x0',
          10048:'cmp x9, #4',10050:'ldr w9, [x0], #4',10051:'sub x10, x6, x0',
          10052:'cmp x9, x10',10054:'add x10, x0, x9',10057:'mov x17, #0',
          10060:'mov x0, x10',10061:'subs x4, x4, #1',10063:'cmp x0, x6',
          10066:'sub x15, x15, #8',10070:'ldxr x2, [x15]',10072:'stxr w5, x16, [x15]',
          10074:'add x7, x7, #1',10076:'ldxr x2, [x15]',10078:'stxr w5, x2, [x15]',
          10083:'cmp x4, #2, lsl #12',10085:'ldr x3, [sp, #0x240]',
          10086:'mov x5, #0x25000000',10088:'add x5, x3, #0x20, lsl #12',
          10090:'stp xzr, xzr, [x2], #0x10',10095:'ubfx x14, x15, #6, #0xd',
          10096:'add x5, x3, x14, lsl #4',10099:'cmp x2, x15',10105:'stp x15, x14, [x5]',
          10109:'add x5, x3, #0x20, lsl #12',10110:'sub x22, x22, x11',
          10112:'add x13, x13, x11',10113:'mov x6, x18'})
assert (1<<13)*16==0x20<<12
for pc,kind in [(5578,'cbnz'),(10026,'cbnz'),(10049,'b.lo'),(10053,'b.hi'),
                (10055,'cbnz'),(10056,'cbz'),(10064,'b.eq'),(10067,'cbz'),
                (10073,'cbnz'),(10079,'cbnz'),(10100,'b.ne')]:
    assert v.op(pc).mnemonic==kind

# File workers may share a page table on a single pass. The existing
# guard on immediate predicate state and the guarded stack are unchanged.
v.expect({9674:'ldr x9, [sp, #0x608]',10115:'ldr x9, [sp, #0x788]',
          10117:'ldr x9, [sp, #0x648]'})
for pc in (9673,9675,9677,9679,10116,9681,9683,9685,9687,9689,9691):
    v.targets({pc:9698})
    assert v.op(pc).mnemonic==('cbz' if pc==9675 else 'cbnz')

# For lengths >=16 mix full pairs and compare every byte, regardless of
# the hash and length tag. Each final window stays within both spans.
v.expect({10120:'cmp x9, #0x10',10122:'ldp x5, x15, [x14], #0x10',
          10123:'add x13, x13, x5',10124:'eor x13, x13, x15, ror #23',
          10127:'subs x5, x10, x14',10129:'cmp x5, #0x10',
          10130:'sub x5, x10, #0x10',10131:'csel x14, x14, x5, hs',
          10134:'subs x2, x9, #0x10',10137:'ldr q0, [x0, x14]',
          10138:'str q0, [x5, x14]',10140:'subs x14, x14, #0x10',
          10141:'csel x14, x14, xzr, hs',10144:'subs x2, x9, #0x10',
          10147:'add x5, x15, #4',10148:'ldr q0, [x0, x14]',10149:'ldr q1, [x5, x14]',
          10150:'eor v0.16b, v0.16b, v1.16b',10151:'umaxv b0, v0.16b',
          10152:'fmov w2, s0',10155:'subs x14, x14, #0x10',10156:'csel x14, x14, xzr, hs'})
for pc in (10121,10135,10145):
    assert v.op(pc).mnemonic=='b.lo'
for n in [*range(16,528),65535,65536,65537,1048575,1048576]:
    left = 0
    while left+16<n:
        nxt = min(left+16,n-16)
        assert left<nxt<=left+16 and nxt+16<=n
        left = nxt
    assert left+16==n
    right = n-16
    while right:
        nxt = max(0,right-16)
        assert 0<=nxt<right<=nxt+16<=n
        right = nxt

# Trace the non-partitioned intern routine. Its callers keep a cache
# cursor, a count, an empty-key flag, the aggregate and both page ends live.
work = [5392]
visited = set()
protected = {f'{reg}{n}' for reg in 'wx' for n in (0,1,3,4,6,7,10,11,16,17,18,22)}
while work:
    pc = work.pop()
    if pc in visited or pc in (4886,5578,8008):
        continue
    visited.add(pc)
    op = v.op(pc)
    written = {op.reg_name(r) for r in op.regs_access()[1]}
    assert not (written & protected), (pc,op.op_str,written)
    assert op.mnemonic not in ('bl','blr','br','ret','svc')
    if pc==6549:
        assert op.mnemonic=='cbz'
        v.targets({pc:6156})
        work.append(6156)
        continue
    if op.mnemonic.startswith('b.') or op.mnemonic in ('b','cbz','cbnz','tbz','tbnz'):
        work.append(op.operands[-1].imm//4)
    if op.mnemonic!='b':
        work.append(pc+1)
assert {5407,5450,5671,10122,10138,10151}<=visited
print('Verified byte spans, worker guards, exact membership and live registers during key lookup')
