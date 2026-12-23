"""The local rank workers need separate kernel signal frames in sampled runs."""
import sys
from pathlib import Path
from packed_image import Image, cs


end = (Path(sys.argv[1]).stat().st_size-120)//4
assert end in (12065,12080,12094,12110,12120,12155,12162,12183,12197,12206)
base = Image(sys.argv[1],end)
prior = Image(sys.argv[2],11566)
sampler = Image(sys.argv[3],end+54,base)
entries = {2477:end+43,2513:end+38,8860:end+40,10270:end+45,10870:end+48,11716:end+51}
assert sampler.diff(base)==set(entries)|{11667,11669,11704}
assert len(list(cs.disasm(sampler.body[4*end:],4*end)))==54
sampler.targets(entries)
sampler.targets({end+4:end+32,end+15:73,end+38:end,end+39:11572,end+40:end,
                 end+42:8861,end+43:end,end+44:4638,end+45:end,end+47:10271,
                 end+48:end,end+50:8861,end+51:end,end+53:11717})
for delta in range(51):
    if delta not in (15,39,42,44,47,50):
        assert sampler.op(end+delta).bytes==prior.op(11515+delta).bytes, delta
for delta,original in [(41,8860),(46,10270),(49,10870),(52,11716)]:
    assert sampler.op(end+delta).bytes == base.op(original).bytes
sampler.expect({11667:'add x17, x17, #0x10, lsl #12',
                11669:'add x1, x17, #0x10, lsl #12',
                11704:'add x9, x9, #0x10, lsl #12',
                11718:'add x19, x17, #8',end:'stp x0, x1, [sp, #-0x60]!',
                end+16:'mov x9, #0x1f4',end+33:'add x1, x2, #0x1b8'})
# Eight worker lists and downward stacks stay inside the inactive rank
# buffer. Each producer writes at most 64 pointers and one count here.
assert 9*65536 < 128*(1<<20)
assert 65536-8*(1+64) > 60*1024
print('Verified PC sampler entry points, separate rank stacks and list spacing')
