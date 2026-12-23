"""Independent counts, candidate positions, byte matches and expected branch PCs."""
from itertools import product
from random import Random
from types import SimpleNamespace

from cases import Case, U64, words


def runs(grouped):
    bins = [i * 71 if i != 255 else U64 for i in range(256)]
    flags = bytes([0, 1, 2, 0x81] * 64)
    # Include packed headers, invalid IDs, empty spans, overlong and empty runs.
    for header, left, stream, entries in product(
            (0, 1, 2, 3, 6, 8, 2 << 24, U64-1), (0, 3, 1 << 24),
            (b"", b"\0", b"\1", b"\2tail", b"\xff"), (0, 2, 256)):
        n = header // 2
        error = 9084 if grouped else 9359
        used = 0
        if n == 0:
            pc = error
        elif header % 2:
            pc = 9052 if grouped else 9290
        elif n > left or not stream:
            pc = error
        else:
            used = 1
            pc = (9081 if grouped else 9270) if stream[0] < entries else error
        inputs = dict(stream=stream, size=len(stream), header=header, left=left, entries=entries)
        expected = dict(used=used, run=n)
        if grouped:
            take = pc == 9081
            yield Case(dict(inputs, bins=words(*bins), old_index=999, old_count=331),
                       dict(expected, index=stream[0] if used else 999,
                            count=(bins[stream[0]]+n) & U64 if take else 331), pc)
        else:
            for mode in (0, 1, 2):
                take = pc == 9270
                extra = flags[stream[0]]*n if take and mode == 0 else 0
                yield Case(dict(inputs, flags=flags, mode=mode, before=U64-1),
                           dict(expected, count=(U64-1+extra) & U64, remaining=left-n if take else left),
                           9372 if take and mode else pc)


def cases(name):
    if name in ("group_run", "filter_run"):
        yield from runs(name == "group_run")
    elif name == "store_bin":
        for index, delta in product((0, 1, 127, 254, 255), (1, 7, 1 << 24)):
            old = list(range(256))
            new = old.copy()
            new[index] += delta
            yield Case(dict(index=index, bins=words(*old), left=1 << 24, run=delta, updated=new[index]),
                       dict(remaining=(1 << 24)-delta), 9037, dict(bins=words(*new)))
    elif name == "first_candidate":
        for bit, suffix in product(range(64), (0, U64)):
            mask = (1 << bit) | ((suffix << bit) & U64)
            for base in (0, 123, U64-16):
                yield Case(dict(mask=mask, base=base), dict(next=base+1+bit//4), 4811)
    elif name.startswith("advance_"):
        width = int(name.split("_")[1])
        for cur, distance in product((0, 123, U64-128), (0, 1, width-1, width, width+1, 65)):
            yield Case(dict(cursor=cur, last=cur+distance), dict(next=cur+min(width, distance)),
                       9516 if not distance else (11861 if width == 16 else 11881))
    elif name == "suffix":
        for length, sym in product((0, 1, 2, 8, 15, 16, 31, 32, 33, 79), (1, 120, 128, 255)):
            prefix = bytes([sym]) * length
            for data, term in product((prefix, prefix+b"y", prefix+b"\0"),
                                      (prefix+b"\0", prefix+b"z\0", prefix+b"\0a\0")):
                probe = {1: 0, 120: max(0, length-1), 128: length, 255: U64}[sym]
                ch = term[length]
                exhausted = length == len(data)
                used = length + int(ch != 0 and not exhausted)
                yield Case(dict(data=data, size=len(data), term=term, capacity=len(term), probe=probe),
                           dict(used=used, read=length+1, byte=ch),
                           4818 if not ch else (4820 if exhausted else 11928))
    else:
        raise KeyError(name)


def strings():
    # A repeated prefix can survive both endpoint checks and fail late.
    for n in (0, 1, 2, 3, 15, 16, 17, 30, 31, 32, 33, 47, 63, 64, 65, 95):
        for term in (b"", b"x", b"xy", b"google", b"ababac", b"axxa",
                     b"a"*16+b"ba", "東京".encode(), b"\xffa\x80"):
            yield b"a"*n, term
            yield (b"ab"*n)[:n], term
            for at in sorted({0, n//2, n}):
                yield b"\0"*at + term + b"x"*(n-at), term
    rng = Random(2037)
    for _ in range(320):
        text = bytes(rng.choices(b"ababa\0c", k=rng.randrange(120)))
        term = bytes(rng.choices(b"ababac", k=rng.randrange(1, 24)))
        yield text, term
        k = rng.randrange(len(text)+1)
        yield text[:k] + term + text[k:], term


def connected_search(raw):
    """Execute the actual decision, adaptive update and suffix branches."""
    from emulate import Emulator, arm
    blocks = [(4804, 4814), (4846, 4854), (9489, 9521), (11854, 11909), (11913, 11934)]
    pcs = {i for first, end in blocks for i in range(first, end)}
    block = SimpleNamespace(name="search", start=4804, exits=(4818, 4820),
                            hints=dict(reg_bindings=dict(data="x0", size=dict(reg="x10", minus_reg="x0"),
                                                         needle="x5"), ret_bindings={}))
    class FreshSearch(Emulator):
        def execute(self, *args, **kwargs):
            self.machine.reg_write(arm.UC_ARM64_REG_D23, 0)
            super().execute(*args, **kwargs)
    trials = [Case(dict(data=data, size=len(data), needle=term+b"\0"), {},
                   4818 if term in data else 4820) for data, term in strings()]
    return FreshSearch(block, raw[120:], ranges=pcs).run(trials)


def connected_group(raw):
    """Exercise the jump between the load/update proof and the store proof."""
    from contracts import run_update
    from emulate import Emulator
    block = SimpleNamespace(name="histogram", start=9039, exits=(9052, 9084, 9037),
                            hints=dict(reg_bindings=run_update(True).hints["reg_bindings"],
                                       ret_bindings={"remaining": "x13"}))
    trials = []
    for case in runs(True):
        args = case.inputs
        post = bytearray(args["bins"])
        pc = case.exit_pc
        left = args["left"]
        if pc == 9081:
            pc = 9037
            left -= args["header"] // 2
            offset = 8 * args["stream"][0]
            post[offset:offset+8] = words(case.expected["count"])
        trials.append(Case(args, dict(remaining=left), pc, dict(bins=bytes(post))))
    pcs = set(range(9039, 9052)) | set(range(9081, 9084))
    return Emulator(block, raw[120:], ranges=pcs).run(trials)
