"""Check lifetimes of resolved byte dictionaries and optional compact copies."""
import sys
from packed_image import Image

base=Image(sys.argv[1],12312)
v,small,build,reuse,foreign,other=(Image(p,12328,base) for p in sys.argv[2:])
assert v.diff(base)=={8412,12178}
# The dictionary decoder is separate from the PLAIN decoder and accepts
# only a fixed private destination. The source of a deferred dictionary
# can belong to a different worker. The destination never does.
v.targets({2794:2804,2803:8957,8969:8411,8970:2804,8976:10880,
           10882:10885,10884:8977,10887:8977,8980:8411,
           8410:8390,8412:12312,12314:8400,8401:2816,2851:11491,
           11935:11981,11937:11981,11939:12155,12162:12170,
           12164:12170,12165:12170,12169:12171,12170:11981,
           12178:12315,12319:12170,12324:12198,12327:12181})
v.expect({1228:'stp x12, xzr, [sp, #0x48]',751:'ldr x10, [sp, #0x50]',
          752:'ldr x11, [sp, #0x58]',2793:'cmp x4, #0xc',
          2800:'ldr x1, [sp, #0x10]',2801:'mov x2, #0x1a000000',
          2802:'add x1, x1, x2',2804:'str x0, [sp, #0x50]',
          8974:'ldr x1, [sp, #0x10]',8977:'mov x2, #0x1a000000',
          8978:'add x1, x1, x2',8979:'ldr x4, [sp, #0x58]',
          8981:'str x0, [sp, #0x50]',2816:'mov x3, x1',2850:'mov x0, x3',
          8411:'str x8, [sp, #0x7b8]',12168:'cmp x11, #0x10, lsl #12',
          12181:'mov x5, x11',12198:'ldr x30, [sp, #0x78]',
          12312:'add x5, x1, #0x80, lsl #12',12313:'str xzr, [x5]',
          12315:'ldr x5, [sp, #0x10]',12316:'mov x2, #0x1a000000',
          12317:'add x5, x5, x2',12318:'cmp x10, x5',
          12320:'add x2, x10, #0x80, lsl #12',12321:'ldr x5, [x2]',
          12322:'mov x1, x10',12323:'add x10, x2, #8',
          12325:'str x10, [x2]',12326:'mov x2, x10'})
assert v.op(12319).mnemonic=='b.ne' and v.op(12324).mnemonic=='cbnz'
assert v.op(12324).op_str.startswith('x5, ')
# Any larger table can overwrite the marker but cannot consult it.
assert v.op(12169).mnemonic=='b.ls'
assert small.diff(v)=={12168}
small.expect({12168:'cmp x11, #1, lsl #12'})
assert other.diff(v)=={12318}
other.expect({12318:'cmp x10, #0'})
for trial,pc,kind in ((build,12325,'b'),(reuse,12324,'cbnz'),(foreign,12319,'b.ne')):
    assert trial.diff(v)=={pc} and trial.op(pc).mnemonic==kind
    trial.targets({pc:73})
assert reuse.op(12324).op_str.startswith('x5, ')
for count in (0,1,4096,4097,65535,65536,65537,1<<24):
    begin=416<<20
    marker=begin+(128<<12)
    end=begin+8*count
    assert end<=544<<20
    if count<=65536:
        assert end<=marker and marker+8+4*count<=417<<20
    else:
        assert count>65536 and end>marker
# BL 8411 is for dictionaries. A PLAIN byte page intervening between
# ID pages must not invalidate the marker.
edges=set()
for i in range(12328):
    try:
        op=v.op(i)
    except StopIteration:
        continue
    if op.mnemonic in ('b','bl','cbz','cbnz','tbz','tbnz') or op.mnemonic.startswith('b.'):
        if op.operands[-1].imm in (8411*4,8412*4):
            edges.add((i,op.mnemonic))
assert edges=={(8969,'bl'),(8980,'bl')},edges
print('Verified dictionary invalidation, private ownership, bounds, nullable fallback and reuse detectors')
