"""Check scratch addresses, checkout and erase paths in the packed request reader."""
from pathlib import Path
import sys
from packed_image import Image

MIB = 1 << 20


def slices(reader, keep):
    ends = (32, 160, 288, 656)
    retained = []
    reader.expect({12475:'mov x0, x11',12476:'mov x1, #0x2000000'})
    previous = reader.op(12476).operands[1].imm
    for i, pc in enumerate((12478,12482,12486)):
        reader.expect({pc+1:'add x0, x11, x0'})
        for offset, reg in ((0,'x0'),(2,'x1')):
            op = reader.op(pc+offset)
            assert op.mnemonic == 'mov' and op.op_str.startswith(reg+', #')
        start = reader.op(pc).operands[1].imm
        length = reader.op(pc+2).operands[1].imm
        assert start == previous + keep*MIB and start+length == ends[i+1]*MIB
        assert all(value % 65536 == 0 for value in (start,length))
        retained.append((previous,start))
        previous = start+length
    assert previous == reader.op(106).operands[1].imm
    assert sum(b-a for a,b in retained)*8 == keep*24*MIB
    return retained


def check(root):
    assert __debug__
    base = Image(root/'channel-hard',12441)
    pool = Image(root/'channel-pool',12537,base)
    reset,brief,missing,limited,hit,bad = [
        Image(root/('channel-'+name),12537,pool)
        for name in ('reset','brief','nomap','limited','hitpool','badpool')]
    dirty = Image(root/'channel-dirty',12551,pool)
    partial=Image(root/'channel-partial',12541,pool)
    failed=Image(root/'channel-unwind',12537,pool)
    wipe=Image(root/'channel-poolnowipe',12537,pool)
    hide=Image(root/'channel-poolnohide',12542,pool)
    split=Image(root/'channel-splitreset',12519,base)
    half=Image(root/'channel-fourpool',12519,split)
    trace=Image(root/'channel-pooltrace',12537,base)
    fork=Image(root/'channel-forktrace',12537,base)
    assert reset.diff(split)=={12508} and half.diff(split)=={12495,12509}
    assert trace.diff(split)=={73}
    assert fork.diff(trace)=={11537}
    half.expect({12495:'mov x10, #4',12509:'cmp x10, #4'})
    fork.targets({11537:73,73:12519,12536:8993})
    fork.expect({12530:'stp x0, x1, [sp, #-0x10]!',12531:'mov x0, #2',
                 12532:'mov x1, sp',12533:'mov x2, #0xc0',12534:'mov x8, #0x40',
                 12535:'svc #0'})
    assert wipe.diff(pool)=={12519} and hide.diff(pool)=={12531}
    wipe.expect({12519:'mov x0, #1'})
    hide.targets({12531:12537,12538:12540,12541:12532})
    hide.expect({12537:'cmp x12, #5',12539:'mov x0, #1',12540:'svc #0'})
    assert hide.op(12538).mnemonic=='b.ne'
    bulk=Image(root/'channel-bulk',12512,pool)
    trap,error,smaller=[Image(root/('channel-'+s),12512,bulk)
                        for s in ('bulkhit','maperr','quaderr')]
    assert pool.body[:12494*4]==bulk.body[:12494*4]
    assert trap.diff(bulk)=={12458} and error.diff(bulk)==set(range(12503,12507))
    assert smaller.diff(error)=={12496}
    trap.targets({12458:73})
    bulk.expect({12495:'mov x1, #0x29000000',12496:'lsl x1, x1, #3',12502:'svc #0'})
    bulk.targets({12503:12321})
    error.expect({12504:'neg x0, x0',12505:'mov x8, #0x5d',12506:'svc #0'})
    error.targets({12503:12321})
    assert bulk.op(12503).mnemonic=='tbnz' and error.op(12503).mnemonic=='tbz'
    smaller.expect({12496:'lsl x1, x1, #2'})
    assert pool.diff(base) == {112,12317,12362}
    assert reset.diff(pool) == brief.diff(pool) == {12478,12480,12482,12484,12486,12488}
    assert missing.diff(pool) == {12503} and limited.diff(pool) == {12449}
    assert hit.diff(pool) == {12458} and dirty.diff(pool) == {12489}
    assert bad.diff(pool) == {12478}
    bad.expect({12478:'mov x0, #1'})
    missing.expect({12503:'mov x0, #-1'})
    assert partial.diff(pool)=={12503} and failed.diff(pool)=={12513}
    partial.targets({12503:12537,12538:12509,12540:12504})
    partial.expect({12537:'cmp x10, #5',12539:'svc #0'})
    assert partial.op(12538).mnemonic=='b.eq'
    failed.expect({12513:'mov x1, #0'})
    limited.expect({12449:'cmp x10, #1'})
    hit.targets({12458:73})
    for image in (bad,):
        try:
            slices(image,4)
        except AssertionError:
            pass
        else:
            raise AssertionError('Unaligned wipe was accepted')
    # Reserve before reading any requests. No input mapping can reuse a slot.
    pool.expect({
        106:'mov x1, #0x29000000',111:'mov x8, #0xde',12166:'stp x0, x1, [x11, #0x40]',
        12289:'mov x1, #0x600000',12298:'msr tpidr_el0, x19',
        12299:'add x0, x19, #0x100, lsl #12',12316:'ldr x24, [sp, #8]',
        12494:'add x9, x19, #0x90, lsl #12',12495:'mov x10, #8',
        12496:'mov x0, #0',12497:'mov x1, #0x29000000',12498:'mov x2, #3',
        12499:'mov x3, #0x22',12500:'mov x4, #-1',12501:'mov x5, #0',
        12502:'mov x8, #0xde',12503:'svc #0',12505:'str x0, [x9, #8]!',
        12506:'subs x10, x10, #1',12509:'cmp x10, #8',12511:'ldr x0, [x9]',
        12513:'mov x1, #0x29000000',12514:'mov x8, #0xd7',12515:'svc #0',
        12517:'add x10, x10, #1'})
    assert 64+32768*16 <= 0x90000 < 0x90000+9*8 <= MIB
    assert pool.op(12504).mnemonic=='tbnz' and pool.op(12504).op_str.startswith('x0, #0x3f,')
    assert pool.op(12507).mnemonic=='b.ne' and pool.op(12510).mnemonic=='b.hs'
    assert pool.op(12516).mnemonic=='cbnz' and pool.op(12516).op_str.startswith('x0,')
    clear=pool.op(12512)
    assert clear.mnemonic=='str' and clear.op_str.startswith('xzr, [x9], ') and clear.operands[-1].imm==-8
    pool.targets({112:12441,113:73,12317:12494,12504:12509,12507:12496,12508:12519,
                  12510:12321,12516:12210,12518:12509,
                  12448:12445,12450:12462,12453:12462,12461:113,12464:12216,
                  12217:12155,12219:113})
    pool.expect({
        12441:'stp x9, x10, [sp, #-0x20]!',12442:'stp x11, x12, [sp, #0x10]',
        12443:'mrs x9, tpidr_el0',12444:'add x9, x9, #0x90, lsl #12',
        12445:'ldaxr x10, [x9]',12446:'add x11, x10, #1',12447:'stlxr w12, x11, [x9]',
        12449:'cmp x10, #8',12451:'add x11, x9, x10, lsl #3',12452:'ldr x12, [x11, #8]',
        12458:'mov x0, x12',12459:'ldp x11, x12, [sp, #0x10]',12460:'ldp x9, x10, [sp], #0x20',
        12462:'ldp x11, x12, [sp, #0x10]',12463:'ldp x9, x10, [sp], #0x20'})
    assert all(pool.op(pc).mnemonic=='nop' for pc in range(12454,12458))
    assert pool.op(12450).mnemonic=='b.hs'
    assert pool.op(12448).mnemonic=='cbnz' and pool.op(12448).op_str.startswith('w12,')
    assert pool.op(12453).mnemonic=='cbz' and pool.op(12453).op_str.startswith('x12,')
    pool.targets({12358:12210,12360:12210,12361:12187,12362:12465,12469:12492,
                  12474:12490,12477:12205,12481:12205,12485:12205,12489:12205,
                  12491:12473,12493:12198,12208:12210,12210:73})
    pool.expect({
        12205:'mov x2, #4',12206:'mov x8, #0xe9',12207:'svc #0',12209:'ret ',
        12465:'stp x29, x30, [sp, #-0x10]!',12466:'add x9, x19, #0x90, lsl #12',
        12467:'ldr x10, [x9]',12468:'str xzr, [x9]',12470:'mov x11, #8',
        12471:'cmp x10, x11',12472:'csel x10, x10, x11, ls',12473:'ldr x11, [x9, x10, lsl #3]',
        12490:'subs x10, x10, #1',12492:'ldp x29, x30, [sp], #0x10'})
    assert all(pool.op(pc).mnemonic=='bl' for pc in (12361,12362,12477,12481,12485,12489))
    assert pool.op(12491).mnemonic=='b.ne'
    assert pool.op(12474).mnemonic=='cbz' and pool.op(12474).op_str.startswith('x11,')
    assert pool.op(12469).mnemonic=='cbz' and pool.op(12469).op_str.startswith('x10,')
    slices(reset,0)
    slices(brief,1)
    preserved = slices(pool,4)
    # Every partial startup leaves an empty directory. The slot cursor
    # at index zero remains disjoint from the pointers at indices 1–8.
    for allocated in range(8):
        cursor=allocated*8
        left=8-allocated
        outstanding=set(range(8,cursor+1,8))
        while left<8:
            outstanding.remove(cursor)
            cursor+=clear.operands[-1].imm
            left+=1
        assert not outstanding and cursor==0
    # Address-space sharing keeps the directory. A private child must
    # see both a zero directory and no mappings for reusable scratch.
    pool.expect({12519:'sub x0, x9, #0x40',12520:'mov x1, #1',12521:'mov x2, #0x12',
                 12522:'mov x8, #0xe9',12523:'svc #0',12525:'mov x11, x9',
                 12526:'mov x12, #8',12527:'ldr x0, [x11]',12528:'mov x1, #0x29000000',
                 12529:'mov x2, #0xa',12530:'mov x8, #0xe9',12531:'svc #0',
                 12533:'sub x11, x11, #8',12534:'subs x12, x12, #1'})
    pool.targets({12524:12509,12532:12509,12535:12527,12536:12321})
    assert pool.op(12535).mnemonic=='b.ne'
    for pc in [12524,12532]:
        assert pool.op(pc).mnemonic=='cbnz' and pool.op(pc).op_str.startswith('x0,')
    for page in (4096,16384,65536):
        assert 0x90000%page==0 and 72<=page and 0x90000+page<=0x100000
    dirty.targets({12489:12537,12537:12205,12546:12544,12549:12543,12550:12490})
    dirty.expect({12538:'mov x0, #0x2000000',12539:'add x0, x11, x0',12540:'mov x2, #-1',
                  12541:'mov x3, #3',12542:'mov x4, #0x7c00000',12543:'mov x1, #0x400000',
                  12544:'stp x2, x2, [x0], #0x10',12545:'subs x1, x1, #0x10',
                  12547:'add x0, x0, x4',12548:'subs x3, x3, #1'})
    assert preserved == [(i*MIB,(i+4)*MIB) for i in (32,160,288)]
    assert dirty.op(12537).mnemonic=='bl'
    assert dirty.op(12546).mnemonic==dirty.op(12549).mnemonic=='b.ne'
    print('Verified scratch reuse, optional reservation, atomic claims, both fallbacks, discard boundaries and poison writes')


if __name__=='__main__':
    check(Path(sys.argv[1]))
