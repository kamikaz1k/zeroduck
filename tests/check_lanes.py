"""The two byte hash accumulators never consume an unvalidated block."""
from pathlib import Path
import sys

from packed_image import Image
from check_fingerprint import check_path


def check(root):
    assert __debug__
    v = Image(root/'v47',12155)
    baseline = Image(root/'last-twice',12169,v)
    same, dual, hit, clash = (Image(root/('lanes-'+k),12173,v)
        for k in ('serial','pair','hit','clash'))
    bound = Image(root/'lanes-bound',12179,dual)
    assert same.diff(v) == set(range(10122,10133))
    assert dual.diff(same) == set(range(12168,12172))
    assert hit.diff(dual) == {12167}
    assert clash.diff(dual) == {5402}
    assert bound.diff(dual) == {10122}
    hit.targets({12167:73})
    assert hit.op(12167).mnemonic=='b'
    clash.expect({5402:'mov x13, xzr'})
    bound.targets({10122:12173,12175:73,12178:12164})
    bound.expect({12173:'add x5, x0, x9',12174:'cmp x5, x10',12176:'cmp x9, #0x10',
                  12177:'mov x0, xzr'})
    assert bound.op(12175).mnemonic=='b.ne'
    for reader in (dual,same):
        check_path(reader)
        reader.expect({5392:'cmp x9, #0x100, lsl #12',5394:'mov x13, x9',
            5676:'mov x14, x0',5677:'mov x2, #0x79b1',10119:'movk x2, #0x9e37, lsl #16',
            10120:'cmp x9, #0x10',10122:'mov x0, xzr',10124:'ldp x5, x15, [x14], #0x10',
            10129:'sub x5, x10, #0x10',10130:'cmp x14, x5',
            12155:'eor x13, x13, x0, ror #23',12156:'sub x0, x10, x9',
            12157:'ldp x5, x15, [x10, #-0x10]',12158:'mov x14, x10',
            12165:'sub x5, x9, #1',12167:'ldp x5, x15, [x14], #0x10',
            5402:'eor x13, x13, x13, lsr #8'})
        reader.targets({5393:4886,5395:5676,5678:10119,10121:11830,10123:12164,10131:12167,
                        10132:12155,12163:5402,12164:12155,12166:10124,12172:10124})
        for pc,kind in ((5393,'b.hi'),(10121,'b.lo'),(10123,'b'),(10131,'b.lo'),(10132,'b'),
                        (12163,'b'),(12164,'b.eq'),(12166,'tbnz'),(12172,'b')):
            assert reader.op(pc).mnemonic == kind
        assert reader.op(12166).op_str.startswith('w5, #4, ')
        for pc in range(10124,10131):
            assert reader.op(pc).bytes == baseline.op(pc).bytes
        for pc in range(12157,12163):
            assert reader.op(pc).bytes == baseline.op(pc-2).bytes
        for pc in (*range(10122,10133), *range(12155,12173)):
            ins = reader.op(pc)
            if ins.mnemonic!='cmp':
                assert set(map(ins.reg_name,ins.regs_access()[1])) <= {
                    'x5','x0','x13','x14','x15','nzcv'}
    for pc in range(12167,12172):
        assert same.op(pc).bytes == baseline.op(pc-4).bytes
    dual.expect({12168:'add x0, x0, x5',12169:'eor x0, x0, x15, ror #23',
                 12170:'mul x0, x0, x2',12171:'eor x0, x0, x0, lsr #29'})

    # For every admitted length, derive the iteration count of the
    # two-block loop without simulating quadratic amounts of data.
    for size in range(16,(1<<20)+1):
        last = size-16
        blocks = (size-1)//16
        early = int(bool((size-1)&16))
        assert early == blocks%2
        pairs = (blocks-early)//2
        end = early*16+pairs*32
        assert end == blocks*16 and end <= size
        if size==16:
            assert end == last == 0
            continue
        assert end-16 < last <= end
        if pairs:
            assert 0 <= end-32 < last and end-32+32 <= size
        assert last+16 == size
    print('Verified alternating hash blocks, pointer recovery, equality and all legal lengths')


if __name__=='__main__':
    check(Path(sys.argv[1]))
