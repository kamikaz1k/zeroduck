"""Optional S14 preflight using the lab SDK, synthetic settings and no network."""

from contextlib import closing
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic
from unittest.mock import Mock, patch
from urllib.parse import parse_qs

from test_pool import HASH, OBJ, assignment
from direct_node import configure
from endpoints import Indexed, request
from r2_pages import check
from ranged import Origin
from remote_worker import Direct


def observe(origin, kind, read):
    # Exercise the actual coordinator/worker fetch logic up to the HTTPS
    # connection. No live authority or credentials are required.
    headers = {"Content-Range": "bytes 4-8/32", "Content-Length": "5", "ETag": OBJ.tag}
    link = Mock()
    response = link.getresponse.return_value
    response.status, response.chunked = 206, False
    response.getheader.side_effect = headers.get
    response.read.return_value = b"range"
    with patch.object(origin, "connect", return_value=link):
        check(read() == b"range", "wrong body")
    link.request.assert_called_once()
    method, url = link.request.call_args.args
    path, query = url.split("?", 1)
    params = parse_qs(query, strict_parsing=True)
    check(
        method == "GET"
        and path == origin.target(HASH[:16], kind, OBJ)
        and link.request.call_args.kwargs["headers"]
        == {"Range": "bytes=4-8", "If-Match": OBJ.tag, "Connection": "close"}
        and params["X-Amz-SignedHeaders"] == ["host;if-match;range"]
        and params["X-Amz-Expires"] == ["240"]
        and params["X-Amz-Credential"][0].endswith("/auto/s3/aws4_request"),
        "unexpected request scope",
    )


def exercise(work, suffix):
    settings = dict(
        mode="R2",
        authority="a" * 32 + suffix + ".r2.cloudflarestorage.com",
        bucket="zeroduck-example",
    )
    config, client = configure(
        dict(
            origin=settings,
            hosts=["worker"],
            token="0" * 64,
            cert="fixture",
            ZERODUCK_R2_S3_ID="example",
            ZERODUCK_R2_S3_SECRET="fixture-signing-value",
        ),
        work,
    )
    with closing(client):
        check(not any(k.startswith("ZERODUCK_R2_") for k in os.environ), "lingering environment")
        store = Indexed(config, HASH[:16], client=client)
        observe(store.origin, "index", lambda: store.span(OBJ, 4, 9, "index"))
        payload, image, _ = request(store, assignment(), 1, None, "zlib1", 1000)
        check(b"fixture-signing-value" not in payload, "unexpected worker settings")
        worker = Direct(json.loads(payload), Origin(settings), monotonic() + 5, image)
        observe(worker.origin, "data", lambda: worker.span(OBJ, 4, 9, "data"))


if __name__ == "__main__":
    with (
        TemporaryDirectory() as tmp,
        patch.dict(
            os.environ,
            dict(
                AWS_CONFIG_FILE=os.devnull,
                AWS_SHARED_CREDENTIALS_FILE=os.devnull,
                AWS_EC2_METADATA_DISABLED="true",
            ),
            clear=True,
        ),
        patch("socket.getaddrinfo", side_effect=AssertionError("unexpected DNS")),
        patch("socket.socket.connect", side_effect=AssertionError("unexpected connection")),
    ):
        for suffix in ("", ".eu", ".fedramp"):
            exercise(Path(tmp), suffix)
    print("Six synthetic signed GETs matched the intended requests. No provider was contacted.")
