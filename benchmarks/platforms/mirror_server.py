"""Read-only range fixture for CELLxGENE in an internal Docker network.

The AWS emulator's large-object limits made a complete replay impractical.
This server has no public port and serves only this run's listed files.
It checks range, ETag and grant shape, NOT AWS credentials. Signature
enforcement is a separate check against the AWS emulator or real R2.
"""

import os
import re
from hashlib import md5
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Lock, Thread
from time import monotonic, sleep
from urllib.parse import urlsplit

from r2_pages import MIB, Blob, check, digest, encode, integer, read_ticket
from ranged import grant, path


class Link:
    """Optional, explicit model of delay per GET and a common throughput cap."""

    def __init__(self, delay_ms, mib_s):
        self.delay = integer(delay_ms, 0, 500) / 1000
        self.rate = integer(mib_s, 0, 2000) * MIB
        self.free = 0
        self.lock = Lock()

    def wait(self, n):
        if self.rate:
            with self.lock:
                self.free = end = max(monotonic(), self.free) + n / self.rate
            sleep(max(0, end - monotonic()))


class Routes:
    """Lab only. Switch between a single link and two links between trials."""

    def __init__(self, cfg):
        self.delay, self.rate = cfg["delay_ms"], cfg["mib_s"]
        self.lock = Lock()
        self.links = []
        self.roles = {}
        self.traffic = []

    def begin(self, hosts, count):
        check(
            len(hosts) == len(set(hosts)) == 5 and count in (1, 2), "invalid link model"
        )
        with self.lock:
            old = self.traffic
            # Workers 1 and 3 move to the second link. The coordinator and
            # workers 0 and 2 use the first, even in the split condition.
            self.roles = {host: i for i, host in enumerate(hosts)}
            self.links = [Link(self.delay, self.rate) for _ in range(count)]
            self.traffic = []
        totals = [dict(gets=0, bytes=0) for _ in hosts]
        for i, size, _ in old:
            totals[i]["gets"] += 1
            totals[i]["bytes"] += size
        return dict(
            by_node=totals, ranges=digest(encode(sorted(row[2] for row in old)))
        )

    def read(self, host, path, lo, hi):
        with self.lock:
            i = self.roles[host]
            check(
                (i == 4) == path.endswith(".idx") and len(self.traffic) < 128,
                "unexpected route",
            )
            self.traffic.append((i, hi - lo, digest(encode([path, lo, hi]))))
            return self.links[i % len(self.links)]


class Reader(BaseHTTPRequestHandler):
    # A client may reuse the link within an attempt. Each GET is validated
    # and charged on its own. Send small ranges without delayed ACK stalls.
    protocol_version = "HTTP/1.1"
    disable_nagle_algorithm = True
    timeout = 20

    def log_message(self, *args):
        pass

    def parse_request(self):
        valid = super().parse_request()
        if valid and self.command != "GET" and getattr(self.server, "meter", None):
            self.server.meter.unexpected_method()
        return valid

    def do_GET(self):
        try:
            u = urlsplit(self.path)
            grant(u.query)
            obj, source = self.server.objects[u.path]
            a, b = re.fullmatch(
                r"bytes=([0-9]+)-([0-9]+)", self.headers.get("Range", "")
            ).groups()
            lo, hi = int(a), int(b) + 1
            check(0 <= lo < hi <= obj.size and hi - lo <= 8 * MIB, "invalid bounds")
            check(self.headers["If-Match"] == obj.tag, "unexpected version")
        except (ValueError, KeyError, AttributeError, FileNotFoundError):
            self.send_error(400)
            return
        routes = self.server.routes
        if getattr(self.server, "meter", None):
            self.server.meter.read(u.path, lo, hi)
        link = (
            routes.read(self.client_address[0], u.path, lo, hi)
            if routes
            else self.server.link
        )
        if link.delay:
            sleep(link.delay)
        self.send_response(206)
        self.send_header("Content-Range", f"bytes {lo}-{hi - 1}/{obj.size}")
        self.send_header("Content-Length", str(hi - lo))
        self.send_header("ETag", obj.tag)
        self.end_headers()
        with source.open("rb") as fp:
            check(os.fstat(fp.fileno()).st_size == obj.size, "wrong size")
            fp.seek(lo)
            left = hi - lo
            while left:
                chunk = fp.read(min(left, 128 * 1024))
                check(chunk, "truncated source")
                link.wait(len(chunk))
                self.wfile.write(chunk)
                left -= len(chunk)


class LakeObjects:
    """Map one request at a time. Never load the lake's file list."""

    def __init__(self, cfg):
        self.runs = frozenset(cfg["ice"])
        self.bucket = cfg["bucket"]
        self.lake = Path("/mirror/lake" if cfg.get("volume") else "/lake")

    def __getitem__(self, url):
        run, kind, h = re.fullmatch(
            r"/zeroduck-emulator-lab/iceberg-a1/([a-f0-9]{16})/(data|index)/([a-f0-9]{64})\.(?:parquet|idx)",
            url,
        ).groups()
        check(run in self.runs, "unknown lake")
        base = self.lake / run
        source = (
            base / "pages" / h
            if kind == "index"
            else base / "data" / h[:2] / (h + ".parquet")
        )
        obj = Blob(h, source.stat().st_size, '"' + h[:32] + '"')
        check(path(self.bucket, run, kind, obj) == url, "unknown object")
        return obj, source


def fixture(cfg):
    check(cfg["bucket"] == "zeroduck-emulator-lab", "local only")
    root = Path("/mirror" if cfg.get("volume") else "/")
    if cfg.get("volume"):
        check(os.path.ismount(root) and os.statvfs(root).f_flag & os.ST_RDONLY,
              "storage volume must be read only")
    if cfg.get("ice"):
        return LakeObjects(cfg)
    meta, data = root / "fixture", root / "data"
    pin = read_ticket(meta / "pin")
    check(pin["mode"] == "emulator", "local pin")
    objects = {}
    for row in read_ticket(meta / "inventory"):
        obj = Blob(*row)
        objects[path(cfg["bucket"], pin["run"], "data", obj)] = obj, data / obj.sha
    check(len(objects) == 45, "wrong inventory")
    for p in (meta / "pages").iterdir():
        raw = p.read_bytes()
        check(digest(raw) == p.name, "unexpected page")
        obj = Blob(
            p.name, len(raw), '"' + md5(raw, usedforsecurity=False).hexdigest() + '"'
        )
        objects[path(cfg["bucket"], pin["run"], "index", obj)] = obj, p
    return objects


def serve(cfg, tls, send, receive):
    with ThreadingHTTPServer(("0.0.0.0", 9297), Reader) as server:
        server.objects = fixture(cfg)
        server.link = Link(cfg["delay_ms"], cfg["mib_s"])
        server.routes = Routes(cfg) if cfg.get("topology") else None
        if cfg.get("meter"):
            from capacity_meter import RangeMeter

            server.meter = RangeMeter()
        server.socket = tls.wrap_socket(server.socket, server_side=True)
        send({"ready": True})
        if server.routes is None and not cfg.get("meter"):
            server.serve_forever()
            return
        # Only the parent can change the model over its private pipe.
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            while cmd := receive():
                if cfg.get("meter"):
                    check(cmd == {"measure": True}, "invalid measurement")
                    send(server.meter.finish())
                else:
                    send(server.routes.begin(cmd["hosts"], cmd["links"]))
        finally:
            server.shutdown()
            thread.join()
