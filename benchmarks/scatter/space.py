"""Admission for disk-backed research trials. No query execution or file deletion."""

import os
import shutil
from pathlib import Path

GIB = 1 << 30
DEFAULT_RESERVE_GIB = 24


def require_space(source, scratch, writes):
    # Apple containers advertise a large sparse virtual root disk even when
    # APFS is full. The read-only VirtioFS input mount reports the host's
    # available space. Check it separately, before copying and between trials.
    reserve = int(os.environ.get("ZD_SCATTER_RESERVE_GIB", DEFAULT_RESERVE_GIB))
    if reserve < 1 or type(writes) is not int or writes < 0:
        raise ValueError("invalid disk reservation")
    inputs = Path("/inputs")
    host = inputs if inputs.is_mount() else Path(source)
    for label, path, want in (
        ("host", host, reserve * GIB + writes),
        ("scratch", scratch, GIB + writes),
    ):
        free = shutil.disk_usage(path).free
        if free < want:
            raise ValueError(
                f"Stopped before the next trial. {label} has {free / GIB:.1f} GiB available, "
                f"need {want / GIB:.1f} GiB including headroom."
            )
