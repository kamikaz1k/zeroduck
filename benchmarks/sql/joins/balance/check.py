"""Pin the engines, worker-count edits and exact marker bytes used for CPU traces."""
from hashlib import sha256
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
HEAD = 61104
LIMIT = HEAD + 5368*4
SOURCES = ROOT/"benchmarks/results/sql-join-profile/readers.txt"


def audit(src, out):
    expected = {name:digest for digest,name,_ in (line.split() for line in SOURCES.read_text().splitlines())}
    reference = (src/"files-time").read_bytes()
    assert sha256(reference).hexdigest() == expected["files-time"]
    probe = {24,96,104,*(HEAD+4*k for k in (1512,2513,2587))}
    for engine in ("files","files-codec","groups-codec","buffered-policy"):
        original = (src/engine).read_bytes()
        assert sha256(original).hexdigest()==expected[engine] and len(original)==LIMIT
        for width in (8,4):
            stem = f"{engine}-{width}"
            for suffix in ("","-time"):
                name = stem+suffix
                raw = (out/name).read_bytes()
                assert raw==bytes.fromhex(" ".join(line.partition(";")[0] for line in
                                        (out/(name+".hex")).read_text().splitlines()))
                assert len(raw)==(len(reference) if suffix else LIMIT)
                allowed = (probe if suffix else set()) | ({HEAD+4428*4} if width==4 else set())
                actual = {i for i in range(0,LIMIT,4) if raw[i:i+4]!=original[i:i+4]}
                assert actual==allowed
                assert raw[HEAD+4428*4:HEAD+4429*4].hex()==("890080d2" if width==4 else "090180d2")
                if suffix:
                    assert all(raw[i:i+4]==reference[i:i+4] for i in probe)
                    assert raw[LIMIT:]==reference[LIMIT:]
                print(sha256(raw).hexdigest(),name,len(raw))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    audit(*map(Path,sys.argv[1:]))
