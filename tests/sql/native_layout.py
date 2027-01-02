"""Check both SQL overlays against the separately rebuilt, pinned cores."""
import csv
from hashlib import sha256
from struct import unpack_from

import capstone

from kernel_offsets import EXTERNAL, EXTERNAL_SIZE, ROOT
from layout import ENTRY, read_source

IMAGE = ROOT / "bin/zeroduck"
BASE = 0x400000
NATIVE = ROOT / "engine/sql/native"
STREAM = NATIVE.parent / "stream"
MIB = 1 << 20
READER, SQL, SPILL, LISTS = 44, 12204, 21494, 21834
FROZEN = "c89e1968a6212250c6bc318fa65f87fb22bdaeffcf0b0c1dc909fd59b4c33f33"
DECODER = capstone.Cs(capstone.CS_ARCH_ARM64, 0)
DECODER.detail = True


def instruction(image, index):
    return next(DECODER.disasm(image[4*index:4*index+4], 4*index))


def immediate(image, index):
    op = instruction(image, index)
    arg = op.operands[-1]
    assert arg.type == capstone.CS_OP_IMM
    return arg.imm << arg.shift.value


def check_arena(data, stream):
    def value(n):
        return immediate(data, SQL + n)

    with (NATIVE / "arena.csv").open() as f:
        bounds = {row["region"]: (int(row["offset"]), int(row["end"])) for row in csv.DictReader(f)}
    size = value(261)
    assert size == 128 << 10 and value(10) == 48*MIB
    assert value(768) == size//4
    selectors = value(768)
    required = dict(control=4*MIB, tokens=size*16, text=size*2, flags=size*16,
                    selectors=selectors, terms=selectors*32,
                    predicates=2*(size + 8*size) + 65537, rows=selectors*1024+32768)
    assert set(bounds) == set(required)
    end = 0
    for name, (lo, hi) in bounds.items():
        assert end <= lo and lo + required[name] <= hi, name
        end = hi
    assert end <= value(10)
    assert bounds["tokens"] == (value(47 if stream else 49), value(259))
    assert bounds["text"][0] == value(258)
    assert bounds["selectors"][0] == value(610) == value(1202) == value(1680)
    assert bounds["terms"][0] == value(615)
    assert bounds["predicates"][0] == value(846)
    assert bounds["rows"][0] == value(1678)
    if not stream:
        assert value(49) == value(2305)
        assert value(2071) == value(2112) == bounds["flags"][0] - value(49)
        assert value(768) == value(2416) == value(2754)
        assert value(610) == value(2308) == value(2976)
        assert value(1678) == value(2974)
        # Joins assemble one temporary term, then append it to one side.
        for start, stop in ((value(2595), 4*MIB), (value(2609), value(2610)),
                            (value(2610), value(2974))):
            assert start + size*9 + 1 <= stop
        assert value(2609) >= value(846)


def verify_changes(data, core, *sources):
    """Only named substitutions are legal. Check both sides and reject duplicate sites."""
    changes = {}
    for path in sources:
        for line in path.read_text().splitlines():
            word, _, notes = line.partition(";")
            if not word.strip():
                continue
            index, previous, *_ = notes.split()
            i = int(index)
            assert i not in changes and core[i*4:i*4+4].hex() == previous, line
            changes[i] = bytes.fromhex(word)
    actual = {i//4: data[i:i+4] for i in range(0, len(core), 4) if data[i:i+4] != core[i:i+4]}
    assert changes == actual
    assert unpack_from("<QQ", data, 96) == (len(data), len(data))
    return changes


def target(op):
    if op.mnemonic in ("b", "bl", "adr", "cbz", "cbnz", "tbz", "tbnz") or op.mnemonic.startswith("b."):
        t = op.operands[-1].imm
        assert t % 4 == 0
        return t//4
    return -1


def check_extension(data, changes, lo, hi, incoming, outgoing):
    """Every extension word decodes. Check all transfers across its boundary."""
    code = list(DECODER.disasm(data[lo*4:hi*4], lo*4))
    assert len(code) == hi-lo
    exits = {}
    for i, op in enumerate(code):
        pc = target(op)
        if pc != -1 and not lo <= pc < hi:
            assert READER <= pc < lo
            exits[i] = pc
    assert exits == outgoing, exits
    entries = {i: pc-lo for i in changes if i >= READER and i not in (SQL+830, SQL+831)
               and lo <= (pc := target(instruction(data, i))) < hi}
    assert entries == incoming, entries


def check_lists(data, changes, lo, stream):
    links = STREAM if stream else NATIVE
    assert data[4*lo:] == read_source(NATIVE / "list-core.hex") + read_source(links / "list-links.hex")
    inbound = {1905: 0, 4700: 120, 6376: 152, 7760: 158, 9142: 128, 9253: 136, 14227: 144}
    outbound = {112: 978, 113: 1930, 114: 1933, 115: 978, 116: 978,
                122: 1961, 124: 1975, 127: 1975, 131: 9143, 134: 9154,
                139: 9254, 142: 9265, 147: 14228, 150: 14240, 155: 978,
                157: 6377, 160: 978, 162: 7761}
    if not stream:
        inbound.update({15492: 192, 16430: 200, 16432: 2, 17902: 184, 20595: 164, 20701: 172})
        outbound.update({115: 16452, 116: 16454, 167: 20596, 170: 20608, 175: 20702,
                         177: 20716, 180: 20716, 186: 16481, 188: 16495, 191: 16495,
                         195: 15493, 198: 15729, 205: 16431, 252: 16436})
        assert target(instruction(data, SQL+2620)) == SQL+2626
        assert immediate(data, lo+226) == (1 << 16)
        assert immediate(data, lo+228) == 4  # 16-byte descriptor per term
    check_extension(data, changes, lo, len(data)//4, inbound, outbound)
    check_arena(data, stream)


def check_stream():
    core = (ROOT / ".build/zeroduck-stream").read_bytes()
    assert sha256(core).hexdigest() == FROZEN
    data = (ROOT / ".build/zeroduck-stream-wide").read_bytes()
    changes = verify_changes(data, core, STREAM / "wide.hex", NATIVE / "arena.hex")
    check_lists(data, changes, len(core)//4, True)
    print("Counted files", len(data), sha256(data).hexdigest())


def check_spill(data, changes):
    assert data[SPILL*4:LISTS*4] == read_source(NATIVE / "overflow.hex")
    check_extension(data, changes, SPILL, LISTS, {
        10259: 84, 10285: 132, 10298: 240, 10338: 280, 11094: 0, 11165: 184, 20957: 24,
    }, {3: 2521, 5: 2521, 8: 2521, 12: 18812, 23: 2521, 31: 19804, 33: 20958,
        75: 117, 87: 10265, 109: 10265, 130: 10263, 134: 10286, 175: 117, 180: 10286,
        188: 11179, 238: 11179, 239: 11174, 263: 10299, 279: 117, 283: 11194,
        284: 20924, 333: 10339, 336: 11242, 337: 11203})
    # Producer metadata fits inside the first result slot. Private pair
    # pages never touch the resident log. The set and sequence are disjoint.
    parts = immediate(data, READER+10287)
    assert parts == 64 and immediate(data, SPILL+280) + 16*parts <= 4096
    assert immediate(data, SPILL+198) + 8*parts*8192 <= immediate(data, SPILL+291) == 8*MIB
    resident = immediate(data, READER+11156)
    suffix = immediate(data, SPILL+41)
    assert resident == suffix == immediate(data, SPILL+301) == 8*MIB
    cache = immediate(data, READER+11209)
    scratch = immediate(data, SPILL+293)
    assert 2*(resident+suffix) <= cache and cache + 65536 <= scratch
    assert scratch + resident + suffix <= immediate(data, READER+10991)


def check(data, core):
    assert len(core) == EXTERNAL_SIZE and sha256(core).hexdigest() == EXTERNAL
    assert unpack_from("<Q", core, 24)[0] == BASE + ENTRY
    assert unpack_from("<Q", data, 24)[0] == BASE + len(core)
    changes = verify_changes(data, core, NATIVE / "header.hex", NATIVE / "arena.hex")
    check_spill(data, changes)
    check_lists(data, changes, LISTS, False)
    tail = data[len(core):SPILL*4]
    assert len(tail) == 920 and tail == read_source(ROOT / "engine/sql/native/cli.hex")
    assert tail[568:576] == b"256\0" + b"0\0\0\0"
    names = [tail[i:i+16].rstrip(b"\0") for i in range(576, 720, 16)]
    assert names == [b"-q", b"--sql", b"--dimension", b"--scratch-mib",
                     b"--max-replays", b"--spill-rows", b"--", b"-h", b"--help"]
    assert tail[720:917].startswith(b"Usage: zeroduck ") and tail[916:] == b"\n\0\0\0"
    decoder = capstone.Cs(capstone.CS_ARCH_ARM64, 0)
    decoder.detail = True
    code = list(decoder.disasm(tail[:568], len(core)))
    assert len(code) == 142
    # The sole outbound branch hands control back to the original entry.
    for n, op in enumerate(code):
        if op.mnemonic.startswith(("b", "cb")):
            target = op.operands[-1].imm
            if n == 107:
                assert op.mnemonic == "b" and target == ENTRY
            else:
                assert len(core) <= target < len(core) + 568 and target % 4 == 0
    assert code[107].mnemonic == "b"


if __name__ == "__main__":
    assert __debug__
    code = IMAGE.read_bytes()
    check(code, (ROOT / ".build/zeroduck-external").read_bytes())
    print("Standalone CLI", len(code), sha256(code).hexdigest(), "overlays checked")
    check_stream()
