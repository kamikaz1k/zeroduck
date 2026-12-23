"""Compare every helper path with the CLI and every wrapper path with the session."""
from pathlib import Path
import sys

from packed_image import Image


def check(root):
    assert __debug__
    core = Image(root/'direct-index-next', 12206)
    session = Image(root/'channel-next', 12510)
    span = 12510 - 12206
    hooks = {8787, 8863, 8873, 8874, 8909, 10878, 10902}
    assert hooks.isdisjoint(session.diff(core))
    for limit, target in [('lend', 8875), ('pages', 8927)]:
        cli = Image(root/('direct-'+limit), 12275, core)
        query = Image(root/('channel-'+limit), 12579, session)
        stop = Image(root/('channel-hit'+limit), 12579, query)
        assert query.diff(session) == cli.diff(core) == hooks
        assert stop.diff(query) == {12573}
        for pc in sorted(hooks | set(range(12206, 12275))):
            new = pc if pc < 12206 else pc + span
            a, b = cli.op(pc), query.op(new)
            if a.mnemonic in ('b','bl','cbz','cbnz','tbz','tbnz') or a.mnemonic.startswith('b.'):
                assert a.mnemonic == b.mnemonic
                assert a.op_str.rsplit('#', 1)[0] == b.op_str.rsplit('#', 1)[0]
                dest = a.operands[-1].imm//4
                assert 0 <= dest < 12275
                query.targets({new: dest if dest < 12206 else dest + span})
            else:
                assert a.bytes == b.bytes
        query.targets({8787:12510, 8863:12549, 8874:8864, 8909:12559, 10878:12576,
                       10902:12568, 12543:target, 12558:8873, 12567:6784, 12575:8921,
                       12578:11605})
        query.expect({8873:'add x14, x12, x11', 12557:'str x12, [sp, #0x30]',
                      12571:'add x4, x4, #0x340', 12572:'ldar x5, [x4]',
                      12573:'add x7, x7, x5', 12574:'str xzr, [x4]'})
        stop.targets({12573:8926, 8926:73})
        assert stop.op(12573).mnemonic == 'cbnz' and stop.op(12573).op_str.startswith('x5, ')
    assert Image(root/'channel-pages',12579).diff(Image(root/'channel-lend',12579)) == {12543}
    print('Verified scalar helper branches, child cursors, subtotal transfers and error controls in both sessions')


if __name__ == '__main__':
    check(Path(sys.argv[1]))
