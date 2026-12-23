"""Audit the direct offset consumer with both prefetch sites enabled."""
from pathlib import Path
import sys

from check_fingerprint import check_path
from packed_image import Image


def check(root):
    assert __debug__
    base = Image(root/'v47', 12155)
    direct = Image(root/'stream-direct', 12183, base)
    ahead = Image(root/'ahead-next', 12164, base)
    both = Image(root/'direct-next', 12192, base)
    assert both.diff(direct) == ahead.diff(base) == {10537, 11481}
    # The first seven words have the same operands, including the
    # relative skip. The two return targets have moved relative to them.
    assert both.body[12183*4:12190*4] == ahead.body[12155*4:12162*4]
    both.targets({10533:11476, 10537:12183, 11481:12183,
                  12186:12190, 12190:10538, 12191:11482,
                  10540:12168, 12170:10541, 10543:10060, 10546:12181,
                  11488:11497, 11490:8353, 11502:6157, 10553:6157})
    both.expect({10532:'and x5, x13, #0x3fffff',
                 10536:'add x14, x14, x5, lsl #2',
                 11480:'add x14, x14, x5, lsl #2',
                 10538:'stp x0, x13, [x12], #0x10',
                 12168:'str x3, [x12, #0xf0]',
                 12169:'add x3, x3, #4',
                 10541:'sub x5, x12, x14', 10542:'cmp x5, #0x100',
                 11482:'fmov x15, d25', 8353:'ldr x5, [sp, #0x7d8]',
                 6159:'add x5, x13, #4', 5407:'ldar w15, [x13]'})
    for pc in (10537, 11481, 12191):
        assert both.op(pc).mnemonic=='b'
    for pc,reg in ((10533,'x1'),(12186,'x15'),(12190,'x1')):
        ins = both.op(pc)
        assert ins.mnemonic == ('cbnz' if pc==10533 else 'cbz')
        assert ins.op_str.startswith(reg+', ')
    # The optional prefetch must not overwrite a live queue register.
    for pc in range(12183,12192):
        ins = both.op(pc)
        assert set(map(ins.reg_name,ins.regs_access()[1])) <= {'x5','x15'}
    # First use of the clobbered register must be a complete write.
    # X1 remains zero in the direct path. The pending non-empty key
    # guarantees that a final drain resolves at least one queue entry.
    for queue in (10538,11482):
        pending=[(queue, frozenset({5,15}))]
        walked=set()
        while pending:
            pc,live=pending.pop()
            if not live or pc in (73,4886) or (pc,live) in walked:
                continue
            walked.add((pc,live))
            op=both.op(pc)
            assert op.mnemonic not in ('ret','br','bl','blr','svc')
            assert pc not in (9883,12181)
            reads,writes=[set(map(op.reg_name,r)) for r in op.regs_access()]
            if op.mnemonic=='cmp':
                reads.update(writes)
                writes.clear()
            for reg in live:
                names={f'x{reg}', f'w{reg}'}
                assert reads.isdisjoint(names), (pc,queue,reg)
                if names & writes:
                    live=live-{reg}
            # cbz x5 is necessarily taken on the private fast path,
            # x1 distinguishes the direct and indirect queue, and
            # x12 advanced at 10538 even for a single match.
            fixed={6549:6156,10533:10534,10546:10547,12190:10538}
            if pc in fixed:
                pending.append((fixed[pc],live))
                continue
            if op.mnemonic!='b':
                pending.append((pc+1,live))
            if op.mnemonic in ('b','tbz','tbnz','cbz','cbnz') or op.mnemonic.startswith('b.'):
                pending.append((op.operands[-1].imm//4,live))
    for i in (0,1,2**22-1):
        primary=(4<<20)+4*i
        secondary=primary+4*i+(16<<20)
        assert 4<<20 <= primary < 20<<20 <= secondary < 52<<20
        assert secondary < 132<<20
    check_path(both)
    print('Direct offsets and index hints, both queues and live registers checked')


if __name__=='__main__':
    check(Path(sys.argv[1]))
