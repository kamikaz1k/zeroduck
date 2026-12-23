"""Check expected results and full coverage of the pinned Apache snapshot."""
import collections
import csv
from pathlib import Path
import sys

def read(path):
    with path.open() as f:
        rows=list(csv.DictReader(f,delimiter='\t'))
    index={r['file']:r for r in rows}
    assert len(index)==len(rows)
    return index

reference=read(Path(__file__).resolve().parents[1]/'benchmarks/results/prejoin/apache.tsv')
current=read(Path(sys.argv[1]))
assert reference.keys()==current.keys()
required={'data/empty_data_pages_v1.parquet','data/empty_data_pages_v2.parquet',
          'data/page_v2_empty_compressed.parquet','data/sort_columns.parquet',
          'data/datapage_v1-snappy-compressed-checksum.parquet',
          'data/datapage_v1-uncompressed-checksum.parquet'}
for name,row in current.items():
    assert row['sha256']==reference[name]['sha256'],name
    assert row['result'] in ('matched','rejected'),row
    if name.startswith('bad_data/'): assert row['result']=='rejected',row
    if 'corrupt-checksum' in name: assert row['result']=='rejected',row
    if name in required or reference[name]['result']=='matched': assert row['result']=='matched',row
print(collections.Counter((r['oracle'],r['result']) for r in current.values()))
