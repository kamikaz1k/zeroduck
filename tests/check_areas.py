"""Validate the post-query residency diagnostic. It never reports page contents."""
from pathlib import Path
import sys
from packed_image import Image


def check(root):
    assert __debug__
    base = Image(root/'channel-fresh', 12441)
    profile = Image(root/'channel-areas', 12461, base)
    assert profile.diff(base) == {12361}
    assert base.op(12361).mnemonic == profile.op(12361).mnemonic == 'bl'
    base.targets({12361:12187})
    profile.targets({12358:12210,12360:12210,12361:12441,12362:12198,
                     12442:12187,12448:12442,12452:12210,12459:12210,12460:12442})
    profile.expect({
        106:'mov x1, #0x29000000',108:'mov x3, #0x22',
        12166:'stp x0, x1, [x11, #0x40]',12187:'ldr x21, [x19]',
        12441:'ldr x21, [x19]',12443:'sub x21, x21, #0x10',
        12444:'add x8, x19, x21',12445:'ldp x0, x1, [x8, #0x40]',
        12446:'mov x9, #0x29000000',12447:'cmp x1, x9',
        12449:'add x2, x19, #0x90, lsl #12',12450:'mov x8, #0xe8',12451:'svc #0',
        12453:'mov x0, #2',12454:'mov x1, x2',12455:'lsr x2, x9, #0xc',
        12456:'mov x8, #0x40',12457:'svc #0',12458:'cmp x0, x2'})
    for pc, op in ((12442,'cbz'),(12448,'b.ne'),(12452,'cbnz'),(12459,'b.ne'),(12460,'b')):
        assert profile.op(pc).mnemonic == op
    assert profile.op(12442).op_str.startswith('x21, ') and profile.op(12452).op_str.startswith('x0, ')
    vec = 656*2**20 // 4096
    assert vec == 167936 and 64 + 32768*16 <= 0x90000 < 0x90000+vec <= 2**20
    assert all(reg not in profile.op(pc).op_str.split(', ')[:1]
               for reg in ('x19','x30','sp') for pc in range(12441,12461))
    print('Verified post-wait directory walk, scratch filter, mincore vector bounds and teardown')


if __name__ == '__main__':
    check(Path(sys.argv[1]))
