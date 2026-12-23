"""Identify the PLAIN V1 Snappy payloads and independently hash their output."""
from pathlib import Path
from hashlib import sha256
import sys
import pyarrow as pa
import pyarrow.parquet as pq

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tests'))
from metadata_order import Footer

out = Path('.build/vm-input')
with (out/'pages.txt').open('w') as pages, (out/'pages.sha256').open('w') as checks:
    for shape in ('URL', 'Title', 'spread', 'many'):
        digest = sha256()
        shards = sorted(Path('.build/real/decode').glob(f'{shape}-SNAPPY-*.parquet'))
        assert len(shards) == (4 if shape in ('URL', 'Title') else 8)
        for shard in shards:
            meta = pq.ParquetFile(shard).metadata
            with shard.open('rb') as fp:
                for i in range(meta.num_row_groups):
                    k = meta.row_group(i).column(1)
                    assert k.compression == 'SNAPPY' and k.dictionary_page_offset is None
                    fp.seek(k.data_page_offset)
                    raw = fp.read(k.total_compressed_size)
                    cursor = Footer(raw, set())
                    while cursor.i < len(raw):
                        start = cursor.i
                        assert cursor.byte() == 0x15 and cursor.number() == 0
                        assert cursor.byte() == 0x15
                        size = cursor.number() // 2
                        assert cursor.byte() == 0x15
                        stored = cursor.number() // 2
                        cursor.i = start
                        cursor.value(12, ())
                        print(shape, 'decode/'+shard.name, k.data_page_offset+cursor.i, stored, size, file=pages)
                        digest.update(pa.Codec('snappy').decompress(raw[cursor.i:cursor.i+stored], size))
                        cursor.i += stored
                    assert cursor.i == len(raw)
        print(digest.hexdigest(), shape, file=checks)
