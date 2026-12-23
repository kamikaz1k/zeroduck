"""Audit the compact scalar set and verify key recovery at every probe position."""
from pathlib import Path
import sys
from random import Random

from packed_image import Image

MASK=(1<<43)-1
FACTOR=0x9e3779b1


def code(payload):
    n=len(payload)
    assert n<=5
    x=int.from_bytes(payload,'little')|((n+1)<<40)
    x=(x^(x>>22))*FACTOR&MASK
    return x^(x>>22)


def recover(x):
    # Both shifts are their own inverses within 43 bits. The factor is
    # odd, so multiplication permutes the residues modulo 2**43.
    x=(x^(x>>22))*pow(FACTOR,-1,MASK+1)&MASK
    x^=x>>22
    n=(x>>40)-1
    if n not in range(6) or (x&((1<<40)-1))>=1<<(8*n):
        return None
    return (x&((1<<40)-1)).to_bytes(n,'little')


def prove(bits,scatter):
    # Every probe number selects one strictly increasing address function
    # of i for any fixed q. The high bit can transition only from 0 to 1.
    primary=1<<bits
    width=43-bits
    step=(1<<(25-bits))-1
    rng=Random(911)
    assert 133<<width<1<<31
    assert primary+step*(primary-1)+127+scatter < (1<<25)+1024
    for i in (0,1,511,primary-3,primary-2,primary-1):
        for q in (0,1,(1<<width)-1,rng.randrange(1<<width)):
            for j in range(132):
                entry=((j+1)<<width)|q
                lane=i+j if j<4 else primary+step*i+(q&scatter)+j-4
                assert 0<=lane<(1<<25)+1024
                for seen in (0,1):
                    stored=(seen<<31)|entry
                    assert 0<stored<1<<32
                    upper=stored&((1<<width)-1)
                    pos=((stored&0x7fffffff)>>width)-1
                    offset=lane-pos if pos<4 else (lane-primary-(upper&scatter)-(pos-4))//step
                    assert (upper,offset,pos)==(q,i,j)
    for n in range(6):
        for data in [bytes(n),b'\xff'*n,*[rng.randbytes(n) for _ in range(512)]]:
            stored=n.to_bytes(4,'little')+data
            size=4 if n<4 else 8
            assert size<=len(stored)
            raw=int.from_bytes(stored[-size:],'little')>>((-8*n)%(size*8))
            assert raw==int.from_bytes(data,'little')
            x=code(data)
            assert x<=MASK and recover(x)==data
            # Same low bits or same quotient alone are insufficient.
            assert recover(x^1)!=data and recover(x^(1<<bits))!=data


def check(root):
    assert __debug__
    base=Image(root/'v47',12155)
    def trial(name):
        return Image(root/('quotient-'+name),12249,base)
    wide,small,spread=map(trial,('wide','small','spread'))
    assert wide.diff(base)=={5394,5810,11547,11557}
    assert small.diff(wide)=={12183,12184,12185,12197,12203,12204}
    assert spread.diff(wide)=={12206,12207}
    wide.targets({5394:12155,5810:12230,11547:12242,11557:12245,
                  11546:11548,11554:11569,11561:2496,11563:11560,
                  12156:12163,12158:12163,12161:12165,12164:5676,12166:12163,
                  12169:12173,12172:12175,12188:12190,12191:12212,12193:12220,
                  12195:12224,12199:12190,12200:12163,12211:12190,12213:12192,
                  12215:12190,12216:12221,12218:10060,12220:10060,12222:8353,
                  12224:12221,12226:10060,12228:12225,12229:12217,12230:12240,
                  12233:5818,12235:5818,12238:12234,12239:5817,12241:5811,
                  12244:11548,12248:11560})
    wide.expect({12155:'cmp x9, #5',12157:'ldr x14, [sp, #0x640]',
                 12159:'ldr x5, [sp, #0x630]',12160:'cmp x14, x5',
                 12163:'mov x13, x9',12165:'ldr x14, [x14, #0x60]',
                 12167:'neg x2, x9, lsl #3',12168:'cmp x9, #4',
                 12170:'ldur x13, [x10, #-8]',12171:'lsr x13, x13, x2',
                 12173:'ldur w13, [x10, #-4]',12174:'lsr w13, w13, w2',
                 12175:'add x2, x9, #1',12176:'orr x13, x13, x2, lsl #40',
                 12177:'eor x15, x13, x13, lsr #22',12178:'mov x2, #0x79b1',
                 12179:'movk x2, #0x9e37, lsl #16',12180:'mul x15, x15, x2',
                 12181:'and x15, x15, #0x7ffffffffff',12182:'eor x15, x15, x15, lsr #22',
                 12186:'add x15, x14, x15, lsl #2',12187:'mov x2, #4',
                 12189:'orr w13, w13, #0x80000000',12190:'ldar w5, [x15]',
                 12192:'eor w5, w5, w13',12194:'tst w5, #0x7fffffff',
                 12196:'add x15, x15, #4',12198:'subs x2, x2, #1',
                 12201:'sub x5, x15, x14',12202:'sub x5, x5, #0x10',
                 12205:'sub x15, x15, x5',12206:'nop ',12207:'nop ',
                 12208:'add x15, x14, x15',12209:'mov x14, #0',12210:'mov x2, #0x80',
                 12212:'ldaxr w5, [x15]',12214:'stlxr w5, w13, [x15]',
                 12217:'add x7, x7, #1',12221:'add x15, x15, #1',
                 12225:'ldxr w5, [x15]',12227:'stxr w5, w13, [x15]',
                 12231:'sub x15, x15, #1',12232:'ldr w2, [x15]',
                 12234:'ldxr w2, [x15]',12236:'orr w2, w2, #0x80000000',
                 12237:'stxr w3, w2, [x15]',12240:'sub x15, x15, #8',
                 12242:'mov x1, #0x48000000',12243:'add x1, x1, #1, lsl #12',
                 12245:'mov x1, #0x40000000',12246:'add x1, x0, x1',
                 12247:'str x1, [x0, #0x60]',11545:'ldr x10, [sp, #0x640]',
                 11562:'stlxr w12, x0, [x9]',11549:'mov x3, #0x22'})
    for pc,op in {11557:'cbnz',12156:'b.hi',12158:'cbz',12161:'b.eq',
                  12166:'cbz',12169:'b.lo',12188:'cbnz',12191:'cbz',12193:'cbz',
                  12195:'b.eq',12199:'b.ne',12200:'cbz',12213:'cbnz',12215:'cbnz',
                  12216:'cbnz',12220:'cbz',12224:'cbnz',12228:'cbnz',12238:'cbnz'}.items():
        assert wide.op(pc).mnemonic==op
    for pc,reg in ((12226,'w5'),(12233,'w2'),(12235,'w2')):
        op=wide.op(pc)
        assert op.mnemonic=='tbnz' and op.op_str.startswith(reg+', #0x1f,')
    assert wide.op(12230).mnemonic=='tbz' and wide.op(12230).op_str.startswith('w15, #0,')
    spread.expect({12206:'and x5, x13, #3',12207:'add x15, x15, x5, lsl #2'})
    for v,bits,scatter in ((wide,22,0),(small,20,0),(spread,22,3)):
        prove(bits,scatter)
        v.expect({12183:f'lsr x13, x15, #{bits:#x}',
                  12185:f'and x15, x15, #{(1<<bits)-1:#x}',
                  12203:f'sub x5, x5, x5, lsl #{25-bits}',
                  12204:f'mov x15, #{4<<bits:#x}'})
        for pc in (12184,12197):
            v.expect({pc:f'add w13, w13, #{1<<(31-bits):#x}, lsl #12'})
        for pc in range(12155,12230):
            op=v.op(pc)
            if op.mnemonic in ('cmp','tst'):
                continue
            writes=set(map(op.reg_name,op.regs_access()[1]))
            assert not writes&{'x0','x1','x3','x4','x6','x9','x10','x12','x16','x17','sp'}
    for name,pc in (('second',12201),('hit',12190),('used',12236)):
        v=trial(name)
        assert v.diff(wide)=={pc}
        v.targets({pc:73})
    failed=trial('fallback')
    assert failed.diff(wide)=={11553}
    failed.expect({11553:'mov x0, #-1'})
    spill=trial('spill')
    assert spill.diff(wide)=={12200,12219}
    spill.targets({12200:12219,12219:73})
    assert spill.op(12200).mnemonic=='cbz' and spill.op(12200).op_str.startswith('x14,')
    print('Verified the reversible 43-bit encoding, 132 positions, publication, presence and fallback')


if __name__=='__main__':
    check(Path(sys.argv[1]))
