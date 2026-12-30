"""Private R2 via the existing local Wrangler binding. No bucket listing.

The query path reads verified, version-pinned ranges only. In particular an
oversized response cannot allocate an entire Parquet object before failing.
"""

import threading
import time
from collections import Counter
from contextlib import contextmanager
from http.client import HTTPConnection, HTTPException

from r2_pages import GROUP_CAP, PACKED, Blob, check, digest


class Remote:
    def __init__(self, w):
        self.w = w
        self.mode = w.ep.mode
        self.lock = threading.Lock()
        self.metrics = Counter()

    def key(self, h, kind):
        check(kind in ("index", "data"), "unknown object class")
        return self.w.prefix + (f"index/{h}.idx" if kind == "index" else f"data/{h}.parquet")

    def put(self, raw, kind="index"):
        obj = self.w.put(self.key(digest(raw), kind), raw, "stream_" + kind, identical=True)
        return Blob(obj.sha, obj.size, obj.tag)

    def span(self, obj, lo, hi, kind):
        cap = PACKED if kind == "index" else GROUP_CAP
        check(0 <= lo < hi <= obj.size and hi - lo <= cap, "range budget")
        path = self.key(obj.sha, kind)
        endpoint = self.w.ep
        headers = {**endpoint.headers, "If-Match": obj.tag, "Range": f"bytes={lo}-{hi - 1}"}
        for attempt in range(4):
            conn = HTTPConnection("127.0.0.1", endpoint.port, timeout=75)
            total = 0
            try:
                conn.request("GET", "/" + path, headers=headers)
                response = conn.getresponse()
                if response.status not in (429, 500, 502, 503, 504):
                    check(response.status == 206, f"{kind} read refused, status {response.status}")
                    for name, want in [
                        ("Content-Range", f"bytes {lo}-{hi - 1}/{obj.size}"),
                        ("X-Source", obj.sha),
                        ("X-Storage", self.mode),
                        ("X-Size", str(obj.size)),
                        ("ETag", obj.tag),
                    ]:
                        check(response.getheader(name) == want, f"{kind} identity or range changed")
                    check(
                        response.getheader("Content-Length") in (None, str(hi - lo)), "wrong content length"
                    )
                    raw = response.read(hi - lo + 1)
                    total = len(raw)
                    check(total == hi - lo, "short or oversized read")
                    return raw
            except (OSError, HTTPException) as e:
                total = len(getattr(e, "partial", b""))
                if attempt == 3:
                    raise RuntimeError("R2 transport interrupted") from e
            finally:
                conn.close()
                with self.lock:
                    self.metrics[kind + "_gets"] += 1
                    self.metrics[kind + "_bytes"] += total
                    self.metrics["retries"] += int(attempt != 0)
            if attempt < 3:
                time.sleep(0.25 * (1 << attempt))
        raise RuntimeError("R2 busy, retry limit reached")


class IndexOnly(Remote):
    """Keep a second guard at the transport boundary for metadata-only queries."""

    def span(self, obj, lo, hi, kind):
        check(kind == "index", "planner attempted to download Parquet")
        return super().span(obj, lo, hi, kind)


@contextmanager
def binding(run, *, publish=False, index_only=False):
    # Catalog and publication dependencies do not belong on a read node.
    if publish:
        check(not index_only, "index-only transport cannot publish a snapshot")
        from ice_store import connect

        with connect(run) as (wire, _):
            yield Remote(wire)
    else:
        import os
        from types import SimpleNamespace

        from r2_private import bridge

        with bridge(os.environ["ZERODUCK_R2_BUCKET"], census=True, iceberg=run, ranges_only=True) as (ep, _, _, _):
            transport = IndexOnly if index_only else Remote
            yield transport(SimpleNamespace(ep=ep, prefix="iceberg-a1/" + run + "/"))
