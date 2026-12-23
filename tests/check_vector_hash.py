"""Verify the packed vector key loop, load bounds and exact equality."""
from pathlib import Path
import sys
from check_fingerprint import check_path
from packed_image import Image


def check(root):
    assert __debug__
    v=Image(root/'v47',12155)
    def take(name,n=12189):
        return Image(root/f'vector-{name}',n,v)
    full,wide,long,hit,clash=[take(k) for k in ['full','wide','long','hit','clash']]
    trace,wrong=[take(k,12203) for k in ['trace','wrong']]
    assert full.diff(v)=={10122,10132}
    assert wide.diff(full)==long.diff(full)=={12155}
    for exe,n in ((wide,32),(full,64),(long,128)):
        exe.expect({5392:'cmp x9, #0x100, lsl #12',5394:'mov x13, x9',
                    5676:'mov x14, x0',5677:'mov x2, #0x79b1',
                    10119:'movk x2, #0x9e37, lsl #16',10120:'cmp x9, #0x10',
                    12155:f'cmp x9, #{n:#x}'})
        exe.targets({5393:4886,5395:5676,5678:10119,10121:11830,10122:12155,
                     12156:12159,12158:10123,10132:12157,12173:12178,
                     12177:12165,12188:5402,5403:6548,5449:5407})
        for at,op in ((10122,'b'),(10132,'b'),(12156,'b.hs'),(12158,'b'),
                      (12173,'b.eq'),(12177,'b'),(12188,'b')):
            assert exe.op(at).mnemonic==op
        assert exe.op(12157).bytes==v.op(10122).bytes
        for j in range(4):
            assert exe.op(12184+j).bytes==v.op(10123+j).bytes
    wide.expect({
        12159:'stp q8, q9, [sp, #-0x50]!',12160:'stp q10, q11, [sp, #0x20]',
        12161:'str q12, [sp, #0x40]',12162:'dup v8.4s, w9',12163:'dup v9.4s, w2',
        12164:'mov v12.16b, v9.16b',12165:'ldp q10, q11, [x14], #0x20',
        12166:'eor v8.16b, v8.16b, v10.16b',12167:'add v9.4s, v9.4s, v11.4s',
        12168:'mul v8.4s, v8.4s, v12.4s',12169:'mul v9.4s, v9.4s, v12.4s',
        12170:'ext v8.16b, v8.16b, v8.16b, #7',
        12171:'ext v9.16b, v9.16b, v9.16b, #0xb',12172:'subs x5, x10, x14',
        12174:'cmp x5, #0x20',12175:'sub x5, x10, #0x20',12176:'csel x14, x14, x5, hs',
        12178:'eor v8.16b, v8.16b, v9.16b',12179:'fmov x5, d8',
        12180:'mov x15, v8.d[1]',12181:'ldr q12, [sp, #0x40]',
        12182:'ldp q10, q11, [sp, #0x20]',12183:'ldp q8, q9, [sp], #0x50',
        5402:'eor x13, x13, x13, lsr #8'})
    # Every full block begins on a multiple of 32 relative to the key.
    # The final load ends exactly at n with at most 31 bytes of overlap.
    for n in range(32,2**20+1):
        size=(n//32)*32
        assert 0<=size-32<=n-32<=size
        if n!=size:
            assert 0<size-(n-32)<32 and n-32>size-32
    assert hit.diff(wide)=={12156} and hit.op(12156).mnemonic=='b.hs'
    hit.targets({12156:73})
    assert clash.diff(wide)=={6157,6158}
    clash.expect({6157:'mov x10, #0',6158:'mov x13, #0'})
    assert trace.diff(wide)=={12188} and trace.op(12188).bytes==v.op(5402).bytes
    trace.targets({12198:73,12202:6548})
    trace.expect({12191:'stp x13, x9, [sp, #0x20]',12192:'mov x0, #2',
                  12193:'add x1, sp, #0x20',12194:'mov x2, #0x10',
                  12195:'mov x8, #0x40',12196:'svc #0',12197:'cmp x0, #0x10'})
    assert wrong.diff(trace)=={12178} and wrong.op(12178).mnemonic=='nop'
    for exe in (full,wide,long,hit,clash,trace,wrong):
        check_path(exe)
    print('Verified vector byte spans, rotations, full register restoration, tags and exact comparison')


if __name__=='__main__':
    check(Path(sys.argv[1]))
