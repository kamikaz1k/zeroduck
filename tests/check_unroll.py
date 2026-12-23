"""Keep the tag, load order and placement invariant on the short probe path."""
import sys
from pathlib import Path

from check_fingerprint import check_path
from packed_image import Image

folder = Path(sys.argv[1])
base = Image(folder/'v47', 12155)
ahead = Image(folder/'ahead-next', 12164, base)


def read(name):
    return Image(folder/('unroll-'+name), 12190, base)


plain, queued, delayed, last, same = map(read, ('plain', 'next', 'miss', 'last', 'same'))
assert plain.diff(base) == queued.diff(ahead) == {5406}
assert plain.diff(queued) == {10537, 11481}
assert delayed.diff(plain) == {12170}
for reader in (plain, queued, delayed):
    check_path(reader, (12167, 12173, 12179))
    reader.expect({6158:'and x13, x13, #0x3fffff', 6159:'add x5, x13, #4',
                   6161:'str x5, [sp, #0x618]', 12184:'sub x5, x13, x14',
                   12185:'add x5, x14, x5, lsl #1', 12186:'mov x15, #0x1000000',
                   12187:'prfm pldl1keep, [x5, x15]', 12188:'add x13, x13, #4'})
    reader.targets({5406:12164, 5449:5407, 5419:5422, 5426:6164, 5428:5407,
                    12183:5407, 12189:12171})
    assert reader.op(12164).bytes == base.op(5406).bytes
    for pc in (12165, 12171, 12177):
        for shift in (0, 2, 3):
            assert reader.op(pc+shift).bytes == base.op(5407+shift).bytes
        reader.targets({pc+1:5429, pc+4:5430})
        empty = reader.op(pc+1)
        assert empty.mnemonic == 'cbz' and empty.op_str.startswith('x15, ')
        assert reader.op(pc+4).mnemonic == 'b.eq'
        if pc == 12165 and reader is delayed:
            reader.targets({pc+5:12184})
            assert reader.op(pc+5).mnemonic == 'b'
        else:
            assert reader.op(pc+5).bytes == base.op(5422).bytes
# Simulate the last possible primary start as well as unaligned lines.
# The fourth probe still takes the original transition. The optional
# prefetch targets the secondary start relative to the unchanging base.
for index in (0, 1, 13, 14, 15, 16, (1<<22)-3, (1<<22)-2, (1<<22)-1):
    end = 4*(index+4)
    assert all(4*(index+k)<end for k in (0, 1, 2, 3))
    assert end < 4*(1<<25)
    assert 2*4*index+(1<<24) == 4*((1<<22)+2*index) < 4*(1<<25)

for forced, tag in ((last,'x9'), (same,'#0')):
    assert forced.diff(delayed) == {6157,6158}
    forced.expect({6157:'mov x10, '+tag,6158:'mov x13, #0x3fffff'})
for name, original, pc, kind in [('one',last,12170,'b'), ('two',last,12176,'b'),
                                ('three',last,12182,'b'), ('equal',same,12169,'b.eq')]:
    witness = read(name)
    assert witness.diff(original) == {pc}
    assert witness.op(pc).mnemonic == kind
    witness.targets({pc:73})

print('Verified three direct tag probes, fourth-slot transition, both prefetch sites and forced collisions')
