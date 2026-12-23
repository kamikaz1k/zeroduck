"""Detect omitted, repeated and misattributed row groups under parallel scans."""
from pathlib import Path
import pyarrow as pa
import pyarrow.parquet as pq
from metadata_order import Footer


def generate(root):
    root.mkdir(parents=True, exist_ok=True)
    for shard, (groups, width) in enumerate([
            (1, 19), (2, 61), (14, 81), (15, 157), (16, 2309),
            (17, 1067), (37, 311), (61, 4021), (97, 473)]):
        n = groups * width - width // 3
        values = {
            'g': pa.array([shard * 1000 + i // width for i in range(n)], pa.int32()),
            'a': pa.array([None if i % 17 == 0 else (i + 1) * (shard + 1) - 193
                           for i in range(n)], pa.int64()),
            'b': pa.array([None if i % 23 == 0 else (i % 97) - 45 for i in range(n)], pa.int32()),
            's': [None if i % 31 == 0 else '' if i % 29 == 0 else
                  'x' * (i % 24) + chr(65 + i % 7) + 'y' * (i % 5) for i in range(n)],
        }
        order = ('gabs', 'sabg', 'bsga')[shard % 3]
        path = root / f'balance-{shard}.parquet'
        pq.write_table(pa.table({key: values[key] for key in order}), path,
                       compression='NONE' if shard % 3 == 2 else 'SNAPPY',
                       row_group_size=width, data_page_size=4096, write_batch_size=79,
                       use_dictionary=shard % 3 != 1, data_page_version=('1.0', '2.0')[shard % 2],
                       dictionary_pagesize_limit=2048, write_page_checksum=True)
        assert pq.ParquetFile(path).num_row_groups == groups

    # Damage a late measure page, leaving its footer and first groups readable.
    path = root / 'balance-7.parquet'
    pg = pq.ParquetFile(path)
    col = pg.metadata.row_group(57).column(pg.schema.names.index('a'))
    data = bytearray(path.read_bytes())
    cursor = Footer(data, set())
    cursor.i = col.data_page_offset
    cursor.value(12, ())
    data[cursor.i + 2] ^= 1
    (root / 'balance-damaged.parquet').write_bytes(data)


def balance(out, check):
    generate(out)
    for ids in ('70', '034271', '71200000', '00000007684375001',
                '00000000000010372001700006747'):
        paths = ' '.join('balance-' + i for i in ids)
        for mode in ('+', '^'):
            # Every group has its own key. A matching global count alone
            # could conceal an omitted group offset by an extra group.
            check(paths, 'g', 'nn', 0, 'a', mode + '#', 'true')
            check(paths, 'g', 'ge', 3000, 'a', mode + '@', '$ >= 3000', prefix='--also b')
            check(paths, 'g', 'lt', 4008, '*', mode + '@', '$ < 4008 AND b > 2',
                  prefix='--and b gt 2')
            check(paths, 'a', 'nn', 0, '%', mode + '@', '$ IS NOT NULL')
            check(paths, 's', 'ne', ':', '%', mode + '@', "s<>''")
            check(paths, 's', 'ne', ':', '*', mode + '#', "s<>''",
                  prefix='--by s', group='s', binary=True)
            check(paths + ' balance-damaged', 'g', 'nn', 0, 'a', mode + '@')


if __name__ == '__main__':
    generate(Path('.build/runtime-bin/balance'))
