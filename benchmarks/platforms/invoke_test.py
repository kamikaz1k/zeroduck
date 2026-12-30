"""Use the AWS SDK against only loopback Lambda RIE. No external function."""

from contextlib import closing
from time import monotonic
from unittest.mock import patch

from botocore.stub import Stubber
from endpoints import PoolClient
from lab import workers
from lambda_api import Invoke
from native import LostWorker
from r2_pages import check
from trials import once, scenario


def synthetic_errors(entry):
    endpoint = Invoke(entry, emulator=True)
    client = endpoint.build(5)
    check(client.meta.endpoint_url.startswith("http://127.0.0.1:"), "not loopback")
    check(client.meta.config.retries.get("total_max_attempts") == 1, "unexpected SDK retry")
    with (
        closing(client),
        Stubber(client) as stub,
        patch.object(endpoint, "build", return_value=client),
    ):
        stub.add_client_error("invoke", "TooManyRequestsException", http_status_code=429)
        stub.add_client_error("invoke", "ResourceNotFoundException", http_status_code=404)
        for error in (LostWorker, ValueError):
            try:
                endpoint.send(b"{}", monotonic() + 7)
            except error:
                continue
            raise RuntimeError("expected invocation refusal")
        stub.assert_no_pending_responses()


def run():
    cfg = workers("lambda", 2)
    for entry in cfg["workers"]:
        entry["lambda_sdk"] = True
    synthetic_errors(cfg["workers"][0])
    for engine in ("zero", "duckdb"):
        for dataset, key in (("pin1", "winner"), ("pin2", "winner"), ("holdout", "spread")):
            spec, answer = scenario(dataset, key, engine, 2, batch=4)
            # Two slots, same signed GETs, once over the simple HTTP adapter
            # and once through boto3 Invoke with no profile or signing.
            direct = once("lambda", dataset, key, spec, answer)
            result = once(
                "lambda", dataset, key, spec, answer, transport=PoolClient(cfg, controls=True)
            )
            check(
                all(
                    result[k] == direct[k]
                    for k in ("result", "plan_sha", "data_bytes", "index_bytes", "tasks", "storage")
                ),
                "changed SDK result",
            )
            if engine == "zero":
                check(result["partial_sha"] == direct["partial_sha"], "different partials")
            print(engine, dataset, "SDK and HTTP matched", result["tasks"], "tasks", flush=True)


if __name__ == "__main__":
    run()
