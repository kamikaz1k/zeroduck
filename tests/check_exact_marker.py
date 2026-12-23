"""Scalar byte DISTINCT, using a count word or the unused high length bit."""
import sys
from packed_image import Image

base = Image(sys.argv[1],12155)
slim = Image(sys.argv[2],12181,base)
sign = Image(sys.argv[3],12189,slim)
dense = Image(sys.argv[4],12203,sign)
limit,clash,indirect,plain = (Image(p,12203,dense) for p in sys.argv[5:])
assert slim.diff(base)=={5646}
assert sign.diff(slim)=={5431,*range(5810,5817),*range(10066,10074),12157,12160,12179,12180}
assert dense.diff(sign)=={8863,12157,12179}
for v,minimum,add in ((slim,20,19),(sign,28,11),(dense,4,11)):
    v.targets({5393:4886,5408:5429,5429:5644,5646:12155,
               12156:8445,12165:12177,12171:8008,12174:5645})
    v.expect({5392:'cmp x9, #0x100, lsl #12',5407:'ldar w15, [x13]',
              5439:'str w9, [x15]',5440:'add x5, x15, #4',
              5450:'stlxr w5, w14, [x13]',5644:'ldr x14, [sp, #0x630]',
              5645:'ldr x15, [sp, #0x638]', 5778:'str x0, [sp, #0x640]',
              5936:'str xzr, [sp, #0x640]',12155:'ldr x2, [sp, #0x640]',
              12158:'cmp x9, x2',12159:'csel x2, x9, x2, hs',
              12160:f'add x2, x2, #{add:#x}',
              12161:'and x2, x2, #0xfffffffffffffff8',
              12162:'add x2, x15, x2',12163:'ldr x5, [sp, #0x610]',
              12164:'cmp x5, x2',12166:'sub x2, x2, x15',
              12167:'add x2, x2, #0x18, lsl #12',12168:'ldxr x15, [x14]',
              12169:'add x5, x15, x2',12170:'sub x5, x5, #1',
              12172:'add x5, x5, #1',12173:'stxr w2, x5, [x14]',
              12175:'str x5, [sp, #0x610]',12176:'sub x2, x5, #0x18, lsl #12',
              12177:'str x2, [sp, #0x638]',12178:'add x15, x14, x15'})
    assert v.op(12157).mnemonic=='mov' and v.op(12157).operands[1].imm==minimum
    for pc,token in {12156:'cbz x2,',12165:'b.hs ',12171:'tbnz w5, #0x1e,',
                     12174:'cbnz w2,'}.items():
        op=v.op(pc)
        assert (op.mnemonic+' '+op.op_str).startswith(token)
    # All sizes past the small cutoff repeat with a period of eight,
    # with exactly one extra word per eight additional payload bytes.
    prefix = 8 if v==slim else 0
    for n in [*range(64),*(2**20-i for i in range(16))]:
        stride=(max(minimum,n)+add)&~7
        assert prefix+4+n<=stride<=(max(12,n)+27)&~7
        assert stride >= (8 if v==dense else 32)
        assert stride+(96<<10)<2**30
        for pos in (132<<20,(1<<30)-stride-(96<<10),(1<<30)-stride,1<<30):
            end=pos+stride+(96<<10)
            assert bool((end-1)&(1<<30))==(end>(1<<30))
    # Publication reads W9 and W10. An allocation cannot change the
    # payload, length, hashed slot, destination or active scalar count.
    for pc in (*range(12155,12179),*(range(12189,12203) if v==dense else ())):
        op=v.op(pc)
        # Capstone includes the first source of a register CMP among
        # its writes. The operand pairs above fix these flag-only aliases.
        if pc in (12158,12164,12194):
            assert op.mnemonic=='cmp'
            continue
        assert set(map(op.reg_name,op.regs_access()[1]))<={'x2','w2','x5','x14','x15','nzcv'}
slim.expect({12179:'add x15, x15, #8',5810:'sub x15, x15, #8',10066:'sub x15, x15, #8'})
slim.targets({12180:5439})
sign.targets({12179:5439})
for v in (sign,dense):
    v.targets({5431:12182,12187:5422,12188:5704,5809:5818,5811:5818,5813:5818,
               5816:5812,10066:12180,12181:10094,10068:10554,10070:10554,
               10073:10069,10075:10554})
    v.expect({12180:'sub x15, x15, #8',12182:'ldr x14, [sp, #0x630]',
              12183:'add x15, x14, x15, lsl #3',12184:'ldr w5, [x15]',
              12185:'eor w5, w5, w9',12186:'tst w5, #0x7fffffff',
              5808:'ldr x15, [x0], #8',10044:'ldr x16, [sp, #0x640]'})
    assert v.op(12187).mnemonic=='b.ne'
    assert v.op(10066).mnemonic=='cbz' and v.op(10066).op_str.startswith('x16, ')
    for pc,reg in [(5810,3),(10067,5)]:
        v.expect({pc:'ldr w2, [x15]',pc+2:'ldxr w2, [x15]',
                  pc+4:'orr w2, w2, #0x80000000',
                  pc+5:f'stxr w{reg}, w2, [x15]',pc+7:'add x7, x7, #1'})
        for i in (pc+1,pc+3):
            assert v.op(i).mnemonic=='tbnz' and v.op(i).op_str.startswith('w2, #0x1f, ')
        assert v.op(pc+6).mnemonic=='cbnz' and v.op(pc+6).op_str.startswith(f'w{reg}, ')
    # Same payload can be encountered with either value of the presence bit.
    for n in (0,1,7,8,65535,65536,2**20):
        for bit in (0,1<<31):
            word=bit|n
            assert word&0x7fffffff==n
            assert word|0x80000000==n+(1<<31)
            assert ((word^(n^(1<<16)))&0x7fffffff)!=0

dense.targets({10871:8861,12179:12189,12190:12200,12195:8008,12198:12192,12202:5439})
dense.expect({5938:'str xzr, [sp, #0x650]',8863:'str xzr, [sp, #0x650]',
              12189:'ldr x5, [sp, #0x650]',12191:'add x14, x14, #0x300, lsl #12',
              12192:'ldxr x5, [x14]',12193:'mov x2, #0x1be0000',
              12194:'cmp x5, x2',12196:'add x5, x5, #0x100',
              12197:'stxr w2, x5, [x14]',12199:'mov x5, #0x100',
              12200:'sub x5, x5, #1',12201:'str x5, [sp, #0x650]'})
assert [dense.op(i).mnemonic for i in (12190,12195,12198)]==['cbnz','b.hs','cbnz']
assert (192<<10)<(3<<20)<(4<<20)  # above header and reservation directory
assert 0x1be0000==(892<<20)//32 < (1<<25)
assert not (0x1be0000%256)
assert limit.diff(dense)=={12193} and clash.diff(dense)=={6157,6158}
limit.expect({12193:'mov x2, #0x400'})
clash.expect({6157:'mov x10, #0',6158:'mov x13, #0'})
for detector,pc in ((indirect,5814),(plain,10071)):
    assert detector.diff(dense)=={pc}
    detector.targets({pc:73})
    assert detector.op(pc).mnemonic=='b'
print('Verified compact scalar records, presence claims, capacity and forced collision controls')
