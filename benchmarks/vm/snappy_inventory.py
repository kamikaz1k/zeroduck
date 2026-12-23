"""Describe Snappy command boundaries offline. No part of the reader uses this."""
from collections import Counter
import csv
from pathlib import Path
import sys
import pyarrow.parquet as pq
from page_rows import Footer


def commands(data):
    p = Footer(data, set())
    n = p.number()
    produced = 0
    while p.i < len(data):
        tag = p.byte()
        t, k = tag & 3, tag >> 2
        if t:
            size = 1 << (t-1)
            distance = int.from_bytes(data[p.i:p.i+size], "little")
            p.i += size
            if t == 1:
                distance |= (k >> 3) << 8
                length = (k & 7) + 4
            else:
                length = k + 1
            assert 0 < distance <= produced
        else:
            if k >= 60:
                size = k - 59
                k = int.from_bytes(data[p.i:p.i+size], "little")
                p.i += size
            length = k + 1
            p.i += length
            distance = 0
        produced += length
        yield t, length, distance
    assert produced == n and p.i == len(data)


def bodies(root, name, budget):
    for path in sorted(Path('.build/real', root).glob('*.parquet'))[:4]:
        meta = pq.ParquetFile(path)
        col = meta.metadata.row_group(0).column(meta.schema.names.index(name))
        assert col.compression == 'SNAPPY'
        with path.open('rb') as f:
            f.seek(col.dictionary_page_offset or col.data_page_offset)
            raw = f.read(col.total_compressed_size)
        p = Footer(raw, set())
        while p.i < len(raw):
            start = p.i
            header = []
            for _ in range(3):
                assert p.byte() == 0x15
                header.append(p.number()//2)
            p.i = start
            p.value(12, ())
            assert header[0] in (0, 2)
            size = header[2]
            yield raw[p.i:p.i+size]
            p.i += size
            budget -= size
            if budget <= 0:
                return


def sample(root, name, budget=2**20):
    c = Counter()
    for payload in bodies(root, name, budget):
        literal = False
        for t, length, distance in commands(payload):
            c['commands'] += 1
            c['output'] += length
            c[('literal','one','two','four')[t]] += 1
            c['short8'] += length <= 8
            c['short16'] += length <= 16
            c['short32'] += length <= 32
            c['overlap'] += 0 < distance < length
            c['near64'] += 0 < distance < 64
            c['near16'] += 0 < distance < 16
            c['literal_copy16'] += 2*(literal and t in (1,2) and length <= min(distance,16))
            c['literal_copy8'] += 2*(literal and t in (1,2) and length <= min(distance,8))
            literal = not t and length <= 16
    return c


if __name__ == '__main__':
    out = csv.writer(sys.stdout, lineterminator='\n')
    cols = 'commands output literal one two four short8 short16 short32 overlap near64 near16 literal_copy16 literal_copy8'.split()
    out.writerow(['path','column',*cols])
    for root,names in [('sf10/balanced','quantity cents'),('hits','URL Title SearchPhrase UserID'),
                       ('projected-snappy','URL Title'),('yellow_narrow','PULocationID cents'),
                       ('hits_narrow','RegionID width_px')]:
        for name in names.split():
            results = sample(root, name)
            out.writerow([root,name,*(results[k] for k in cols)])
