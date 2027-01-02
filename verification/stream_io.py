"""Run the packed stream ELF with deterministic Linux I/O faults in Unicorn.

The local VM tests use real files and the Linux kernel. This independent harness
can force short transfers, interruption and resource errors at exact call sites.
It does not replace the native DuckDB differential.
"""

import argparse
from collections import Counter, deque
from dataclasses import dataclass
from hashlib import sha256
import errno
import json
from pathlib import Path
from struct import pack, unpack_from
import sys

import pyarrow as pa
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".tools/proof-python"))
import unicorn as uc  # noqa: E402
from unicorn import arm64_const as arm  # noqa: E402

IMAGE = 0x400000
SP = 0x700000
R = [getattr(arm, f"UC_ARM64_REG_X{i}") for i in range(31)]
MASK = (1 << 64) - 1
DEFAULT = ROOT / ".build/vm-input/stream/reader"


def require(test, reason):
    if not test:
        raise AssertionError(reason)


def rounded(length):
    return (length + 4095) & ~4095


def fixture(keys, dictionary=False):
    sink = pa.BufferOutputStream()
    pq.write_table(
        pa.table({"k": pa.array(keys, type=pa.int64())}),
        sink,
        use_dictionary=dictionary,
        compression="snappy",
        store_schema=False,
    )
    return sink.getvalue().to_pybytes()


@dataclass
class Result:
    status: int
    out: bytes
    err: bytes
    calls: Counter
    peak_scratch: int
    reads: int
    writes: int
    max_fd: int
    last: list


def run(
    image,
    files,
    manifest=b"1\na\n",
    sql="select k,count(*) from t group by 1 order by 2 desc,1",
    groups=3,
    budget=16,
    fault=None,
    first_run_change=None,
    short=False,
    trace=False,
    direct_wait=None,
    direct_options=None,
):
    cpu = uc.Uc(uc.UC_ARCH_ARM64, uc.UC_MODE_ARM)
    cpu.mem_map(IMAGE, rounded(len(image)), uc.UC_PROT_READ | uc.UC_PROT_EXEC)
    cpu.mem_write(IMAGE, image)
    cpu.mem_map(SP - (2 << 20), (2 << 20) + 65536, uc.UC_PROT_READ | uc.UC_PROT_WRITE)
    args = ["reader", "--sql", sql, str(groups), str(budget), "scratch", "1"]
    if direct_wait is not None:
        # Supply just a child status. The direct reader must discard
        # the worker state, rebind no files and execute its own serial
        # fallback. The guest suite covers the actual fork and publish.
        limits = str(budget) if direct_options is None else f"{budget},{direct_options}"
        args = ["reader", "--sql", sql, limits, "", "a"]
    pos = SP + 4096
    values = [len(args)]
    for arg in args:
        raw = arg.encode() + b"\0"
        cpu.mem_write(pos, raw)
        values.append(pos)
        pos += len(raw)
    cpu.mem_write(SP, pack(f"<{len(values)}Q", *values))
    cpu.reg_write(arm.UC_ARM64_REG_SP, SP)
    calls = Counter()
    current = 0
    scratch = {}
    opened = {}
    peak = reads = writes = 0
    last = deque(maxlen=24)
    output = {1: bytearray(), 2: bytearray()}
    status = None
    address = 1 << 34
    events = {}
    max_fd = 0
    if trace:

        def block(_cpu, pc, size, _):
            last.append(((pc - IMAGE - 176) // 4, size // 4))

        cpu.hook_add(uc.UC_HOOK_BLOCK, block)

    def text(at):
        s = bytearray()
        while len(s) < 4096:
            b = cpu.mem_read(at + len(s), 1)[0]
            if not b:
                return bytes(s)
            s.append(b)
        raise ValueError("unterminated string")

    def syscall(_, interrupt, __):
        nonlocal current, status, address, peak, reads, writes, max_fd
        a, b, c, d, e, f, call = (cpu.reg_read(R[i]) for i in (0, 1, 2, 3, 4, 5, 8))

        def respond(value):
            cpu.reg_write(R[0], value & MASK)

        require(interrupt == 2, interrupt)
        key = {
            56: "temp" if c else "open",
            57: "close",
            62: "seek",
            63: "list",
            64: "answer" if a == 1 else "stats",
            67: "read",
            68: "write",
            83: "sync",
            46: "truncate",
            93: "exit",
            215: "unmap",
            220: "clone",
            222: "map",
            226: "protect",
            233: "advise",
            223: "hint",
            260: "wait",
            80: "stat",
        }.get(call)
        require(key, f"unhandled call {call}")
        calls[key] += 1
        if fault and (key, calls[key]) == fault[:2]:
            respond(fault[2])
            return
        if short and key in ("list", "answer", "stats", "read", "write"):
            c = min(c, short)
        if key == "exit":
            status = a
            cpu.emu_stop()
        elif key in ("open", "temp"):
            path = text(b)
            fd = next(i for i in range(3, 7) if i not in opened and i not in scratch)
            max_fd = max(max_fd, fd)
            if key == "open":
                if path not in files:
                    respond(-errno.ENOENT)
                    return
                opened[fd] = files[path]
            else:
                folder = b"scratch" if direct_wait is None else b"/tmp"
                require((path, c, d) == (folder, 0x484002, 0o600), "unsafe temporary flags")
                scratch[fd] = bytearray()
            respond(fd)
        elif key == "close":
            del opened[a]
            respond(0)
        elif key == "seek":
            require((b, c) == (0, 2), "seek")
            respond(len(opened[a]))
        elif key == "map":
            require(not (c & 4) and not a and not f, "unexpected mapping")
            base = address
            address += rounded(b) + 4096
            cpu.mem_map(base, rounded(b), c)
            if e != MASK:
                require(len(opened[e]) == b and c == 1, "file mapping")
                cpu.mem_write(base, opened[e])
            events[base] = b
            respond(base)
        elif key == "protect":
            require(direct_options is not None and c==3 and events[a-65536]==b+65536,
                    "protected worker stack")
            cpu.mem_protect(a, rounded(b), c)
            respond(0)
        elif key == "unmap":
            require(events.pop(a) == b, "unmap")
            cpu.mem_unmap(a, rounded(b))
            respond(0)
        elif key == "list":
            require(a == 0, "manifest descriptor")
            data = manifest[current : current + c]
            current += len(data)
            cpu.mem_write(b, data)
            respond(len(data))
        elif key == "write":
            buf = scratch[a]
            require(d + c <= budget << 20, "write outside quota")
            if len(buf) < d + c:
                buf.extend(bytes(d + c - len(buf)))
            buf[d : d + c] = cpu.mem_read(b, c)
            peak = max(peak, sum(map(len, scratch.values())))
            require(peak <= budget << 20, "combined scratch quota")
            writes += c
            respond(c)
        elif key == "read":
            if first_run_change and calls["read"] == 1:
                offset, value = first_run_change
                require(d == 0 and c == 8, "expected the initial run header")
                require(offset + 8 <= len(scratch[a]), "fixture smaller than fault offset")
                scratch[a][offset : offset + 8] = pack("<Q", value)
            data = bytes(scratch[a][d : d + c])
            cpu.mem_write(b, data)
            reads += len(data)
            respond(len(data))
        elif key == "sync":
            require(a in scratch, "sync")
            respond(0)
        elif key == "truncate":
            require(b == 0, "truncate")
            scratch[a].clear()
            respond(0)
        elif key in ("answer", "stats"):
            output[a].extend(cpu.mem_read(b, c))
            respond(c)
        elif key == "clone":
            shared = direct_options is not None and a==0x111 and b!=0
            require(direct_wait is not None and ((a==17 and b==0) or shared) and calls[key]<=8,
                    "unexpected clone")
            respond(416+calls[key])
        elif key == "wait":
            if direct_wait is not None and calls["wait"]<=calls["clone"]:
                states = direct_wait if isinstance(direct_wait,tuple) else (direct_wait,)
                at = calls["wait"]-1
                cpu.mem_write(b,pack("<I",states[at] if at<len(states) else 0))
                respond(417+at)
            else:
                respond(-errno.ECHILD)
        elif key == "stat":
            respond(-errno.ENOSYS)
        else:
            respond(0)

    cpu.hook_add(uc.UC_HOOK_INTR, syscall)
    try:
        cpu.emu_start(unpack_from("<Q", image, 24)[0], IMAGE + len(image), count=25_000_000)
    except Exception as error:
        pc = (cpu.reg_read(arm.UC_ARM64_REG_PC) - IMAGE - 176) // 4
        raise RuntimeError(f"pc {pc}, {list(last)}, {calls}") from error
    require(status is not None, "missing exit")
    return Result(
        status, bytes(output[1]), bytes(output[2]), calls, peak, reads, writes, max_fd, list(last)
    )


def run_checks(image):
    seq = [7, 5, 3, 5, None, -1, 2, 1, 5, 0, 7, 1, -1, -2]
    files = {
        b"a": fixture(seq),
        b"b": fixture([None, -1, 5, -(1 << 63), (1 << 63) - 1], True),
        b"empty": fixture([]),
    }
    paths = b"4\na\nempty\nb\na\n"
    keys = seq + [None, -1, 5, -(1 << 63), (1 << 63) - 1] + seq
    reference = Counter(keys)
    ordered = sorted(reference, key=lambda k: (-reference[k], k is None, k))
    expected = "".join(f"{'NULL' if k is None else k},{reference[k]}\n" for k in ordered).encode()
    tests = Counter()

    def accepted(group, *, wanted=expected, **options):
        result = run(image, files, paths, **options)
        require((result.status, result.out) == (0, wanted), (group, options, result, wanted))
        stats = tuple(map(int, result.err.decode().split(",")))
        require(
            len(stats) == 8
            and stats[0] == 4
            and stats[3:6] == (result.peak_scratch, result.reads, result.writes),
            ("stats", options, result),
        )
        require(result.max_fd <= 5, ("fd budget", result))
        if wanted == expected:
            cap = options.get("groups", 3)
            require(stats[6:] == (len(reference), min(len(reference) - 1, cap)), ("groups", stats))
        tests[group] += 1
        return result

    baseline = accepted("reference")
    require(baseline.calls["open"] == 5 and baseline.calls["temp"] == 2, baseline)
    for cap in (1, 2, 4, 7, 8, len(reference) - 2, len(reference) - 1, 131072):
        result = accepted("capacity", groups=cap)
        require(bool(result.writes) == (cap < len(reference) - 1), ("unexpected spill", result))
    accepted("in_memory", groups=len(reference) - 1, budget=0)
    for chunk in (1, 3, 7, 15, 17):
        accepted("short_transfers", short=chunk)
        accepted(
            "short_scalar",
            short=chunk,
            sql="SELECT count(*), count(k), min(k), max(k) FROM t;",
            wanted=f"{len(keys)},{len(keys) - reference[None]},{-(1 << 63)},{(1 << 63) - 1}\n".encode(),
        )
    for site in ("list", "temp", "read", "write", "sync", "truncate", "answer", "stats"):
        require(baseline.calls[site], ("site not exercised", site))
        for i in range(1, baseline.calls[site] + 1):
            trial = accepted("EINTR", fault=(site, i, -errno.EINTR))
            require(trial.calls[site] == baseline.calls[site] + 1, (site, i, trial))
    # The fixture fits in one CSV block, so even a failure in the final
    # scratch read must emit zero bytes. A failed stdout after earlier
    # successful blocks can only be detected by checking exit status.
    failures = {
        "list": errno.EIO,
        "open": errno.ENOENT,
        "close": errno.EIO,
        "map": errno.ENOMEM,
        "unmap": errno.EINVAL,
        "seek": errno.EIO,
        "temp": errno.EOPNOTSUPP,
        "read": errno.EIO,
        "write": errno.ENOSPC,
        "sync": errno.ENOSPC,
        "truncate": errno.EIO,
        "answer": errno.EIO,
    }
    for site, number in failures.items():
        require(baseline.calls[site], ("untested error site", site))
        for i in range(1, baseline.calls[site] + 1):
            trial = run(image, files, paths, fault=(site, i, -number))
            require((trial.status, trial.out, trial.err) == (2, b"", b""), ("error", site, i, trial))
            tests["error_" + site] += 1
    for site in ("read", "write", "answer"):
        for i in {1, baseline.calls[site]}:
            trial = run(image, files, paths, fault=(site, i, 0))
            require((trial.status, trial.out) == (2, b""), ("zero transfer", site, i, trial))
            tests["zero_transfer"] += 1
    # A failure after the first short output cannot retract that prefix.
    # A stats failure happens even later, with the answer already written.
    # Both cases must still report a failed process.
    for site in ("answer", "stats"):
        for error in (-errno.EIO, 0):
            trial = run(image, files, paths, short=7, fault=(site, 2, error))
            out, err = (expected[:7], b"") if site == "answer" else (expected, baseline.err[:7])
            require((trial.status, trial.out, trial.err) == (2, out, err), ("late failure", site, trial))
            tests["late_output"] += 1
    # Force impossible lengths on the first private run, then a zero
    # multiplicity and an overflow when repeated keys meet during merging.
    # These are framing and arithmetic checks, not a scratch checksum.
    for offset, value in ((0, 0), (0, 17), (0, 1 << 20), (0, MASK - 15), (16, 0), (32, MASK)):
        trial = run(image, files, paths, first_run_change=(offset, value))
        require(
            (trial.status, trial.out, trial.err) == (2, b"", b""), ("run bounds", offset, value, trial)
        )
        tests["run_bounds"] += 1
    # Verify quota checks against actual syscall extents, including the
    # previous generation. A zero cap should avoid opening scratch too.
    trial = run(image, files, paths, budget=0)
    require(trial.status == 2 and not trial.out and not trial.calls["temp"], ("quota", trial))
    tests["quota"] += 1
    return {
        "sha256": sha256(image).hexdigest(),
        "checks": sum(tests.values()),
        "cases": dict(sorted(tests.items())),
        "reference_stats": list(map(int, baseline.err.split(b","))),
        "reference_syscalls": dict(sorted(baseline.calls.items())),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", nargs="?", type=Path, default=DEFAULT)
    parser.add_argument("--save", type=Path)
    args = parser.parse_args()
    report = run_checks(args.image.read_bytes())
    if args.save:
        args.save.write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
