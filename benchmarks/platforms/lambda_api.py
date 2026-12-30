"""Synchronous Lambda Invoke. Use an explicit published version, or loopback RIE."""

import re
from contextlib import closing, nullcontext

from native import LostWorker
from r2_pages import check
from ranged import time_left
from remote_worker import MAX_REQUEST, MAX_RESPONSE

ARN = re.compile(
    r"arn:aws:lambda:([a-z]{2}(?:-[a-z]+)+-[1-9][0-9]*):[0-9]{12}:function:[A-Za-z0-9_-]{1,64}:([1-9][0-9]{0,18})"
)


def body(response, version):
    # A synchronous handler failure can have a successful HTTP status.
    with closing(response["Payload"]) as stream:
        check(
            response["StatusCode"] == 200 and "FunctionError" not in response,
            "Lambda execution failed",
        )
        if version is not None:
            check(response.get("ExecutedVersion") == version, "wrong Lambda version")
        raw = stream.read(MAX_RESPONSE + 1)
        check(0 < len(raw) <= MAX_RESPONSE and not stream.read(1), "Lambda response size")
        return raw


class Invoke:
    def __init__(self, config, *, emulator):
        self.local = None
        if emulator:
            from endpoints import INVOKE, Endpoint

            check(
                "function_arn" not in config and config.get("lambda_sdk") is True,
                "local invocation only",
            )
            self.local = Endpoint(config, emulator=True)
            check(
                self.local.path == INVOKE
                and self.local.netloc.startswith("127.0.0.1:")
                and config["url"].startswith("http://127.0.0.1:")
                and not config.get("route"),
                "SDK emulator requires loopback",
            )
            self.target, self.region, self.version = "function", "us-east-1", None
        else:
            check(set(config) == {"function_arn"}, "explicit Lambda deployment required")
            self.target = config["function_arn"]
            match = ARN.fullmatch(self.target)
            check(
                match and not match[1].startswith(("us-gov-", "cn-", "us-iso")),
                "expected a published Lambda version",
            )
            self.region, self.version = match.groups()
        self.client = self.timeout = None

    def build(self, timeout):
        import boto3
        from botocore import UNSIGNED
        from botocore.config import Config

        opts = {
            "ignore_configured_endpoint_urls": True,
            "retries": {"total_max_attempts": 1},
            "connect_timeout": min(5, timeout),
            "read_timeout": timeout,
            "proxies": {},
        }
        params = {}
        if self.local:
            # No role or credentials are needed or loaded in this mode.
            opts["signature_version"] = UNSIGNED
            params["endpoint_url"] = "http://" + self.local.netloc
        else:
            params["endpoint_url"] = f"https://lambda.{self.region}.amazonaws.com"
        return boto3.session.Session().client(
            "lambda", region_name=self.region, config=Config(**opts), **params
        )

    def send(self, payload, end):
        from botocore.exceptions import ClientError, HTTPClientError
        from botocore.exceptions import ConnectionError as SDKConnection

        check(0 < len(payload) <= MAX_REQUEST, "task message budget")
        with self.local.exclusive(end) if self.local else nullcontext():
            left = time_left(end)
            timeout = min(180, int(left) or left)
            # An endpoint slot has a single owner, even in a shared pool.
            if self.timeout != timeout:
                if self.client is not None:
                    self.client.close()
                    self.client = self.timeout = None
                self.client = self.build(timeout)
                self.timeout = timeout
            time_left(end)
            try:
                result = self.client.invoke(
                    FunctionName=self.target,
                    InvocationType="RequestResponse",
                    LogType="None",
                    Payload=payload,
                )
                raw = body(result, self.version)
            except ClientError as exc:
                if exc.response.get("ResponseMetadata", {}).get("HTTPStatusCode") in (
                    429,
                    500,
                    502,
                    503,
                    504,
                ):
                    raise LostWorker("Lambda unavailable") from exc
                raise ValueError("Lambda invocation refused") from None
            except (OSError, SDKConnection, HTTPClientError) as exc:
                raise LostWorker("Lambda response lost") from exc
            time_left(end)
            return raw
