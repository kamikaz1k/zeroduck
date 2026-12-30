"""Execute the packed reader under adversarial short, failed and interrupted I/O."""

import errno
import json
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from pathlib import Path
from struct import pack

from stream_io import ROOT, fixture, require, run


def check(image):
    tests = Counter()
    values = [-3, 1, 5, 4, 8, 2, None, 2, 2, 11, 7]
    files = {b"a": fixture(values), b"b": fixture([None, 1, -3, 2], True), b"empty": fixture([])}
    paths = b"a\nempty\nb\na\n"
    end = b"!4\n"
    ack = pack("<4Q", 1, 2, 3, 4)
    expected = Counter(values * 2 + [None, 1, -3, 2])
    body = "".join(
        f"{v if v is not None else 'NULL'},{expected[v]}\n"
        for v in sorted(expected, key=lambda k: (-expected[k], k is None, k))
    ).encode()

    def good(name, wanted=body, **options):
        r = run(image, files, paths + end, **options)
        require(r.status == 0 and r.out == ack + wanted and r.err.startswith(b"4,"), (name, options, r))
        tests[name] += 1
        return r

    base = good("positive")
    require(base.peak_scratch > 0, "test must force spill")
    for i in (1, 2, 3, 7, 8, 13, 15, 31):
        good("short", short=i)
        good("short_scalar", b"26,23\n", sql="select count(*),count(k) from t", short=i)
    for i in range(len(paths + end)):
        r = run(image, files, (paths + end)[:i])
        require(r.status == 2 and ack.startswith(r.out) and not r.err, ("truncated", i, r))
        tests["truncated"] += 1
    for suffix in [
        b"!0\n",
        b"!3\n",
        b"!5\n",
        b"!-4\n",
        b"!\n",
        b"!4\nx",
        b"!4\n\n",
        b"!4\n!4\n",
        b"!4\r\n",
        b"!4\0\n",
        b"!9223372036854775808\n",
        b"missing\n!5\n",
    ]:
        r = run(image, files, paths + suffix, short=2)
        require((r.status, r.out, r.err) == (2, ack, b""), ("bad trailer", suffix, r))
        tests["trailer"] += 1
    for site in ("list", "answer", "stats", "read", "write", "sync", "truncate", "temp"):
        for i in range(1, base.calls[site] + 1):
            good("interrupted", fault=(site, i, -errno.EINTR))
    for site in (
        "list",
        "open",
        "close",
        "map",
        "unmap",
        "temp",
        "read",
        "write",
        "sync",
        "truncate",
        "answer",
        "stats",
    ):
        require(base.calls[site] > 0, site)
        for i in range(1, base.calls[site] + 1):
            r = run(image, files, paths + end, fault=(site, i, -errno.EIO))
            require(r.status == 2 and (ack + body).startswith(r.out), (site, i, r))
            if site not in ("stats", "answer"):
                require(ack.startswith(r.out), ("partial rows", site, i, r))
            tests["error_" + site] += 1
    for site in ("list", "answer", "read", "write"):
        for i in (1, base.calls[site]):
            r = run(image, files, paths + end, fault=(site, i, 0))
            if site == "list" and i == base.calls[site]:
                require(r.status == 0 and r.out == ack + body, "normal EOF")
            else:
                require(r.status == 2 and ack.startswith(r.out), ("zero-progress", site, i, r))
            tests["zero_progress"] += 1
    return dict(sha=sha256(image).hexdigest(), checks=tests, total=sum(tests.values()))


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("--save", type=Path)
    a = p.parse_args()
    result = check((ROOT / ".build/vm-input/remote/reader").read_bytes())
    if a.save:
        a.save.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(result)
