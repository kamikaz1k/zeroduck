"""Offline run statistics for the original ClickBench V1 Parquet columns."""
from collections import Counter
from pathlib import Path
import csv
import sys

import pyarrow as pa
import pyarrow.parquet as pq

from measure_pages import header


def integer(buf, pos):
    value = 0
    for shift in range(0, 63, 7):
        b = buf[pos]
        pos += 1
        value |= (b & 127) << shift
        if b < 128:
            return value, pos
    raise ValueError('oversized run')


def inspect(buf, logical, stats):
    width, pos = buf[0], 1
    assert 0 < width <= 24
    stats[f'width_{width}'] += logical
    while logical:
        n, pos = integer(buf, pos)
        count = n >> 1
        assert count
        if n & 1:
            assert count*8 <= logical+7
            pos += width * count
            used = min(count*8, logical)
            stats['packed'] += used
            stats['packed_runs'] += 1
            if count*width < 16:
                stats['packed_under_16B'] += used
        else:
            assert count <= logical
            pos += (width+7)//8
            used = count
            stats['repeated'] += used
            stats['repeat_runs'] += 1
            if count >= 128:
                stats['repeat_128'] += used
            if count >= 1024:
                stats['repeat_1024'] += used
        logical -= used
        assert pos <= len(buf)
    assert pos == len(buf)


def profile(paths, keys):
    codec = pa.Codec('snappy')
    counts = {key: Counter() for key in keys}
    for path in paths:
        src = pq.ParquetFile(path)
        with path.open('rb') as f:
            for key in keys:
                stats = counts[key]
                col = src.schema.names.index(key)
                assert src.schema.column(col).max_definition_level == 1
                for index in range(src.num_row_groups):
                    chunk = src.metadata.row_group(index).column(col)
                    assert chunk.compression == 'SNAPPY'
                    remaining = chunk.num_values
                    stats['rows'] += remaining
                    f.seek(chunk.data_page_offset)
                    while remaining:
                        page = header(f)
                        assert page[1] == 0
                        meta = page[5]
                        n = meta[1]
                        assert 0 < n <= remaining
                        remaining -= n
                        if meta[2] == 0:
                            f.seek(page[3], 1)
                            stats['plain'] += n
                            continue
                        assert meta[2] in (2, 8) and meta[3] == 3
                        nulls = meta[5][3]
                        body = codec.decompress(f.read(page[3]), decompressed_size=page[2],
                                                asbytes=True)
                        start = 4 + int.from_bytes(body[:4], 'little')
                        assert start <= len(body) and 0 <= nulls <= n
                        stats['id_pages'] += 1
                        stats['id_bytes'] += len(body)-start
                        stats['id_nulls'] += nulls
                        if not nulls:
                            stats['id_all_defined'] += n
                        if n != nulls:
                            inspect(memoryview(body)[start:], n-nulls, stats)
    fields = ['rows','plain','id_pages','id_bytes','id_nulls','id_all_defined','repeated',
              'repeat_runs','repeat_128','repeat_1024','packed','packed_runs','packed_under_16B']
    out = csv.writer(sys.stdout, lineterminator='\n')
    out.writerow(['column','files',*fields,'bit_width:rows'])
    for key, stats in counts.items():
        assert stats['plain']+stats['id_nulls']+stats['repeated']+stats['packed']==stats['rows']
        widths = ' '.join(f'{i}:{stats[f"width_{i}"]}' for i in range(1,25) if stats[f'width_{i}'])
        out.writerow([key,len(paths),*(stats[k] for k in fields),widths])


if __name__ == '__main__':
    paths = [Path(f'.build/real/hits/{i}.parquet') for i in range(int(sys.argv[1]) if len(sys.argv)>1 else 100)]
    profile(paths,['MobilePhoneModel','SearchPhrase','RegionID','UserID','SearchEngineID'])
