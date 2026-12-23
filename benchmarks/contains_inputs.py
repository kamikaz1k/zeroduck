"""Synthetic substring probes with no URL content or query-specific constants."""
from pathlib import Path
import hashlib
import random

import pyarrow as pa
import pyarrow.parquet as pq


def generate(root):
    root.mkdir(parents=True, exist_ok=True)
    for style in ('alternating', 'labels', 'short'):
        for shard in range(8):
            rng = random.Random(59002 + shard)
            rows = []
            for row in range(65536):
                # Several valid starts per row. For some strings only the last
                # possible start can match. Others share a long failing prefix.
                i = rng.randrange(5)
                n = rng.randrange(17, 192)
                if style == 'alternating':
                    value = 'ab' * n + ('a', 'aba', 'aa', 'abac', 'b')[i]
                elif style == 'labels':
                    prefix = ('state open ', 'status pending ', 'issue cleared ',
                              'priority 2 ', 'task queued ')[i]
                    end = ('あい', 'réussi', 'просмотр', 'done', 'state')[row % 5]
                    value = prefix + (f'id={row:08x} ' + 'pending '*27)[:n] + end
                else:
                    value = ('abacabac' * 12)[:rng.randrange(67)]
                rows.append(None if shard % 3 == 1 and row % 37 == 0 else value)
            table = pa.table({'s': rows})
            name = root / f'{style}-{shard}.parquet'
            pq.write_table(table, name, row_group_size=32768,
                           compression='SNAPPY' if shard % 2 else 'NONE',
                           use_dictionary=shard in (2, 5), write_page_checksum=True,
                           data_page_version='2.0' if shard >= 4 else '1.0')
            assert pq.read_table(name, page_checksum_verification=True).equals(table)
            print(hashlib.sha256(name.read_bytes()).hexdigest(), ' '+name.name)


if __name__ == '__main__':
    generate(Path('.build/vm-input/substrings'))
