"""Check that simultaneous admissions never redirect a previously seen key."""
import itertools
import sys

from check_fingerprint import check_path
from packed_image import Image

base=Image(sys.argv[1],12155)
two,four,hint,clash,wide,repeat,odd=(Image(path,12178,base) for path in sys.argv[2:-1])
turn=Image(sys.argv[-1],12179,odd)
assert two.diff(base)=={6158,12075}
assert four.diff(two)=={12165}
assert hint.diff(two)=={10532,10535,11479}
assert clash.diff(two)=={6157,12171,12173}
assert wide.diff(two)=={12173} and repeat.diff(two)=={12164}
wide.targets({12173:73})
repeat.targets({12164:73})
assert repeat.op(12164).mnemonic=='b.ne'
assert odd.diff(clash)=={12157,12171,12173}
clash.expect({6157:'mov x10, #0',12171:'mov x13, #0',12173:'mov x13, #0'})
odd.expect({12157:'mov x5, #0',12171:'mov x13, #1',12173:'mov x13, #1'})
assert turn.diff(odd)=={12075}
turn.targets({12075:12178,12178:73})
assert turn.op(12075).mnemonic=='tbnz' and turn.op(12075).op_str.startswith('w13, #2, ')
hint.expect({10532:'ubfx x5, x13, #4, #0x13',10535:'add x14, x14, #0x100, lsl #12',
             11479:'add x14, x14, #0x100, lsl #12',10536:'add x14, x14, x5, lsl #2',
             11480:'add x14, x14, x5, lsl #2',10537:'prfm pldl1keep, [x14]',
             11481:'prfm pldl1keep, [x14]'})
for reader,limit in ((two,2),(four,4),(hint,2)):
    check_path(reader)
    reader.targets({6158:12155,6162:5404,6166:6172,6168:12065,6173:5427,
                    12066:12073,12072:5427,12079:6169,12164:12171,12166:12173,
                    12170:12162,12172:6159,12177:12068})
    reader.expect({
        5407:'ldar w15, [x13]',5427:'add x13, x13, x14',
        6157:'eor x10, x9, x13, lsr #22',6159:'add x5, x13, #4',
        6160:'lsl x5, x5, #2',6161:'str x5, [sp, #0x618]',
        6167:'sub x13, x13, #0x10',6169:'mov x5, #-4',6170:'add x13, x13, x5',
        6171:'str xzr, [sp, #0x618]',6172:'and x13, x13, #0x7ffffff',
        12065:'lsr x5, x13, #0x18',12067:'add x13, x13, x13',
        12068:'mov x5, #0x1000000',12069:'add x13, x13, x5',
        12070:'add x5, x13, #0x10',12071:'str x5, [sp, #0x618]',
        12073:'mov x5, #0x1000000',12074:'sub x13, x13, x5',
        12075:'and x13, x13, #0xfffffffffffffff8',12076:'lsr x13, x13, #1',
        12077:'add x13, x13, x13, lsl #2',12078:'neg x13, x13',
        12155:'ldr x14, [sp, #0x630]',12156:'add x14, x14, #0x100, lsl #12',
        12157:'ubfx x5, x13, #4, #0x13',12158:'add x5, x14, x5, lsl #2',
        12159:'and w2, w13, #0xf',12160:'mov w15, #1',12161:'lsl w2, w15, w2',
        12162:'ldaxr w15, [x5]',12163:'tst w15, w2',
        12165:f'cmp w15, #{limit<<4:#x}, lsl #12',
        12167:'orr w15, w15, w2',12168:'add w15, w15, #0x10, lsl #12',
        12169:'stlxr w14, w15, [x5]',12171:'and x13, x13, #0x3fffff',
        12173:'and x13, x13, #0x7fffff',12174:'lsl x13, x13, #2',
        12175:'ldr x14, [sp, #0x630]',12176:'add x14, x14, #0x400, lsl #12'})
    for i,op in ((12164,'b.ne'),(12166,'b.hs'),(12170,'cbnz'),(12172,'b'),(12177,'b')):
        assert reader.op(i).mnemonic==op
    assert reader.op(12170).op_str.startswith('w14, ')

# The first 192 KiB hold shared state and reservation metadata. The
# optional credit word at 3 MiB and the 4 MiB slot base are both untouched.
assert 192<<10 < 1<<20
assert (1<<20)+4*(1<<19)==3<<20 < 4<<20
for cap in (2,4):
    # The exclusive store either succeeds on this snapshot or retries
    # the whole decision with a new snapshot. Enumerate all reachable
    # snapshots and all requested positions, including the final race.
    def choose(word,bit):
        if word&bit:
            return 0,word
        if word>=cap<<16:
            return 1,word
        return 0,(word|bit)+(1<<16)

    for count in range(cap+1):
        for slots in itertools.combinations(range(16),count):
            mask=sum(1<<j for j in slots)
            word=mask+(count<<16)
            for i in range(16):
                bit=1<<i
                bank,new=choose(word,bit)
                assert bank==int(count==cap and not (mask&bit))
                assert new&mask==mask
                assert new>>16==(new&65535).bit_count()<=cap
                assert choose(new,bit)==(bank,new)
                if new!=word:
                    assert new-word==bit+65536
                    assert new&bit and not word&bit
                if count==cap:
                    assert new==word

primary,capacity=1<<22,1<<25
assert (892<<20)//32==29229056<capacity
for start in (0,1,2,3,primary-3,primary-2,primary-1,primary,2*primary-3,2*primary-2,2*primary-1):
    small=start&(primary-1)
    assert (4*(small+4)-16)>>24==0
    # The primary uses only even secondary starts. Direct entries may
    # be odd. Clear the low bit before halving a byte offset.
    for second in (2*small,start):
        marker=4*(primary+second+4)
        assert marker<4*capacity and (marker-16)>>24
        relative=marker-16-(primary<<2)
        original=(relative&~7)>>1
        assert original==4*(second//2)
        tail=(-5*original-4)&((capacity<<2)-1)
        assert tail==4*(capacity-1-5*(second//2))
        assert 3*primary<tail//4<capacity and not tail%4
        assert (tail+4*(capacity-tail//4))&((capacity<<2)-1)==0
print('Verified two admission thresholds, retries, both queues, odd and even secondary overflow, wrap and capacity')
