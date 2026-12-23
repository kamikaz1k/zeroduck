"""Holdouts for composite lookup, including ordinary low-valued integers."""
from pathlib import Path
import hashlib
import random

import pyarrow as pa
import pyarrow.parquet as pq


def build(root):
    root.mkdir(exist_ok=True, parents=True)
    for layout, groups in (('dense', 97), ('low', 511), ('high', 161),
                           ('both', 13), ('many', 100003), ('long', 257)):
        for part in range(8):
            rng = random.Random(8701 + part)
            rows = []
            for j in range(65536):
                r = j + part*65536
                group = r % groups
                # Each case exercises the same two logical columns.
                # Levels, ordering, text length and integer dispersion vary.
                key = b'city'+group.to_bytes(3, 'big')
                if layout == 'long':
                    key = b'/records/locations/current/'*3 + key
                v = r % 50021 - 25010
                if layout == 'high':
                    v *= 1 << 32
                if layout == 'both':
                    v *= (1 << 32) + 1
                if layout == 'dense':
                    v = r // 271 % 67 - 33
                if layout == 'many':
                    v = rng.randrange(-2**63, 2**63)
                if j % 317 == 0:
                    v = None
                if r % 199 == 0:
                    key = None if j & 1 else b''
                rows.append((key, v))
            # All ten cutoff entries have unique counts above any other group.
            for rank in range(10):
                rows.extend([(b'peak' + bytes([rank]), -rank)] * (177 + rank))
            rng.shuffle(rows)
            table = pa.table(dict(zip(('s', 'n'), zip(*rows))))
            dest = root / f'{layout}-{part}.parquet'
            pq.write_table(table, dest, compression='snappy' if part % 2 else 'NONE',
                           use_dictionary=part % 4 < 2, data_page_version='2.0' if part < 4 else '1.0',
                           row_group_size=16381, write_batch_size=1021, write_page_checksum=True)
            assert pq.read_table(dest, page_checksum_verification=True).equals(table)
            print(hashlib.sha256(dest.read_bytes()).hexdigest(), ' ' + dest.name)


if __name__ == '__main__':
    build(Path('.build/vm-input/mix-holdout'))
