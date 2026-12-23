"""Check the two probe transitions, address recovery and final wraparound."""
import sys

from packed_image import Image, cs

base = Image(sys.argv[1],12065)
normal = Image(sys.argv[2],12080,base)
assert normal.diff(base)=={6168,6169}
assert len(list(cs.disasm(normal.body[4*12065:],4*12065)))==15
normal.targets({5408:5429,5426:6164,5428:5407,5449:5407,6160:5404,
                6166:6172,6168:12065,6173:5427,12066:12073,12072:5427,12079:6169})
normal.expect({
    5406:'add x13, x14, x13, lsl #2',5407:'ldar w15, [x13]',
    5422:'add x13, x13, #4',5425:'sub x13, x13, x14',5427:'add x13, x13, x14',
    6157:'add x5, x13, #4',6158:'lsl x5, x5, #2',6159:'str x5, [sp, #0x618]',
    6164:'ldr x5, [sp, #0x618]',6165:'cmp x5, x13',6167:'sub x13, x13, #0x10',
    6169:'mov x5, #-4',6170:'add x13, x13, x5',6171:'str xzr, [sp, #0x618]',
    6172:'and x13, x13, #0x7ffffff',10532:'and x13, x13, #0x3fffff',
    12065:'lsr x5, x13, #0x18',12067:'add x13, x13, x13',
    12068:'mov x5, #0x1000000',12069:'add x13, x13, x5',
    12071:'str x5, [sp, #0x618]',12073:'mov x5, #0x1000000',
    12074:'sub x13, x13, x5',12076:'lsr x13, x13, #1',
    12077:'add x13, x13, x13, lsl #2',12078:'neg x13, x13'})
assert normal.op(6166).mnemonic=='b.ne'
assert normal.op(12066).mnemonic=='cbnz' and normal.op(12066).op_str.startswith('x5, ')
primary, capacity = 1<<22, 1<<25
mask = 4*capacity-1
assert (1024-132)*(1<<20)//32 < capacity
for p,path in [(16,sys.argv[2]),(4,sys.argv[3]),(32,sys.argv[4])]:
    v = Image(path,12080,normal)
    assert v.diff(normal)==(set() if p==16 else {12070,12075})
    for pc,kind,delta in [(12070,'add',4*p),(12075,'sub',4*p-16)]:
        assert v.op(pc).mnemonic==kind and v.op(pc).operands[-1].imm==delta
    assert v.op(12070).op_str.startswith('x5, x13, ')
    assert v.op(12075).op_str.startswith('x13, x13, ')
    # Both thresholds are exclusive. Every ordinary probe increments the
    # byte offset before comparing, including the transition at slot zero.
    for i in (0,1,primary//2-1,primary//2,primary-2,primary-1):
        first=(i+4)*4
        assert first<4*capacity and ((first-16)>>24)==0
        second=2*(first-16)+4*primary
        assert second==4*(primary+2*i)
        limit=second+4*p
        assert limit<4*capacity and (limit-16)>>24
        initial=(limit-16-4*primary-(4*p-16))>>1
        assert initial==4*i
        last=(-5*initial-4)&mask
        assert last==4*(capacity-1-5*i)
        assert 3*primary < last//4 < capacity
    # Final linear probing reaches every slot. Incrementing a slot offset
    # can never equal the cleared threshold before the mask is applied.
    assert (4*capacity)&mask==0
trap = Image(sys.argv[5],12080,normal)
assert trap.diff(normal)=={6166,6174,6175}
trap.targets({6166:6174,6174:4886,6175:6172})
assert trap.op(6174).mnemonic=='tbnz' and trap.op(6174).op_str.startswith('w13, #0x1b, ')
print('Verified three probe sequences, exact index recovery and the final wrap detector')
hooks = {6157:12080,5407:12087,12067:12094,12073:12101,10249:12108}
for src,obs in zip((sys.argv[3],sys.argv[2],sys.argv[4]), sys.argv[6:], strict=True):
    image = Image(src,12080)
    counter = Image(obs,12120,image)
    assert counter.diff(image)==set(hooks)
    counter.targets(hooks)
    for k, (pc, entry) in enumerate(hooks.items()):
        delta = 10 if pc==10249 else 5
        # Hooks run outside the exclusive insertion loop. X5 is a
        # scratch register and X15 is overwritten at the next acquire.
        assert counter.op(pc).mnemonic=='b'
        assert counter.op(entry+delta).bytes==image.op(pc).bytes
        counter.targets({entry+delta+1:pc+1})
        if pc!=10249:
            off=0x340+8*k
            counter.expect({entry:'ldr x5, [sp, #0x3a8]',
                            entry+2:f'ldr x15, [x5, #{off:#x}]',
                            entry+3:'add x15, x15, #1',
                            entry+4:f'str x15, [x5, #{off:#x}]'})
            assert counter.op(entry+1).mnemonic=='cbz'
            counter.targets({entry+1:entry+5})
    counter.expect({12109:'add x1, x19, x9, lsl #12',12110:'add x1, x1, #0x340',
                    12111:'mov x2, #0x20',12112:'mov x0, #2',12113:'mov x8, #0x40'})
    counter.targets({12117:12109})
    assert 0x340+32 < 4096
print('Verified the four counters and the per-worker trace output')
