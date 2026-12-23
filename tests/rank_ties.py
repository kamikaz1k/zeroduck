"""Full DuckDB answers for exact groups with ties inside and across LIMIT."""
from pathlib import Path

import duckdb
import pyarrow as pa
import pyarrow.parquet as pq


def build(out):
    out.mkdir(parents=True, exist_ok=True)
    db = duckdb.connect(config={'threads': 1})
    kinds = {
        'count': ("'0x'||hex(s), count(*)", "s<>''::BLOB", '1'),
        'nullable': ("coalesce('0x'||hex(s),'NULL'), count(*)", 'p>0', '1'),
        'distinct': ("'0x'||hex(s), count(DISTINCT n)", "s<>''::BLOB", '1'),
        'composite': ("coalesce(n::VARCHAR,'NULL'), '0x'||hex(s), count(*)", "s<>''::BLOB", '1,2'),
    }
    nums = [0, -2**63, 2**63-1, -1, 1<<32, -(1<<32),
            0x40000000, 0x7fff00000000, 0xffff00000000, 0xffff00000001]
    sizes = (1, 2, 8, 16, 31, 32, 44, 45, 63, 64, 65, 257)
    for layout, ngroups in [('small', 23), ('ties', 93)]:
        paths = []
        for part in range(3):
            rows = [(None, 0, 1)]*50 + [(b'', None, 1)]*27
            for i in range(ngroups):
                key = bytes([i+1])+bytes([i%5])*(sizes[i%len(sizes)]-1)
                # The last third of the groups have only NULL measures.
                # Adjacent extreme and address-sized integers must stay distinct.
                cardinality = 0 if i >= 2*ngroups//3 else 1+(i//3)%len(nums)
                for j, value in enumerate(nums[:cardinality]+[None]):
                    rows.extend([(key, value, 1)] * (1+((i//4+j)%5)))
            if part == 1:
                rows.reverse()
            if part == 2:
                rows = rows[::2]+rows[1::2]
            path = out/f'{layout}-{part}.parquet'
            pq.write_table(pa.table(dict(zip(('s','n','p'), zip(*rows)))), path,
                           compression='snappy' if part else 'none',
                           data_page_version='2.0' if part==1 else '1.0',
                           use_dictionary=part!=1, row_group_size=193,
                           write_page_checksum=True)
            paths.append(str(path))
        paths.append(paths[0])
        for name, (select, where, by) in kinds.items():
            data = db.execute(f'SELECT {select} FROM read_parquet(?) WHERE {where} '
                              f'GROUP BY {by} ORDER BY {len(by.split(","))+1} DESC', [paths]).fetchall()
            assert data and len(set(v[-1] for v in data)) < len(data)
            if name == 'distinct':
                assert len(data) == ngroups and data[-1][-1] == 0
            (out/f'{layout}-{name}.csv').write_text(
                ''.join(','.join(map(str,row))+'\n' for row in data))
    db.close()


if __name__ == '__main__':
    build(Path(__file__).resolve().parents[1]/'.build/query-tests/rank-ties')
