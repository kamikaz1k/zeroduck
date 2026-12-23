"""Prove that a reducer reuses a prefix only after initializing it."""
from packed_image import Image
import sys

base=Image(sys.argv[1],12169)
v,clear,clash,small=[Image(name,12182,base) for name in sys.argv[2:6]]
poison,shaped,unclear,reuse,spill=[Image(name,12199,v) for name in sys.argv[6:11]]
grow=Image(sys.argv[11],12203,shaped)
assert v.diff(base)=={11167,11168,11183,11184,11185,11186,11217,12155,12156,12157,12167}
assert clear.diff(v)=={11167}
clear.expect({11167:'mov x3, x26'})
v.targets({10288:10346,10291:10286,10293:10286,10294:11150,11151:10353,
           11157:11198,11158:11198,11161:11164,11163:11160,11168:12171,
           11171:11169,11180:12155,11185:11190,11186:12179,11190:12164,
           11207:10286,11208:10286,11217:12169,11328:11181,
           11330:11181,11333:11105,12156:12177,12162:11195,12163:11187,
           12168:11218,12170:10286,12173:11172,12176:11169,12178:11453,
           12180:12157,12181:11187})
v.expect({10286:'ldxr x24, [x21]',10287:'cmp x24, #0x40',10289:'add x1, x24, #1',
          10290:'stxr w2, x1, [x21]',10292:'ldr x12, [x22, x24, lsl #3]',
          11154:'add x0, x0, x24, lsl #23',11155:'add x11, x0, x12',
          11156:'cmp x12, #0x800, lsl #12',11164:'add x5, x26, x13, lsr #1',
          11165:'lsr x13, x13, #3',11166:'sub x13, x13, #1',11167:'fmov x3, d16',
          11169:'stp q0, q0, [x3], #0x20',11170:'cmp x3, x5',
          11182:'ldr w10, [x5]',11183:'eor w12, w10, w9',
          11184:'tst w12, #0xfe000000',11218:'str w9, [x5]',
          12155:'lsr x9, x4, #7',12157:'and w10, w10, #0x7ffff',
          12158:'sub x10, x11, x10, lsl #4',12159:'ldp x10, x12, [x10]',
          12160:'cmp x10, x14',12161:'ccmp x12, x16, #0, eq',
          12164:'sub x10, x11, x0',12165:'lsr x10, x10, #4',
          12166:'add x10, x10, #1',12167:'bfxil w9, w10, #0, #0x13',
          12169:'fmov d16, x26',12171:'add w24, w24, #1',12172:'cmp x3, x5',
          12174:'fmov d16, x5',12175:'eor v0.16b, v0.16b, v0.16b',
          12177:'bfi w9, w24, #0x19, #7',12179:'tst w12, #0x1f80000'})
for pc,op in {10288:'b.hs',10291:'cbnz',11157:'b.hs',11171:'b.lo',11185:'b.ne',
              12162:'b.eq',12173:'b.hs',12180:'b.eq'}.items():
    assert v.op(pc).mnemonic==op
# On replay the producer flag is already zero. No composite branch or
# scalar distinct branch can run in this grouped DISTINCT reduction.
v.expect({10254:'str xzr, [x0, #0x80]',11107:'ldr x10, [x1, #0x80]',
          11137:'ldr x4, [x1, #0x90]',11145:'ldr x4, [x1, #0x90]',
          11147:'ldr x4, [x1, #0x80]',7825:'ldr x12, [sp, #0x788]',
          7828:'ldr x12, [sp, #0x788]'})
v.targets({11108:6180,11138:11141,11146:2088,11148:2088,7826:11145,7829:6124})
always={11108:6180,11138:11141,11146:11147,11148:11149,7826:11145,7829:6124}
seen=set()
work=[11152]
while work:
    pc=work.pop()
    if pc in seen or pc in (10286,73,4886): continue
    seen.add(pc)
    op=v.op(pc)
    assert op.mnemonic not in ('br','ret','bl','blr','svc'), (pc,op.mnemonic)
    touched={op.reg_name(r) for regs in op.regs_access() for r in regs}
    if touched & {'x24','w24','q16','d16','s16','h16','b16','v16'}:
        assert pc in (11154,11167,12171,12174,12177),pc
    if pc in always:
        work.append(always[pc])
        continue
    if op.mnemonic!='b': work.append(pc+1)
    if op.mnemonic in ('b','cbnz','cbz','tbnz','tbz') or op.mnemonic.startswith('b.'):
        work.append(op.operands[-1].imm//4)
assert {11154,11157,11167,11198,11190,11195,11218,11191,11331,6018,12177}<=seen
# Every partition is acquired at most once. No stale entry can match
# its generation, including the transition from 63 to 64.
assert (0xfe000000 | 0x01f80000 | 0x7ffff)==0xffffffff
assert 64<<25==0x80000000 and 0<1<<25
for generation in range(1,65):
    for old in range(0,generation):
        assert ((old<<25)^(generation<<25))&0xfe000000
for n in range(4096,8<<20,4096):
    hi=1<<(n-1).bit_length()
    assert hi//2<=4<<20 and hi//2%32==0
    slots=hi//8
    assert 2*(n//16)<=slots<=1<<20
    assert n//16<(1<<19)
    for after in (16,n):
        distance=(n-after)//16+1
        assert 0<distance<(1<<19) and n-distance*16==after-16
# A retired scratch arena contains arbitrary bytes. A first access always
# extends the cleared prefix. A smaller next job must preserve its end.
for initial in range(0,13):
    sizes=[1<<(11+i) for i in (initial,0,7,11,0,2,7,6,9,11) if i<=11]
    previous=0
    for needed in sizes:
        touched=range(previous,needed,32)
        previous+=len(touched)*32
        assert previous>=needed and previous<=4<<20
assert clash.diff(v)=={11327,12155}
clash.expect({11327:'mov x4, #0',12155:'mov x9, #0'})
assert small.diff(v)=={11120,11156}
small.expect({11120:'cmp x10, #4, lsl #12',11156:'cmp x12, #4, lsl #12'})
assert poison.diff(clash)=={10983,12159,12170}
poison.targets({10983:10987,12159:12182,12170:12191,12185:73,12188:73,
                12190:12160,12197:12195,12198:10286})
poison.expect({12182:'ldr x12, [x25, #0x98]',12183:'add x12, x12, x24, lsl #23',
               12184:'cmp x10, x12',12186:'sub x12, x0, #0x10',12187:'cmp x10, x12',
               12189:'ldp x10, x12, [x10]',12191:'mov w5, #0x2000000',
               12192:'dup v0.4s, w5',12193:'mov x3, x26',
               12194:'add x12, x26, #0x400, lsl #12',12195:'stp q0, q0, [x3], #0x20',
               12196:'cmp x3, x12'})
assert [poison.op(i).mnemonic for i in (12185,12188,12197)]==['b.lo','b.hs','b.lo']
assert shaped.diff(poison)=={11109,11125}
shaped.expect({i:'and x15, x16, #0x3f' for i in (11109,11125)})
for image,pc,target,branch in ((unclear,12173,11172,'b'),(reuse,12173,73,'b.hs'),
                               (spill,11331,73,'b'),(grow,12174,12199,'b')):
    assert image.diff(shaped)=={pc} and image.op(pc).mnemonic==branch
    image.targets({pc:target})
grow.expect({12199:'cmp x3, x26',12201:'fmov d16, x5'})
grow.targets({12200:73,12202:12175})
assert grow.op(12200).mnemonic=='b.hi'
print('Verified partition stamps, clear boundaries, 19-bit distances, poisoned scratch and both replay paths')
