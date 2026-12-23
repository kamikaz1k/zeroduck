"""Audit exact composite counts in the direct cache before pair lookup."""
from pathlib import Path
import sys

from packed_image import Image


def lifetime(v):
    # X2 is either an empty cell of this worker, or zero for the
    # definition path and occupied cells. Neither the fast claim nor
    # the exact pair lookup may modify it before 12174.
    todo=[11245,11246]
    seen=set()
    while todo:
        i=todo.pop()
        if i in seen:
            continue
        seen.add(i)
        if i in (4886,12174):
            continue
        ins=v.op(i)
        assert ins.mnemonic not in ('blr','br','svc','ret','bl')
        if ins.mnemonic not in ('cmp','cmn','tst','ccmp'):
            writes={ins.reg_name(reg) for reg in ins.regs_access()[1]}
            for reg in (0,1,2,3,11,13,14,15,16,17,30):
                assert not writes&{f'x{reg}',f'w{reg}'},(i,reg)
        reads={ins.reg_name(reg) for reg in ins.regs_access()[0]}
        assert not reads&{'x2','w2'},(i,reads)
        if i in (7826,7829):
            # Nonzero composite mode excludes distinct reducers.
            v.expect({i-1:'ldr x12, [sp, #0x788]'})
            assert ins.mnemonic=='cbz' and ins.op_str.startswith('x12, ')
        elif ins.mnemonic in ('b','tbz','tbnz','cbz','cbnz') or ins.mnemonic.startswith('b.'):
            todo.append(ins.operands[-1].imm//4)
        if ins.mnemonic!='b' and i not in (11070,11108):
            todo.append(i+1)
    assert {12174,4886,6006,6018,11252,7826,7829,11257,5904,5993,7832}<=seen


def check(root):
    assert __debug__
    base=Image(root/'v47',12155)
    def get(name):
        return Image(root/('match-'+name),12183,base)
    stride,early,more,clash=map(get,('stride','early','more','clash'))
    assert stride.diff(base)=={11294,11310,11317,11318}
    assert early.diff(stride)=={7824,7832,12092}
    assert more.diff(early)=={11293,11310,12160}
    assert clash.diff(early)=={11293,12160}
    for v,bits in ((stride,10),(early,10),(more,11),(clash,0)):
        entries=1<<(bits or 10)
        start=(544<<20)-1+0x2c00000+1
        assert start==588<<20 and start+32*entries<589<<20
        # The flush visits every cell once, irrespective of collisions.
        v.expect({11289:'mov x2, #0x2c00000',11290:'add x2, x2, x30',
                  11291:'add x2, x2, #1',11294:'add x2, x2, x4, lsl #5',
                  11295:'ldp x4, x5, [x2]',11297:'cmp x4, x10',
                  11299:'add x5, x5, #1',11300:'stp x10, x5, [x2]',
                  11302:'ldxr x5, [x10]',7833:'add x5, x5, #1',7834:'stxr w12, x5, [x10]',
                  11307:'mov x2, #0x2c00000',11308:'add x2, x2, x30',
                  11309:'add x2, x2, #1',11311:'ldp x10, x5, [x2]',
                  11313:'ldxr x12, [x10]',11314:'add x12, x12, x5',
                  11315:'stxr w14, x12, [x10]',11318:'add x2, x2, #0x20',
                  11319:'cmp x2, x4',12180:'stp xzr, xzr, [x2, #0x10]',
                  12181:'stp xzr, xzr, [x2]'})
        v.targets({7835:11302,7836:12082,11296:11299,11298:11302,11301:12082,
                   11303:7833,11312:11318,11316:11313,11317:12180,11320:11311,
                   11321:537,12182:11318})
        for pc in (11293,12160):
            if bits:
                assert v.op(pc).mnemonic=='ubfx'
                assert v.op(pc).op_str.startswith('x4, x4, #5, ')
                assert v.op(pc).operands[-1].imm==bits
            else:
                v.expect({pc:'mov x4, #0'})
        width=32*entries//4096
        v.expect({11310:'add x4, x2, '+('#8' if width==8 else '#0x10')+', lsl #12'})
        if v is stride:
            v.targets({7824:11245,7832:11289,12092:11246})
            continue
        v.targets({7824:12178,7832:12174,11044:11050,11070:11758,11108:6180,
                   11258:7832,11407:7300,11409:7300,11411:12080,12088:12093,
                   12092:12155,12165:12170,12169:12082,12173:11246,12174:11289,
                   12177:11300,12179:11245})
        v.expect({11043:'ldr x10, [sp, #0x788]',11408:'ldr x1, [sp, #0x648]',
                  11410:'ldr x5, [sp, #0x788]',12080:'mov x15, #0',
                  12085:'ldr w2, [x3], #4',12087:'ldr x16, [x0], #8',
                  12089:'ldr x14, [sp, #0x608]',12090:'add x14, x14, x2',
                  12091:'add x14, x14, #0x10',12155:'mov x2, #0x2c00000',
                  12156:'add x2, x2, x30',12157:'add x2, x2, #1',
                  12158:'eor x4, x14, x16, ror #54',12159:'eor x4, x4, x4, lsr #13',
                  12161:'add x2, x2, x4, lsl #5',12162:'ldp x4, x5, [x2, #0x10]',
                  12163:'cmp x4, x14',12164:'ccmp x5, x16, #0, eq',
                  12166:'ldr x5, [x2, #8]',12167:'add x5, x5, #1',
                  12168:'str x5, [x2, #8]',12170:'ldr x4, [x2]',
                  12171:'cmp x4, #0',12172:'csel x2, x2, xzr, eq',
                  12175:'stp x14, x16, [x2, #0x10]',12176:'mov x5, #1',
                  12178:'mov x2, xzr'})
        for pc,branch,reg in ((11044,'cbnz','x10'),(11070,'cbz','x4'),(11108,'cbz','x10'),
                              (11407,'cbnz','x17'),(11411,'cbnz','x5'),
                              (12088,'cbz','x2'),(12174,'cbz','x2')):
            assert v.op(pc).mnemonic==branch and v.op(pc).op_str.startswith(reg+', ')
        assert v.op(12165).mnemonic=='b.ne'
        assert all(v.op(pc).mnemonic=='b' for pc in
                   (7824,7832,11317,12092,12169,12173,12177,12179,12182))
        lifetime(v)
    for name,pc in [('hit',12166),('spill',11302),('drop',12167),('number',12163),
                    ('first',12164),('low',12164),('stale',12180)]:
        v=get(name)
        assert v.diff(clash)=={pc}
        if name in ('hit','spill'):
            v.targets({pc:73})
            assert v.op(pc).mnemonic=='b'
        elif name=='number':
            v.expect({pc:'cmp x4, x4'})
        elif name=='low':
            v.expect({pc:'ccmp w5, w16, #0, eq'})
        else:
            assert v.op(pc).mnemonic=='nop'
    print('Checked composite key lifetime, full comparison, fallback, flush and bad controls')


if __name__=='__main__':
    check(Path(sys.argv[1]))
