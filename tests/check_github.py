"""Verify pinned fixtures, cache isolation and offline behavior without network by default."""
from hashlib import sha256
from pathlib import Path
from shutil import copyfile
import argparse
import os
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true")
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError("Enable Python assertions")
    catalog = ROOT / "examples/github-blobs.txt"
    records = [line.split() for line in catalog.read_text().splitlines() if line and not line.startswith("#")]
    assert len({r[0] for r in records}) == len(records)
    assert {"orders", "orders-a", "orders-b", "sample"} <= {r[0] for r in records}
    with tempfile.TemporaryDirectory() as name:
        tmp = Path(name)
        (tmp / "examples").mkdir()
        script = tmp / "examples/github.sh"
        copyfile(ROOT / "examples/github.sh", script)
        copyfile(catalog, script.with_name(catalog.name))
        env = os.environ.copy()
        env.pop("ZERODUCK_OFFLINE", None)
        if not args.live:
            # A mock endpoint serves the known content, never touching the network.
            stub = tmp / "gh"
            stub.write_text("""#!/bin/bash
set -eu
if [[ $1 == auth ]]; then
  [[ $2 == status && $3 == --hostname && $4 == github.com && $TEST_LOGIN == yes ]]
  exit
fi
[[ $TEST_LOGIN == yes && $1 == api && $6 == "$ENDPOINT" ]]
cat "$TEST_BLOB"
""")
            stub.chmod(0o700)
            public = tmp / "curl"
            public.write_text("""#!/bin/bash
set -eu
[[ $TEST_LOGIN == no && $3 == =https && $5 == =https ]]
[[ $7 == 'Accept: application/vnd.github.raw+json' ]]
[[ $8 == "https://api.github.com/$ENDPOINT" && $9 == -o ]]
cat "$TEST_BLOB" > "${10}"
""")
            public.chmod(0o700)
            env["TEST_LOGIN"] = "yes"
            env["PATH"] = str(tmp) + os.pathsep + env["PATH"]

        def fetch(alias, offline=False, ok=True):
            result = subprocess.run(["bash", script, "github:" + alias], capture_output=True,
                                    timeout=60, text=True, env=dict(env, ZERODUCK_OFFLINE=str(int(offline))))
            assert (result.returncode == 0) == ok, result
            if ok:
                return Path(result.stdout.strip())
            assert not result.stdout, result

        fetch("../unlisted", ok=False)
        for alias, repo, blob, digest, size, path in records:
            source = ROOT / path
            content = source.read_bytes()
            assert len(content) == int(size) and sha256(content).hexdigest() == digest
            assert subprocess.check_output(["git", "hash-object", source], text=True).strip() == blob
            env["ENDPOINT"] = f"repos/{repo}/git/blobs/{blob}"
            env["TEST_BLOB"] = str(source)
            fetch(alias, offline=True, ok=False)
            cache = fetch(alias)
            assert cache == tmp / ".build/github" / (digest + ".parquet")
            assert cache.read_bytes() == content
            assert fetch(alias, offline=True) == cache
            cache.write_bytes(bytes([content[0] ^ 1]) + content[1:])
            fetch(alias, offline=True, ok=False)
            if not args.live:
                # Exercise the public path with gh installed and signed out.
                env["TEST_LOGIN"] = "no"
                wrong = tmp / "bad.parquet"
                wrong.write_bytes(cache.read_bytes())
                env["TEST_BLOB"] = str(wrong)
                fetch(alias, ok=False)
                assert not list(cache.parent.glob("download.*"))
                env["TEST_BLOB"] = str(source)
                assert fetch(alias).read_bytes() == content
                env["TEST_LOGIN"] = "yes"
        print(f"{len(records)} GitHub blobs verified. Offline hits, misses and equal-size corruption checked.")


if __name__ == "__main__":
    main()
