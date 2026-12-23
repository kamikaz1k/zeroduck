"""Audit the neighboring-key trial and the exact queue memory boundaries."""
from pathlib import Path
import sys

from check_fingerprint import check_path
from packed_image import Image


def verify(root):
    base=Image(root/'v47',12155)
    scalar=Image(root/'neighbor-set',12185,base)
    allkeys=Image(root/'neighbor-all',12195,base)
    wide=Image(root/'neighbor-wide',12195,base)
    assert scalar.diff(base)=={10055}
    assert allkeys.diff(base)==wide.diff(base)=={10055,10067,10077,10101,10104,10538}
    assert wide.diff(allkeys)=={10055}
    assert scalar.body[12157*4:12184*4]==wide.body[12157*4:12184*4]
    wide.targets({10055:12155,12156:5392})
    wide.expect({12155:'cmp x9, #0x10'})
    assert wide.op(12156).mnemonic=='b.lo'
    allkeys.targets({10055:12157})
    scalar.targets({10055:12156,12156:5392,12184:10060})
    assert scalar.op(12156).mnemonic=='cbz' and scalar.op(12156).op_str.startswith('x16, ')
    for reader in (scalar,allkeys,wide):
        check_path(reader)
        reader.targets({10049:10065,10053:10065,10058:5392,10542:10060,
                        10546:10107,10559:10060,12159:5392,12163:5392,
                        12165:12176,12171:5392,12172:12184,12175:12166,
                        12180:5392,12183:12177})
        assert reader.op(10055).mnemonic=='cbnz' and reader.op(10055).op_str.startswith('x9, ')
        reader.expect({10050:'ldr w9, [x0], #4',10051:'sub x10, x6, x0',
                       10052:'cmp x9, x10',10054:'add x10, x0, x9',10060:'mov x0, x10',
                       10530:'fmov d24, x12',10541:'cmp x5, #0x100',
                       10550:'ldp x0, x13, [x12], #0x10',10551:'ldur w9, [x0, #-4]',
                       10557:'fmov x12, d24',12157:'fmov x14, d24',
                       12158:'cmp x12, x14',12160:'ldur x5, [x12, #-0x10]',
                       12161:'ldur w2, [x5, #-4]',12162:'cmp w9, w2',
                       12164:'subs x14, x9, #0x10',12176:'mov x14, #0',
                       12177:'ldrb w2, [x0, x14]',12178:'ldrb w13, [x5, x14]',
                       12179:'cmp w2, w13',12181:'add x14, x14, #1',12182:'cmp x14, x9'})
        for pc,kind in [(10049,'b.lo'),(10053,'b.hi'),(12159,'b.eq'),(12163,'b.ne'),
                        (12165,'b.lo'),(12171,'cbnz'),(12172,'cbz'),(12180,'b.ne'),(12183,'b.lo')]:
            assert reader.op(pc).mnemonic==kind
        # Same tested backwards vector comparison with a different exit pair.
        for i in (0,1,2,3,4,7,8,9):
            assert reader.op(12166+i).bytes==base.op(10148+i).bytes
        for i in (5,6):
            assert reader.op(12166+i).op_str.split(',')[0]==base.op(10148+i).op_str.split(',')[0]
    for v in (allkeys,wide):
        v.targets({10067:12192,10079:10076,10094:10076,10098:10104,10100:10076,
                   10538:12189,12186:5392,12188:10060,12191:10539,12194:10094})
        assert v.op(10067).mnemonic=='cbz' and v.op(10067).op_str.startswith('x16, ')
        assert v.op(12186).mnemonic=='b.eq'
        v.expect({10077:'add x2, x2, x9',10101:'add x14, x14, x9',10104:'mov x14, x9',
                  12184:'ldur w2, [x12, #-4]',12185:'adds w2, w2, #1',
                  12187:'stur w2, [x12, #-4]',12189:'mov w13, w13',
                  12192:'ldur w9, [x12, #-4]',12193:'add x9, x9, #1',
                  6157:'eor x10, x9, x13, lsr #22',6158:'and x13, x13, #0x3fffff'})
        assert v.op(12190).bytes==base.op(10538).bytes
    # At every active queue depth the pointer, copy count, and current entry
    # are disjoint except for the intentionally reused high half of the hash.
    for used in range(1,17):
        end=16*used
        assert 0<=end-16<end-8<end-4<=252
        for extra in (0,1,65535,2**32-2,2**32-1):
            for h in (0,2**27-1,2**32-1,2**64-1,0x87654321fedcba98):
                word=extra<<32|h&0xffffffff
                assert word&0x3fffff==h&0x3fffff
                assert word&0x7ffffff==h&0x7ffffff
                assert 1+(word>>32)==extra+1
                assert ((extra+1)&0xffffffff==0)==(extra==2**32-1)
    for size in [*range(16,1025),4095,65537,1048575,1048576]:
        first=pos=size-16
        while pos:
            prev=pos
            pos=max(0,pos-16)
            assert 0<=pos<prev<=pos+16
        assert pos==0 and first+16==size
    for name,src,pc in [('hit',allkeys,12184),('long',wide,12184),('cell',allkeys,10100),
                        ('wrong',allkeys,12171),('split',allkeys,12185)]:
        witness=Image(root/('neighbor-'+name),12195,src)
        assert witness.diff(src)=={pc}
        if name=='wrong':
            assert witness.op(pc).mnemonic=='nop'
        elif name=='split':
            witness.expect({pc:'cmp w2, w2'})
        else:
            witness.targets({pc:73})
            assert witness.op(pc).mnemonic==('b.ne' if name=='cell' else 'b')
    print('Neighbor equality, queue bounds, frequency credits and five witnesses verified')


if __name__=='__main__':
    assert __debug__
    verify(Path(sys.argv[1]))
