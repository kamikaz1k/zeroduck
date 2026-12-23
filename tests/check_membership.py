"""Bound the variable-length literal index and verify every match exit."""
import sys
from packed_image import Image, cs

prev = Image(sys.argv[1], 11033)
v = Image(sys.argv[2], 11095, prev)
assert v.diff(prev) == {6367,6368,6369,6370,6371,6379,6387,6393,6400,
                        6401,6435,6441,6448}
assert len(list(cs.disasm(v.body[11033*4:],11033*4))) == 62
v.targets({6360:6363,6364:6437,6437:6440,6438:4824,6439:6365,6443:6449,
           6445:6442,6447:6442,6448:11033,6453:4824,6455:4824,
           11036:6372,11038:11035,11040:11035,6386:4886,6389:6392,
           6393:11041,11043:6394,6396:6399,6398:6405,6399:6415,6401:11044,
           11048:11076,11082:11049,11049:6402,6402:6407,6404:6394,6406:6395,
           6413:6359,6419:6423,6422:6417,6423:6428,6427:6424})
# One comma has been read at 11033. Both passes count empty items, even
# at either end. Headers are [bitmap, 8192 bucket heads], with X2 at +8.
v.expect({6440:'mov x13, x5',6441:'mov w14, #1',6442:'ldrb w15, [x13], #1',
          6444:'cmp w15, #0x2c',11033:'mov x9, #0x10000',11034:'add x9, x9, #0x38',
          11035:'ldrb w15, [x13], #1',11037:'cmp w15, #0x2c',
          11039:'add x9, x9, #0x18',6372:'stp x0, x1, [sp, #-0x60]!',
          6374:'stp x4, x5, [sp, #0x20]',6379:'mov x1, x9',6380:'mov x2, #3',
          6381:'mov x3, #0x22',6384:'mov x8, #0xde',6385:'svc #0',
          6387:'add x2, x0, #8',6390:'str x2, [sp, #0x6d0]',
          6392:'str x2, [sp, #0x6d8]',11041:'add x4, x2, #0x10, lsl #12',
          11042:'ldr x0, [sp, #0x28]',6394:'mov x10, x0',6395:'ldrb w3, [x10]',
          6397:'cmp w3, #0x2c',6403:'add x0, x10, #1',6405:'add x10, x10, #1',
          6412:'ldp x0, x1, [sp], #0x60',6435:'and x9, x9, #0x1fff',
          6400:'ldr x14, [x2, x9, lsl #3]',11044:'sub x13, x10, x0',
          11045:'stp x0, x13, [x4]',11046:'str x14, [x4, #0x10]',
          11047:'str x4, [x2, x9, lsl #3]',11076:'mov x15, #1',
          11077:'lsl x15, x15, x13',11078:'ldur x14, [x2, #-8]',
          11079:'orr x14, x14, x15',11080:'stur x14, [x2, #-8]',
          11081:'add x4, x4, #0x18'})
assert 0x6d0-96 == 0x670 and 0x6d8-96 == 0x678
for n in (2,3,64,4096,65537,131071,2**21):
    size = 0x10000 + 0x38 + 24*(n-2)
    assert 8 + 8*(0x1fff+1) == 8 + 0x10000
    assert 8 + 0x10000 + 24*n == size < 2**32
# A clear length bit can reject. Otherwise a chain hit must pass the
# length test and every byte of the payload. Restore both saved registers.
v.targets({6367:11071,11074:11069,11075:6415,6368:11050,11052:11069,11055:11065,
           11056:11083,11085:11057,11058:11067,11062:11065,11064:11057,
           11090:11065,11091:11067,11094:11087,11066:11052,11068:4818,11070:4820})
v.expect({6365:'stp x2, x30, [sp, #-0x10]!',6366:'mov x2, x9',
          11071:'sub x13, x10, x0',11072:'ldur x14, [x2, #-8]',
          11073:'lsr x14, x14, x13',11050:'ldr x2, [x2, x9, lsl #3]',
          11051:'sub x9, x10, x0',11053:'ldp x13, x14, [x2]',11054:'cmp x14, x9',
          11065:'ldr x2, [x2, #0x10]',11083:'mov x14, #0',11084:'cmp x9, #8',
          11057:'cmp x14, x9',11059:'ldrb w15, [x13, x14]',
          11060:'ldrb w30, [x0, x14]',11061:'cmp w15, w30',11063:'add x14, x14, #1',
          11086:'sub x14, x9, #8',11087:'ldr x15, [x13, x14]',
          11088:'ldr x30, [x0, x14]',11089:'cmp x15, x30',11092:'subs x14, x14, #8',
          11093:'csel x14, x14, xzr, hs',11067:'ldp x2, x30, [sp], #0x10',
          11069:'ldp x2, x30, [sp], #0x10'})
for pc, kind in {11036:'cbz',11038:'b.ne',11052:'cbz',11055:'b.ne',
                 11058:'b.eq',11062:'b.ne',11074:'tbz',11085:'b.lo',
                 11090:'b.ne',11091:'cbz'}.items():
    assert v.op(pc).mnemonic == kind
assert v.op(11074).op_str.startswith('w14, #0, ')
for length in range(8,258):
    end = length
    offset = length-8
    while True:
        assert 0 <= offset <= end <= offset+8 <= length
        if not offset:
            break
        end, offset = offset, max(0, offset-8)
print('Checked IN index sizes, empty members, chain links, length mask and exact match bounds')
