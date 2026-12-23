"""Verify four-byte slot controls and the instrumented composite probes."""
import sys

from packed_image import Image

four,two,room,near,middle,turn=(Image(p,12155) for p in sys.argv[1:7])
for base,v in ((four,room),(two,near)):
    assert v.diff(base)=={6181,6187}
    v.expect({6181:'add x12, x4, #8',6187:'sub x4, x4, #8'})
assert middle.diff(two)=={*range(6174,6179),6188,6189,6190}
middle.expect({6174:'sub x4, x4, #0x200, lsl #12',
               6175:'lsl x12, x4, #4',6176:'sub x4, x12, x4, lsl #1',
               6177:'add x4, x4, #0x400, lsl #12',6180:'and x4, x4, #0x1fffff',
               6181:'add x12, x4, #4',6182:'str x12, [sp, #0x618]',
               6184:'ldr x12, [sp, #0x618]',6185:'cmp x4, x12',
               6187:'sub x4, x4, #4',6189:'add x4, x4, #0x200, lsl #12',
               6191:'str xzr, [sp, #0x618]',6192:'and x4, x4, #0x1ffffff'})
middle.targets({6178:6191,6183:5982,6186:6192,6188:6174,6190:6181,6193:5982})
assert middle.op(6188).mnemonic=='tbnz' and middle.op(6188).op_str.startswith('w4, #0x15, ')
assert turn.diff(middle)=={6177,6180}
turn.expect({6177:'mov x4, #0x1ffffff',6180:'mov x4, #0'})
# The comparison is against the end, even where the last probes cross
# an adjacent bank. The test of bit 21 occurs after subtracting four.
start=1<<21
slots=1<<25
assert 2*start+14*start==slots
for i in (0,1,start//2,start-8,start-4,start-3,start-2,start-1):
    for n in range(2):
        last=i+n*start+4
        assert last<slots and ((last-4)>>21)==n
    tail=2*start+14*i
    assert 2*start<=tail<=slots-14
assert (slots-1+1)&(slots-1)==0
# One counter block in each of the eight producer slots, no helper
# writes or reducer visits in the single-predicate composite tests.
patch={6180:12155,5984:12162,6191:12169,5915:12176,10249:12183}
for orig,path in zip((four,two,room,near,middle),sys.argv[7:],strict=True):
    v=Image(path,12195,orig)
    assert v.diff(orig)==set(patch)
    v.targets(patch)
    for i,(pc,start) in enumerate(list(patch.items())[:4]):
        stem,reg=(12,10) if i==1 else (5,12)
        v.expect({start:f'ldr x{stem}, [sp, #0x3a8]',
                  start+2:f'ldr x{reg}, [x{stem}, #{0x340+8*i:#x}]',
                  start+3:f'add x{reg}, x{reg}, #1',
                  start+4:f'str x{reg}, [x{stem}, #{0x340+8*i:#x}]'})
        v.targets({start+1:start+5,start+6:pc+1})
        assert v.op(start+5).bytes==orig.op(pc).bytes
    v.expect({12183:'mov x9, #0',12184:'add x1, x19, x9, lsl #12',
              12185:'add x1, x1, #0x340',12186:'mov x2, #0x20',
              12187:'mov x0, #2',12188:'mov x8, #0x40',12189:'svc #0',
              12190:'add x9, x9, #1',12191:'cmp x9, x20'})
    assert v.op(12193).bytes==orig.op(10249).bytes
    v.targets({12192:12184,12194:10250})
    for pc in range(12155,12183):
        op=v.op(pc)
        assert not set(map(op.reg_name,op.regs_access()[1])) & {'nzcv','x14','x15','x16','x1','sp'}
print('Verified local probe ranges, scattered starts, wraparound and all five counter readers')
