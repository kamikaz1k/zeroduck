"""Keep the scalar reducer at 64 tasks and group partitions within their map."""
import sys

from packed_image import Image

base=Image(sys.argv[1],12080)
assert len(sys.argv) in (5,8)
for bits,path in zip((7,8,9),sys.argv[2:5],strict=True):
    parts=1<<bits
    width=29-bits
    length=1<<width
    v=Image(path,12087,base)
    assert v.diff(base)=={10286,10287,11109,11120,11125,11128,11154,11156,11327,11461}
    v.targets({10286:12080,12081:12084,12083:12085,12086:10287,10288:10346,
               10291:10286,10293:10286,10294:11150,11151:10353,11157:11198,
               11158:11198,11121:11135,11124:11119,11455:11326,11464:11326})
    v.expect({10282:'add x21, x25, #0x100',10283:'add x22, x25, #1, lsl #12',
              12080:'ldr x1, [sp, #0x640]',12082:f'mov x1, #{parts:#x}',
              12084:'mov x1, #0x40',12085:'ldxr x24, [x21]',10287:'cmp x24, x1',
              10289:'add x1, x24, #1',10290:'stxr w2, x1, [x21]',
              10292:'ldr x12, [x22, x24, lsl #3]',10353:'add x0, x23, x24, lsl #23',
              11109:f'and x15, x4, #{parts-1:#x}',11110:'mov x10, #0x2c00000',
              11113:'add x5, x10, x15, lsl #3',11117:'add x10, x1, #1, lsl #12',
              11118:'add x12, x10, x15, lsl #3',
              11120:f'cmp x10, #{length>>12:#x}, lsl #12',11122:'add x2, x10, #1, lsl #12',
              11125:f'and x15, x4, #{parts-1:#x}',11127:'add x12, x12, #0x800, lsl #12',
              11128:f'add x12, x12, x15, lsl #{width}',11150:'ldr x0, [sp, #0x640]',
              11153:'add x0, x0, #0x800, lsl #12',11154:f'add x0, x0, x24, lsl #{width}',
              11156:f'cmp x12, #{length>>12:#x}, lsl #12',
              11327:f'and x4, x13, x4, lsr #{bits}',11461:f'and x10, x13, x10, lsr #{bits}'})
    assert v.op(12081).mnemonic=='cbnz' and v.op(12081).op_str.startswith('x1, ')
    assert all(v.op(i).mnemonic=='b.hs' for i in (10288,11121,11157,11455))
    mib=1<<20
    assert 4096+parts*8<=8192 and 44*mib+parts*8<48*mib
    assert 8*mib+parts*length==520*mib
    assert length%4096==0 and 2*length<=16*mib
    for p in range(parts):
        start=8*mib+p*length
        assert start%4096==0 and 8*mib<=start<start+length<=520*mib
if len(sys.argv)==8:
    small,shared,failed=[Image(p,12087,v) for p in sys.argv[5:]]
    assert small.diff(v)=={11120,11156}
    small.expect({11120:'cmp x10, #1, lsl #12',11156:'cmp x12, #1, lsl #12'})
    assert shared.diff(v)=={11158}
    shared.targets({11158:11198})
    assert shared.op(11158).mnemonic=='b'
    assert failed.diff(v)=={11341}
    failed.expect({11341:'mov x0, #-0xc'})
    assert failed.op(11342).mnemonic=='tbnz'
    print('Verified full-partition, forced-replay and unavailable-map controls')
print('Verified three grouped partition sizes, scalar separation and exact replay thresholds')
