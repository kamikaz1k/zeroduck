"""The disk experiment varies only storage, projection, failure and scale."""

from round_matrix import Trial

WIDTH = 262144
LARGE = 80
KEY = 7
DISK = 3072
RESULT = 256
SIZES = (4, 16, 20, LARGE)


def case(n, op=1, *, right=0, k=0, other="", repeats=1, fault="", window=8):
    return Trial(
        str(n),
        op,
        KEY,
        right,
        k,
        other,
        batch=1,
        window=window,
        fan=2,
        groups=65536,
        repeats=repeats,
        fault=fault,
    )


SUITES = {
    "smoke": {
        "small-disk": case(4, window=2),
        "small-sort": case(4, 2, window=2),
        "small-rank": case(4, 14, right=7, k=10, window=2),
        "retry-disk": case(4, window=2, fault="owner"),
        "loss-disk": case(4, window=2, fault="forget-prefix"),
    },
    "cross": {
        "mid-ndv": case(16, window=4, repeats=3),
        "mid-rank": case(16, 14, right=7, k=10, window=4, repeats=3),
        "mid-cross": case(16, 13, right=7, other="20", window=4, repeats=3),
        "mid-cross-rank": case(16, 15, right=7, k=10, other="20", window=4, repeats=3),
    },
    "large": {
        "big-ndv": case(LARGE, repeats=3),
        "big-sort": case(LARGE, 2, repeats=3),
    },
    "window": {
        "normal-ndv": case(LARGE, window=256, repeats=3),
    },
    "selective": {
        "cells-default": Trial("cells-45", 1, 2085, batch=2, window=256, fan=2, repeats=5),
        "cells-disk": Trial("cells-45", 1, 2085, batch=2, window=256, fan=2, repeats=5),
        "keys-default": case(4, window=2, repeats=5),
        "keys-disk": case(4, window=2, repeats=5),
    },
}
