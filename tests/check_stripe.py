"""Audit feature detection, bounded reads, register lifetime and equality."""
from pathlib import Path
import sys

from check_fingerprint import check_path
from packed_image import Image


def overwritten(v,watch):
    todo=[6548]
    seen=set()
    while todo:
        pc=todo.pop()
        if pc in seen or pc in (73,4886):
            continue
        seen.add(pc)
        op=v.op(pc)
        r,w=[set(map(op.reg_name,k)) for k in op.regs_access()]
        if op.mnemonic in ('cmp','cmn','tst'):
            r |= w-{'nzcv'}
            w &= {'nzcv'}
        if op.mnemonic in ('cbz','cbnz','tbz','tbnz'):
            r.discard('nzcv')
        assert not r&watch, (pc,r,w,op.mnemonic)
        assert op.mnemonic not in ('blr','br','ret','bl','svc')
        if w&watch:
            continue
        if op.mnemonic!='b':
            todo.append(pc+1)
        # A fresh item was just queued at 10538 even for a partial batch.
        if pc!=10546 and (op.mnemonic in ('b','cbz','cbnz','tbz','tbnz') or op.mnemonic.startswith('b.')):
            todo.append(op.operands[-1].imm//4)
    return len(seen)


def check(root):
    assert __debug__
    base=Image(root/'v47',12155)
    def take(name,n):
        return Image(root/('stripe-'+name),n,base)
    simple,plain=(take(name,12184) for name in ('simple','plain'))
    dual,hit,portable,missing,clash=(take(name,12192) for name in
                                    ('dual','hit','portable','missing','clash'))
    sample,trace,wrong=(take(name,12206) for name in ('sample','trace','wrong'))
    assert simple.diff(base)==dual.diff(base)=={0,10122,10132}
    assert simple.body[:12172*4]==dual.body[:12172*4]
    # This slot belongs exclusively to the standalone ELF. Different
    # experiments reserve it for other uses and cannot share this hook.
    for i in range(12155):
        try:
            ins=base.op(i)
        except StopIteration:
            continue
        assert 'tpidr' not in ins.op_str
    simple.targets({0:12155,5393:4886,5395:5676,5678:10119,10121:11830,
                    10122:12168,10128:5402,10132:12170,12159:12158,
                    12161:12165,12163:12160,12164:12166,12167:888,
                    12169:12172,12171:10123,12176:12181,12180:12172,12183:6548})
    simple.expect({5392:'cmp x9, #0x100, lsl #12',5394:'mov x13, x9',
                   5676:'mov x14, x0',5677:'mov x2, #0x79b1',
                   10119:'movk x2, #0x9e37, lsl #16',10120:'cmp x9, #0x10',
                   12155:'ldr x9, [sp]',12156:'add x10, sp, #0x10',
                   12157:'add x10, x10, x9, lsl #3',12158:'ldr x9, [x10], #8',
                   12160:'ldp x9, x11, [x10], #0x10',12162:'cmp x9, #0x10',
                   12165:'mov x11, xzr',12166:'msr tpidr_el0, x11',
                   12168:'mrs x5, tpidr_el0',12175:'subs x5, x10, x14',
                   12177:'cmp x5, #0x10',12178:'sub x5, x10, #0x10',
                   12179:'csel x14, x14, x5, hs'})
    assert simple.op(12170).bytes==base.op(10122).bytes
    assert simple.op(12169).op_str.startswith('w5, #7, ')
    for pc,name in ((0,'b'),(5393,'b.hi'),(10121,'b.lo'),(10122,'b'),(10132,'b'),
                    (12159,'cbnz'),(12161,'cbz'),(12163,'b.ne'),(12164,'b'),
                    (12167,'b'),(12169,'tbnz'),(12171,'b'),(12176,'b.eq'),
                    (12180,'b'),(12183,'b')):
        assert simple.op(pc).mnemonic==name
    for i in (12159,12161):
        assert simple.op(i).op_str.startswith('x9, ')
    dual.targets({12173:12185,12175:12179,12184:12176,12191:6548})
    dual.expect({12172:'cmp x9, #0x10',12174:'sub x15, x9, #1',
                 12182:'sub x15, x10, #0x10',12183:'cmp x14, x15',
                 12188:'mov x14, x10'})
    for pc,name in ((12173,'b.eq'),(12175,'tbnz'),(12184,'b.lo'),(12191,'b')):
        assert dual.op(pc).mnemonic==name
    assert dual.op(12175).op_str.startswith('w15, #4, ')
    for v,blocks,fold in ((simple,(12172,),12181),(dual,(12176,12179,12185),12189)):
        for i in blocks:
            v.expect({i:'ldp x5, x15, [x10, #-0x10]' if i==12185 else 'ldp x5, x15, [x14], #0x10',
                      i+1:'crc32x w13, w13, x5',i+2:'crc32cx w2, w2, x15'})
        v.expect({fold:'orr x13, x13, x2, lsl #32',fold+1:'eor x13, x13, x2',
                  10538:'stp x0, x13, [x12], #0x10'})
        v.targets({10546:10107})
        assert overwritten(v,{'x2','w2'})==114
        assert overwritten(v,{'x15','w15'})==(124 if v is simple else 127)
        assert overwritten(v,{'nzcv'})==50
        check_path(v)
    # Before the tail, the required count is ceil((n-16)/16).
    # Bit four of n-1 selects the odd first iteration. The loop checks
    # the cursor only at pair boundaries. All complete pairs precede
    # n-16 and all loads fit. Exercise every allowed length.
    for n in range(16,1048577):
        tail=n-16
        first=int(bool((n-1)&16))
        pairs=max(0,(tail-first*16+31)//32)
        blocks=first+2*pairs
        assert blocks==(n-1)//16 and (blocks-1)*16<tail<=blocks*16
        assert n==16 or first or pairs
    assert plain.diff(simple)==portable.diff(hit)=={12166}
    for v in plain,portable:
        v.expect({12166:'msr tpidr_el0, xzr'})
    assert missing.diff(hit)=={12164} and missing.op(12164).mnemonic=='nop'
    assert hit.diff(dual)=={12172} and hit.op(12172).mnemonic=='b'
    hit.targets({12172:73})
    assert clash.diff(dual)=={12190}
    clash.expect({12190:'mov x13, xzr'})
    assert sample.diff(dual)=={12191} and sample.op(12191).mnemonic=='nop'
    assert trace.diff(simple)=={12183}
    trace.targets({12183:12192})
    assert sample.body[12192*4:]==trace.body[12192*4:]
    sample.expect({12194:'stp x13, x9, [sp, #0x20]',12195:'mov x0, #2',
                   12196:'add x1, sp, #0x20',12197:'mov x2, #0x10',
                   12198:'mov x8, #0x40',12199:'svc #0',12200:'cmp x0, #0x10'})
    sample.targets({12201:73,12205:6548})
    assert wrong.diff(sample)=={12187}
    wrong.expect({12187:'crc32cx w2, w13, x15'})
    print('Checked CPU dispatch, two independent lanes, all block bounds and exact equality')


if __name__=='__main__':
    check(Path(sys.argv[1]))
