"""The active bit must reflect the saved score even at a new page."""
import sys

from packed_image import Image
from check_reuse_pairs import check_live, check_registers

_, src, page, probe, hit, sleep, resume, skip, start, ready, check, guard, before, prior = sys.argv
base = Image(src,12183)
first = Image(page,12191,base)
assert first.diff(base)=={1193}
first.targets({2054:1705,2060:1191,1193:12183,12185:12190,12190:1194})
first.expect({2053:'ldr x30, [sp, #0x78]',1192:'mov x5, #0x2c00000',
              12183:'add x5, x30, x5',12184:'ldr x2, [sp, #0x648]',
              12186:'nop ',12187:'ldr w2, [x5, #0x200]',
              12188:'tst w2, #0x80000000',12189:'cinc x5, x5, pl',
              1194:'fmov d22, x5',11110:'fmov x10, d22'})
assert first.op(12185).mnemonic=='cbz'
short = Image(probe,12193,first)
assert short.diff(first)=={11117,12174,12175}
short.targets({11116:11130,11117:12191,12191:12181,12192:12171,12182:11118})
short.expect({11114:'ldr x10, [x5]',11115:'tst x10, #0xfff',
              12173:'add w12, w12, #0x100',12174:'cmp w12, #2, lsl #12',
              12175:'mov w2, #-0x40000',12176:'csel w12, w2, w12, ge',
              12181:'add x10, x1, #1, lsl #12'})
assert short.op(12191).mnemonic=='cbz' and short.op(12191).op_str.startswith('x10, ')
for v in (first,short):
    check_live(v,True,True,cache_write=12180)
    check_registers(v)
    v.targets({11111:12155,12162:12166,12165:11113,12170:11413})
    v.expect({1971:'mov x10, #0x22000000',1972:'add x10, x0, x10',
              1973:'str x10, [sp, #0x78]',2053:'ldr x30, [sp, #0x78]',
              1192:'mov x5, #0x2c00000',1198:'sub x30, x30, #1',
              11113:'add x5, x10, x15, lsl #3',12155:'sub x10, x10, #1',
              12171:'sub x10, x5, x15, lsl #3',12172:'ldr w12, [x10, #0x200]',
              12177:'str w12, [x10, #0x200]',12178:'tst w12, #0x80000000',
              12179:'cinc x10, x10, pl',12180:'fmov d22, x10'})
    # X30 is biased *after* the cursor array is formed. It is the
    # group reference, not the cache address, that needs a minus one.
    for scratch in (0x10000,0x7fff0000,0x7f12340000):
        group=scratch+0x22000000
        base=group+0x2c00000
        assert base%4096==0
        for score in (0,1,0x7fffffff,0x80000000,0xfffffe00,0xffffffff):
            tagged=base+int(score<0x80000000)
            cursor=tagged-(tagged&1)
            assert cursor==base and not tagged&0xffe
            for channel in (0,1,62,63):
                slot=cursor+8*channel
                assert slot%8==0 and slot+8<=base+0x200
                assert slot-8*channel+0x200==base+512
    # All 64 initial blocks can be open before a thousand pairs have
    # arrived. Charging them immediately would consume two samples.
    assert 64*256==2*8192 and 8192==2*4096 and 262144==64*4096
for name,pc,op in ((hit,12166,'b'),(sleep,12176,'b.ge')):
    v = Image(name,12193,short)
    assert v.diff(short)=={pc} and v.op(pc).mnemonic==op
    v.targets({pc:4886})
for name,pc,op,target in ((resume,12176,'cbz',12177),(skip,12189,'b.mi',1194)):
    v = Image(name,12196,short)
    assert v.diff(short)=={pc} and v.op(12193).mnemonic==op
    v.targets({pc:12193,12193:4886,12195:target})
    assert v.op(12194).bytes==short.op(pc).bytes
v=Image(start,12193,short)
assert v.diff(short)=={12186}
assert v.op(12186).mnemonic=='tbnz' and v.op(12186).op_str.startswith('w5, #0, ')
v.targets({12186:4886})
v=Image(check,12197,short)
assert v.diff(short)=={11113}
v.expect({12193:'tst x10, #0xfff',12195:'add x5, x10, x15, lsl #3'})
v.targets({11113:12193,12194:4886,12196:11114})
assert v.op(12194).mnemonic=='b.ne'
for old,new,base_image,pc in ((before,ready,short,12193),(prior,guard,first,12191)):
    correct=Image(new,pc+4,base_image)
    archived=Image(old,pc+4,correct)
    assert correct.diff(base_image)=={11111} and archived.diff(correct)=={12186}
    archived.expect({12186:'sub x5, x5, #1'})
    correct.expect({pc:'tst x10, #0xffe'})
    correct.targets({11111:pc,pc+1:4886,pc+2:12155,pc+3:11113})
    assert correct.op(pc+1).mnemonic=='b.ne'
    assert correct.op(pc+2).mnemonic=='tbnz' and correct.op(pc+2).op_str.startswith('w10, #0, ')
    # The historical subtraction maps a negative saved balance to
    # base-1. The active branch then subtracts again, yielding base-2.
    assert (0x1000-1)&0xffe and (0x1000-2)%8==6
print('Verified aligned cursors, active bits, cross-page filter state and runtime detector paths')
