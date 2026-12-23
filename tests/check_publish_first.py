"""Audit early PLAIN presence, loss cleanup and forced store-exclusive failure."""
from itertools import permutations, product
import sys
from packed_image import Image

v=Image(sys.argv[1],12155)
sign=Image(sys.argv[2],12189,v)
dense=Image(sys.argv[3],12203,sign)
first,ps,pd,lost,retry,missing,store,ghost,seen,forced=(
    Image(file,n,v) for file,n in zip(sys.argv[4:],
        (12165,12197,12211,12173,12169,12173,12169,12173,12211,12172),strict=True))


def branch(im,pc,op,target,reg=None):
    im.targets({pc:target})
    ins=im.op(pc)
    assert ins.mnemonic==op
    if reg:
        assert ins.op_str.startswith(reg+', ')


for im in (first,ps,pd):
    im.expect({10043:'mov x1, #0',10044:'ldr x16, [sp, #0x640]',
               10550:'ldp x0, x13, [x12], #0x10',10552:'add x10, x0, x9',
               10554:'fmov x14, d26',10555:'cmp x12, x14',10558:'fmov x10, d25',
               5448:'ldaxr w2, [x13]',5450:'stlxr w5, w14, [x13]',
               5452:'add x10, x0, x9',10074:'add x7, x7, #1'})
    # Equal keys, including a PLAIN value that was in a previous dictionary,
    # still pass through the ordinary consumer. Only an empty slot can get here.
    im.targets({5408:5429,5429:5644,5414:5452,10154:5452,10572:5452,
                5453:5578,5578:11503,5579:10059,10059:10066,10075:10554,
                10556:10550,10559:10060,10560:10107})
    branch(im,5449,'cbnz',12162 if im==first else 5407,'x2')
    # A first fused winner bypasses 5452. The drain overwrites X10 before
    # reading it, for another entry or the end of the batch.
    for pc in (*range(10554,10559),10550,10551,10552):
        ins=im.op(pc)
        assert 'x10' not in map(ins.reg_name,ins.regs_access()[0])
    # Nonzero x1 writes a dictionary or row reference, never an eager count.
    branch(im,10533,'cbnz',11476,'x1')
    im.expect({11498:'ldr x1, [x2], #8',11505:'str x15, [x1]'})

assert first.diff(v)=={5436,5437,5449,5451}
first.expect({12155:'mov x5, #1',12156:'stur x5, [x15, #-8]',12163:'stur xzr, [x15, #-8]'})
for pc,op,dest,reg in [
    (5436,'cbnz',5448,'x1'),(5437,'b',12155,None),(5451,'b',12158,None),
    (12157,'b',5448,None),(12158,'cbnz',5448,'w5'),(12159,'cbnz',5452,'x1'),
    (12160,'cbnz',10074,'x16'),(12161,'b',10554,None),
    (12162,'cbnz',5407,'x1'),(12164,'b',5407,None)]:
    branch(first,pc,op,dest,reg)
for im,base,source,pc in ((ps,sign,12179,12189),(pd,dense,12202,12203)):
    assert im.diff(base)=={5451,source}
    branch(im,source,'b',pc)
    branch(im,pc,'cbnz',5439,'x1')
    im.expect({pc+1:'orr w5, w9, #0x80000000',pc+2:'str w5, [x15]',
               5440:'add x5, x15, #4',12186:'tst w5, #0x7fffffff'})
    branch(im,pc+3,'b',5440)
    branch(im,5451,'b',pc+4)
    branch(im,pc+4,'cbnz',5448,'w5')
    branch(im,pc+5,'cbnz',5452,'x1')
    branch(im,pc+6,'cbnz',10074,'x16')
    branch(im,pc+7,'b',5452)
    assert (1<<20)<(1<<31)

assert lost.diff(first)=={10549,12157}
lost.targets({10549:12170,12157:12165,12167:5448,12169:12162,12172:10550})
lost.expect({12165:'fmov x2, d16',12166:'cmp x2, x13',12168:'fmov d16, x13',
             12170:'fmov d16, xzr',12171:'mov x12, x14'})
branch(lost,12167,'b.eq',5448)
assert retry.diff(first)=={12157}
retry.targets({12157:12165,12166:12162,12168:5450})
retry.expect({12165:'ldaxr w2, [x13]'})
assert retry.op(12167).mnemonic=='clrex'
assert missing.diff(lost)==ghost.diff(lost)=={12163}
assert ghost.op(12163).mnemonic=='nop'
assert store.diff(retry)=={12158} and seen.diff(pd)=={12205}
branch(missing,12163,'b',73)
branch(store,12158,'cbnz',73,'w5')
branch(seen,12205,'b',73)
# publish-store detects every failure, including ordinary contention.
# This narrower witness tests only the operation following CLREX.
assert forced.diff(retry)=={12168}
branch(forced,12168,'b',12169)
assert forced.op(12169).bytes==v.op(5450).bytes
branch(forced,12170,'cbnz',73,'w5')
branch(forced,12171,'b',12159)

# Three producers reserved the same key before one could publish. Model
# every publication and later selection order. Dictionary entry interning
# may have zero, one or many corresponding rows. Lost reservations are
# still visible to the full record walk. A PLAIN winner may delay credit
# until after another worker has consumed the published entry.
orders=[p for p in permutations(range(6)) if all(p.index(i)<p.index(i+3) for i in range(3))]
assert len(orders)==90
for modes in product(('plain','unused','once','repeated'),repeat=3):
    sizes=[{'plain':1,'unused':0,'once':1,'repeated':7}[m] for m in modes]
    for order in orders:
        freq=[int(m=='plain') for m in modes]
        presence=freq.copy()
        credit=[0,0,0]
        winner=None
        for step in order:
            i=step%3
            if step<3:
                if winner is None:
                    winner=i
                else:
                    freq[i]=0  # compact scalar records have no walk
            elif i==winner and modes[i]=='plain':
                credit[i]+=1
            elif sizes[i]:
                freq[winner]+=sizes[i]
                if not presence[winner]:
                    presence[winner]=1
                    credit[i]+=1
        assert sum(credit)==int(any(sizes))
        assert sum(freq)==freq[winner]==sum(sizes)
print('Verified fused first count, sign bit, exact credits, loss cleanup and retry paths')
