"""Read-only differential test for v47 @3470 through the copy exit at @3491.

Exercise the two pinned SQL images and four deliberately damaged loops.
Both a guard page and an access hook enforce x22. Only the completed prefix is
observable at the exit. A bounded temporary write inside the output is allowed.
"""

import random
import sys
from hashlib import sha256
from pathlib import Path

sys.path.insert(0, str(Path.cwd() / ".tools/proof-python"))
import unicorn as uc
from unicorn import arm64_const as a

REG = [getattr(a, f"UC_ARM64_REG_X{i}") for i in range(31)]
IMAGE, LITERAL_END, GUARD = 0x400000, 0x800000, 0xA00000


def fixtures():
    # Literal length, match length, distance, free output after the match,
    # unread literals after this run, and bytes available before the run.
    rng = random.Random(4716)
    for n in [*range(3, 35), 47, 48, 49, 63, 64, 65, 127, 128, 129, 257]:
        for d in sorted({1, 2, 4, 7, 8, 9, 15, 16, 17, 31, 32, n - 1, n, n + 1}):
            for room in (0, 14, 15, 16):
                ll = rng.choice((0, 0, 1, 3, 7, 8, 9, 16, 17, 31))
                yield ll, n, d, room, rng.choice((0, 1, 7, 8)), max(0, d - ll)
    for ll in (0, 1, 7, 8, 9, 15, 16, 17):
        for n in (3, 7, 8, 9, 15, 16, 17, 31, 32, 33):
            yield ll, n, 16, -1, 8, 32
            if ll:
                yield ll, n, 16, 15, -1, 32
            yield ll, n, 0, 15, 8, 32
            yield ll, n, 32 + ll + 1, 15, 8, 32
            yield ll, n, (1 << 64) - 1, 15, 8, 32


def trial(raw, offset):
    def pc(i):
        return IMAGE + offset + 4 * i

    machine = uc.Uc(uc.UC_ARCH_ARM64, uc.UC_MODE_ARM)
    machine.mem_map(IMAGE, 0x20000, uc.UC_PROT_READ | uc.UC_PROT_EXEC)
    machine.mem_write(IMAGE, raw)
    machine.mem_map(LITERAL_END - 4096, 4096, uc.UC_PROT_READ)
    machine.mem_map(GUARD - 4096, 4096, uc.UC_PROT_READ | uc.UC_PROT_WRITE)

    def access(m, op, p, size, value, data):
        nonlocal produced
        if op == uc.UC_MEM_WRITE:
            assert out <= p <= produced and p + size <= end, ("write", case, p, size)
            produced = max(produced, p + size)
        elif not (lit <= p and p + size <= LITERAL_END):
            # A previous speculative literal write cannot extend valid history.
            assert hist <= p and p + size <= min(produced, m.reg_read(REG[21])), (
                "read",
                case,
                p,
                size,
            )

    machine.hook_add(uc.UC_HOOK_MEM_READ | uc.UC_HOOK_MEM_WRITE, access)
    machine.hook_add(
        uc.UC_HOOK_CODE, lambda m, *_: m.emu_stop(), begin=pc(3274), end=pc(3274)
    )
    data = random.Random(20270101).randbytes(4096)
    machine.mem_write(LITERAL_END - 4096, data)
    digest = sha256()
    good = bad = 0
    for i, case in enumerate(fixtures()):
        ll, n, distance, room, extra, before = case
        end = GUARD if i % 3 else GUARD - 5
        out = produced = end - room - ll - n
        hist, lit = out - before, LITERAL_END - ll - extra
        prefix = data[:before]
        machine.mem_write(hist, prefix + b"\xa5" * (GUARD - out))
        args = {
            13: distance,
            14: n,
            15: ll,
            21: out,
            22: end,
            23: hist,
            26: lit,
            27: LITERAL_END,
        }
        for r, v in args.items():
            machine.reg_write(REG[r], v)
        machine.emu_start(pc(3470), pc(3491), count=4096)
        ok = room >= 0 and extra >= 0 and 0 < distance <= before + ll
        assert machine.reg_read(a.UC_ARM64_REG_PC) == pc(3491 if ok else 3274), case
        digest.update(bytes([ok]))
        if ok:
            expected = (
                prefix + data[lit - LITERAL_END + 4096 : lit - LITERAL_END + 4096 + ll]
            )
            expected += (expected[-distance:] * ((n + distance - 1) // distance))[:n]
            actual = machine.mem_read(hist, len(expected))
            assert actual == expected and produced >= out + ll + n, case
            assert (
                machine.reg_read(REG[21]) == out + ll + n
                and machine.reg_read(REG[26]) == lit + ll
            ), case
            assert all(machine.reg_read(REG[r]) == args[r] for r in (22, 23, 27)), case
            digest.update(actual)
            good += 1
        else:
            bad += 1
    return good, bad, digest.hexdigest()


def main():
    from kernel_offsets import COMPACT, ROOT, TEXT

    assert __debug__ and uc.__version__ == "2.1.4"
    body = (ROOT / ".build/zeroduck-text").read_bytes()
    reference = (ROOT / ".build/zeroduck-shared").read_bytes()
    assert sha256(body).hexdigest() == TEXT
    assert sha256(reference).hexdigest() == COMPACT[74204][1]
    valid, rejected, digest = trial(reference, 176)
    assert (valid, rejected) == (2240, 390)
    assert trial(body, 176) == (valid, rejected, digest)
    print(
        valid,
        "Zstandard sequences and",
        rejected,
        "rejections matched independent bytes and baseline",
    )
    for pc, old, new, why in [
        (4275, "bf4100f1", "bf3d00f1", "allow distance 15 with 16-byte source reads"),
        (4276, "80284ffa", "80284efa", "allow 14 spare destination bytes"),
        (
            4282,
            "f50303aa",
            "1f2003d5",
            "keep rounded rather than logical output cursor",
        ),
        (
            4285,
            "439cff54",
            "1f2003d5",
            "skip the distance guard for the eight-byte fallback",
        ),
    ]:
        at = 176 + 4 * pc
        assert body[at : at + 4].hex() == old
        altered = body[:at] + bytes.fromhex(new) + body[at + 4 :]
        try:
            trial(altered, 176)
        except (AssertionError, uc.UcError) as e:
            print("rejected", pc, why, type(e).__name__, str(e)[:120])
        else:
            raise AssertionError(("missed", why))


if __name__ == "__main__":
    main()
