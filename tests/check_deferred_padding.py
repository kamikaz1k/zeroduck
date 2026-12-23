"""Check both reservation-tail strategies and the forced rank edges."""
import sys

from check_fingerprint import check_path
from packed_image import Image


def check_index(v):
    v.targets({5599:12080, 11719:12085, 11747:12088, 12081:5602, 12084:12093,
               12087:11720, 12090:11748, 12097:12105, 12102:12106, 12104:12095,
               12108:11720, 12109:5596})
    v.expect({
        5596:'cmp x2, x1', 5598:'ldr x3, [x2, #8]',
        11717:'add x1, x9, x16', 11720:'cmp x2, x1',
        11746:'ldr w3, [x2, #0x10]', 11748:'cmp x3, x16',
        11749:'csel x3, x3, x16, hs', 11750:'add x3, x3, #0x1b',
        12080:'ldr x5, [x2]', 12082:'mov x7, x0', 12083:'mov x8, #0',
        12085:'mov x20, #0', 12086:'mov x16, #0xc', 12088:'ldp x5, x7, [x2]',
        12089:'orr x5, x5, x7',
        12091:'mov x7, x9', 12092:'mov x8, #1', 12093:'sub x3, x2, x7',
        12094:'lsr x3, x3, #0x10', 12095:'add x6, x7, x3, lsl #16',
        12096:'cmp x6, x1', 12098:'add x5, x7, #0x20, lsl #12',
        12099:'ldr w5, [x5, x3, lsl #2]', 12100:'add x6, x7, x5',
        12101:'cmp x6, x2', 12103:'add x3, x3, #1', 12105:'mov x6, x1',
        12106:'cmp x6, x1', 12107:'csel x2, x6, x1, lo',
        11624:'lsr x5, x15, #0x10', 11625:'add x5, x14, x5, lsl #2',
        11626:'add x5, x5, #0x20, lsl #12', 11627:'str w15, [x5]'})
    for i,branch in [(5599,'cbz x3'),(11747,'cbz w3'),(12081,'cbnz x5'),
                     (12090,'cbnz x5'),(12097,'b.hs'),(12102,'b.hi'),(12108,'cbnz x8')]:
        assert (v.op(i).mnemonic+' '+v.op(i).op_str).startswith(branch)
    for i in range(11720,11754):
        op=v.op(i)
        for reg in op.regs_access()[1]:
            assert op.reg_name(reg) not in ('x16','w16','x9','w9'), (i,op.op_str)


def check_limit(v):
    check_path(v)
    v.targets({5651:5668, 5654:5666, 5662:8008, 5664:5655, 5665:11624,
               5672:5439, 11629:5653})
    assert v.op(5651).mnemonic=='b.hs'
    v.expect({5270:'str xzr, [sp, #0x610]', 5673:'str xzr, [sp, #0x638]',
              8861:'str xzr, [sp, #0x638]', 8862:'str xzr, [sp, #0x610]',
              5644:'ldr x14, [sp, #0x630]', 5645:'ldr x15, [sp, #0x638]',
              5649:'ldr x5, [sp, #0x610]', 5650:'cmp x5, x2',
              5653:'str x5, [sp, #0x610]', 5655:'ldxr x15, [x14]',
              5659:'add x2, x2, #0x18, lsl #12', 5660:'mov x5, #0x40000000',
              5663:'stxr w5, x2, [x14]', 5666:'sub x2, x2, #0x18, lsl #12',
              5668:'str x2, [sp, #0x638]', 5669:'add x15, x14, x15',
              5670:'add x5, x15, #0x10', 5671:'str x5, [x15], #0x10',
              5439:'str w9, [x15]', 11628:'sub x5, x2, #0x40'})


def check_flush(v):
    v.targets({2588:12080, 5580:12080, 5652:12091, 6785:2588, 8909:6784,
               12081:12088, 12088:8891, 12090:5581, 12091:5655, 12096:5655})
    v.expect({4439:'str xzr, [sp, #0x638]', 6784:'mov x0, #0',
              12080:'ldr x2, [sp, #0x638]', 12082:'ldr x5, [sp, #0x610]',
              12083:'ldr x6, [sp, #0x630]', 12084:'sub x5, x5, x2',
              12085:'add x5, x5, #0x2c', 12086:'add x6, x6, x2',
              12087:'str w5, [x6, #0x10]', 12089:'ldr x25, [sp, #0x278]',
              12092:'sub x5, x5, x15', 12093:'add x5, x5, #0x2c',
              12094:'add x2, x14, x15', 12095:'str w5, [x2, #0x10]'})
    for pc,reg in [(12081,'x2'),(12088,'x0'),(12091,'x15')]:
        assert v.op(pc).mnemonic=='cbz' and v.op(pc).op_str.startswith(reg+',')


def geometry():
    # An unused tail is zeroed. Even unpublished and empty records have
    # a pointer or count. The next start can share the cursor's directory
    # cell, and the exclusive end may lie inside that same cell.
    start,stop,block = 132<<20,1<<30,1<<16
    for gap in range(64,96*1024+1,8):
        # End minus 64, then add 44 to recover the padding length.
        assert (max(gap-64+44,12)+27)&~7==gap
        for next_start in [start+3*block, start+3*block+8,
                           stop-block-8, stop-8, stop]:
            cursor = next_start-gap
            for end in [next_start, min(next_start+3*block,stop)]:
                directory = {start//block:start}
                if next_start<stop:
                    directory[next_start//block] = next_start
                cell = cursor//block
                while cell*block<end:
                    assert 0<=cell<16384
                    candidate = directory.get(cell,0)
                    if candidate>cursor:
                        break
                    cell += 1
                else:
                    candidate=end
                assert min(candidate,end)==next_start
                assert cell-cursor//block<=3
    assert (1<<17) + 4*16384 == 192*1024


if __name__=='__main__':
    _,origin,plain,quick,flush,*controls=sys.argv
    source=Image(origin,12080)
    index=Image(plain,12110,source)
    fast=Image(quick,12110,source)
    sealed=Image(flush,12097,source)
    hot={5651,5652,5653,5654,5667,5669,5670,5671,5672,11628,11629}
    jump={5599,11719,11747,11748,11749}
    assert index.diff(source)==jump|{5669,5670,5671,5672}
    assert fast.diff(source)==jump|hot
    assert sealed.diff(source)=={2588,4439,5580}|hot
    index.targets({5669:5573})
    index.expect({5574:'add x5, x15, #0x10',5575:'str x5, [x15]'})
    for v in (index,fast):
        check_index(v)
    for v in (fast,sealed):
        check_limit(v)
    check_flush(sealed)
    rank,must,clone,partial,status=[Image(path,12110,fast) for path in controls]
    assert rank.diff(fast)=={11637,11638,11641}
    rank.expect({11637:'cmp x5, #0',11641:'mov x5, #0x8400000'})
    assert rank.op(11638).mnemonic=='b.eq'
    rank.targets({11638:11644})
    assert must.diff(rank)=={11644,11698}
    must.targets({11644:11703,11698:11703,11703:73})
    for v,i,inst in [(clone,11674,'mov x0, #-1'), (partial,11679,'cmp x14, #3'),
                     (status,11755,'mov x0, #2')]:
        assert v.diff(rank)=={i}
        v.expect({i:inst})
        v.targets({11676:11681,11698:11644,11645:5594})
    geometry()
    print('Verified reservation limits, cursor and owner exits, directory bounds and fallback walks')
