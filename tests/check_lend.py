"""Audit scalar page admission, scratch lifetime, exit and the single subtotal."""
from pathlib import Path
import sys

from packed_image import Image


def check(root):
    assert __debug__
    base=Image(root/'v47',12155)
    def get(name,length=12224):
        return Image(root/('lend-'+name),length,base)
    v=get('pages')
    assert v.diff(base)=={8787,8863,8909,10878,10902}
    # V1 and Snappy are established before entering the extra dispatch.
    # 460 separates ordinary primary scans from the masked worker modes.
    v.targets({43:73,44:73,45:8907,1238:8884,1359:1243,1363:10634,
               7420:8898,8784:8822,8786:8822,8787:12155,10679:8784,
               12156:8788,12158:12193,12161:12193,12164:12193,12167:12193,
               12169:12193,12171:12193,12173:12193,12175:12193,12177:12193,
               12179:12193,12182:12193,12187:12192,12188:8927,12190:12193,
               12191:8836,12192:8815,12193:8822})
    v.expect({8785:'cmp x1, #2',12155:'ldr x4, [sp, #0x460]',
              12157:'ldr x4, [sp, #0x640]',12159:'ldr x5, [sp, #0xc0]',
              12160:'cmp x5, #0xc',12162:'ldr x5, [sp, #0x608]',
              12163:'cmp x4, x5',12165:'ldr x5, [sp, #0x630]',
              12166:'cmp x4, x5',12168:'ldr x5, [sp, #0x438]',
              12170:'ldr x5, [sp, #0x680]',12172:'ldr x5, [sp, #0x440]',
              12174:'ldr x5, [sp, #0x670]',12176:'ldr x5, [sp, #0x648]',
              12178:'cmp x22, x11',12180:'mov x4, #0x8000000',
              12181:'cmp x9, x4',12183:'ldr x13, [sp, #0x30]',
              12184:'add x14, x13, x11',12185:'ldr x4, [sp, #0x7f8]',
              12186:'ldr x5, [sp, #0x40]',12189:'ldr x4, [sp, #0x3a8]'})
    for pc,register in [(8784,'x19'),(12156,'x4'),(12187,'x5'),(12188,'x4'),
                        (12195,'x5'),(12205,'x4'),(12214,'x4'),(12222,'x4'),
                        (12211,'w12')]+[(i,'x5') for i in (12169,12171,12173,12175,12177)]:
        assert v.op(pc).mnemonic=='cbnz' and v.op(pc).op_str.startswith(register+', ')
    for pc in (12158,12190):
        assert v.op(pc).mnemonic=='cbz' and v.op(pc).op_str.startswith('x4, ')
    for pc in (8786,12161,12164,12167):
        assert v.op(pc).mnemonic=='b.ne'
    assert v.op(12179).mnemonic=='b.lo' and v.op(12182).mnemonic=='b.hi'
    for pc in (8909,12192,8927):
        assert v.op(pc).mnemonic=='tbnz'
        assert v.op(pc).op_str.startswith(('x0' if pc==8909 else 'x4')+', #0x3f, ')
    # The parent keeps its original cursor. A child rebases its own
    # byte mask using the saved owner scratch after copying a 0x820 frame.
    v.targets({8815:76,8817:8824,8838:8822,8841:8935,8844:8840,8845:8938,
               8848:10817,8863:12194,8865:8875,8872:8935,8879:8815,
               8882:8877,8883:8822,8899:8905,8904:8818,8908:8923,8909:12204,
               8910:8945,8918:8926,8919:8926,8926:73,8927:8875,8929:8875,
               8932:8875,8936:8875,8941:8846,8951:8945,8952:10888,
               10820:10878,10824:10878,10833:10878,10839:10874,10859:10874,
               10860:10868,10871:8861,10878:12221,10902:12213,11607:8866,
               12195:8864,12203:8864,12205:6784,12211:12208,12212:6784,
               12214:8921,12220:8921,12222:11601,12223:11605})
    v.expect({8818:'sub x22, x22, x11',8819:'str x14, [sp, #0x30]',
              8837:'cmp x5, #0x100, lsl #12',8840:'ldxr x12, [x5]',
              8843:'stxr w13, x12, [x5]',8861:'str xzr, [sp, #0x638]',
              8862:'str xzr, [sp, #0x610]',8864:'str x4, [sp, #0x7f8]',
              8876:'add x5, x5, #0x200',8877:'ldxr x4, [x5]',8878:'cmp x22, x4',
              8880:'sub x12, x22, x11',8881:'stxr w4, x12, [x5]',
              8884:'str xzr, [sp, #0x7f8]',8928:'cmp x4, #3',
              8931:'cmp x5, #0x100, lsl #12',8940:'str x22, [x4, #0x200]',
              8949:'sub x4, x4, #1',8950:'str x4, [sp, #0x7f8]',
              10842:'sub x1, x1, #0x820',10849:'ldr x0, [sp, #0x30]',
              10850:'str x0, [x1, #0x1a8]',10851:'str x4, [x1, #0x30]',
              10852:'str x4, [x1, #0x260]',10853:'mov x0, #0x111',
              10857:'mov x8, #0xdc',10858:'svc #0',10870:'mov x4, #-2',
              10901:'ldp x8, x7, [sp], #0x10',
              12194:'ldr x5, [sp, #0x460]',12196:'mov x7, xzr',
              12197:'ldr x5, [sp, #0x188]',12198:'ldr x12, [sp, #0x30]',
              12199:'sub x12, x12, x5',12200:'ldr x5, [sp, #0x10]',
              12201:'add x12, x12, x5',12202:'str x12, [sp, #0x30]',
              12204:'ldr x4, [sp, #0x460]',12206:'ldr x4, [sp, #0x3a8]',
              12207:'add x4, x4, #0x340',12208:'ldaxr x5, [x4]',
              12209:'add x5, x5, x7',12210:'stlxr w12, x5, [x4]',
              12213:'ldr x4, [sp, #0x460]',12215:'ldr x4, [sp, #0x3a8]',
              12216:'add x4, x4, #0x340',12217:'ldar x5, [x4]',
              12218:'add x7, x7, x5',12219:'str xzr, [x4]',
              12221:'ldr x4, [sp, #0x480]'})
    assert [p+32 for p in (0x10,0x188,0x240,0x460)]==[0x30,0x1a8,0x260,0x480]
    assert 768+3*8<=0x340 and 0x340%64==0 and 0x348<=4096
    # A result slot belongs to one producer. Claiming a new chunk
    # requires all prior children reaped and their subtotal cleared.
    for pc in (8787,8863,10878,10902,12191,12193,12203,12212,12220,12223):
        assert v.op(pc).mnemonic=='b'
    one=get('one')
    assert one.diff(v)=={12188}
    one.targets({12188:8875})
    assert one.op(12188).mnemonic=='cbnz'
    soon=get('soon')
    assert soon.diff(v)=={8837,8931}
    soon.expect({pc:'cmp x5, #0x40, lsl #12' for pc in (8837,8931)})
    for name,pc in (('start',12191),('child',12196),('finish',12218),
                    ('lost',12218),('stale',12219),('extra',12196),('fail',10857)):
        diag=get(name)
        assert diag.diff(v)=={pc}
        if name in ('start','child','finish'):
            diag.targets({pc:73})
            assert diag.op(pc).mnemonic==('cbnz' if name=='finish' else 'b')
        elif name=='fail':
            diag.expect({10857:'mov x8, #-1'})
        else:
            assert diag.op(pc).mnemonic=='nop'
    clean,dirty=(get(n,12227) for n in ('clean','dirty'))
    assert clean.diff(v)=={12220} and dirty.diff(clean)=={12219}
    clean.targets({12220:12224,12225:73,12226:8921})
    clean.expect({12224:'ldr x5, [x4]'})
    assert clean.op(12225).mnemonic=='cbnz' and dirty.op(12219).mnemonic=='nop'
    meter=get('meter',12252)
    assert meter.diff(v)=={8883,12196,12212}
    meter.targets({8883:12228,12196:12224,12212:12239,12227:12197,
                   12229:8822,12231:8822,12238:8822,12249:73,12251:6784})
    meter.expect({12224:'str xzr, [sp, #0x650]',12225:'str xzr, [sp, #0x658]',
                  12226:'mov x7, xzr',12228:'ldr x4, [sp, #0x7f8]',
                  12230:'ldr x4, [sp, #0x460]',12232:'ldr x4, [sp, #0x650]',
                  12233:'add x4, x4, #1',12234:'str x4, [sp, #0x650]',
                  12235:'ldr x5, [sp, #0x658]',12236:'add x5, x5, x11',
                  12237:'str x5, [sp, #0x658]',12239:'ldr x4, [sp, #0x650]',
                  12240:'ldr x5, [sp, #0x658]',12241:'stp x4, x5, [sp, #-0x20]!',
                  12242:'stp x7, xzr, [sp, #0x10]',12243:'mov x0, #2',
                  12244:'mov x1, sp',12245:'mov x2, #0x18',12246:'mov x8, #0x40',
                  12247:'svc #0',12248:'cmp x0, #0x18',12250:'add sp, sp, #0x20'})
    assert meter.op(12229).mnemonic=='tbz' and meter.op(12229).op_str.startswith('x4, #0x3f, ')
    assert meter.op(12231).mnemonic=='cbnz' and meter.op(12231).op_str.startswith('x4, ')
    for name,reader in (('one',one),('soon',soon)):
        diagnostic=Image(root/('lent-'+name),12252,meter)
        assert diagnostic.diff(meter)==reader.diff(v)
        assert diagnostic.diff(reader)==meter.diff(v)
    print('Verified scalar page checks, ownership, wait, merge, scratch and failure paths')


if __name__=='__main__':
    check(Path(sys.argv[1]))
