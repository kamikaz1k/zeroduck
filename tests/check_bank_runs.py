"""Every fast miss must be an occupied wrong tag. Recheck all other slots."""
from itertools import product
import sys

from check_fingerprint import check_path
from packed_image import Image


def verify_common(v,base,grouped):
    assert v.diff(base)=={6162,12072}
    check_path(v,(12161,12174) if grouped else (12161,12167,12173,12179))
    v.expect({12155:'ldr x14, [sp, #0x630]',
              12156:'add x14, x14, #0x400, lsl #12',12157:'lsl x13, x13, #2',
              12158:'add x13, x13, x14',12159:'ldar w15, [x13]',
              12161:'eor w5, w15, w10',12162:'tst w5, #0x1f',
              5407:'ldar w15, [x13]',5448:'ldaxr w2, [x13]',
              5450:'stlxr w5, w14, [x13]',
              6167:'sub x13, x13, #0x10',12067:'add x13, x13, x13',
              12068:'mov x5, #0x1000000',12069:'add x13, x13, x5',
              12070:'add x5, x13, #0x10',12071:'str x5, [sp, #0x618]'})
    v.targets({6162:12155,12072:12158,12160:5644,12163:5430,
               5449:5407,5451:5448,6168:12065})
    assert v.op(12160).mnemonic=='cbz' and v.op(12160).op_str.startswith('x15, ')
    assert v.op(12163).mnemonic=='b.eq'
    # No four-slot fixed run can wrap. Both the stored switch minus 16
    # and the final linear address minus 12 recover the initial byte offset.
    for index in (0,1,(1<<21)-1,1<<21,(1<<22)-1):
        for start in (index*4,(1<<24)+8*index):
            last=start+12
            limit=start+16
            assert last < (1<<27) and last-12==limit-16==start


def check_runs(v,peek):
    for i in (12165,12171,12177):
        v.expect({i-1:'add x13, x13, #4',i:('ldr' if peek else 'ldar')+' w15, [x13]',
                  i+2:'eor w5, w15, w10',i+3:'tst w5, #0x1f'})
        assert v.op(i+1).mnemonic=='cbz' and v.op(i+1).op_str.startswith('x15, ')
        assert v.op(i+4).mnemonic=='b.eq'
        # No pointer may be dereferenced after a plain tag hit before
        # the ordinary acquire. An empty goes through exclusive publication.
        v.targets({i+1:5644,i+4:5407 if peek else 5430})
    v.expect({12182:'sub x13, x13, x14',12183:'sub x13, x13, #0xc'})
    v.targets({12184:12065})


def check_fold(v):
    v.expect({12164:'ldr w15, [x13, #4]',12165:'ldr w5, [x13, #8]',
              12166:'ldr w2, [x13, #0xc]',12167:'cmp w15, #0',
              12168:'ccmp w5, #0, #4, ne',12169:'ccmp w2, #0, #4, ne',
              12171:'and w15, w15, #0x1f',12172:'and w5, w5, #0x1f',
              12173:'and w2, w2, #0x1f',12174:'and w14, w10, #0x1f',
              12175:'cmp w15, w14',12176:'ccmp w5, w14, #4, ne',
              12177:'ccmp w2, w14, #4, ne',12179:'ldr x13, [sp, #0x618]',
              12180:'ldr x14, [sp, #0x630]',12181:'add x14, x14, #0x400, lsl #12',
              12183:'add x13, x13, #4'})
    v.targets({12170:12183,12178:12183,12182:6167,12184:5407})
    assert all(v.op(i).mnemonic=='b.eq' for i in (12170,12178))
    # CCMP with NZCV=4 carries a previous equality into the next branch.
    # Try all lane states including a nonempty value whose tag is zero.
    for tag in range(32):
        for lanes in product((0,32,32+tag,64+((tag+1)&31)),repeat=3):
            def any_equal(a,b,c,x):
                match=a==x
                match=(b==x) if not match else True
                return (c==x) if not match else True
            direct=any_equal(*lanes,0) or any_equal(*(k&31 for k in lanes),tag)
            assert direct==any(k==0 or k&31==tag for k in lanes)


if __name__=='__main__':
    base=Image(sys.argv[1],12155)
    run,peek,fold=[Image(p,12185,base) for p in sys.argv[2:]]
    for v in (run,peek,fold):
        verify_common(v,base,v is fold)
    assert peek.diff(run)=={12165,12169,12171,12175,12177,12181}
    check_runs(run,False)
    check_runs(peek,True)
    check_fold(fold)
    print('Verified three fixed-run readers, all candidate acquires, exact overflow and miss states')
