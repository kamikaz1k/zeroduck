"""A known-full partition may skip the reservation, but never the shared set."""
import sys
from packed_image import Image

_,base,active,stock,recent,small,sample,hit,hot,real,used=sys.argv
for source,words,path,reduced,trip,normal,pc,setpc in (
        (base,12155,stock,small,hit,real,12155,12158),
        (active,12183,recent,sample,hot,used,12183,12185)):
    old=Image(source,words)
    v=Image(path,setpc+3,old)
    tiny=Image(reduced,setpc+3,v)
    assert v.diff(old)=={11117,11121}
    v.targets({11108:6180,11116:11130,11117:pc,11121:setpc,11124:11119,
               11136:6180,11157:11198,pc:11135,setpc+2:11135})
    v.expect({11109:'and x15, x4, #0x3f',11113:'add x5, x10, x15, lsl #3',
              11114:'ldr x10, [x5]',11115:'tst x10, #0xfff',
              11118:'add x12, x10, x15, lsl #3',
              11119:'ldxr x10, [x12]',11120:'cmp x10, #0x800, lsl #12',
              11122:'add x2, x10, #1, lsl #12',11123:'stxr w15, x2, [x12]',
              11130:'stp x14, x16, [x10], #0x10',11131:'str x10, [x5]',
              11135:'mov x15, #0',11156:'cmp x12, #0x800, lsl #12',
              setpc:'mov x10, #-0x1000',setpc+1:'str x10, [x5]'})
    assert v.op(11116).mnemonic=='b.ne'
    assert v.op(11121).mnemonic==v.op(11157).mnemonic=='b.hs'
    assert v.op(pc).mnemonic=='tbnz' and v.op(pc).op_str.startswith('x10, #0x3f, ')
    if source==base:
        assert v.op(pc+1).bytes==old.op(11117).bytes
        v.targets({pc+2:11118})
    else:
        v.targets({pc+1:12171})
    assert tiny.diff(v)=={11120,11156}
    tiny.expect({11120:'cmp x10, #4, lsl #12',11156:'cmp x12, #4, lsl #12'})
    for reader,original in ((trip,tiny),(normal,v)):
        check=Image(reader,setpc+3,original)
        assert check.diff(original)=={pc}
        check.targets({pc:4886})
        assert check.op(pc).mnemonic=='tbnz' and check.op(pc).op_str.startswith('x10, #0x3f, ')
# A new reservation is made strictly on a page boundary. No valid
# pointer into either mapping can have bit 63 set. Reserved lengths grow
# in 4096-byte steps until all producers finish.
marker=(1<<64)-4096
assert marker>>63 and not marker&4095
for limit in (4096,8<<20):
    for page in (0x1000,0x100000000,0x7f00000000):
        for partition in (0,17,63):
            start=page+(8<<20)+(partition<<23)
            for offset in (0,limit-4096):
                for i in range(257):
                    cursor=start+offset+16*i
                    assert (not cursor&4095)==(i in (0,256))
                    assert cursor>>63==0 and cursor!=marker
                    assert cursor<=page+(520<<20)
print('Verified retired cursor sentinel, monotonic reservations, forced capacity and full replay')
