"""Read one pinned byte range over HTTPS. Only the deployment sets the origin."""

import http.client
import ipaddress
import re
import socket
import ssl
from time import monotonic
from urllib.parse import parse_qs, urlsplit

from r2_pages import GROUP_CAP, PACKED, check, hexword, integer

MAX_GRANT = 2048


def path(bucket, run, kind, obj):
    check(kind in ("index", "data"), "object type")
    suffix = "parquet" if kind == "data" else "idx"
    return f"/{bucket}/iceberg-a1/{hexword(run, 16)}/{kind}/{obj.sha}.{suffix}"


def grant(query):
    # Authorization is checked by object storage. Do not let a grant change
    # the HTTP path, host, method or any header.
    check(type(query) is str and 0 < len(query) <= MAX_GRANT, "grant size")
    check(re.fullmatch(r"[A-Za-z0-9_.~%=&+-]+", query), "grant encoding")
    parts = parse_qs(
        query, strict_parsing=True, keep_blank_values=True, max_num_fields=16
    )
    check(all(len(v) == 1 for v in parts.values()), "duplicate grant field")
    check(parts.get("X-Amz-SignedHeaders") == ["host;if-match;range"], "unscoped range")
    check(
        parts.get("X-Amz-Algorithm") == ["AWS4-HMAC-SHA256"]
        and "X-Amz-Signature" in parts,
        "grant method",
    )
    return query


def time_left(end):
    seconds = end - monotonic()
    if seconds <= 0:
        raise TimeoutError("worker deadline")
    return seconds


class Origin:
    def __init__(self, config):
        self.emulator = config["mode"] == "emulator"
        self.bucket = config["bucket"]
        check(re.fullmatch(r"[a-z0-9][a-z0-9-]{1,61}[a-z0-9]", self.bucket), "bucket")
        self.authority = config["authority"]
        self.route = None
        if self.emulator:
            check(
                re.fullmatch(r"127\.0\.0\.1:[1-9][0-9]{0,4}", self.authority),
                "emulator endpoint",
            )
            self.context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
            self.context.load_verify_locations(cadata=config["ca"])
            # In Docker the emulator has a private bridge IP. The SDK and
            # TLS use the same loopback host name the emulator signs for.
            if "route" in config:
                host, port = config["route"]
                addr = ipaddress.IPv4Address(host)
                check(
                    addr.is_private
                    and not addr.is_unspecified
                    and not addr.is_link_local,
                    "emulator route",
                )
                self.route = (str(addr), integer(port, 1, 65535))
        else:
            check(
                config["mode"] == "R2"
                and re.fullmatch(
                    r"[0-9a-f]{32}(?:\.(?:eu|fedramp))?\.r2\.cloudflarestorage\.com",
                    self.authority,
                ),
                "expected an R2 endpoint",
            )
            self.context = ssl.create_default_context()

    def target(self, run, kind, obj):
        return path(self.bucket, run, kind, obj)

    def sign(self, client, run, kind, obj, lo, hi, lifetime):
        key = self.target(run, kind, obj)
        url = urlsplit(
            client.generate_presigned_url(
                "get_object",
                Params={
                    "Bucket": self.bucket,
                    "Key": key[len(self.bucket) + 2 :],
                    "IfMatch": obj.tag,
                    "Range": f"bytes={lo}-{hi - 1}",
                },
                ExpiresIn=integer(lifetime, 1, 300),
            )
        )
        check(
            url.scheme == "https" and url.netloc == self.authority and url.path == key,
            "unexpected signing target",
        )
        return grant(url.query)

    def connect(self, end):
        link = http.client.HTTPSConnection(
            self.authority, context=self.context, timeout=time_left(end)
        )
        if self.route is not None:
            address = self.route
            link._create_connection = lambda ignored, timeout, source_address: (
                socket.create_connection(address, timeout, source_address)
            )
        return link

    def fetch(self, obj, lo, hi, run, kind, query, end, *, task=None):
        key = self.target(run, kind, obj)
        integer(lo, 0, obj.size - 1)
        integer(
            hi, lo + 1, min(obj.size, lo + (GROUP_CAP if kind == "data" else PACKED))
        )
        reusable = task is not None and task.reuse
        if task is None:
            conn = self.connect(end)
        else:
            check(kind == "data" and task.origin is self, "unexpected range scope")
            conn = task.take(end)
        try:
            if conn.sock is not None:
                conn.sock.settimeout(time_left(end))
            conn.request(
                "GET",
                key + "?" + grant(query),
                headers={
                    "Range": f"bytes={lo}-{hi - 1}",
                    "If-Match": obj.tag,
                    "Connection": "keep-alive" if reusable else "close",
                },
            )
            conn.sock.settimeout(time_left(end))
            res = conn.getresponse()
            if res.status in (429, 500, 502, 503, 504):
                raise ConnectionError("object service unavailable")
            check(
                res.status == 206
                and res.getheader("ETag") == obj.tag
                and res.getheader("Content-Range") == f"bytes {lo}-{hi - 1}/{obj.size}"
                and res.getheader("Content-Length") == str(hi - lo)
                and not res.chunked
                and res.getheader("Transfer-Encoding") is None
                and not res.getheader("Content-Encoding"),
                "object version or range mismatch",
            )
            body = res.read(hi - lo + 1)
            check(len(body) == hi - lo, "short range")
            time_left(end)
            # Only reuse a fully consumed, self-delimiting response. If
            # the service chooses to close, start a new connection next time.
            if (
                reusable
                and res.isclosed()
                and not res.will_close
                and conn.sock is not None
            ):
                task.idle, conn = conn, None
            return body
        finally:
            if conn is not None:
                conn.close()


class TaskRanges:
    """One serial map attempt owns at most one open storage connection.

    Every GET still uses its own signed grant, expected version and byte
    range. A broken stream fails the attempt. Never replay a GET here.
    """

    def __init__(self, origin, reuse):
        check(type(reuse) is bool, "connection policy")
        self.origin = origin
        self.reuse = reuse
        self.idle = None
        self.opens = 0
        self.closed = False

    def take(self, end):
        check(not self.closed, "closed range session")
        conn, self.idle = self.idle, None
        if conn is None:
            self.opens += 1
            conn = self.origin.connect(end)
        return conn

    def fetch(self, obj, lo, hi, run, kind, query, end):
        return self.origin.fetch(obj, lo, hi, run, kind, query, end, task=self)

    def __enter__(self):
        check(not self.closed, "closed range session")
        return self

    def __exit__(self, *exc):
        self.closed = True
        if self.idle is not None:
            self.idle.close()
            self.idle = None
