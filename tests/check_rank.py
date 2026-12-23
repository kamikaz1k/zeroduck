"""Check the optional group profiler against each uninstrumented ELF."""
import sys
from pathlib import Path
from capstone import Cs, CS_ARCH_ARM64

cs = Cs(CS_ARCH_ARM64, 0)
cs.detail = True
hooks = {2476:8784, 2510:8800, 2513:8792, 2588:8796, 5404:8813,
         5422:8816, 5429:8819, 5430:8821, 5584:8804, 5640:8808}
reference = None
for filename, diagnostic in zip(sys.argv[1::2], sys.argv[2::2], strict=True):
    base, image = [Path(p).read_bytes() for p in (filename, diagnostic)]
    assert len(base) == 120 + 4 * 8784 and len(image) == 120 + 4 * 8856
    assert image[:96] == base[:96] and image[112:120] == base[112:120]
    assert all(int.from_bytes(image[i:i+8], 'little') == len(image) for i in (96,104))
    def word(blob, pc):
        return blob[120+4*pc:124+4*pc]
    def op(pc):
        return next(cs.disasm(word(image, pc), pc*4))
    def check(pc, expected):
        instr = op(pc)
        assert instr.mnemonic + ' ' + instr.op_str == expected, pc
    assert {i for i in range(8784) if word(base,i) != word(image,i)} == hooks.keys()
    assert reference is None or reference == image[len(base):]
    reference = image[len(base):]
    for pc, target in (hooks | {8788:2477,8795:8824,8799:8830,8803:6786,8807:5585,
                               8812:5641,8815:5405,8818:5423,8820:5644,8823:5431,8829:4435}).items():
        assert op(pc).mnemonic == 'b' and op(pc).operands[0].imm == target*4
    for pc in (8786,8794,8798,8802,8806,8810):
        check(pc-2, 'str x30, [sp, #-0x10]!')
        assert op(pc-1).mnemonic == 'bl' and op(pc-1).operands[0].imm == 8832*4
        check(pc, 'ldr x30, [sp], #0x10')
    for i, pc in enumerate([8821,8813,8816,8819]):
        check(pc, f'add v{27+i}.2s, v{27+i}.2s, v31.2s')
        check(8824+i, f'fmov d{27+i}, xzr')
    check(8828, 'movi v31.2s, #1')
    # The output ends at 208 after the 144-byte Linux ARM64 rusage.
    # x0,x1,x2,x8 occupy [208,240), below the saved link register.
    assert 64 + 18*8 == 208 and 208 + 32 <= 256
    for pc, expected in enumerate((
        'sub sp, sp, #0x100','stp x0, x1, [sp, #0xd0]','stp x2, x8, [sp, #0xe0]',
        'mrs x0, cntvct_el0','mrs x1, cntfrq_el0','stp x0, x1, [sp]',
        'mov x8, #0xac','svc #0','stp x0, x30, [sp, #0x10]',
        'stp d27, d28, [sp, #0x20]','stp d29, d30, [sp, #0x30]',
        'mov x0, #0','add x1, sp, #0x40','mov x8, #0xa5','svc #0',
        'mov x0, #2','mov x1, sp','mov x2, #0xd0','mov x8, #0x40','svc #0',
        'ldp x0, x1, [sp, #0xd0]','ldp x2, x8, [sp, #0xe0]','add sp, sp, #0x100'),8832):
        check(pc, expected)
    assert op(8855).mnemonic == 'ret'
    print(diagnostic, 'verified 10 hooks, six events, counters and stack bounds')
