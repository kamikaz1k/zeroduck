"""Guard join hash sites, clustering and the lifetime of sparse group references."""
from collections import Counter
from itertools import product
from pathlib import Path
from random import Random
from struct import pack
from argparse import ArgumentParser

from check_join_attributes import ATTRIBUTES, INTERN
from check_join_range import CTX, DIM, HASH, HI, KEYS, LIST, LO, MASK, REFS
from kernel_offsets import Kernel
from machine import BASE, PlanMachine, REGISTER, ROOT, STACK, words
from sparse_layout import A, B, CLASH, LABEL_CLASH, bucket

CAP = 1 << 18


def distribution():
    # Every key in the narrow domain has its own start. No arbitrary
    # set of wide keys has this guarantee. Retain ordinary integer layouts
    # that used to alias, plus high-only, mixed and independent holdouts.
    for label in (False, True):
        keys = range(-CAP//4,CAP//4) if label else range(CAP//2)
        starts = {bucket(k, label=label) for k in keys}
        assert len(starts) == CAP//2 and min(starts) >= 0 and max(starts) < CAP
    assert {bucket(k) for k in CLASH} == {CAP-1}
    assert {bucket(k,label=True) for k in LABEL_CLASH} == {CAP-1}
    rng = Random(93157)
    n = CAP//2
    patterns = {
        "negative": range(-n, 0), "straddle": range(n//2, n+n//2),
        "both": range(-n//2, n//2), "upper": range(HI-n+1, HI+1),
        "mixed": [i if i%2 else LO+i for i in range(n)],
        "shuffled": rng.sample(range(1 << 46), n),
    }
    for stride in (3, 17, 257, 1023, 65535, 65537, 1<<26, 1<<32, 1<<46):
        patterns[str(stride)] = range(17, n*stride+17, stride)
    worst = [0, 0]
    for name, keys in patterns.items():
        occupied = bytearray(CAP)
        cost = 0
        for key in keys:
            start = i = bucket(key)
            while occupied[i]:
                i = (i+1) & (CAP-1)
                assert i != start and (i-start) % CAP < 256, (name, key)
            occupied[i] = 1
            cost += 1+(i-start) % CAP
        # Number of probes for a miss starting at each possible bucket,
        # including the terminating slot and runs that cross the wrap.
        stop = occupied.index(0)
        run = 0
        misses = 0
        for i in range(stop, stop-CAP, -1):
            run = run+1 if occupied[i] else 0
            misses += run+1
        assert cost < 3*n and misses < 6*CAP, (name, cost/n, misses/CAP)
        worst = [max(worst[0],cost/n), max(worst[1],misses/CAP)]
    print(f"{len(patterns)} half-full layouts. Worst modeled means {worst[0]:.3f} hit, "
          f"{worst[1]:.3f} uniform-start miss. These are test cases, not upper bounds.")


def test(image):
    kernel = Kernel(image)
    assert kernel.sparse
    machine = PlanMachine("", executable=image)
    m = machine.m

    def execute(start, stop, **regs):
        for k, v in regs.items():
            m.reg_write(REGISTER[int(k[1:])], v & MASK)
        end = BASE + kernel.offset(stop)
        m.emu_start(BASE+kernel.offset(start), end, count=10000)
        assert machine.pc == end, (start, stop, hex(machine.pc))

    rng = Random(8245951)
    samples = [LO, HI, -1, 0, 1, *CLASH, *[2**p+d for p in range(1,63) for d in (-1,0,1)],
               *(rng.randint(LO, HI) for _ in range(512))]
    execute(5407,5409)
    assert (machine.x(17),machine.x(14)) == (A,B)
    sites = ((1992,120,15,1), (4693,4697,15,1), (5415,5419,15,1),
             (3027,3030,1,2), (4964,4967,1,2), (5224,5227,2,5))
    for start, stop, src, dst in sites:
        for key in samples:
            execute(start,stop,**{f"x{src}":key})
            assert machine.x(src) == key & MASK
            assert machine.x(dst) == bucket(key,label=src!=15), (start,key,machine.x(dst))
    print(f"{len(sites)} packed hash sites matched the model on {len(samples)} IDs each.")

    # Force a wrap with shared and NULL attributes. A deleted middle key
    # here is omitted from the build, never erased from an existing chain.
    for addr in (CTX, DIM+LIST, ATTRIBUTES, HASH, KEYS, REFS):
        machine.map(addr,4096)
    machine.map(DIM, 4<<20)
    machine.map(INTERN, 4<<20)
    labels = [LABEL_CLASH[3], None, 0, LABEL_CLASH[0], LABEL_CLASH[3], None, HI, LO]
    keys = [*CLASH[1:6], HI, LO, 0]
    groups = list(dict.fromkeys(labels))
    lookup = {key:64*groups.index(label)+1 for key,label in zip(keys,labels,strict=True)}
    occupied = {}
    m.mem_write(CTX, bytes(4096))
    m.mem_write(CTX+72,words(1))
    m.mem_write(CTX+288,b"\xa5"*40)
    m.mem_write(STACK+0x4a0,words(CTX))
    m.mem_write(STACK+0x380,words(len(keys)))
    m.mem_write(ATTRIBUTES,words(len(keys),0))
    for i,(key,label) in enumerate(zip(keys,labels,strict=True)):
        slot = bucket(key)
        while slot in occupied:
            slot = (slot+1) % CAP
        occupied[slot] = key
        m.mem_write(DIM+16*slot,words(key & MASK,1))
        m.mem_write(DIM+LIST+8*i,words(DIM+16*slot))
        m.mem_write(ATTRIBUTES+16*(i+1),words((int(label is not None)<<32)+16*slot+1,(label or 0)&MASK))
    execute(4792,1324,x22=DIM)
    assert m.mem_read(CTX+288,40) == words(0,DIM,0,DIM+8,len(groups))
    expected = bytearray(4<<20)
    for slot,key in occupied.items():
        expected[16*slot:16*slot+16] = words(key & MASK,lookup[key])
    assert m.mem_read(DIM,len(expected)) == expected
    assert machine.u64(ATTRIBUTES) == len(groups)
    for i,label in enumerate(groups):
        assert m.mem_read(ATTRIBUTES+16*(i+1),16) == words(
            (int(label is not None)<<32)+16*i+1,(label or 0)&MASK)
    m.mem_write(STACK+0x408,words(DIM))
    m.mem_write(STACK+0x430,words(CTX))
    m.mem_write(STACK+0x380,words(0))
    m.mem_write(HASH,bytes(64*len(groups))+b"\xa5"*64)
    execute(1974,4802,x10=HASH)
    assert machine.u64(STACK+0x380) == len(groups)
    counts = Counter()
    values = [*reversed(keys),*CLASH,-1,1,0]
    m.mem_write(KEYS,words(*(v & MASK for v in values)))
    for cutoff, mask in product((LO,0,HI),range(16)):
        refs = [lookup.get(v,0) if mask & (1 if v>cutoff else 2 if v==cutoff else 4) else 0 for v in values]
        size = len(values)*4
        m.mem_write(REFS,b"\xa5"*(size+4))
        execute(1975,2038,x0=KEYS,x7=17,x9=2,x10=mask,x11=len(values),
                x13=REFS,x16=cutoff,x30=HASH)
        assert machine.x(7) == 17+sum(map(bool,refs))
        assert m.mem_read(REFS,size+4) == pack(f"<{len(refs)}I",*refs)+b"\xa5"*4
        counts.update(refs)
        for i in range(len(groups)):
            assert machine.u64(HASH+64*i+8) == counts[64*i+1]
        assert m.mem_read(HASH+64*len(groups),64) == b"\xa5"*64
    assert m.mem_read(DIM,len(expected)) == expected, "worker mutated the inherited dimension"
    print("Wrapped grouped lookups retained all keys and references, including NULL and zero groups.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    p = ArgumentParser(description=__doc__)
    p.add_argument("--reader",type=Path,default=ROOT/".build/zeroduck-sparse")
    args = p.parse_args()
    distribution()
    test(args.reader)
