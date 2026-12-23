"""Audit the hash tag and register lifetime in the shared byte interner."""
import sys

from packed_image import Image

def check_path(v, extra_tag_reads=(), *, length_pcs=(8989,8990), extra_exits=()):
    # From the new tag computation to publication/hit or clean rejection,
    # all paths must keep X0 and X9 intact and use X10 only as the tag.
    pending, visited = [6158], set()
    while pending:
        i = pending.pop()
        if i in visited:
            continue
        visited.add(i)
        if i in (5452,4886,*extra_exits):
            continue
        op = v.op(i)
        reads, writes = (set(map(op.reg_name,regs)) for regs in op.regs_access())
        # Capstone can report CMP's first operand as a destination. This
        # alias of SUBS with destination ZR only writes the flags.
        if op.mnemonic=='cmp':
            reads.update(writes-{'nzcv'})
            writes={'nzcv'}
        assert not writes.intersection(('x0','w0','x9','w9','x10','w10')), (i,op.op_str)
        assert bool({'x10','w10'} & reads) == (i in (5409,5435,*extra_tag_reads)), (i,op.op_str)
        assert op.mnemonic not in ('bl','br','blr','ret','svc')
        if op.mnemonic in ('b','tbz','tbnz','cbz','cbnz') or op.mnemonic.startswith('b.'):
            pending.append(op.operands[-1].imm//4)
        if op.mnemonic!='b':
            pending.append(i+1)
    needed={5452,4886,5409,5435,5449,5671,*length_pcs,5418,10570,10153,10572,*extra_exits}
    needed.update(extra_tag_reads)
    assert needed<=visited, needed-visited
    assert (12073 in visited)==(len(v.body)>4*12065)
    assert len(visited)<250
    return visited

def check(base, tagged, length):
    before = Image(base,length)
    v = Image(tagged,length,before)
    assert v.diff(before)=={5409,5435,5452,5453,*range(6157,6163),10532,10536,11480}
    v.targets({5411:5422,5414:5452,5449:5407,5451:5448,5453:5578,6162:5404,
               8991:5422,10154:5452,10533:11476,10553:6157,10572:5452,
               11477:6157,11502:6157})
    v.expect({
        5409:'eor w5, w15, w10',5410:'tst w5, #0x1f',
        5435:'bfxil w14, w10, #0, #5',5452:'add x10, x0, x9',
        6157:'eor x10, x9, x13, lsr #22',6158:'and x13, x13, #0x3fffff',
        6159:'add x5, x13, #4',6160:'lsl x5, x5, #2',6161:'str x5, [sp, #0x618]',
        8989:'ldr w5, [x15]',8990:'cmp w5, w9',
        10532:'and x5, x13, #0x3fffff',10536:'add x14, x14, x5, lsl #2',
        10538:'stp x0, x13, [x12], #0x10',10550:'ldp x0, x13, [x12], #0x10',
        11480:'add x14, x14, x5, lsl #2',11483:'stp x0, x13, [x15], #0x10',
        11497:'ldp x0, x13, [x2], #0x10'})
    check_path(v)
    return v

if __name__ == '__main__':
    _, wide, four, sixteen, tagged_wide, tagged_four, tagged_sixteen, tagged_eight = sys.argv
    check(wide,tagged_wide,12065)
    check(four,tagged_four,12080)
    v16 = check(sixteen,tagged_sixteen,12080)
    v8 = Image(tagged_eight,12080,v16)
    assert v8.diff(v16)=={12070,12075}
    v8.expect({12070:'add x5, x13, #0x20',12075:'sub x13, x13, #0x10'})
    check_path(v8)
    print('Verified four fingerprint variants, queue hashes, exact length checks and register lifetimes')
