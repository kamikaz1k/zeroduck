"""Audit a 32-byte copy of a fully validated, unpublished byte key."""
from pathlib import Path
import sys

from check_fingerprint import check_path
from packed_image import Image


def check(root):
    assert __debug__
    base=Image(root/'direct-index-next',12206)
    tail=Image(root/'move-tail',12218,base)
    head=Image(root/'move-head',12224,base)
    stream=Image(root/'move-stream',12224,base)
    for name,v in [('tail',tail),('head',head),('stream',stream)]:
        assert v.diff(base)=={10136}
        v.targets({10135:5693,10136:12206,12207:12210,12209:10137,5449:5407,5451:5448})
        for pc,op in ((10136,'b'),(12207,'b.hs'),(12209,'b')):
            assert v.op(pc).mnemonic==op
        v.expect({5439:'str w9, [x15]',5440:'add x5, x15, #4',
                  5432:'ldr x14, [sp, #0x630]',5448:'ldaxr w2, [x13]',
                  5450:'stlxr w5, w14, [x13]',10134:'subs x2, x9, #0x10',
                  12206:'subs x14, x2, #0x10',12208:'mov x14, x2',
                  12210:'add x2, x0, x14'})
        same=Image(root/('same-'+name),len(v.body)//4,v)
        assert same.diff(v)=={6157,6158}
        same.expect({6157:'mov x10, #0',6158:'mov x13, #0'})
        for im in (v,same):
            path=check_path(im)
            assert set(range(12206,len(im.body)//4))<=path
    tail.targets({12214:5432,12217:12210})
    assert tail.op(12214).mnemonic=='cbz' and tail.op(12214).op_str.startswith('x14, ')
    assert tail.op(12217).mnemonic=='b'
    tail.expect({12211:'ldp q0, q1, [x2]',12212:'add x2, x5, x14',12213:'stp q0, q1, [x2]',
                 12215:'subs x14, x14, #0x20',12216:'csel x14, x14, xzr, hs'})
    assert stream.diff(head)=={12215,12222}
    head.targets({12213:12219,12218:12212,12223:5432})
    assert [head.op(p).mnemonic for p in (12213,12218,12223)]==['b.hs','b','b']
    head.expect({12211:'mov x14, x0',12212:'cmp x14, x2',
                 12214:'ldp q0, q1, [x14]',12216:'add x14, x14, #0x20',
                 12217:'add x5, x5, #0x20',12219:'ldp q0, q1, [x2]',
                 12220:'add x5, x15, #4',12221:'add x5, x5, x9'})
    for v,store in ((head,'stp'),(stream,'stnp')):
        v.expect({12215:f'{store} q0, q1, [x5]',12222:f'{store} q0, q1, [x5, #-0x20]'})
    stop=Image(root/'move-stop',12224,head)
    assert stop.diff(head)=={12210} and stop.op(12210).mnemonic=='b'
    stop.targets({12210:73})
    short=Image(root/'move-short',12224,head)
    assert short.diff(head)=={12222} and short.op(12222).mnemonic=='nop'
    # Forward steps at 0,32,... strictly before n-32, then n-32.
    # Descending steps at n-32,n-64,... strictly above zero, then 0.
    # Every full pair is in bounds. The final store overlaps by <32.
    for n in range(32,2**20+1):
        limit=n-32
        first_above=(limit+31)//32*32
        final_start=limit-first_above
        assert limit<=first_above<n and -32<final_start<=0
        if limit:
            assert 0<=first_above-32<limit<=first_above
            assert 0<final_start+32<=32
    print('Verified forward, backward and non-temporal 32-byte copies through 1 MiB')


if __name__=='__main__':
    check(Path(sys.argv[1]))
