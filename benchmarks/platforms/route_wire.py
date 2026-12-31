"""Bounded framing for a native partitioner. The transport sees opaque bytes."""

from hashlib import file_digest
from struct import pack, unpack
from subprocess import PIPE, Popen
from tempfile import TemporaryFile
from time import monotonic_ns
from zlib import compress, decompressobj, error as ZlibError

from native import Native, image_sha
from r2_pages import MIB, check, digest, encode, hexword, integer
from scatter_limits import MAX_ATTEMPTS

ROUTE_SHA = "8c472f6675cdb45c0d42edc4cdac1807559a0beb0035d30d002d75167f347bd3"
# Per message, independent of the number of accepted tasks in a query.
MAX_WINDOW = 1024
DEFAULT_WINDOW = 256
MAX_RUNS = 2 * 64  # at most one sorted run per ordinal bit per input
MAX_PIECES = MAX_WINDOW + MAX_RUNS
MAX_MAP = 8 * MIB
MAX_RANK = 64 * MIB - 64
MAX_OWNER = 24 * MIB
MAX_HELD = 32 * MIB
MAX_MESSAGE = 3_000_000
MAX_META = 65536
MAX_TX = 512 * MIB
FIELDS = {
    "source",
    "owner",
    "number",
    "task",
    "attempt",
    "input",
    "size",
    "sha",
    "wire",
    "hash",
}


class Route(Native):
    program = "route"
    sha = ROUTE_SHA

    def __init__(self, folder, src, guard=None):
        self.guard = guard
        self.start = monotonic_ns()
        exe = folder / self.program
        check(image_sha(exe) == self.sha, "unexpected exchange executable")
        src.seek(0)
        self.errors = TemporaryFile()  # noqa: SIM115 - Native closes this on every exit
        try:
            self.p = Popen([exe], stdin=src, stdout=PIPE, stderr=self.errors, bufsize=0)
            # Transfer ownership of this temporary file to Native.__exit__.
            self.p.stdin = src
        except BaseException:
            self.errors.close()
            raise
        self.usage = None


def partition(folder, path, receipt, fan, binary, guard):
    """Verify the original task commitment and exactly account for the split."""
    check(fan in (1, 2, 4), "unsupported fan")
    size = integer(receipt["size"], 0, MAX_MAP)
    with TemporaryFile(dir=path.parent) as src, path.open("rb") as original:
        check(
            path.stat().st_size == size
            and file_digest(original, "sha256").hexdigest() == receipt["sha"],
            "wrong map output",
        )
        original.seek(0)
        src.write(pack("<8Q", 1 if binary else 2, fan, 0, 0, 0, 0, 0, 0))
        while block := original.read(65536):
            src.write(block)
        with Route(folder, src, guard) as proc:
            left = size + (fan - 1) * 48 if binary else size
            for i in range(fan):
                n = integer(unpack("<Q", proc.exact(8))[0], 48 if binary else 0, left)
                left -= n
                yield i, proc.exact(n)
            check(
                left == 0
                and not proc.read(1)
                and not proc.complete("partition failed"),
                "partition size",
            )
            receipt["routing"] = proc.usage


def merge(folder, src, sizes, limit, result):
    check(
        len(sizes) in (1, 2, 4) and src.tell() == 64 + sum(sizes) <= MAX_RANK + 64,
        "rank size",
    )
    src.seek(0)
    src.write(pack("<8Q", 3, len(sizes), limit, 0, *sizes, *([0] * (4 - len(sizes)))))
    with Route(folder, src) as proc:
        result.receive(proc)
        check(not proc.complete("invalid ordered partitions"), "rank diagnostic")
        return proc.usage


def seal(raw, codec):
    data = compress(raw, 1) if codec == "zlib1" else raw
    return dict(size=len(raw), sha=digest(raw), wire=len(data), hash=digest(data)), data


def validate_sizes(part, cap):
    integer(part["size"], 0, cap)
    integer(part["wire"], 0, part["size"] + 65536)
    hexword(part["sha"])
    hexword(part["hash"])


def open_piece(part, data, codec, cap=MAX_MAP):
    validate_sizes(part, cap)
    check(
        len(data) == part["wire"] and digest(data) == part["hash"], "damaged transfer"
    )
    if codec == "zlib1":
        d = decompressobj()
        data = d.decompress(data, part["size"] + 1)
        check(
            d.eof and not d.unused_data and not d.unconsumed_tail, "compressed length"
        )
    check(len(data) == part["size"] and digest(data) == part["sha"], "damaged result")
    return data


def validate_piece(p, owner, n, side=None):
    check(
        type(p) is dict and set(p) == (FIELDS if side is None else FIELDS | {"side"}),
        "partition fields",
    )
    if side is not None:
        check(integer(p["side"], 0, 1) == side, "wrong relation input")
    integer(p["source"], 0, 3)
    check(
        integer(p["number"], 1) == n and integer(p["owner"], 0, 3) == owner,
        "wrong partition",
    )
    integer(p["attempt"], 1, MAX_ATTEMPTS)
    hexword(p["task"])
    hexword(p["input"])
    validate_sizes(p, MAX_MAP)
    return p


def address(scope, p):
    return digest(encode([scope, p]))


def control_body(payload, cap=MAX_MESSAGE):
    """One self-contained deflate frame. Never share history across grants."""
    check(0 < len(payload) <= cap, "control size")
    if len(payload) >= 512:
        small = compress(payload, 1)
        if len(small) + 64 < len(payload):
            return small
    return payload


def unpack_control(body, encodings, cap):
    check(0 < len(body) <= cap, "control envelope")
    if not encodings:
        return body
    check(encodings == ["deflate"], "unknown control encoding")
    decoder = decompressobj()
    try:
        raw = decoder.decompress(body, cap + 1)
    except ZlibError as error:
        raise ValueError("invalid control compression") from error
    check(
        0 < len(raw) <= cap
        and decoder.eof
        and not decoder.unused_data
        and not decoder.unconsumed_tail,
        "control length",
    )
    return raw
