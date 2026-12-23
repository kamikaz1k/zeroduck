"""Prove the PLAIN cursor invariant on the measured packed readers."""
from pathlib import Path
import sys

from packed_image import Image
from check_fingerprint import check_path

assert __debug__
folder=Path(sys.argv[1])
base=Image(folder/'stream-direct',12183)
cover=Image(folder/'plain-cover',12190,base)
early=Image(folder/'plain-early',12190,base)
hit=Image(folder/'plain-hit',12190,base)
inline=Image(folder/'plain-inline',12183,base)
assert cover.diff(base)=={10045,*range(10047,10059)}
assert early.diff(cover)==set(range(10050,10058))
assert inline.diff(base)==set(range(10051,10058))
assert hit.diff(cover)=={10047}
hit.targets({10047:10065})
assert hit.op(10047).mnemonic=='b'

# With the partition field clear and X1 zero, follow the ordinary
# validation, queue, hash, allocation, counter and retry paths. The
# bound register and row count must stay live without being accessed.
def liveness(v):
    pending=[10527,5392,10544,12177]
    fixed={10533:10534,6549:6156,5578:5579}
    done=set()
    while pending:
        pc=pending.pop()
        if pc in done:
            continue
        done.add(pc)
        if pc in (10047,10060,12176,12181,4886):
            continue
        if pc in fixed:
            pending.append(fixed[pc])
            continue
        op=v.op(pc)
        assert op.mnemonic not in ('blr','ret','svc','br','bl')
        reads,writes=[set(map(op.reg_name,group)) for group in op.regs_access()]
        assert not (reads|writes)&{'x6','w6'},(pc,op.op_str)
        if op.mnemonic!='cmp':
            assert not writes&{'x4','w4'},(pc,op.op_str)
        if op.mnemonic!='b':
            pending.append(pc+1)
        if op.mnemonic in ('b','tbz','tbnz','cbz','cbnz') or op.mnemonic.startswith('b.'):
            pending.append(op.operands[-1].imm//4)
    assert {10047,10060,12176,12181,4886,10559}<=done


for v in (cover,early,inline):
    liveness(v)
    check_path(v)
    v.targets({9815:9841,9816:10009,10062:10047,10064:10544,10065:73,
               10559:10060,12175:5392})
    v.expect({10060:'mov x0, x10',10061:'subs x4, x4, #1',10063:'cmp x0, x6',
              12174:'mov x17, #0'})
    assert v.op(9815).mnemonic=='cbz' and v.op(9815).op_str.startswith('x4, ')
    assert v.op(10064).mnemonic=='b.eq'
for v in (cover,early):
    v.expect({10047:'ldr w9, [x0], #4',10048:'add x6, x6, #4',
              10049:'add x10, x0, x9',12183:'lsr x5, x4, #0x3e',
              12185:'subs x6, x6, x4, lsl #2',12187:'cmp x0, x6'})
    v.targets({10045:12183,12184:10065,12186:10065,12188:10065,12189:10527})
    assert [v.op(i).mnemonic for i in (12184,12186,12188)]==['cbnz','b.lo','b.hi']
    assert v.op(12184).op_str.startswith('x5, ')
    pos,empty=(10050,10053) if v is cover else (10055,10051)
    v.expect({pos:'cmp x10, x6',empty+2:'str wzr, [x3], #4'})
    v.targets({pos+1:10065,empty:10061,empty+1:12174,empty+3:10061})
    assert v.op(pos+1).mnemonic=='b.hi'
    assert v.op(empty).mnemonic=='cbz' and v.op(empty).op_str.startswith('x17, ')
    assert v.op(empty+1).mnemonic=='tbz' and v.op(empty+1).op_str.startswith('w17, #0, ')
for v,pc,dest in ((inline,10052,10056),(cover,10052,5392),(early,10050,10055)):
    v.targets({pc:dest})
    assert v.op(pc).mnemonic=='cbnz' and v.op(pc).op_str.startswith('x9, ')
inline.expect({10051:'add x10, x0, x9',10056:'cmp x10, x6'})
inline.targets({10053:10061,10054:12171,10057:10065,10058:5392})
early.targets({10057:5392})
assert inline.op(10057).mnemonic=='b.hi'

# X6 starts at end-4*N. Before any new length the cursor cannot have
# crossed X6. After advancing the bound, the same condition on the next
# payload implies the invariant again. Input addresses plus a uint32
# length fit comfortably within unsigned 64-bit arithmetic.
for n in [1,2,15,16,17,256,1<<24]:
    for surplus in (0,1,2,3,4,8,128,(1<<30)-1):
        end=(1<<56)+n*4+surplus
        bound=end-4*n
        for r in (n,1):
            limit=end-r*4
            for remaining in (0,surplus):
                cursor=limit-remaining
                assert cursor+4<=end and cursor+4+(1<<32)<1<<64
                for size in (0,1,remaining,remaining+1,0xffffffff):
                    assert (cursor+4+size<=limit+4)==(size<=remaining)
        assert bound+4*n==end
print('Checked direct and empty paths, row count, cursor, four-byte prefix bounds and final exhaustion')
