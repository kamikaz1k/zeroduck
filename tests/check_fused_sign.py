"""Check relocation and the two consumers with nonzero X16."""
from pathlib import Path
import sys

from check_fingerprint import check_path
from packed_image import Image


def edge(im, pc, mnemonic, dest, args=''):
    ins = im.op(pc)
    assert ins.mnemonic == mnemonic
    assert ins.op_str.rsplit('#', 1)[0] == args
    im.targets({pc: dest})


def check(root):
    assert __debug__
    v = Image(root/'v47', 12155)
    direct = Image(root/'direct-index-next', 12206, v)
    old = Image(root/'exact-sign', 12189, v)
    sign = Image(root/'fused-sign', 12240, direct)
    once = Image(root/'fused-once', 12249, sign)
    # The base reader already has separately checked scalar and grouped
    # alternatives. Compare every changed word including external jumps.
    assert old.diff(v).isdisjoint(direct.diff(v))
    assert sign.diff(direct) == old.diff(v)
    for pc in old.diff(v) - {5431, 5646, 10066}:
        assert sign.op(pc).bytes == old.op(pc).bytes
    for pc, target in {5431:12182, 5646:12155, 10066:12180}.items():
        for im, shift in ((old, 0), (sign, 51)):
            if pc == 10066:
                edge(im, pc, 'cbz', target+shift, 'x16, ')
            else:
                edge(im, pc, 'b', target+shift)
    external = {12156:8445, 12171:8008, 12174:5645, 12179:5439,
                12181:10094, 12187:5422, 12188:5704}
    for pc in range(12155, 12189):
        ins = old.op(pc)
        if pc in external:
            for im, shift in ((old, 0), (sign, 51)):
                edge(im, pc+shift, ins.mnemonic, external[pc], ins.op_str.rsplit('#',1)[0])
        else:
            assert ins.bytes == sign.op(pc+51).bytes
    sign.targets({12216:12228})
    length_pcs = (12235, 12236, 12237)
    check_path(sign, length_pcs=length_pcs)
    assert once.diff(sign) == {5451, 12230}
    for pc, op, target, args in [
        (12230, 'b', 12240, ''), (12240, 'cbnz', 5439, 'x1, '),
        (12243, 'b', 5440, ''), (5449, 'cbnz', 5407, 'x2, '),
        (5451, 'b', 12244, ''), (12244, 'cbnz', 5448, 'w5, '),
        (12245, 'cbnz', 5452, 'x1, '), (12246, 'tbnz', 5452, 'w17, #0, '),
        (12247, 'cbnz', 10074, 'x16, '), (12248, 'b', 5452, ''),
        (5578, 'cbnz', 11503, 'x1, '), (12176, 'tbz', 10066, 'w17, #0, '),
        (12207, 'cbz', 8445, 'x2, '), (12156, 'cbz', 10081, 'x5, ')]:
        edge(once, pc, op, target, args)
    once.expect({5778:'str x0, [sp, #0x640]', 5936:'str xzr, [sp, #0x640]',
                 10029:'mov x17, #0', 10041:'ldr x17, [sp, #0x640]',
                 10043:'mov x1, #0', 10044:'ldr x16, [sp, #0x640]',
                 12155:'ldr x5, [sp, #0x648]', 12157:'mov x17, #1',
                 12158:'ldr x16, [sp, #0x608]', 12159:'add x16, x16, #0x10',
                 12206:'ldr x2, [sp, #0x640]', 12241:'orr w5, w9, #0x80000000',
                 12242:'str w5, [x15]', 5439:'str w9, [x15]', 5440:'add x5, x15, #4',
                 5448:'ldaxr w2, [x13]', 5450:'stlxr w5, w14, [x13]',
                 5452:'add x10, x0, x9', 12177:'ldr x2, [x12, #0xf0]',
                 12178:'sub x5, x15, x16', 12179:'str w5, [x2]', 10074:'add x7, x7, #1'})
    once.targets({5453:5578, 5579:10059, 10059:12176, 12180:10554, 10075:10554})
    # The tag walk cannot clobber X1, the offset base, or the mode bit.
    seen = check_path(once, length_pcs=length_pcs, extra_exits=(10074,))
    for pc in seen - {4886, 5452, 10074}:
        ins = once.op(pc)
        if ins.mnemonic != 'cmp':
            assert not {'x1','w1','x16','w16','x17','w17'}.intersection(
                map(ins.reg_name, ins.regs_access()[1])), pc
    assert {12240,12246,12247,5448,5449,5450,12207} <= seen
    for name, pc, dest, op, args in [('group',12246,4886,'tbnz','w17, #0, '),
                                     ('scalar',12247,73,'cbnz','x16, ')]:
        witness = Image(root/('fused-'+name), 12249, once)
        assert witness.diff(once) == {pc}
        edge(witness, pc, op, dest, args)
    retry = Image(root/'fused-retry', 12255, once)
    assert retry.diff(once) == {5448, 12244}
    retry.expect({12249:'ldaxr w2, [x13]', 12253:'ldaxr w2, [x13]'})
    assert retry.op(12251).mnemonic == 'clrex'
    edge(retry, 5448, 'b', 12249)
    edge(retry, 12250, 'cbnz', 5407, 'x2, ')
    edge(retry, 12252, 'b', 5450)
    edge(retry, 12244, 'cbnz', 12253, 'w5, ')
    edge(retry, 12254, 'b', 5449)
    forced = Image(root/'fused-forced', 12255, retry)
    assert forced.diff(retry) == {12244}
    edge(forced, 12244, 'cbnz', 73, 'w5, ')
    print('Combined offset, scalar presence, first-credit routing and forced retries checked')


if __name__ == '__main__':
    check(Path(sys.argv[1]))
