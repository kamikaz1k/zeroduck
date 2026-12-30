"""Publish only synthetic fixtures to the disposable, loopback AWS Emulator."""

import json
from secrets import token_hex

from botocore.exceptions import ClientError
from endpoints import signer
from fixtures import snapshot
from lab import BUCKET, LAB, config
from r2_pages import Blob, Local, check, read_ticket, write_ticket
from ranged import Origin


class Publisher(Local):
    def __init__(self, folder):
        super().__init__(folder)
        cfg = config()
        self.origin = Origin(cfg["origin"])
        check(self.origin.emulator and self.origin.bucket == BUCKET, "lab bucket required")
        self.client = signer(cfg)
        self.mode = "emulator"
        self.run = token_hex(8)
        try:
            self.client.create_bucket(Bucket=BUCKET)
        except ClientError as e:
            if e.response["Error"]["Code"] != "BucketAlreadyOwnedByYou":
                raise

    def put(self, raw, kind="index"):
        obj = super().put(raw, kind)
        key = self.origin.target(self.run, kind, obj)[len(BUCKET) + 2 :]
        tag = self.client.put_object(Bucket=BUCKET, Key=key, Body=raw)["ETag"]
        return Blob(obj.sha, obj.size, tag)


def inputs(name):
    folder = LAB / name
    return read_ticket(folder / "ticket"), json.loads((folder / "reference.json").read_bytes())[
        "cases"
    ]


def small():
    for version in (1, 2):
        name = f"pin{version}"
        out = LAB / name
        if (out / "ticket").exists():
            continue
        pub = Publisher(LAB / (name + "-objects"))
        snapshot(out, version, sink=pub)
        pin = read_ticket(out / "pin")
        write_ticket(out / "ticket", dict(pin, run=pub.run))


def extra():
    from distinct import build
    from model import generate

    for name in ("repeated", "million"):
        out = LAB / name
        if (out / "ticket").exists():
            continue
        out.mkdir(exist_ok=True)
        pub = Publisher(LAB / (name + "-objects"))
        if name == "repeated":
            generate(pub, out, 128, 32, 8)
        else:
            build(pub, out, 16, width=65536)
        write_ticket(out / "ticket", dict(read_ticket(out / "pin"), run=pub.run))


def directory(width=2048):
    from model import N_PB, generate

    check(width in (2048, 512, 128), "study page size")
    name = "directory" if width == 2048 else f"directory-{width}"
    dest = LAB / name
    if (dest / "ticket").exists():
        return
    dest.mkdir(exist_ok=True)
    pub = Publisher(LAB / (name + "-objects"))
    generate(pub, dest, N_PB, width, 128)
    write_ticket(dest / "ticket", dict(read_ticket(dest / "pin"), run=pub.run))


if __name__ == "__main__":
    small()
    extra()
