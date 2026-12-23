"""Prove the paired decoder's load order, distance guard and scratch register use."""
from functools import lru_cache
from pathlib import Path
import re
import sys
from packed_image import Image


def downstream(v):
    # Follow both the callee and the continuation at calls. Propagating
    # the original set to the continuation also covers a clobbering callee.
    # The decoder saves its caller at entry and returns via 1334.
    op = lru_cache(None)(v.op)
    calls = set()
    for pc in range(len(v.body)//4):
        try:
            i = op(pc)
        except StopIteration:
            continue
        if i.mnemonic in ('b','bl','cbz','cbnz','tbz','tbnz') or i.mnemonic.startswith('b.'):
            if i.operands[-1].imm == 1244*4:
                assert i.mnemonic == 'bl'
                calls.add(pc)
    assert calls == {1366,1437,2433}
    v.expect({1244:'str x30, [sp, #0xf0]', 1333:'ldr x30, [sp, #0xf0]'})

    def regs(i, ids):
        return {int(m[1]) for r in map(i.reg_name, ids)
                if (m := re.fullmatch('(?:[dqshbv])([0-9]+)',r))}

    scratch = {2,3,8,9,10,11}
    todo = [(pc+1,scratch) for pc in calls]
    done = {}
    while todo:
        pc, live = todo.pop()
        if live <= done.get(pc,set()):
            continue
        done[pc] = done.get(pc,set()) | live
        i = op(pc)
        reads,writes = i.regs_access()
        if live & regs(i, reads):
            # Capstone includes the destination as an input for TBL.
            # Unlike TBX it zeroes absent lanes. Verify all 16 lanes.
            assert pc in (9306,10445)
            v.expect({pc:'tbl v3.16b, {v1.16b}, v0.16b'})
        live = live - regs(i,writes)
        assert i.mnemonic not in ('br','blr')
        if i.mnemonic in ('b','bl','tbz','tbnz','cbz','cbnz') or i.mnemonic.startswith('b.'):
            todo.append((i.operands[-1].imm//4, live))
        if i.mnemonic not in ('b','ret'):
            todo.append((pc+1,live))
    assert {9306,10445} <= done.keys()


def check(root):
    assert __debug__
    v = Image(root/'v47',12155)
    early, late, order, wrong, read, wait = (Image(root/('sources-'+name),12155,v)
        for name in ('early','late','order','wrong','read','wait'))
    assert late.diff(v) == set(range(8703,8712)) | set(range(9738,9770))
    assert early.diff(late) == set(range(9756,9762))
    assert order.diff(late) == wrong.diff(early) == {9750}
    assert order.op(9750).bytes == wrong.op(9750).bytes
    for im in (early,late,order):
        im.targets({8680:8712,8682:8712,8684:8714,8688:1257,8701:1257,
                    8711:9738,9739:9766,9754:9766,9765:8677,9769:1257})
        im.expect({8679:'cmp x4, #0x81',8681:'cmp x5, #0x80',
                   8702:'add x0, x0, x1',8703:'ldrb w15, [x0], #1',
                   8708:'add x4, x13, x16',8709:'ldrh w17, [x0]',
                   8710:'ldrb w16, [x3, x15]',9738:'ands x10, x15, #3',
                   9746:'sub x5, x4, x17',9747:'csel x5, x0, x5, lo',
                   9748:'sub x2, x4, x13',9749:'add x2, x2, x16',
                   9750:'cmp x17, x16' if im == order else 'cmp x17, x2',
                   9751:'sub x2, x4, x12',9752:'ccmp x2, x17, #0, hs',
                   9753:'ccmp x10, #0, #4, lo',9755:'add x0, x0, x1',
                   9762:'stp q8, q9, [x4]',9763:'stp q10, q11, [x4, #0x20]',
                   9764:'add x13, x4, x16',9766:'stp q0, q1, [x13]',
                   9767:'stp q2, q3, [x13, #0x20]',9768:'mov x13, x4'})
        for pc in (8711,9765,9769):
            assert im.op(pc).mnemonic == 'b'
        assert im.op(9739).mnemonic == 'cbz' and im.op(9739).op_str.startswith('x16, ')
        assert im.op(9754).mnemonic == 'b.ne'
        for pc in range(9740,9746):
            assert im.op(pc).bytes == v.op(pc+3).bytes
        dest = 9760 if im == early else 9756
        im.expect({dest:'stp q0, q1, [x13]',dest+1:'stp q2, q3, [x13, #0x20]'})
        for pos, reg in ((8704,0),(9756 if im == early else 9758,8)):
            for i in range(4):
                addr = f'[x5, #{16*i:#x}]' if i else '[x5]'
                im.expect({pos+i:f'ldr q{reg+i}, {addr}'})
    for im, pc, op in ((read,9756,'b'),(wait,9754,'b.ne')):
        assert im.diff(early) == {pc} and im.op(pc).mnemonic == op
        im.targets({pc:73})
    downstream(early)
    # Covers all distance/length boundaries, including a speculative read
    # crossing the first store and ending exactly at either guard.
    for a in range(1,65):
        for b in range(1,65):
            assert 61+1+64 <= 129 and a+64 <= 128
            for prefix in (0,1,64,65535):
                high = prefix+a
                for distance in {0,b-1,b,a+b-1,a+b,a+b+1,high,high+1,65535}:
                    src = high-distance
                    assert (a+b <= distance <= high) == (src >= 0 and src+b <= prefix)
                    if b <= distance <= high:
                        assert src+64 <= prefix+128 and src+b <= high
    print('Verified two-source transfers, bounds, fallback, route traps and scratch vectors')


if __name__ == '__main__':
    check(Path(sys.argv[1]))
