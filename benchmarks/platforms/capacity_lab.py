"""Host-only membership controller for the isolated Linux study.

Kubernetes can own process lifetimes. The benchmark uses separate containers,
a private pipe and identical admission boundaries in each matched pair.
"""

import json
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack, contextmanager
from pathlib import Path
from time import monotonic_ns as clock
from time import sleep

import mirror_volume
from direct_lab import block_io, bridge_bytes, host_sample, identity, process
from lab import run
from native import Partial
from r2_pages import MIB, check, digest, hexword

HERE = Path(__file__).resolve().parent
SAMPLE = {"measure": True}


def compute_limit():
    return dict(
        cpu=1,
        ram=256 * MIB,
        swap=0,
        tmp=340 * MIB,
        oom=0,
        control=digest((HERE.parent / "scatter/duck_control.py").read_bytes()),
    )


def delta(before, after, expected=None):
    a, b = (bridge_bytes(m["interfaces"]) for m in (before, after))
    d = dict(rx=b[0] - a[0], tx=b[1] - a[1])
    if expected:
        check(before["limit"] == after["limit"] == expected, "changed cgroup or worker")
        d.update(peak_kib=after["peak_kib"], cpu_us=after["cpu_us"] - before["cpu_us"])
        if "io" in before:
            check(before["part"] == after["part"], "changed spill device")
            (r, w), (rr, ww) = (block_io(m["io"], m["part"]) for m in (before, after))
            d.update(read=rr - r, written=ww - w)
    check(min(d.values()) >= 0, "counter decreased")
    return d


@contextmanager
def cluster(
    names, net, tag, driver, tls, token, cfg, spill, store, fixture, volume, mirror, delay_ms, mib_s
):
    start = clock()
    workers, driver_name = names[:4], names[4]
    limit = compute_limit()
    peer = digest((HERE / "peer_control.py").read_bytes())
    report = dict(
        target="mirror",
        cap=limit,
        delay_ms=delay_ms,
        mib_s=mib_s,
        spill_mib=spill,
        host_start=host_sample(),
        mirror=fixture,
        peer_control=peer,
    )
    report["images"] = [hexword(image.rsplit(":", 1)[1], 16) for image in (tag, driver)]
    slots = {}
    disks = set()

    def inspect(name, compute=True):
        mounts = json.loads(
            run("docker", "inspect", "--format", "{{json .Mounts}}", identity(name))
        )
        mirror_volume.validate_mounts(mounts, volume, compute=compute)
        if compute and spill:
            (vol,) = [m for m in mounts if m["Destination"] == "/retained"]
            check(
                vol["Type"] == "volume" and vol["Driver"] == "local" and vol["RW"],
                "private temporary volume required",
            )
            check(vol["Name"] not in disks, "reused local disk")
            disks.add(vol["Name"])

    def launch(i, delay=0):
        begin = clock()
        if delay:
            sleep(delay / 1000)
        with ExitStack() as stack:
            call = stack.enter_context(
                process(workers[i], tag, "worker", net, spill=spill, graceful=True)
            )
            boot = call(
                dict(origin=cfg["origin"], slot=i, peers=workers, token=token, elastic=True, **tls)
            )
            check(boot["ready"] and boot["peer_control"] == peer, "wrong worker code")
            instance = hexword(boot["instance"], 16)
            first = call(SAMPLE)
            check(first["limit"] == limit, "wrong worker resources")
            inspect(workers[i])
            slots[i] = dict(
                call=call,
                instance=instance,
                start=begin,
                boot_ns=clock() - begin,
                initial=first,
                stack=stack.pop_all(),
            )

    def stop(i):
        node = slots[i]
        node["stack"].close()
        del slots[i]
        return clock()

    def adjust(width):
        changes = set(range(width)) ^ set(slots)
        list(pool.map(lambda i: stop(i) if i in slots else launch(i), sorted(changes)))
        check(set(slots) == set(range(width)), "wrong deployment size")

    def trial(request, *, exercise, timeout=180):
        cold = exercise["cold"]
        resident = 1 if cold else 4
        adjust(resident)
        sampling = request.get("action") == "analytics" and request.get("profile")
        if sampling:
            check(not cold, "profile requires fixed workers")
            for worker in slots.values():
                check(worker["call"]({"profile": True}) == {"sampling": True}, "missing meter")
        before = {i: v["call"](SAMPLE) for i, v in slots.items()}
        fixture_before = store(SAMPLE)
        check(not fixture_before["totals"] and not fixture_before["non_get"],
              "unattributed storage requests")
        instance = {str(i): v["instance"] for i, v in slots.items()}
        check(len(set(instance.values())) == resident, "duplicate process identity")
        spec = dict(exercise, workers=instance)
        starting, stopping, shutdown = {}, {}, {}
        nodes = {}
        cost = dict()
        issued = clock()

        def event(cmd):
            op = cmd["op"]
            if op == "launch":
                check(cold and not starting, "unexpected scale up")
                cost["start_ns"] = clock() - issued
                for i in (1, 2, 3):
                    starting[i] = pool.submit(launch, i, spec.get("slow_ms", 0))
            elif op == "admit":
                check(cold and len(starting) == 3, "missing launch")
                cost["polls"] = cost.get("polls", 0) + 1
                pending = not all(f.done() for f in starting.values())
                if pending and cmd["completed"] < 52:
                    return {"ok": True}
                cost["join_at"] = cmd["completed"]
                blocked = clock()
                for i, f in starting.items():
                    f.result()
                    before[i] = slots[i]["initial"]
                cost["barrier_ns"] = clock() - blocked if pending else 0
                cost["boot_ns"] = [slots[i]["boot_ns"] for i in (1, 2, 3)]
                cost["admitted_ns"] = clock() - issued
                return dict(ok=True, workers={str(i): slots[i]["instance"] for i in (1, 2, 3)})
            elif op == "stop":
                check(
                    cold
                    and not stopping
                    and cmd["released"] == {str(i): slots[i]["instance"] for i in (1, 2, 3)},
                    "missing matching retirement receipt",
                )
                cost["stop_ns"] = clock() - issued
                for i in (1, 2, 3):
                    nodes[i] = delta(before[i], slots[i]["call"](SAMPLE), limit)
                    shutdown[i] = slots[i]["start"]
                    stopping[i] = pool.submit(stop, i)
            elif op == "loss":
                check(
                    not cold
                    and spill
                    and spec.get("loss")
                    and cmd["slot"] == 3
                    and cmd["instance"] == slots[3]["instance"],
                    "wrong loss target",
                )
                # Only this lab's disposable non-owner process. Collect
                # counters before SIGKILL since Docker removes the cgroup.
                ident = identity(workers[3])
                nodes[3] = delta(before[3], slots[3]["call"](SAMPLE), limit)
                check(
                    run("docker", "kill", "--signal=KILL", ident) == ident,
                    "could not confirm private reader loss",
                )
                cost["loss_ns"] = stop(3) - issued
            else:
                raise ValueError("unknown host action")
            return {"ok": True}

        r = call(dict(request, exercise=spec), timeout=timeout, event=event)
        end = clock()
        cost["query_ns"] = end - issued
        if cold:
            check(len(stopping) == 3, "retired workers not released")
            finished = {i: f.result() for i, f in stopping.items()}
            cost["stopped_ns"] = [finished[i] - issued for i in (1, 2, 3)]
            cost["worker_ns"] = end - issued + sum(t - shutdown[i] for i, t in finished.items())
        else:
            cost["worker_ns"] = resident * (end - issued)
            if exercise.get("loss"):
                cost["worker_ns"] -= (end - issued) - cost["loss_ns"]
        for i, v in slots.items():
            nodes[i] = delta(before[i], v["call"](SAMPLE), limit)
        fixture_after = store(SAMPLE)
        check(sorted(nodes) == list(range(4)), "missing worker counters")
        r["deployment"] = cost
        r["meters"] = [nodes[i] for i in range(4)] + [
            delta(*r.pop("samples"), limit),
            delta(fixture_before, fixture_after),
        ]
        r["storage"] = {k: fixture_after[k] for k in ("totals", "ranges")}
        check(not fixture_after["non_get"], "unexpected object method")
        if request.get("action") == "analytics":
            r["object_writes"] = fixture_after["non_get"]
        if sampling:
            from qa_profile import totals

            traces = [slots[i]["call"]({"profile": False}) for i in range(4)]
            r["profile"] = totals([*traces, r.pop("trace")])
        return r

    with ExitStack() as root:

        def close():
            for i in list(slots):
                stop(i)

        root.callback(close)
        pool = root.enter_context(ThreadPoolExecutor(4))
        inspect(mirror, False)
        adjust(1)
        call = root.enter_context(process(driver_name, driver, "driver", net, spill=spill))
        hello = call(
            dict(
                **cfg, hosts=workers, cert=tls["cert"], token=token, elastic=True, link_mib_s=mib_s
            )
        )
        check(hello["image"] == Partial.binary_sha, "wrong coordinator")
        inspect(driver_name)
        report.update(boot_ns=clock() - start, driver_ns=hello["boot_ns"])
        fixture.update(read_only=True, host_binds=0, compute_mounts=0)
        yield trial, report
    report["host_end"] = host_sample()
