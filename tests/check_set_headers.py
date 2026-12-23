"""Bound the scalar DISTINCT record variants and verify first-use ownership."""
import sys
from packed_image import Image, cs

old=Image(sys.argv[1],12065)
header=Image(sys.argv[2],12094,old)
bit=Image(sys.argv[3],12101,header)
limit=Image(sys.argv[4],12101,bit)
assert header.diff(old)=={5646}
assert bit.diff(header)==set(range(5810,5817))|{8990,12070,12092}|set(range(10066,10076))
assert limit.diff(bit)=={12083}
for image, words in [(header,29),(bit,36)]:
    assert len(list(cs.disasm(image.body[4*12065:],4*12065)))==words
    image.targets({5646:12065,12066:8445,12069:8445,12078:12089,12083:8008,
                   12085:5645,12088:12090,12093:5439})
    image.expect({5270:'str xzr, [sp, #0x610]',5673:'str xzr, [sp, #0x638]',
                  5644:'ldr x14, [sp, #0x630]',5645:'ldr x15, [sp, #0x638]',
                  12065:'ldr x5, [sp, #0x680]',12067:'ldr x5, [sp, #0x640]',
                  12068:'cmp x5, x14',12071:'and x2, x2, #0xfffffffffffffff8',
                  12072:'mov x5, #0x20',12073:'cmp x2, x5',12074:'csel x2, x2, x5, hs',
                  12075:'ldr x5, [sp, #0x610]',12076:'sub x5, x5, x15',
                  12077:'cmp x5, x2',12079:'add x2, x2, #0x18, lsl #12',
                  12080:'ldxr x15, [x14]',12081:'add x5, x15, x2',
                  12082:'sub x2, x5, #1',12084:'stxr w2, x5, [x14]',
                  12086:'str x5, [sp, #0x610]',12087:'sub x2, x5, #0x18, lsl #12',
                  12089:'add x2, x15, x2',12090:'str x2, [sp, #0x638]',
                  12091:'add x15, x14, x15',5439:'str w9, [x15]'})
    for pc,kind in [(12066,'cbnz'),(12069,'b.ne'),(12078,'b.hs'),(12085,'cbnz')]:
        assert image.op(pc).mnemonic==kind
    assert image.op(12083).op_str.startswith('w2, #0x1e, ')
limit.targets({12083:8008})
assert limit.op(12083).op_str.startswith('w2, #0x17, ')
header.expect({12070:'add x2, x9, #0x13',12092:'add x15, x15, #8',
               5810:'sub x15, x15, #8',10066:'sub x15, x15, #8'})
bit.expect({12070:'add x2, x9, #0xb',12094:'and w5, w5, #0x7fffffff',
            12095:'cmp w5, w9',12097:'sub x15, x15, #8',12099:'add x7, x7, #1'})
assert bit.op(12092).mnemonic=='nop'
bit.targets({8990:12094,12096:8991,10066:10068,10067:12097,
             12098:10094,10075:12099,12100:10554})
for first,done,status in [(5810,5818,3),(10068,10554,5)]:
    bit.targets({first+1:done,first+3:done,first+6:first+2})
    bit.expect({first:'ldr w2, [x15]',first+2:'ldxr w2, [x15]',
                first+4:'orr w2, w2, #0x80000000',first+5:f'stxr w{status}, w2, [x15]'})
    for pc in (first+1,first+3):
        assert bit.op(pc).mnemonic=='tbnz' and bit.op(pc).op_str.startswith('w2, #0x1f, ')
mib=1<<20
for overhead in (4,12):
    for n in [*range(65),mib-1,mib]:
        stride=max(32,(n+overhead+7)&~7)
        assert n+overhead<=stride and stride%8==0
        # The limit test only needs bit 30 since no request doubles the bound.
        assert (1<<30)+stride+96*1024 < (1<<31)
        assert n==((n|(1<<31)) & 0x7fffffff)
assert 4*mib+(1<<25)*4==132*mib and 892*mib//32<1<<25
print('Verified scalar record isolation, bounded reservations and atomic first-use flags')
