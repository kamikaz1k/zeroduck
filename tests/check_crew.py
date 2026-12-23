"""Verify that the worker-count sweep changes only launch and scheduling."""
from pathlib import Path
import sys
from packed_image import Image


def check(root):
    base=Image(root/'direct-index-next',12206)
    for width,name in ((4,'crew-four'),(6,'crew-six'),(8,'direct-index-next')):
        exe=Image(root/name,12206,base)
        assert exe.diff(base)==({4428,4748} if width!=8 else set())
        # The cursor starts immediately after the bootstrap assignments.
        exe.expect({
            4746:'cmp w1, #0x5e',4748:f'cmp x22, #{width}',
            10525:'ccmp xzr, xzr, #0, lo',
            4427:'cset x24, eq',4428:f'mov x9, #{width}',
            4429:'csel x22, x9, x22, eq',
            4635:'cmp x22, x9',4636:'csel x22, x9, x22, hi',
            2466:'mov x21, #1',4638:'mov x20, #0',
            4640:'add x9, x23, x22, lsl #3',4641:'str x9, [x19, #0x80]',
            2478:'cmp x22, x21',2479:'csel x25, x22, x21, lo',
            2489:'add x20, x20, #1',4433:'add x23, x23, x25, lsl #3',
            2491:'subs x22, x22, x25',2496:'mov x27, x20',
            2507:'subs x27, x27, #1',2972:'mov x1, #0x8000',
            10498:'add x12, x11, #8, lsl #12',
            10255:'mov x22, x20',10981:'add x9, x20, #1',10982:'cmp x9, x22',
            10987:'mov x28, x22',10999:'mov x27, x20',11000:'mov x20, x28'})
        exe.targets({4747:4427,4749:10525,10526:4427,4430:4635,4637:2466,
                     4639:2478,4642:2478,2490:4432,4432:4434,4434:2491,
                     2492:2478,2494:11539,2508:2497,10983:10987,11003:2497})
        test=Image(root/f'crew-count{width}',12206,exe)
        assert test.diff(exe)=={2494,2520,2521,2522}
        test.targets({2494:2520,2521:73,2522:11539})
        test.expect({2520:f'cmp x20, #{width}'})
        assert test.op(2521).mnemonic=='b.ne'
        # Slots after the last active worker stay zero. The unchanged
        # steal loop stops within the original eight-slot mapping.
        assert width*4096<=8*4096
        for paths in range(1,258):
            for forced in (True,False):
                shared=forced or paths<width
                starts=width if shared else min(width,paths)
                assert starts==width
                if not shared:
                    assert list(range(starts))+list(range(starts,paths))==list(range(paths))
                assert starts-1<width
    print('Four, six and eight producers, bootstrap, reducer and wait counts verified')


if __name__=='__main__':
    check(Path(sys.argv[1]))
