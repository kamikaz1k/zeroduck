"""Check pointers into a partition's immutable log and both collision controls."""
import sys

from packed_image import Image

_, base, narrow, wide, one, two, spill, small = sys.argv
base = Image(base,12155)
narrow = Image(narrow,12169,base)
wide = Image(wide,12166,base)
collision = Image(one,12169,narrow)
other = Image(two,12166,wide)
for v,clash in ((narrow,collision),(wide,other)):
    assert v.diff(base)=={11164,*range(11180,11187),11190,11218,11462}
    assert clash.diff(v)=={11327,12155}
    clash.expect({11327:'mov x4, #0',12155:'mov x9, #0'})
    v.targets({11151:10353,11157:11198,11158:11198,11161:11164,11163:11160,
               11171:11169,11175:11195,11180:12155,11183:11190,11189:11329,
               11196:11174,11197:10286,11230:11195,11328:11181,11330:11181,
               11333:11105,11455:11326,11464:11326,12156:11453})
    v.expect({11154:'add x0, x0, x24, lsl #23',11155:'add x11, x0, x12',
              11156:'cmp x12, #0x800, lsl #12',11159:'mov x13, #0x1000',
              11160:'cmp x13, x12',11162:'lsl x13, x13, #1',
              11165:'lsr x13, x13, #3',11166:'sub x13, x13, #1',
              11167:'mov x3, x26',11168:'eor v0.16b, v0.16b, v0.16b',
              11169:'stp q0, q0, [x3], #0x20',11170:'cmp x3, x5',
              11174:'ldp x14, x16, [x0], #0x10',
              11187:'add x4, x4, #1',11188:'and x4, x4, x13',
              11195:'cmp x0, x11',11209:'mov x6, #0x1000000',
              11326:'mov x8, #0x80',11327:'and x4, x13, x4, lsr #6',
              11329:'subs x8, x8, #1',11461:'and x10, x13, x10, lsr #6'})
    assert v.op(11183).op_str.startswith('w10, ') and v.op(11183).mnemonic=='cbz'
    assert v.op(11157).mnemonic==v.op(11161).mnemonic=='b.hs'
    # The new tag is live until an exact match, a private insertion or
    # exhaustion of the probe budget. A mismatch never changes the tag.
    for pc in (*range(11453,11465),*range(11326,11331),*range(11181,11190),
               *range(12157,12164 if v is narrow else 12163)):
        op=v.op(pc)
        if op.mnemonic!='cmp':
            assert not set(map(op.reg_name,op.regs_access()[1])) & {'w9','x9'}

narrow.expect({
    11164:'add x5, x26, x13, lsr #1',11181:'add x5, x26, x4, lsl #2',
    11182:'ldr w10, [x5]',11184:'eor w12, w10, w9',11185:'tst w12, #0xfff00000',
    11218:'str w9, [x5]',11462:'add x10, x26, x10, lsl #2',
    12155:'lsr x9, x4, #6',12157:'and w10, w10, #0xfffff',
    12158:'sub x10, x11, x10, lsl #4',12164:'sub x10, x11, x0',
    12165:'lsr x10, x10, #4',12166:'add x10, x10, #1',
    12167:'bfxil w9, w10, #0, #0x14',
})
wide.expect({
    11164:'add x5, x26, x13',11181:'add x5, x26, x4, lsl #3',
    11182:'ldp w10, w12, [x5]',11184:'cmp w12, w9',
    11218:'stp w10, w9, [x5]',11462:'add x10, x26, x10, lsl #3',
    12155:'lsr x9, x4, #0x1a',12157:'sub x10, x11, x10',
    12163:'sub x10, x11, x0',12164:'add x10, x10, #0x10',
})
for v,tag,check,record in ((narrow,11186,12159,12168),(wide,11185,12158,12165)):
    v.targets({tag:12157,11190:check+5,check+3:11195,check+4:11187,record:11218})
    v.expect({check:'ldp x10, x12, [x10]',check+1:'cmp x10, x14',
              check+2:'ccmp x12, x16, #0, eq'})
    assert v.op(tag).mnemonic==v.op(check+3).mnemonic=='b.eq'
spill = Image(spill,12169,collision)
assert spill.diff(collision)=={11331}
spill.targets({11331:73})
small = Image(small,12169,narrow)
assert small.diff(narrow)=={11120,11156}
small.expect({11120:'cmp x10, #4, lsl #12',11156:'cmp x12, #4, lsl #12'})

# X12 starts at one or more full producer claims, with the full capacity
# taking shared replay. Slots never use the private counter cache at +16 MiB.
limit=8<<20
for n in range(4096,limit,4096):
    rounded=1<<(n-1).bit_length()
    slots=rounded>>3
    assert slots>=2*(n//16) and slots&(slots-1)==0
    assert slots*4==rounded//2 and slots*8==rounded and rounded<=limit
    assert (slots*4)%32==0
    for after in (16,n):
        index=((n-after)>>4)+1
        assert 0<index<(1<<20)
        assert n-index*16==n-(n-after+16)==after-16
print('Verified four and eight byte pair slots, exact comparison, collisions and replay bounds')
