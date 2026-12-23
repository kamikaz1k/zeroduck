"""Only the coordinator can change inheritance of the idle key mapping."""
from pathlib import Path
import sys
from packed_image import Image


def check(root):
    assert __debug__
    base=Image(root/'channel-keys',12441)
    idle,ordinary,failed,unavailable=[Image(root/('channel-'+k),12459,base)
                                      for k in ('idle','advice','denied','unavailable')]
    assert idle.diff(base)=={12173,12373}
    assert ordinary.diff(idle)==unavailable.diff(idle)=={12455}
    assert failed.diff(idle)=={12443}
    ordinary.expect({12455:'mov x2, #0xb'})
    failed.expect({12443:'mov x2, #0xffff'})
    unavailable.expect({12455:'mov x2, #0xffff'})
    idle.expect({
        12306:'mov x1, #0x50400000',12308:'mov x3, #0x22',12314:'mov x23, x0',
        12315:'str x0, [x19, #0x18]',12339:'mov x0, #0x111',
        11533:'add x9, x19, #0x2a0',11534:'stlr xzr, [x9]',11535:'mov x0, #0x11',
        11539:'add x9, x19, #0x2a0',11540:'ldar x10, [x9]',11541:'cmp x10, #1',
        11560:'ldaxr x11, [x9]',11562:'stlxr w12, x0, [x9]',11570:'stlr xzr, [x9]',
        12171:'mrs x8, tpidr_el0',12172:'ldr x0, [x8, #0x18]',
        12363:'ldr x9, [x19, #0x20]',12365:'str xzr, [x19, #0x20]',
        12441:'stp x1, x2, [sp, #-0x10]!',12442:'mov x1, #0x50400000',
        12443:'mov x2, #0xb',12444:'mov x8, #0xe9',12445:'svc #0',
        12446:'ldp x1, x2, [sp], #0x10',12448:'mrs x8, tpidr_el0',
        12449:'ldr x0, [x8, #0x18]',12450:'str x0, [x8, #0x20]',
        12453:'mov x0, x23',12454:'mov x1, #0x50400000',12455:'mov x2, #0xa',
        12456:'mov x8, #0xe9',12457:'svc #0'})
    idle.targets({11542:2496,11553:12171,11561:2496,11563:11560,11571:2496,
                  12173:12441,12175:11554,12358:12210,12360:12210,12361:12187,12362:12198,
                  12364:12374,12368:12205,12373:12452,12447:11569,12451:12174,
                  12452:12205,12458:12374})
    for pc in (12173,12373,12451,12458):
        assert idle.op(pc).mnemonic=='b'
    assert idle.op(12452).mnemonic=='bl'
    assert idle.op(12447).mnemonic=='cbnz' and idle.op(12447).op_str.startswith('x0, ')
    assert 0x50400000==1284*2**20 and 0x50400000%65536==0
    print('Verified whole-map advice at both boundaries, publication order and restore failure fallback')


if __name__=='__main__':
    check(Path(sys.argv[1]))
