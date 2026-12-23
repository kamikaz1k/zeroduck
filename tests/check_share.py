"""Check the grouped page handoff against the scalar and ordinary readers."""
from pathlib import Path
import sys

from packed_image import Image


def check(root):
    assert __debug__
    source=Image(root/'lend-pages',12224)
    def get(name,n=12239):
        return Image(root/('share-'+name),n,source)
    v=get('groups')
    assert v.diff(source)=={8873,8874,12157,*range(12162,12178),12203}
    v.expect({12157:'ldr x4, [sp, #0x608]',12162:'ldr x5, [sp, #0x640]',
              12164:'ldr x5, [sp, #0x630]',12165:'cmp x4, x5',
              12167:'ldr x5, [sp, #0x648]',12169:'ldr x5, [sp, #0x438]',
              12171:'ldr x5, [sp, #0x680]',12173:'ldr x5, [sp, #0x670]',
              12175:'ldr x5, [sp, #0x790]',
              12224:'ldr x4, [sp, #0x7f8]',12225:'cmp x4, #0',
              12226:'ldr x4, [sp, #0x188]',12227:'ldr x5, [sp, #0x240]',
              12228:'csel x4, x4, x5, lt',12229:'mov x5, #0x22000000',
              12230:'add x4, x4, x5',12231:'ldr x5, [sp, #0x78]',
              12232:'cmp x4, x5',12234:'ldr x4, [sp, #0x440]',
              12236:'ldr x5, [sp, #0x448]'})
    v.targets({12177:12224,12238:12178,12191:8836,12203:8873,8874:8864,
               12220:8921,12223:11605,8909:12204,10902:12213})
    v.expect({8873:'add x14, x12, x11',8864:'str x4, [sp, #0x7f8]',
              8819:'str x14, [sp, #0x30]'})
    v.targets({8865:8875,8879:8815,8815:76})
    lost=get('loser',12244)
    stale=get('stale',12244)
    assert lost.diff(get('one'))=={8874} and stale.diff(lost)=={8873}
    lost.targets({8874:12239,12241:73,12243:8815})
    lost.expect({12239:'sub x13, x14, x12',12240:'cmp x13, x11',
                 12242:'str x4, [sp, #0x7f8]'})
    assert stale.op(8873).mnemonic=='nop' and lost.op(12241).mnemonic=='b.ne'
    for at,op in [(12158,'cbz'),(12161,'b.ne'),(12163,'cbnz'),(12166,'b.ne'),
                  (12168,'cbz'),(12170,'cbnz'),(12172,'cbnz'),(12174,'cbnz'),
                  (12176,'cbnz'),(12233,'b.ne'),(12235,'cbz'),(12237,'cbnz')]:
        v.targets({at:12193})
        assert v.op(at).mnemonic==op
        if op.startswith('cb'):
            assert v.op(at).op_str.startswith('x4,' if at in (12158,12235) else 'x5,')
    # A child has its own scratch and an identical logical row index.
    # The copied group pointer addresses the owner's last 112 MiB.
    v.expect({1971:'mov x10, #0x22000000',1972:'add x10, x0, x10',
              1973:'str x10, [sp, #0x78]',6084:'ldr x2, [sp, #0x78]',
              6085:'mov x3, #0x3000000',6086:'add x2, x2, x3',
              6087:'ldr x3, [sp, #0x240]',6088:'sub x3, x13, x3',
              6089:'add x2, x2, x3, lsl #2',6090:'add x13, x13, x11',
              12119:'str q0, [x2], #0x10',12130:'str w4, [x2], #4',
              525:'str x13, [sp, #0x30]',12202:'str x12, [sp, #0x30]'})
    v.targets({5542:6080,6081:6084,6092:12103,12122:525,12133:525,
               6075:1216,12212:6784,12192:8815,8817:8824,8821:1376})
    limit=1<<24
    for n in (1,3,4,5,13,64,4096,limit):
        for i in (0,(limit-n)//2,limit-n):
            for owner,helper in ((0x81000000,0x180000000),(0x120000000,0x25000000)):
                cursor=(owner+i-owner)+helper
                # A first lost claim saves X14 before the next page is
                # parsed. The difference must use the helper's base.
                assert cursor+n-helper==i+n and owner+i+n-helper!=i+n
                ref=owner+(544+48)*2**20+4*(cursor-helper)
                assert ref==owner+592*2**20+4*i and ref+n*4<=owner+656*2**20
    for name,pcs in [('one',{12188}),('soon',{8837,8931}),('fail',{10857}),
                     ('start',{12191}),('child',{12196})]:
        d=get(name)
        assert d.diff(v)==pcs
        other=Image(root/('lend-'+name),12224)
        assert all(d.op(i).bytes==other.op(i).bytes for i in pcs)
    for name,target in (('write',73),('drop',525)):
        bad=get(name,12240)
        assert bad.diff(v)=={12104,12105}
        bad.targets({12105:12239,12239:target})
        bad.expect({12104:'ldr x4, [sp, #0x7f8]'})
        assert bad.op(12105).mnemonic=='tbnz' and bad.op(12105).op_str.startswith('x4, #0x3f, ')
    meter=get('meter',12267)
    assert meter.diff(v)=={8883,12196,12212}
    meter.targets({8883:12243,12196:12239,12212:12254,12242:12197,
                   12244:8822,12246:8822,12253:8822,12264:73,12266:6784})
    scalar=Image(root/'lend-meter',12252)
    for i in range(12239,12267):
        a,b=meter.op(i),scalar.op(i-15)
        assert a.mnemonic==b.mnemonic
        if i in (12242,12244,12246,12253,12264,12266):
            assert a.operands[-1].imm==b.operands[-1].imm
            assert a.op_str.split(', ')[:-1]==b.op_str.split(', ')[:-1]
        else:
            assert a.bytes==b.bytes
    for name in ('one','soon'):
        d=Image(root/('shared-'+name),12267,meter)
        assert d.diff(meter)==get(name).diff(v) and d.diff(get(name))==meter.diff(v)
    print('Verified grouped page admission, owner references, helper writes and diagnostic paths')


if __name__=='__main__':
    check(Path(sys.argv[1]))
