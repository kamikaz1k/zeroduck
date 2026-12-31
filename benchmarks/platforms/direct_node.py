"""Private Linux lab entry point. The coordinator and each worker run in separate containers.

Only configuration and bounded JSON messages arrive on stdin. Workers use
the normal /task protocol over TLS. No input directory or Docker socket
is mounted. Provider errors never go to stdout.
"""

import json
import os
import ssl
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic_ns

from r2_pages import check, encode

HERE = Path(__file__).parent


def receive():
    raw = sys.stdin.buffer.readline(1 << 18)
    if not raw:
        return None
    check(raw.endswith(b"\n"), "oversized lab message")
    return json.loads(raw)


def send(value):
    sys.stdout.buffer.write(encode(value) + b"\n")
    sys.stdout.buffer.flush()


def context(cfg, work):
    cert, key = work / "cert", work / "key"
    cert.write_text(cfg["cert"])
    key.write_text(cfg.pop("key"))
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ctx.load_cert_chain(cert, key)
    key.unlink()
    return ctx


def mirror(cfg, work):
    from mirror_server import serve

    serve(cfg, context(cfg, work), send, receive)


def worker(cfg, work):
    from exchange_node import ExchangeNode
    from pod import serve
    from remote_worker import origin

    os.environ["ZD_ORIGIN"] = encode(cfg["origin"]).decode()
    os.environ["ZD_WORKER_TOKEN"] = cfg["token"]
    os.environ["ZD_CONTROLS"] = "1"
    origin()
    ctx = context(cfg, work)
    exchange = ExchangeNode(cfg) if "peers" in cfg else None
    ready = dict(ready=True)
    if exchange is not None:
        from native import image_sha
        from remote_worker import INSTANCE

        ready["peer_control"] = image_sha(HERE / "peer_control.py")
        if cfg.get("elastic"):
            ready["instance"] = INSTANCE

    def on_ready():
        if cfg.get("elastic"):
            from capacity_meter import worker_meter

            worker_meter(send, receive)
        send(ready)

    serve(tls=ctx, exchange=exchange, on_ready=on_ready)


def configure(setup, work):
    from endpoints import signer

    (work / "worker-ca").write_text(setup["cert"])
    (work / "token").write_text(setup["token"])
    cfg = dict(
        origin=setup["origin"],
        workers=[
            dict(
                url=f"https://{host}:8080/task",
                token_file=str(work / "token"),
                ca_file=str(work / "worker-ca"),
            )
            for host in setup["hosts"]
        ],
    )
    if cfg["origin"]["mode"] == "emulator":
        for name in ("reader", "ca"):
            (work / name).write_text(setup[name])
        cfg.update(key_file=str(work / "reader"), ca_file=str(work / "ca"))
        client = signer(cfg)
    else:
        # No key in process args, images, files, reports or worker requests.
        names = ("ZERODUCK_R2_S3_ID", "ZERODUCK_R2_S3_SECRET")
        try:
            for name in names:
                os.environ[name] = setup.pop(name)
            client = signer(cfg)
        finally:
            for name in names:
                os.environ.pop(name, None)
    return cfg, client


class LocalConsumer:
    """Exercise the CLI's final byte stream without logging any returned rows."""

    def __init__(self):
        from hashlib import sha256

        self.hash = sha256()
        self.size = self.blocks = self.peak = 0

    def write(self, block):
        n = len(block)
        check(1 <= n <= 65536, "client block")
        self.hash.update(block)
        self.peak = max(self.peak, n)
        self.size += n
        self.blocks += 1
        return n

    def receipt(self, answer):
        h = self.hash.hexdigest()
        check((self.size, h) == (answer["bytes"], answer["sha"]), "client delivery")
        return dict(size=self.size, blocks=self.blocks, peak=self.peak, sha=h)


def coordinator(setup, work):
    from endpoints import Indexed, PoolClient
    from query_job import Installed, execute_query
    from sizing import Profile, Sizer

    start = monotonic_ns()
    cfg, client = configure(setup, work)
    code = Installed(HERE, controls=True)
    # /ready carries no query and makes no storage requests.
    if setup.get("elastic"):
        check(cfg["origin"]["mode"] == "emulator", "private capacity lab only")
    for endpoint in () if setup.get("elastic") else PoolClient(cfg, controls=True).channels:
        cn = endpoint.conn(endpoint.netloc, timeout=8, **endpoint.tls)
        try:
            cn.request("GET", "/ready")
            check(cn.getresponse().status == 200, "worker unavailable")
        finally:
            cn.close()
    send({"boot_ns": monotonic_ns() - start, "image": code.zero.image})
    while cmd := receive():
        action = cmd.get("action", "query")
        if action == "analytics":
            import base64
            from capacity_meter import measure
            from qa_driver import Budget, run as analytical_query

            check(setup.get("elastic") and cfg["origin"]["mode"] == "emulator", "lab only")
            spec = cmd["spec"]
            store = Indexed(cfg, spec["pin"]["run"], client=client)
            pool = PoolClient(cfg, controls=True)
            profile = None
            if cmd.get("profile"):
                from qa_profile import Profile

                profile = Profile()
            before = measure()
            data, r = analytical_query(
                HERE, store, spec["pin"], spec["sql"], Budget(**spec["budget"]),
                folder=os.environ.get("ZERODUCK_PEER_DIR", work),
                channels=pool.channels, control=spec.get("control"),
                no_index=spec.get("no_index", False),
            )
            r["samples"] = [before, measure()]
            if profile:
                r["trace"] = profile.finish()
            check(len(data) <= 512 * 1024, "comparison output cap")
            r["csv"] = base64.b64encode(data).decode("ascii")
        elif action in ("relation", "query"):
            spec = cmd["spec"]
            store = Indexed(cfg, spec["pin"]["run"], client=client)
            pool = PoolClient(cfg, controls=True)
            if setup.get("elastic"):
                check(action == "relation", "capacity lab requires dedicated peers")
                from capacity_meter import Script, measure

                pool.membership = Script(send, receive, cmd["exercise"], setup["link_mib_s"])
                before = measure()
            reducers = cmd.get("reducers", 1)
            check(type(reducers) is int and reducers in (1, 2, 4), "invalid merger count")
            if action == "relation" or reducers > 1 or cmd.get("peer_one"):
                from peer_query import run

                check(action == "relation" or cmd["schedule"] == {"fixed": 4},
                      "exchange requires the dedicated pool")
                sink = None
                if cmd.get("consume"):
                    check(action == "relation" and cfg["origin"]["mode"] == "emulator",
                          "local client fixture only")
                    sink = LocalConsumer()
                r = run(store, pool, spec, code, work, reducers,
                        relation=action=="relation", control=cmd.get("duckdb",False),
                        fault=cmd.get("fault"), output=sink)
                if sink is not None:
                    r["delivered"] = sink.receipt(r["answer"])
            else:
                sizing = Sizer(Profile(**cmd.get("profile", {})), **cmd["schedule"])
                r = execute_query(store, pool, spec=spec, installed=code, scratch=work, sizing=sizing)
            r["rpc"] = pool.summary()
            if setup.get("elastic"):
                r["observed"] = pool.membership.receipt()
                r["samples"] = [before, measure()]
        else:
            check(
                cfg["origin"]["mode"] == "emulator",
                "fault and load tests are local only",
            )
            from direct_cases import scenario

            r = scenario(action, cfg, code, work, cmd)
        send(r)


def observe_memory():
    """Lab only. Sample cgroup composition and publish a tiny meter in tmpfs.

    The authoritative total remains memory.peak. Reading memory.stat can
    affect reclamation on Linux. Use identical monitoring on all five slots.
    """
    from struct import Struct
    from threading import Thread
    from time import sleep

    fmt = Struct("<5Q")
    path = Path("/sys/fs/cgroup/memory.stat")
    fd = os.open("/tmp/study-ram", os.O_CREAT|os.O_EXCL|os.O_WRONLY, 0o600)
    def sample():
        n = 0
        peaks = (0,0,0,0)
        while True:
            stat = dict(row.split() for row in path.read_text().splitlines())
            n += 1
            values = (int(stat[k]) for k in ("anon","file","file_dirty","shmem"))
            peaks = tuple(max(a, b) for a,b in zip(peaks, values, strict=True))
            check(os.pwrite(fd,fmt.pack(n,*peaks),0)==fmt.size,"RAM instrumentation")
            sleep(.1)
    Thread(target=sample,daemon=True).start()


def main():
    os.umask(0o077)
    with TemporaryDirectory(dir="/tmp") as tmp:
        os.chdir(tmp)
        if os.environ.get("ZERODUCK_PEER_DIR"):
            observe_memory()
        fn = {"worker": worker, "driver": coordinator, "mirror": mirror}[sys.argv[1]]
        fn(receive(), Path(tmp))


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:  # noqa: BLE001 - avoid exposing input on the private pipe
        # Do not print requests, provider responses or setup details.
        error = type(exc).__name__
        if type(exc) is ValueError and str(exc).replace(" ", "").isalpha():
            error = str(exc)
        send({"failed": error})
        sys.exit(1)
