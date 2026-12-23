"""Concrete reference cases shared by ZeroLang spec-eval and the ARM64 emulator.

Use Python's signed comparisons, unbounded integers, bytes and slicing as
independent oracles. No generated or modified instructions are involved.
"""
from dataclasses import dataclass, field
from itertools import product
from pathlib import Path
from random import Random

ROOT = Path(__file__).resolve().parents[1]
U64 = (1 << 64) - 1
I64_MIN = -(1 << 63)
I64_MAX = (1 << 63) - 1
FIRST = 0x800003    # Deliberately unaligned data
STRIDE = 0x120000


def scalar(v):
    v &= U64
    return v if v < 1 << 53 else str(v)


@dataclass
class Case:
    inputs: dict
    expected: dict
    exit_pc: int | None = None   # None means RET to the caller.
    post: dict = field(default_factory=dict)

    def buffers(self):
        return [(k, FIRST+i*STRIDE, b) for i, (k, b) in enumerate(
            (k, v) for k, v in self.inputs.items() if isinstance(v, bytes))]

    def json(self, number):
        args = {k: scalar(v) for k, v in self.inputs.items() if isinstance(v, int)}
        for k, ptr, data in self.buffers():
            args[k+"_hex"] = data.hex()
            args[k+"_base"] = ptr
        out = {k: scalar(v) for k, v in self.expected.items()}
        out.update({k+"_post_hex": b.hex() for k, b in self.post.items()})
        return dict(name=f"case_{number}", inputs=args, expected=out)


def unsigned(data):
    return int.from_bytes(data, "little")


def words(*values):
    return b"".join((v & U64).to_bytes(8, "little") for v in values)


def footer_cases(reader):
    files = [bytes(n) for n in range(12)] + [(ROOT/"sample.parquet").read_bytes()]
    for size in (12, 13, 31, 233, 4096):
        for length in (0, 1, size-12, size-11, 0xffffffff):
            valid = b"PAR1" + b"m"*(size-12) + length.to_bytes(4, "little") + b"PAR1"
            files.extend([valid, b"X"+valid[1:], valid[:-1]+b"x"])
    for data in files:
        n = len(data)
        head, tail = data.startswith(b"PAR1"), data.endswith(b"PAR1")
        length = unsigned(data[-8:-4])
        valid = n >= 12 and head and tail and 0 < length <= n-12
        if not reader:
            yield Case(dict(file=data, size=n), dict(length=length if valid else 0))
        elif n >= 12:
            word = data[:4] if not head else data[-4:] if not tail else data[-8:-4]
            initial = 0xdead1234
            offset = n-8-length if valid else (n if head else initial-FIRST)
            yield Case(dict(file=data, size=n, marker=0x4150, initial=initial),
                       dict(last_word=unsigned(word), offset=offset), 9974 if valid else 73)


def count_cases():
    for n in range(16):
        yield Case(dict(record=bytes(n), size=n, words=n//8), dict(count=0))
    for cutoff in (I64_MIN, -1, 0, 42, I64_MAX):
        for data in ([cutoff], [I64_MAX, I64_MIN, -1, 0, cutoff], [cutoff]*511):
            for n in range(8) if len(data) < 511 else (0,):
                record = words(cutoff, *data) + bytes([255])*n
                yield Case(dict(record=record, size=len(record), words=len(record)//8),
                           dict(count=sum(v >= cutoff for v in data)))


def predicate_cases(nullable):
    values = [I64_MIN, -1, 0, 1, I64_MAX]
    for a, b, mask, valid in product(values, values, [*range(8), U64, 8], [0, 1] if nullable else [1]):
        inputs = dict(value=a, cutoff=b, mask=mask)
        if nullable:
            inputs["valid"] = valid
        match = (a > b and mask & 1) or (a == b and mask & 2) or (a < b and mask & 4)
        yield Case(inputs, dict(selected=int(bool(match and valid))), 966 if nullable else 972)


def arithmetic_cases(name):
    rng = Random(9480)
    def signed():
        return rng.randint(I64_MIN, I64_MAX)
    for i in range(80):
        lo = [0, 1, U64, 1 << 63][i % 4] if i < 32 else signed() & U64
        hi = signed()
        x = [I64_MIN, -1, 0, 1, I64_MAX][(i // 4) % 5] if i < 32 else signed()
        count = U64 if i % 2 else i
        minimum, maximum = sorted((signed(), signed()))
        acc = (hi << 64) + lo
        if name == "signed_aggregate":
            total = acc+x
            yield Case(dict(value=x, low=lo, high=hi, count=count, minimum=minimum, maximum=maximum),
                       dict(low=total, high=total >> 64, count=count+1, minimum=min(x, minimum),
                            maximum=max(x, maximum)), 1726)
        elif name == "merge":
            add_lo = x & U64
            add_hi = signed()
            a, b = sorted((x, signed()))
            total = acc + (add_hi << 64) + add_lo
            yield Case(dict(lo=lo, hi=hi, minimum=minimum, maximum=maximum, add_lo=add_lo,
                            add_hi=add_hi, other_min=a, other_max=b),
                       dict(low=total, high=total >> 64, least=min(a, minimum), greatest=max(b, maximum)), 3075)
        else:
            lower, hits = rng.getrandbits(64), rng.getrandbits(32)
            total = acc + lower + (x << 32)
            yield Case(dict(lo=lo, hi=hi, count=count, lower=lower, upper=x, hits=hits),
                       dict(low=total, high=total >> 64, total=count+hits), 9486)


def dictionary_cases():
    for mode, old, i, flags in product(range(3), (0, 1, 0x84), (0, 1, 2, 3, U64),
                                       [b"", bytes([0, 1, 0x83])]):
        valid = i < len(flags)
        value = old
        if valid:
            flag = flags[i]
            value = (flag, flag & old, flag | old)[mode]
        yield Case(dict(index=i, size=len(flags), mode=mode, count=U64, flags=flags, out=bytes([old])),
                   dict(advanced=int(valid), total=U64+value if valid else U64),
                   9353 if valid else 9359, dict(out=bytes([value])))


def varints():
    for n in range(9):
        yield b"\xff"*n
        yield b"\x80"*n
        for last in (0, 1, 127):
            yield b"\x80"*n + bytes([last]) + b"tail"
            yield b"\xff"*n + bytes([last])
    yield bytes.fromhex("e58e26")
    rng = Random(76)
    for _ in range(100):
        yield rng.randbytes(rng.randrange(13))


def comparisons(n):
    key = bytes((i*73) % 256 for i in range(n))
    yield key, key
    positions = range(n) if n <= 33 else sorted({0, 1, 15, 16, 17, n//2, n-17, n-16, n-1})
    for i in positions:
        yield key, key[:i] + bytes([key[i] ^ 255]) + key[i+1:]


def vector_comparisons():
    for n in (*range(34), 47, 48, 49, 63, 64, 65, 255, 256, 257):
        starts = [*range(n-16, 0, -16), 0]
        for i, (key, other) in enumerate(comparisons(n)):
            args = dict(key=key, length=n, candidate=n.to_bytes(4, "little")+other,
                        span=n+4, index=starts[i % len(starts)])
            if n < 16:
                yield Case(args, dict(position=0, diff=n-16), 10561)
                continue
            for at in starts:
                diff = max(a ^ b for a, b in zip(key[at:at+16], other[at:at+16]))
                if diff:
                    break
            yield Case(args, dict(position=at, diff=diff), 5452 if key == other else 5422)


def cases(name):
    if name in ("footer", "reader_footer"):
        yield from footer_cases(name == "reader_footer")
    elif name == "count_ge":
        yield from count_cases()
    elif name in ("predicate", "nullable_predicate"):
        yield from predicate_cases(name == "nullable_predicate")
    elif name in ("signed_aggregate", "merge", "merge_partials"):
        yield from arithmetic_cases(name)
    elif name == "validity_skip":
        for flags in product((0, 1), repeat=8):
            cursor = U64-64
            count = sum(flags)
            yield Case(dict(valid=bytes(flags), cursor=cursor),
                       dict(used=8, population=count, after=cursor+8*count), 1726)
    elif name == "dictionary":
        yield from dictionary_cases()
    elif name == "varint":
        for data in varints():
            used = shift = value = 0
            end = 73
            for b in data[:8]:
                used += 1
                value += (b % 128) * 2**shift
                if b < 128:
                    end = None
                    break
                shift += 7
            yield Case(dict(data=data, size=len(data)), dict(used=used, shift=shift, value=value), end)
    elif name == "snappy":
        for width, n in product(range(1, 5), range(7)):
            data = bytes.fromhex("812345ff8702")[:n]
            ok = n >= width
            # On a rejected width x17 is untouched. Exercise that fact
            # with the poison value used to initialize scratch registers.
            yield Case(dict(data=data, size=n, width=width),
                       dict(used=width if ok else 0, left=0 if ok else width,
                            value=unsigned(data[:width]) if ok else poison(17)), None if ok else 1243)
    elif name == "short_string":
        for n in range(8):
            for key, other in comparisons(n):
                position = next((i for i, (a, b) in enumerate(zip(key, other)) if a != b), n)
                yield Case(dict(key=key, length=n, candidate=n.to_bytes(4, "little")+other,
                                span=n+4, start=0),
                           dict(position=position), 5452 if key == other else 5422)
    elif name == "long_string":
        yield from vector_comparisons()
    elif name.startswith("string_"):
        n = int(name.split("_")[-1])
        key = bytes(range(n))
        candidates = [key, b"\xff"*n]
        candidates.extend(key[:i] + bytes([key[i]^128]) + key[i+1:] for i in range(n))
        for other in candidates:
            diff = ((unsigned(key[:8]) ^ unsigned(other[:8])) |
                    (unsigned(key[-8:]) ^ unsigned(other[-8:])))
            yield Case(dict(key=key, length=n, candidate=n.to_bytes(4, "little")+other),
                       dict(diff=diff), 5452 if key == other else 5422)
    elif name == "name_equal":
        fields = [b"", b"id", b"id\0", b"id\0a", b"a", b"ID", b"\xff", b"c"*257]
        for a, b in product(fields, repeat=2):
            yield Case(dict(field=a, size=len(a), argument=b+b"\0", capacity=len(b)+1),
                       dict(equal=int(a == b.split(b"\0")[0])))
    elif name == "direct_slot":
        for distance, tag in product([1, 2, 256, 524287, 524288, 1048575], [0, 0xabcfffff, U64]):
            end = 1 << 36
            yield Case(dict(cursor=end-16*(distance-1), end=end, tag=tag),
                       dict(slot=(tag & 0xfff00000) + distance), 12196)
    elif name == "direct_reload":
        for n in (1, 2, 17, 512):
            log = b"".join(words(i, U64-i) for i in range(n))
            for i in sorted({0, n//2, n-1}):
                yield Case(dict(log=log, size=len(log), slot=0xfff00000+n-i),
                           dict(key=i, value=U64-i), 12188)
    else:
        raise KeyError(name)


def poison(index):
    return 0xdeadbeef00000000 + index
