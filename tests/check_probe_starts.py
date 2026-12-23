"""Audit early transitions without changing the coverage of the final bank."""
import sys
from check_fingerprint import check_path
from packed_image import Image

_, path, one, two, ahead, both=sys.argv
base=Image(path,12155)
first=Image(one,12155,base)
second=Image(two,12155,base)
hints=Image(ahead,12164,base)
combined=Image(both,12164,hints)
assert hints.diff(base)==combined.diff(second)=={10537,11481}
assert combined.body[4*12155:]==hints.body[4*12155:]
assert first.diff(base)==second.diff(base)==combined.diff(hints)=={6159,6167,12075}
for v in hints,combined:
    v.targets({10537:12155,11481:12155,12158:12162,12162:10538,12163:11482})
    v.expect({10532:'and x5, x13, #0x3fffff',10536:'add x14, x14, x5, lsl #2',
              10538:'stp x0, x13, [x12], #0x10',10540:'sub x5, x12, x14',
              11480:'add x14, x14, x5, lsl #2',11482:'fmov x15, d25',
              12155:'prfm pldl1keep, [x14]',12156:'ldr x15, [sp, #0x638]',
              12157:'lsr x15, x15, #0x1c',12159:'add x15, x14, x5, lsl #2',
              12160:'mov x5, #0x1000000',12161:'prfm pldl1keep, [x15, x5]'})
    for pc,reg in ((12158,'x15'),(12162,'x1')):
        assert v.op(pc).mnemonic=='cbz' and v.op(pc).op_str.startswith(reg+', ')

primary,capacity=1<<22,1<<25
for v,count in ((base,4),(first,1),(second,2),(hints,4),(combined,2)):
    check_path(v)
    v.targets({5408:5429,5426:6164,5449:5407,6166:6172,6168:12065,
               12066:12073,12072:5427,12079:6169})
    v.expect({6158:'and x13, x13, #0x3fffff',6159:f'add x5, x13, #{count}',
              6160:'lsl x5, x5, #2',6161:'str x5, [sp, #0x618]',
              6167:f'sub x13, x13, #{4*count:#x}' if count==4 else f'sub x13, x13, #{4*count}',
              6171:'str xzr, [sp, #0x618]',6172:'and x13, x13, #0x7ffffff',
              12065:'lsr x5, x13, #0x18',12070:'add x5, x13, #0x10',
              12076:'lsr x13, x13, #1',12077:'add x13, x13, x13, lsl #2'})
    assert v.op(12075).mnemonic=='sub' and v.op(12075).op_str.startswith('x13, x13, ')
    assert v.op(12075).operands[-1].imm==16-4*count
    # Both transitions use the same subtraction before checking the
    # bank. Their ranges stay disjoint, even at i=0 and i=primary-1.
    for i in (0,1,2,primary//2,primary-2,primary-1):
        initial=(i+count)*4
        recovered=initial-4*count
        assert recovered==4*i and recovered>>24==0
        secondary=2*recovered+4*primary
        assert secondary==4*(primary+2*i)
        target=secondary+16-4*count
        assert target>>24 and secondary+16<4*capacity
        original=(target-4*primary-(16-4*count))>>1
        assert original==4*i
        last=(-5*original-4)%(4*capacity)
        assert last==4*(capacity-1-5*i)
        assert 3*primary<last//4<capacity
        assert 4*i+4*i+(1<<24)==secondary
print('Verified one, two and four probes, both queues, secondary hints and wraparound')
