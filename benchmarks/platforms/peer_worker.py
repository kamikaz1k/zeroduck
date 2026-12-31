"""Dedicated, single-job Linux peer. Mount config and TLS material read-only."""

import json
import os
import ssl
import sys
from pathlib import Path

from exchange_node import ExchangeNode
from pod import serve
from r2_pages import check, encode, hexword


def start(path):
    cfg = json.loads(path.read_bytes())
    check(
        set(cfg)
        == {
            "slot",
            "peers",
            "origin",
            "ca_file",
            "token_file",
            "cert_file",
            "key_file",
        },
        "peer configuration",
    )

    def local(k):
        return path.parent / cfg[k]

    tls = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    tls.load_cert_chain(local("cert_file"), local("key_file"))
    cfg["cert"] = local("ca_file").read_text()
    cfg["token"] = hexword(local("token_file").read_text().strip())
    os.environ.pop("ZD_CONTROLS", None)
    os.environ["ZD_WORKER_TOKEN"] = cfg["token"]
    os.environ["ZD_ORIGIN"] = encode(cfg["origin"]).decode()
    serve(tls=tls, exchange=ExchangeNode(cfg))


if __name__ == "__main__":
    os.umask(0o077)
    start(Path(sys.argv[1]))
