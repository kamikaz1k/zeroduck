"""Exercise short byte-key queues and zero-reference runs at page boundaries."""
import pyarrow as pa
import pyarrow.parquet as pq


def batch_keys(out, check):
    sizes = (1, 7, 8, 9, 15, 16, 17, 31, 32, 33, 44, 45, 127)
    keys = [chr(65+i) + 'x' * (sizes[i % len(sizes)]-1) for i in range(33)]
    schema = pa.schema([('s', pa.string()), ('u', pa.int64()),
                        ('dense', pa.int64()), ('v', pa.int64())])
    values = [None, 0, -1, -2**63, 2**63-1, 2**32]
    files = []
    for style in range(4):
        name = f'batch-keys-{style}'
        files.append(name)
        with pq.ParquetWriter(out/(name+'.parquet'), schema, use_dictionary=bool(style & 1),
                              data_page_version='2.0' if style & 2 else '1.0',
                              compression='snappy' if style in (1, 2) else 'none',
                              write_page_checksum=True) as writer:
            for n in range(34):
                # Every number of accepted keys up to two full batches + 1.
                # Include zero to eight rejected values before, inside and after.
                zero = ('', 0, 0, 0)
                rejected = (None, None, 7, None) if style & 2 and n % 2 else zero
                rows = [zero] * (n % 9 + 1)
                uid = {1: -2**63, 2: 2**63-1, 3: 0}.get(n, n)
                order = list(range(n))
                if style in (1, 3):
                    order.reverse()
                for i in order:
                    if i == n // 2:
                        rows.extend([rejected] * ((n+3) % 9))
                    rows.append((keys[i], None if i == 32 else uid, uid, values[i % len(values)]))
                rows.extend([zero] * ((n+5) % 9))
                writer.write_table(pa.Table.from_arrays(list(zip(*rows)), schema=schema))
    # Unique group frequencies from 33 down to 1, and unique distinct counts
    # including a group where no non-null measure exists. File repeats affect
    # frequency but cannot change distinct counts.
    for paths in files + [' '.join(files + files[:2])]:
        for sched in ('', '+', '^'):
            for measure, mode in (('u', '#d'), ('dense', '#d64'), ('v', '#c64'),
                                  ('*', '#'), ('dense', '#10'), ('%', '@')):
                options = {} if measure == '%' else dict(prefix='--by s', group='s', binary=True)
                check(paths, 's', 'ne', ':', measure, sched+mode, "s<>''", **options)
    for sched in ('', '+', '^'):
        check(' '.join(files), 's', 'ne', ':', 'u', sched+'#d8:64', "s<>''",
              prefix='--by s', group='s', binary=True)
