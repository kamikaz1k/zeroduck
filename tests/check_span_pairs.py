"""Check the v47 direct grouped DISTINCT trials and all measurement guards."""
import sys

from packed_image import Image
from check_reuse_pairs import check_live, check_registers, check_filter


def span(v, start, shortcut):
    v.targets({shortcut:start,start+1:11414,start+6:11414,start+13:11414,start+18:start})
    for pc,m in ((shortcut,'b.eq'),(start+1,'b.lo'),(start+6,'b.ne'),(start+13,'b.ne')):
        assert v.op(pc).mnemonic==m
    v.expect({
        11414:'subs x11, x11, #1',11416:'ldr w2, [x3], #4',
        11417:'add x13, x13, #1',11418:'ldr x16, [x0], #8',
        start:'cmp x11, #5',start+2:'orr x14, x2, x2, lsl #32',
        start+3:'ldp x4, x5, [x3]',start+4:'cmp x4, x14',
        start+5:'ccmp x5, x14, #0, eq',start+7:'ldp x4, x5, [x0]',
        start+8:'ldp x10, x12, [x0, #0x10]',start+9:'cmp x4, x16',
        start+10:'ccmp x5, x16, #0, eq',start+11:'ccmp x10, x16, #0, eq',
        start+12:'ccmp x12, x16, #0, eq',
        start+14:'add x0, x0, #0x20',start+15:'add x3, x3, #0x10',
        start+16:'add x13, x13, #4',start+17:'sub x11, x11, #4'})
    v.targets({11407:7300,11409:7300,11411:12080,11412:11416,11415:2090,11419:11430})
    # The selected duplicate still belongs to the remaining count. The two
    # memory streams begin one row later. Preserve that invariant after a skip.
    for remaining in (*range(1,66),65536,65537,1048576):
        extra=4*((remaining-1)//4)
        assert extra*8<=8*(remaining-1) and extra*4<=4*(remaining-1)
        assert 1<=remaining-extra<=4


def active(v, src):
    check_filter(src)
    for i in range(28):
        if i in (10,15,27):
            continue
        assert v.op(12155+i).bytes==src.op(12080+i).bytes
    v.targets({11111:12155,11117:12171,12162:12166,12165:11113,12170:11413,12182:11118})
    assert v.op(11111).mnemonic=='tbnz' and v.op(11111).op_str.startswith('w10, #0, ')
    assert v.op(12162).mnemonic=='b.eq'
    for i in (*range(1192,1200),2090,*range(5888,5900),11110,11112,11113,11114,11115,11116):
        assert v.op(i).bytes==src.op(i).bytes


def main(args):
    base,prior,offset,run,cache,both,hit,sleep,resume,batch,small,shared,nomap=args
    base=Image(base,12155)
    prior=Image(prior,12108)
    offset=Image(offset,12155,base)
    run=Image(run,12174,offset)
    cache=Image(cache,12183,base)
    both=Image(both,12202,cache)
    assert offset.diff(base)==set(range(11420,11428))
    assert run.diff(offset)=={11424}
    for v in (offset,run):
        check_live(v,False,False,plain=True)
        v.expect({1193:'fmov d0, xzr',11420:'fmov x10, d0',11421:'fmov x12, d1',
                  11422:'cmp x10, x2',11423:'ccmp x12, x16, #0, eq',
                  11425:'fmov d0, x2',11426:'fmov d1, x16',11427:'add x2, x30, x2'})
        v.targets({11428:6117})
    offset.targets({11424:11414})
    span(run,12155,11424)
    assert cache.diff(base)=={*range(1192,1200),2090,*range(5888,5900),11110,11111,11112,11117,
                              *range(11421,11429)}
    assert both.diff(cache)==set(range(11420,11426))
    for v in (cache,both):
        check_live(v,True,True,cache_write=12180,raw=v is both)
        active(v,prior)
    check_registers(cache)
    both.expect({11420:'cmp x6, x2',11421:'ccmp x7, x16, #0, eq',
                 11423:'mov x6, x2',11424:'mov x7, x16',11425:'add x2, x30, x2'})
    both.targets({11426:6117})
    span(both,12183,11422)
    for path,pc,kind in ((hit,12166,'b'),(sleep,12176,'b.ge'),(batch,12197,'b')):
        v=Image(path,12202,both)
        assert v.diff(both)=={pc} and v.op(pc).mnemonic==kind
        v.targets({pc:4886})
    resume=Image(resume,12205,both)
    assert resume.diff(both)=={12176}
    resume.targets({12176:12202,12202:4886,12204:12177})
    assert resume.op(12202).mnemonic=='cbz' and resume.op(12202).op_str.startswith('w12, ')
    assert resume.op(12203).bytes==both.op(12176).bytes
    small,shared,nomap=(Image(p,12202,both) for p in (small,shared,nomap))
    assert small.diff(both)=={11120,11156}
    small.expect({11120:'cmp x10, #1, lsl #12',11156:'cmp x12, #1, lsl #12'})
    assert shared.diff(both)=={11158} and shared.op(11158).mnemonic=='b'
    shared.targets({11158:11198})
    assert nomap.diff(both)=={11341}
    nomap.expect({11341:'mov x0, #-0xc'})
    print('Verified all four pair paths, page bounds, full measure comparisons and seven controls')


if __name__=='__main__':
    main(sys.argv[1:])
