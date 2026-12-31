"""Launch four bounded TLS workers and one matched coordinator on local ARM64.

The two local stores require no cloud access. R2 is explicit, GET-only
and limited to the project's existing private bucket. A private pipe
carries each node's startup config. Never log it or put keys in Docker
metadata. Workers only receive the origin and short-lived range grants.
"""

from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack, contextmanager
from functools import cache
import json
import os
from pathlib import Path
import re
from secrets import token_hex
import select
import shutil
import stat
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import monotonic_ns, sleep

from bundle import docker_context
from direct_fixture import SOURCE, MIRROR, LOCAL
from fleet import disk
from lab import LAB, ROOT, BUCKET, UNIFORM, capacity, lab_id, origin, run
from laboratory import guard
import mirror_volume
from r2_pages import check, digest, encode, hexword
from ranged import Origin

HERE = Path(__file__).parent
KEYS = ("ZERODUCK_R2_S3_ID", "ZERODUCK_R2_S3_SECRET")


def read_config(file):
    """A settings file is data, never a shell script."""
    with open(
        file, "rb", opener=lambda name, flags: os.open(name, flags | os.O_NOFOLLOW | os.O_NONBLOCK)
    ) as fp:
        info = os.fstat(fp.fileno())
        check(
            stat.S_ISREG(info.st_mode)
            and info.st_uid == os.getuid()
            and not info.st_mode & 0o077
            and info.st_size <= 4096,
            "private settings required",
        )
        raw = fp.read(4097)
    check(len(raw) <= 4096, "settings size")
    pairs = {}
    for line in raw.decode().splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        name, sep, value = line.partition("=")
        check(
            sep
            and name in (*KEYS, "ZERODUCK_R2_ACCOUNT_ID")
            and name not in pairs
            and value
            and not any(x.isspace() for x in value),
            "unexpected settings",
        )
        pairs[name] = value
    return pairs


def r2_config():
    opts = os.environ if all(os.getenv(k) for k in KEYS) else read_config(SOURCE / "direct.env")
    check(all(opts.get(k) for k in KEYS), "missing R2 settings")
    account = opts.get("ZERODUCK_R2_ACCOUNT_ID")
    if not account:
        # Resolve only the unique account identifier. No access to the
        # Wrangler login file or OAuth token is needed for S3 signing.
        p = subprocess.run(
            [
                "npm",
                "exec",
                "--offline",
                "--yes",
                "--package=wrangler@4.177.0",
                "--",
                "wrangler",
                "whoami",
                "--json",
            ],
            capture_output=True,
            timeout=45,
            check=False,
            env={
                k: v
                for k, v in dict(os.environ, WRANGLER_SEND_METRICS="false").items()
                if k not in KEYS
            },
        )
        check(p.returncode == 0, "provide an account identifier")
        who = json.loads(p.stdout)
        check(who["loggedIn"] and len(who["accounts"]) == 1, "ambiguous account")
        account = who["accounts"][0]["id"]
    hexword(account, 32)
    bucket = (SOURCE / "bucket").read_text().strip()
    check(re.fullmatch(r"zeroduck-[a-z0-9-]{1,51}[a-z0-9]", bucket), "private study bucket only")
    settings = {"mode": "R2", "authority": account + ".r2.cloudflarestorage.com", "bucket": bucket}
    Origin(settings)
    return dict(origin=settings, **{key: opts[key] for key in KEYS})


def build(driver, *, analytics=False):
    with TemporaryDirectory(dir=ROOT) as tmp:
        ctx = Path(tmp) / "build"
        stamp = docker_context(ctx, controls=True, coordinator=driver, exchange=True,
                               analytics=analytics)
        extra = ["direct_node.py", "mirror_server.py", "mirror_store.py", "capacity_meter.py"]
        if driver:
            extra += ["direct_cases.py", "shared_trials.py", "boundary_cases.py"]
        for name in extra:
            shutil.copyfile(HERE / name, ctx / "app" / name)
            (ctx / "app" / name).chmod(0o644)
        version = digest(stamp.encode() + b"".join((HERE / f).read_bytes() for f in extra))[:16]
        with (ctx / "Dockerfile").open("a") as f:
            f.write("RUN mkdir -m 0700 /retained /mirror && chown 10001:10001 /retained /mirror\n")
        tag = f"{lab_id()}-direct-{'driver' if driver else 'worker'}:{version}"
        run(
            "docker",
            "build",
            "--pull=false",
            "--platform=linux/arm64",
            "-q",
            "-t",
            tag,
            str(ctx),
            timeout=300,
        )
        return tag


@cache
def capacity_images(cluster, analytics=False):
    """Reuse the exact same two Linux images within one benchmark process."""
    check(cluster == lab_id(), "wrong capacity lab")
    return build(False, analytics=analytics), build(True, analytics=analytics)


def certificate(hosts):
    with TemporaryDirectory(dir=ROOT) as root:
        cert, key = (Path(root) / file for file in ("cert.pem", "key.pem"))
        domains = ",".join(["IP:127.0.0.1", *("DNS:" + host for host in hosts)])
        run(
            "openssl",
            "req",
            "-x509",
            "-newkey",
            "rsa:2048",
            "-nodes",
            "-days",
            "1",
            "-subj",
            "/CN=ZeroDuck local trial",
            "-addext",
            "subjectAltName=" + domains,
            "-keyout",
            str(key),
            "-out",
            str(cert),
        )
        return dict(cert=cert.read_text(), key=key.read_text())


def identity(name):
    label = run(
        "docker", "inspect", "--format", '{{index .Config.Labels "org.zeroduck.study"}}', name
    )
    check(label == lab_id(), "wrong lab")
    return hexword(run("docker", "inspect", "--format", "{{.Id}}", name))


def host_sample():
    """Anonymous ambient load only. These values never decide which trial to keep."""
    return dict(
        cpus=os.cpu_count(),
        load1=round(os.getloadavg()[0], 2),
        free_gib=shutil.disk_usage(ROOT).free // (1 << 30),
    )


def check_host(*, cooldown=0, wait_s=60):
    """Wait only between runs. Refuse new work when the host reports pressure."""
    check(type(cooldown) is int and 0 <= cooldown <= 60, "invalid cooldown")
    check(type(wait_s) is int and 0 <= wait_s <= 300 and wait_s % 5 == 0, "invalid host wait")
    if cooldown:
        sleep(cooldown)
    delay = 0
    while True:
        pressure = 1
        if sys.platform == "darwin":
            value = subprocess.check_output(
                ["sysctl", "-n", "kern.memorystatus_vm_pressure_level"],
                text=True,
                timeout=10,
            )
            pressure = int(value)
        load = os.getloadavg()[0]
        if pressure == 1 and load < 2 * (os.cpu_count() or 1):
            return cooldown + delay
        # Fail the initial preflight immediately. A short warning between
        # queries can resolve as the kernel reclaims pages. Critical pressure
        # always tears down the group without waiting for the next query.
        check(cooldown and pressure in (1, 2) and delay < wait_s,
              "host busy, stopping before the next query")
        print("waiting for host", pressure, round(load,2), flush=True)
        sleep(5)
        delay += 5


def inspect(name):
    from merge_trials import PROBE

    ident = identity(name)
    data = json.loads(run("docker", "exec", ident, "/var/lang/bin/python", "-B", "-c", PROBE))
    return ident, data


def limits(names):
    from merge_evidence import check_limits

    with ThreadPoolExecutor(5) as pool:
        observed = list(pool.map(inspect, names))
    ids, cap = zip(*observed, strict=True)
    check(len(set(ids)) == 5, "reused container")
    result = {"ids": digest(encode(ids)), "limits": list(cap)}
    check_limits(result, 256, True)
    return result


def checked_routes(ice):
    if not ice:
        return None
    root = (ROOT.parent / "iceflow").resolve(strict=True)
    routes = {}
    for key, (pages, data) in ice.items():
        hexword(key, 16)
        folders = []
        for folder, part in ((pages, "pages"), (data, "data")):
            path = folder.resolve(strict=True)
            check(path.is_relative_to(root) and path.name == part and path.is_dir(),
                  "expected local Iceberg fixture")
            folders.append(path)
        routes[key] = tuple(folders)
    return routes


@contextmanager
def process(name, tag, role, net, *, retained=False, graceful=False, ice=None, spill=0, volume=None):
    options = ["--volume", "/retained"] if retained or spill else []
    if spill:
        check(not retained and role in ("worker","driver"),"exclusive disk mount")
        options += ["-e","ZERODUCK_PEER_DIR=/retained","-e",f"ZERODUCK_PEER_MIB={spill}"]
    if volume:
        check(role == "mirror", "storage volume is private")
        options += ["--mount", f"type=volume,src={volume},dst=/mirror,readonly,volume-nocopy"]
    elif role == "mirror":
        mounts = [(MIRROR, "/fixture"), (LOCAL, "/data")]
        if ice:
            mounts = []
            for run_id, (pages, data) in ice.items():
                for folder, part in ((pages, "pages"), (data, "data")):
                    mounts.append((folder, f"/lake/{run_id}/{part}"))
        for path, dest in mounts:
            options.extend(["--mount", f"type=bind,src={path.resolve()},dst={dest},readonly"])
    caps = (2, 512, 64) if role == "mirror" else UNIFORM
    args = [
        "docker",
        "run",
        "-i",
        "--rm",
        "--name",
        name,
        "--network",
        net,
        "--label",
        "org.zeroduck.study=" + lab_id(),
        "--platform",
        "linux/arm64",
        *capacity(*caps),
        "--user",
        f"{os.getuid()}:10001" if ice and role=="mirror" and not volume and os.getuid()>0 else "10001:10001",
        "--read-only",
        "--cap-drop=ALL",
        "--security-opt",
        "no-new-privileges",
        "-e",
        "AWS_EC2_METADATA_DISABLED=true",
        "-e",
        "AWS_SHARED_CREDENTIALS_FILE=/dev/null",
        "-e",
        "AWS_CONFIG_FILE=/dev/null",
        *options,
        "--entrypoint",
        "/var/lang/bin/python",
        tag,
        "-B",
        "/var/task/direct_node.py",
        role,
    ]
    with subprocess.Popen(args, stdin=subprocess.PIPE, stdout=subprocess.PIPE) as proc:

        def call(request, timeout=180, *, event=None):
            disk()
            end = monotonic_ns() + int(timeout * 1e9)
            while True:
                proc.stdin.write(encode(request) + b"\n")
                proc.stdin.flush()
                left = (end - monotonic_ns()) / 1e9
                check(
                    left > 0 and select.select([proc.stdout], [], [], left)[0], "lab reply timeout"
                )
                buf = proc.stdout.readline(1 << 20)
                check(buf.endswith(b"\n"), "incomplete lab reply")
                row = json.loads(buf)
                if "failed" in row:
                    raise ValueError(row["failed"])
                if event is None or "capacity" not in row:
                    return row
                request = event(row["capacity"])

        try:
            yield call
        finally:
            proc.stdin.close()
            # The topology fixture listens for EOF on the private pipe.
            # Let it exit normally, without racing Docker's --rm cleanup.
            if proc.poll() is None and role != "driver" and not graceful:
                found = run("docker", "ps", "-q", "--filter", "name=^/" + name + "$")
                if found:
                    run("docker", "stop", "-t", "2", identity(name))
            try:
                proc.wait(timeout=12)
            except subprocess.TimeoutExpired:
                run("docker", "stop", "-t", "2", identity(name))
                proc.wait(timeout=15)


def bridge_bytes(dev):
    """Read the isolated Docker link. Reject traffic outside that link.

    Some kernels expose dormant tunnel devices even on an isolated
    network. They must not carry any bytes during these trials.
    """
    seen = {}
    for line in dev.splitlines():
        if ":" not in line:
            continue
        key, data = line.split(":", 1)
        name = key.strip()
        values = data.split()
        check(name and name not in seen and len(values) == 16, "interface fields")
        check(all(v.isdecimal() for v in values), "invalid network counter")
        seen[name] = (int(values[0]), int(values[8]))
    check(
        "eth0" in seen and all(
            pair == (0, 0) for k, pair in seen.items() if k not in ("eth0", "lo")
        ), "isolated interface required"
    )
    return seen["eth0"]


def block_io(stats, disk):
    """Count the backing disk of the private volume once, excluding other devices."""
    check(re.fullmatch(r"[0-9]+:[0-9]+", disk), "missing spill device")
    rows = [s.split() for s in stats.splitlines() if s.split()[:1] == [disk]]
    check(len(rows) <= 1, "duplicate disk counters")
    if not rows:
        return (0, 0)
    dev, *fields = rows[0]
    check(re.fullmatch(r"[0-9]+:[0-9]+", dev), "invalid spill device")
    counters = {}
    for entry in fields:
        key, sep, value = entry.partition("=")
        check(key and sep and key not in counters and value.isdecimal(), "bad I/O field")
        counters[key] = int(value)
    check("rbytes" in counters and "wbytes" in counters, "missing block meter")
    return counters["rbytes"], counters["wbytes"]


def metered(call, containers, *, spill=False):
    """Lab only. Capture interface counters outside the measured query.

    Read every container on the isolated bridge, including the storage
    service. Sum TX once. Counting both RX and TX would double count.
    """
    targets = [identity(n) for n in containers]
    check(len(set(targets)) == 6, "expected five compute slots and a mirror")

    def counters(ident):
        if spill and ident != targets[-1]:
            sample = run("docker", "exec", ident, "sh", "-ec",
                         """cat /proc/net/dev
echo BLOCK
part=$(awk '$5=="/retained"{print $3}' /proc/self/mountinfo)
test -n "$part"
if [ -f "/sys/dev/block/$part/partition" ]; then
    cat "/sys/dev/block/$part/../dev"
else
    echo "$part"
fi
cat /sys/fs/cgroup/io.stat""")
            dev, sep, io = sample.partition("BLOCK")
            check(sep, "missing I/O sample")
            disk, _, stats = io.strip().partition("\n")
            return (*bridge_bytes(dev), *block_io(stats, disk))
        dev = run("docker", "exec", ident, "cat", "/proc/net/dev")
        return bridge_bytes(dev)

    def observe(request, **options):
        with ThreadPoolExecutor(6) as pool:
            before = list(pool.map(counters, targets))
            r = call(request, **options)
            after = list(pool.map(counters, targets))
        r["interfaces"] = [
            dict(rx=b[0] - a[0], tx=b[1] - a[1])
            for a, b in zip(before, after, strict=True)
        ]
        if spill:
            r["block_io"] = [
                dict(read=b[2] - a[2], written=b[3] - a[3])
                for a,b in zip(before[:5],after[:5],strict=True)
            ]
            check(all(min(row.values()) >= 0 for row in r["block_io"]), "regressed block counters")
        return r

    return observe


def spill_status(names, spill):
    # Every process has a different anonymous local volume. No path or
    # volume identity is part of a public receipt.
    volumes=set()
    for n in names:
        ident=identity(n)
        mounts=json.loads(run("docker","inspect","--format","{{json .Mounts}}",ident))
        vol,=[m for m in mounts if m["Destination"]=="/retained"]
        check(vol["Type"]=="volume" and vol["RW"] and vol["Driver"]=="local","need disk mount")
        volumes.add(vol["Name"])
        script="""import os,shutil
p=os.environ['ZERODUCK_PEER_DIR']
assert p=='/retained' and os.path.ismount(p) and os.stat('/tmp').st_dev!=os.stat(p).st_dev
assert not os.listdir(p) and (os.stat(p).st_mode & 0o777)==0o700
assert os.stat(p).st_uid==os.geteuid()
assert shutil.disk_usage(p).free > 5*(int(os.environ['ZERODUCK_PEER_MIB'])+64)*1048576
print(os.environ['ZERODUCK_PEER_MIB'])"""
        check(int(run("docker","exec",ident,"/var/lang/bin/python","-B","-c",script))==spill,"spill configuration")
    check(len(volumes)==5,"shared spill disk")
    return digest(encode(sorted(volumes)))


@contextmanager
def deployment(
    target,
    *,
    delay_ms=0,
    mib_s=0,
    retained=False,
    topology=False,
    ice=None,
    pins=(),
    storage=None,
    generate=None,
    measure_interfaces=False,
    spill=0,
    elastic=False,
    pacing=None,
    analytics=False,
):
    guard()
    disk()
    if pacing is not None:
        from capacity_host import MacPacing

        check(
            type(pacing) is MacPacing and elastic and target == "mirror" and storage == "volume",
            "Mac pacing needs a private capacity study",
        )
    if spill:
        from peer_spill import configuration
        check(target=="mirror" and not retained and not topology and
              (ice or analytics and generate), "local spill lab only")
        check(configuration(spill)["mib"]==spill and shutil.disk_usage(ROOT).free >= (24<<30)+5*(spill<<20),
              "peer volume reserve")
    check(target in ("mirror", "emulator", "r2"), "unknown target")
    check(
        not elastic
        or (
            target == "mirror"
            and not topology
            and not measure_interfaces
            and storage in (None, "volume")
            and mib_s > 0
        ),
        "isolated capacity lab only",
    )
    check(target == "mirror" or not (delay_ms or mib_s), "local model only")
    check(not retained or target == "emulator", "recovery tests are local only")
    check(not topology or target == "mirror", "link model requires a local mirror")
    check(
        not measure_interfaces or target == "mirror" and not topology,
        "interface counters require the isolated local mirror",
    )
    check(
        ice is None or (target == "mirror" and 1 <= len(ice) <= 16),
        "local Iceberg mirror only",
    )
    check(target == "mirror" or (storage is None and not pins and generate is None),
          "local mirror only")
    ice = checked_routes(ice)
    check(generate is None or (not ice and not pins and storage == "volume"),
          "direct fixture requires an empty volume route")
    if (LAB / "mirror-only").exists():
        check(target == "mirror", "internal mirror only")
        # The offline server validates range signatures structurally. Generate
        # a local, disposable signer identity without an idle AWS emulator.
        coordinator = dict(reader=(
            "[default]\naws_access_key_id=EMULATOR" + token_hex(6).upper()
            + "\naws_secret_access_key=" + token_hex(24) + "\n"
        ))
    elif target == "r2":
        coordinator = r2_config()
    else:
        coordinator = dict(
            origin=origin(worker=True),
            reader=(LAB / "emulator_credentials").read_text(),
            ca=(LAB / "ca.pem").read_text(),
        )
    cluster = lab_id()
    net = cluster + "-loop" if target == "r2" else cluster
    check(not analytics or elastic, "analytical trials use the instrumented capacity lab")
    tag, driver = capacity_images(cluster, analytics) if elastic else (build(False), build(True))
    prefix = cluster + "-" + token_hex(4)
    workers = [prefix + f"-w{i}" for i in range(4)]
    names = [*workers, prefix + "-driver"]
    tls = certificate(workers)
    token = token_hex(32)
    with ExitStack() as stack:
        volume = fixture = None
        if target == "mirror":
            stack.enter_context(mirror_volume.lease())
            if storage is None:
                storage = os.getenv("ZERODUCK_LAB_STORAGE", "volume")
            check(storage in ("volume", "bind"), "unknown mirror storage")
            fixture = dict(storage=storage)
            if storage == "volume":
                volume = mirror_volume.volume()
                fixture = mirror_volume.populate(
                    tag,
                    volume,
                    generate if generate else mirror_volume.sources(ice, pins),
                    spill,
                    pacing.wait
                    if pacing
                    else lambda: check_host(cooldown=1, wait_s=300 if elastic else 60),
                )
                if generate:
                    fixture["generated"] = True
                print("Local mirror", fixture["written"], "new objects,",
                      fixture["local_bytes"], "bytes in", round(fixture["setup_ns"]/1e9, 2),
                      "s before queries", flush=True)
            name = prefix + "-fixture"
            cert = certificate([])
            store = stack.enter_context(
                process(
                    name, tag, "mirror", net, graceful=topology or elastic, ice=ice, volume=volume
                )
            )
            check(
                store(
                    dict(
                        **cert,
                        bucket=BUCKET,
                        delay_ms=delay_ms,
                        mib_s=mib_s,
                        topology=topology,
                        meter=elastic,
                        volume=bool(volume),
                        ice=[hexword(generate.pin["run"], 16)] if generate else list(ice or {}),
                    )
                )["ready"],
                "storage not ready",
            )
            addr = run(
                "docker",
                "inspect",
                "--format",
                "{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}",
                name,
            )
            coordinator["ca"] = cert["cert"]
            coordinator["origin"] = dict(
                mode="emulator",
                bucket=BUCKET,
                authority="127.0.0.1:9297",
                ca=cert["cert"],
                route=[addr, 9297],
            )
        if elastic:
            from capacity_lab import cluster as capacity_cluster

            check(volume, "capacity lab requires a Linux volume")
            with capacity_cluster(
                names,
                net,
                tag,
                driver,
                tls,
                token,
                coordinator,
                spill,
                store,
                fixture,
                volume,
                name,
                delay_ms,
                mib_s,
            ) as pair:
                yield pair
            return
        start = monotonic_ns()
        calls = [
            stack.enter_context(process(name, tag, "worker", net, spill=spill)) for name in workers
        ]
        cfg = dict(origin=coordinator["origin"], token=token, **tls)
        with ThreadPoolExecutor(4) as threads:
            peers = list(
                threads.map(
                    lambda i: calls[i](dict(cfg, slot=i, peers=workers)), range(4)
                )
            )
            control = digest((HERE / "peer_control.py").read_bytes())
            check(
                len(peers) == 4
                and all(r["ready"] and r["peer_control"] == control for r in peers),
                "boot or column control mismatch",
            )
        call = stack.enter_context(
            process(names[-1], driver, "driver", net, retained=retained, spill=spill)
        )
        hello = call(dict(**coordinator, hosts=workers, cert=tls["cert"], token=token))
        from native import Partial

        check(hello["image"] == Partial.binary_sha, "different worker")
        boot_ns = monotonic_ns() - start
        cap = limits(names)
        if volume:
            for machine in [*names, prefix + "-fixture"]:
                mounts = json.loads(run("docker", "inspect", "--format", "{{json .Mounts}}", identity(machine)))
                mirror_volume.validate_mounts(mounts, volume, compute=machine in names)
            fixture.update(read_only=True, host_binds=0, compute_mounts=0)
        report = dict(
            target=target,
            boot_ns=boot_ns,
            driver_ns=hello["boot_ns"],
            before=cap,
            host_start=host_sample(),
            peer_control=control,
            delay_ms=delay_ms,
            mib_s=mib_s,
        )
        if fixture:
            report["mirror"] = fixture
        if spill:
            report["spill_mib"]=spill
            report["spill_volumes"]=spill_status(names,spill)
        if topology:
            hosts = [
                run(
                    "docker",
                    "inspect",
                    "--format",
                    "{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}",
                    identity(n),
                )
                for n in names
            ]

            def switch(links):
                return store(dict(hosts=hosts, links=links))

            yield call, report, switch
        else:
            if measure_interfaces:
                call = metered(call, [*names, prefix + "-fixture"], spill=bool(spill))
            yield call, report
        if spill:
            check(spill_status(names,spill)==report["spill_volumes"],"changed spill volumes")
            probe = ("import struct; print(*struct.unpack('<5Q',"
                     "open('/tmp/study-ram','rb').read()))")
            report["memory_samples"] = [
                dict(zip(("samples","anon","file","dirty","shmem"), map(int,run(
                     "docker","exec",identity(n),"/var/lang/bin/python","-B","-c",probe).split()),strict=True))
                for n in names
            ]
        report["host_end"] = host_sample()
        report["after"] = limits(names)
        check(report["before"] == report["after"], "container change or OOM during trial")
        report["peak_kib"] = [
            int(run("docker", "exec", identity(n), "cat", "/sys/fs/cgroup/memory.peak")) // 1024
            for n in names
        ]
