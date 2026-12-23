"""Prove that file advice never rewrites the parser's saved input window."""
import sys
from packed_image import Image, cs

prev = Image(sys.argv[1],11004)
v = Image(sys.argv[2],11033,prev)
assert v.diff(prev)=={12,1636,2605,9975,9995,9997}
assert len(list(cs.disasm(v.body[11004*4:],11004*4)))==29
# The whole slot is reset on new opens. mmap, close and fadvise all load
# only the descriptor. The old SP, descriptor and size survive both frames.
v.expect({12:'ldr w4, [sp, #0x208]',1563:'str xzr, [sp, #0x208]',
          1619:'str x0, [sp, #0x208]',1636:'ldr w0, [sp, #0x208]',
          2605:'ldr w0, [sp, #0x208]',9975:'ldr w0, [sp, #0x208]',
          9986:'stp x0, x1, [sp, #-0x40]!',9989:'ldr x15, [sp, #0x40]',
          9990:'sub x1, x0, x15',9991:'sub x15, x18, x15',9992:'sub x2, x15, x1',
          9997:'ldr w0, [sp, #0x248]',10007:'ldp x0, x1, [sp], #0x40',
          11004:'ldr w8, [sp, #0x24c]',11007:'cmp x2, #0x10, lsl #12',
          11009:'sub sp, sp, #0x80',11010:'ldr w0, [sp, #0x2c8]',11011:'mov x1, sp',
          11012:'mov x8, #0x50',11013:'svc #0',11014:'mov w8, #1',
          11016:'ldr w0, [sp]',11017:'ubfx w8, w0, #8, #0xc',11018:'add sp, sp, #0x80',
          11020:'ldr x0, [sp, #0x40]',11021:'ldr x1, [sp, #0x250]',11022:'mov x2, #0',
          11023:'mov x8, #0xe9',11024:'svc #0',11025:'mov w8, #2',
          11026:'str w8, [sp, #0x24c]',11028:'mov w8, #1',11029:'str w8, [sp, #0x24c]',
          11030:'sub x1, x15, x2',11031:'mov x3, #3'})
v.targets({9994:10005,9995:11004,11005:10005,11006:11031,11008:11030,
           11015:11018,11019:11028,11027:10005,11032:9996,10008:1225})
for pc, op, reg in [(11005,'tbnz','w8, #1,'),(11006,'cbnz','w8,'),
                    (11008,'b.lo',''),(11015,'cbnz','x0,'),(11019,'cbnz','w8,')]:
    assert v.op(pc).mnemonic==op and v.op(pc).op_str.startswith(reg)
assert 0x208+0x40+0x80==0x2c8 and 0x20c+0x40==0x24c and 0x20c+4==0x210
assert 0x210+0x40==0x250
# Linux ARM64 struct stat occupies 128 bytes. All direct SP-relative
# accesses inside the detour have known owners and addresses.
assert {p for p in range(11004,11033) if 'sp' in v.op(p).op_str}=={
    11004,11009,11010,11011,11016,11018,11020,11021,11026,11029}
for filename,site in zip(sys.argv[3:],[11013,11024],strict=True):
    reject = Image(filename,11033,v)
    assert reject.diff(v)=={site}
    reject.expect({site:'mov x0, #-1'})
print('Verified advisory device classification, descriptor widths, fallback and stack restoration')
