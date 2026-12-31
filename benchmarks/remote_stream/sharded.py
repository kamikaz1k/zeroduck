"""Local store for the sharded, digest-named Iceberg fixture."""

import os

from r2_pages import Local, check


class Sharded(Local):
    """Read digest-named data files without importing the publisher or Iceberg."""

    def location(self, h):
        return self.data / h[:2] / (h + ".parquet")

    def span(self, obj, lo, hi, kind):
        if kind == "index":
            return super().span(obj, lo, hi, kind)
        check(kind == "data" and 0 <= lo < hi <= obj.size, "bad file span")
        with self.location(obj.sha).open("rb") as f:
            check(os.fstat(f.fileno()).st_size == obj.size, "data size changed")
            f.seek(lo)
            data = f.read(hi - lo)
            check(len(data) == hi - lo, "short data")
            return data
