"""Preserve exact equality and all replay paths when carrying a hash word."""
import sys
from packed_image import Image

_, ref, cached, fresh, small, reject, clash, spill = sys.argv
base=Image(ref,12155)
v=Image(cached,12184,base)
plain=Image(fresh,12190,v)
assert v.diff(base)=={11075,11117,11130,11153,*range(11176,11181),11203,11456,11457,11458}
assert plain.diff(v)=={*range(11176,11181),11456,11457,11458,12175}
v.targets({11178:11453,11457:11461})
v.expect({11176:'lsr x4, x14, #0x20',11177:'add x14, x18, w14, uxtw',
          11456:'ldr w10, [x10, #4]',12175:'orr x2, x2, x4, lsl #32'})
plain.targets({11176:12184,12186:11177,11180:11453,11457:12187,12189:11458})
plain.expect({12184:'add x14, x18, w14, uxtw',12185:'eor x4, x16, x14, ror #23',
              11456:'ldp x10, x12, [x10]',12187:'add x10, x18, w10, uxtw',
              12188:'eor x10, x12, x10, ror #23',12175:'nop '})
for image in (v,plain):
    image.targets({11075:12155,12157:11076,11117:12158,12158:12171,
                   12160:12162,12164:12168,12166:12163,12167:12171,
                   12170:4886,12172:11118,11130:12173,12177:11131,
                   11153:12178,12180:11154,11157:11198,11158:11198,
                   11175:11195,11186:11195,11202:11199,11203:12181,
                   12183:11332,11333:11105,11455:11326,11464:11326})
    image.expect({
        11071:'ldr x4, [sp, #0x608]',11077:'add x5, x5, #8',
        11087:'and x4, x4, #0x3ffff',11088:'add x10, x5, x4, lsl #4',
        11100:'add x5, x10, #8',11104:'add x14, x2, #8',
        11105:'eor x4, x16, x14, ror #23',11109:'and x15, x4, #0x3f',
        11120:'cmp x10, #0x800, lsl #12',11122:'add x2, x10, #1, lsl #12',
        11156:'cmp x12, #0x800, lsl #12',11165:'lsr x13, x13, #3',
        11174:'ldp x14, x16, [x0], #0x10',11184:'cmp x10, x14',
        11185:'ccmp x12, x16, #0, eq',11201:'ldp x14, x16, [x0], #0x10',
        11327:'and x4, x13, x4, lsr #6',11453:'add x10, x0, #0x70',
        11461:'and x10, x13, x10, lsr #6',11462:'add x10, x26, x10, lsl #4',
        12155:'ldr x5, [x1, #0x98]',12156:'add x5, x5, #0x400, lsl #12',
        12159:'ldr x2, [sp, #0x608]',12161:'ldr x2, [x1, #0x98]',
        12162:'add x10, x1, #0xa0',12163:'ldaxr x12, [x10]',
        12165:'stlxr w12, x2, [x10]',12168:'clrex ',12169:'cmp x12, x2',
        12173:'ldr x2, [x1, #0xa0]',12174:'sub w2, w14, w2',
        12176:'stp x2, x16, [x10], #0x10',12178:'ldr x18, [x25, #0xa0]',
        12179:'add x0, x0, #0x800, lsl #12',12181:'add x14, x18, w14, uxtw',
        12182:'mov x1, x25'})
    for pc in (11175,11202):
        assert image.op(pc).mnemonic=='cbz' and image.op(pc).op_str.startswith('x14, ')
    assert image.op(11186).mnemonic=='b.eq' and image.op(12170).mnemonic=='b.ne'
    # At this barrier logging is off, canonical reduction is on, and
    # composite mode cannot run. Verify X18 on every possible fallback.
    modes={11108:6180,11138:11141,11146:11147,11148:11149,7826:11145,7829:6124}
    image.targets({11108:6180,11138:11141,11146:2088,11148:2088,7826:11145,7829:6124})
    assert [image.op(pc).mnemonic for pc in modes]==['cbz','cbnz','cbz','cbnz','cbz','cbz']
    todo=[12179]
    reached=set()
    while todo:
        pc=todo.pop()
        if pc in reached or pc in (10286,4886):
            continue
        reached.add(pc)
        op=image.op(pc)
        assert not {'x18','w18'}&set(map(op.reg_name,op.regs_access()[1]))
        assert op.mnemonic not in ('ret','br','svc','blr','bl')
        if pc in modes:
            todo.append(modes[pc])
            continue
        if op.mnemonic in ('b','cbz','cbnz','tbz','tbnz') or op.mnemonic.startswith('b.'):
            todo.append(op.operands[-1].imm//4)
        if op.mnemonic!='b':
            todo.append(pc+1)
    assert {11174,11184,11218,11333,11461,12181,6180,11324}<=reached

short=Image(small,12184,v)
assert short.diff(v)=={11120,11156}
short.expect({11120:'cmp x10, #4, lsl #12',11156:'cmp x12, #4, lsl #12'})
bad=Image(reject,12184,v)
assert bad.diff(v)=={12169}
bad.expect({12169:'cmp x12, xzr'})
same=Image(clash,12184,v)
assert same.diff(v)=={11327}
same.expect({11327:'mov x4, #0'})
stop=Image(spill,12184,same)
assert stop.diff(same)=={11331}
stop.targets({11331:73})

# A nonzero offset survives wrap through 4 GiB. Only 20 bits above
# the six partition bits can participate in a local index.
for address in (1<<32,(1<<40)-4096,(1<<47)-(1<<31)):
    for offset in (8,(4<<20)-8,4<<20,(4<<20)+8,132<<20,(1<<30)-8):
        for h in (0,1,1<<26,(1<<32)-1,(1<<64)-1,0xfdb9753101234567):
            low=(address+offset-(address&0xffffffff))&0xffffffff
            pair=low|((h&0xffffffff)<<32)
            assert pair and address+(pair&0xffffffff)==address+offset
            for bits in range(9,21):
                mask=(1<<bits)-1
                assert (pair>>38)&mask==(h>>6)&mask
print('Verified carried hashes, counter bases, wrapped addresses, collisions and both replay paths')
