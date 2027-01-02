"""Model the join's compact linear-probing table. No query timers or CPU counters."""
import argparse
from collections import Counter
import json
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"single_node"))
from cases import file_hash, require
from controls import PIN, TARGET
from fixtures import K, N, remap

MASK = 2**18-1
OUT = TARGET/"spacing/buckets.json"


def bucket(key):
    # engine/join-by.hex 1990s and 4690s. The measured keys are positive.
    x = (key ^ (key << 2)) & (2**64-1)
    return (x ^ (x >> 8)) & MASK


def model(keys,counts,index=bucket):
    require(len(set(keys))==len(keys),"control map changes equality")
    table=bytearray(MASK+1)
    starts=Counter()
    total=worst=0
    for i,key in enumerate(keys):
        slot = first = index(key)
        while table[slot]:
            slot=(slot+1)&MASK
        if i<K:
            table[slot]=1
            starts[first]+=1
        steps=((slot-first)&MASK)+1
        worst=max(worst,steps)
        total+=counts[i]*steps
    return dict(starts=len(starts),max_bucket=max(starts.values()),
                mean_steps=round(total/sum(counts.values()),3),max_steps=worst)


def build(index=bucket, image=PIN):
    # The synthetic fixture draws on logical keys, including misses but
    # omitting the NULLs. One *hypothetical full-table search* per fact.
    facts=np.random.default_rng(78421).integers(0,K+3001,size=N)
    counts=Counter(facts[np.arange(N)%71!=0].tolist())
    mixed=np.random.default_rng(56571).choice(2**32,K+3001,replace=False).tolist()
    layouts=json.loads((Path(__file__).parent/"spacing.json").read_text())["layouts"]
    result={}
    for name in layouts:
        kind=name.split("-")[0]
        if kind in ("dense","span131072"):
            # Both qualify for the range/lookup fast paths.
            continue
        keys=(mixed if kind=="random" else sorted(mixed) if kind=="sorted"
              else [remap(i,kind) for i in range(K+3001)])
        result[name]=model(keys,counts,index)
    return dict(image=image,keys=K,buckets=MASK+1,non_null_fact_rows=sum(counts.values()),layouts=result)


def confirm(image):
    require(file_hash(image)==PIN,"different reader")
    # Confirm the XOR/shift, mask, bucket increment and wrapping words at
    # their byte offsets in the exact ELF. This local check is separate
    # from the portable offline report and from whole-reader verification.
    b=image.read_bytes()
    words=bytes.fromhex("210801ca 212041ca 21444092")
    for off in (66212,71752):
        require(b[off:off+12]==words,"join bucket selection changed")
    require(b[66328:66344]==bytes.fromhex("21000191 23001ecb 635c4092 c103038b"),"private wrap")
    require(bytes.fromhex("42400091 430011cb 63544092 2202038b") in b[71752:],"compact wrap")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--image",type=Path,help="Optional local packed ELF for instruction checks")
    p.add_argument("--sparse",action="store_true",help="Model the shared sparse lookup in the new reader")
    p.add_argument("--write",action="store_true")
    a=p.parse_args()
    if a.sparse:
        sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"tests/sql"))
        from sparse_layout import SPARSE, bucket as sparse_bucket, verify
        if a.image:
            verify(a.image)
        out=build(sparse_bucket,SPARSE)
        OUT=TARGET.parent/"sparse/buckets.json"
    else:
        if a.image:
            confirm(a.image)
        out=build()
    if a.write:
        OUT.write_text(json.dumps(out,indent=2)+"\n")
    require(json.loads(OUT.read_text())==out, "stale bucket model")
    print("Verified",len(out["layouts"]),"wide join layouts",out["image"][:12])
