"""Check all three worker policies in both timed and diagnostic builds."""
import sys
from packed_image import Image

base=Image(sys.argv[1],12155)
trace=Image(sys.argv[2],12294,base)
off,soon,burst=(Image(p,12155,base) for p in sys.argv[3:6])
controls=[Image(p,12294,trace) for p in sys.argv[6:]]
for reader,control,delta in zip((off,soon,burst),controls,({8827},{8837,8931},{8865}),strict=True):
    assert reader.diff(base)==control.diff(trace)==delta
    assert control.diff(reader)==trace.diff(base)
    for pc in delta:
        assert reader.op(pc).bytes==control.op(pc).bytes
    reader.expect({8825:'ldr x4, [sp, #0x7f8]',8875:'ldr x5, [sp, #0x3a8]',
                   8884:'str xzr, [sp, #0x7f8]',8864:'str x4, [sp, #0x7f8]',
                   8928:'cmp x4, #3',8942:'ldr x4, [sp, #0x7f8]',
                   8943:'add x4, x4, #1',8954:'cmp x22, x12',
                   8840:'ldxr x12, [x5]',8843:'stxr w13, x12, [x5]',
                   8948:'ldr x4, [sp, #0x7f8]',8949:'sub x4, x4, #1',
                   8950:'str x4, [sp, #0x7f8]'})
    reader.targets({8826:8927,8838:8822,8841:8935,8844:8840,8845:8938,
                    8858:8866,8859:8942,8872:8935,8879:8815,
                    8882:8877,8909:6784,8910:8945,8919:8926,8927:8875,
                    8929:8875,8932:8875,8934:8953,8936:8875,8939:8846,
                    8944:8864,8951:8945,8952:10888,8955:8875,8956:8839,
                    10871:8861})
off.targets({8827:8822})
assert off.op(8827).mnemonic=='b'
for pc in (8837,8931):
    soon.expect({pc:'cmp x5, #0x40, lsl #12'})
    base.expect({pc:'cmp x5, #0x100, lsl #12'})
    assert soon.op(pc+1).mnemonic=='b.lo'
# A helper takes the negative edge straight to the old claim loop. An
# owner can try another worker subject to the same cursor and pool tests.
burst.targets({8865:8927})
assert burst.op(8865).mnemonic=='b' and burst.op(8927).mnemonic=='tbnz'
assert burst.op(8927).op_str.startswith('x4, #0x3f, ')
assert burst.op(8929).mnemonic=='b.hs' and burst.op(8955).mnemonic=='b.hi'
print('Verified three page helper policies and identical changes to the traced readers')
