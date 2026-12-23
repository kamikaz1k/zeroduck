"""Read-only audit of alternative loops over 16-byte string blocks."""
import sys
from packed_image import Image

base = Image(sys.argv[1],12155)
one = Image(sys.argv[2],12162,base)
two = Image(sys.argv[3],12169,base)
audit, single, wrong = [Image(p,12187,base) for p in sys.argv[4:]]
assert one.diff(base)==two.diff(base)==set(range(10122,10133))
assert audit.diff(two)==single.diff(one)=={12161}
assert wrong.diff(audit)=={12156}
wrong.expect({12156:'add x13, x13, #1'})
base.expect({5392:'cmp x9, #0x100, lsl #12',5394:'mov x13, x9',
             5676:'mov x14, x0',10120:'cmp x9, #0x10',5402:'eor x13, x13, x13, lsr #8'})
base.targets({5393:4886,10121:11830,5403:6548})
base.expect({6548:'ldr x5, [sp, #0x680]'})


def same(v,start,original,n):
    assert v.body[start*4:(start+n)*4]==base.body[original*4:(original+n)*4]


for v in (one,two,audit,single,wrong):
    if v in (one,single):
        assert v.op(10122).mnemonic=='b.eq' and v.op(10130).mnemonic=='b.lo'
        v.targets({10122:12155,10130:10123,10131:12155})
        fast = 10123
    else:
        v.expect({10122:'sub x5, x9, #1'})
        assert v.op(10123).op_str.startswith('w5, #4, ') and v.op(10123).mnemonic=='tbz'
        assert v.op(12162).mnemonic=='b.eq' and v.op(10131).mnemonic=='b.lo'
        v.targets({10123:12162,10131:12163,10132:12155,12162:12155,12168:10124})
        same(v,12163,10122,5)
        fast = 10124
    same(v,fast,10122,5)
    v.expect({fast+5:'sub x5, x10, #0x10',fast+6:'cmp x14, x5',
              12155:'ldp x5, x15, [x10, #-0x10]'})
    if v!=wrong:
        v.expect({12156:'mov x14, x10'})
    same(v,12157,10123,4)
    if v in (one,two):
        v.targets({12161:5402})
    else:
        v.targets({12161:12169,12178:12183,12182:12172,12185:4886,12186:5402})
        v.expect({12169:'str x13, [sp, #-0x10]!',12170:'mov x14, x0',
                  12171:'mov x13, x9',12183:'ldr x5, [sp], #0x10',
                  12184:'cmp x5, x13'})
        same(v,12172,10122,6)
        same(v,12179,10129,3)
        assert v.op(12178).mnemonic=='b.eq' and v.op(12185).mnemonic=='b.ne'

# The permitted range ends at 1 MiB. Check every length, including all
# parity transitions, and the exact sequence on dense and large boundaries.
for n in range(16,(1<<20)+1):
    complete = (n-1)//16
    assert complete==(n-16+15)//16
    assert ((n-1) & 16)==16*(complete%2)
    assert 0<=n-16<=complete*16<n
    if n>512 and n not in (4095,4096,4097,65535,65536,65537,1048575,1048576):
        continue
    expected=[0]
    while expected[-1]+16!=n:
        expected.append(min(n-16,expected[-1]+16))
    assert expected==[*range(0,n-16,16),n-16]
    paired=[0] if (n-1)&16 else []
    while len(paired)*16<n-16:
        i=len(paired)*16
        paired.extend((i,i+16))
    assert [*paired,n-16]==expected
print('Verified both byte loops, the reference guard and all lengths from 16 to 1048576')
