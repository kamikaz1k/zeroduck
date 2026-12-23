"""Composite groups including singletons, unused byte keys and NULL-only counts."""
from collections import Counter
from hashlib import sha256
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq


def generate(root):
    root.mkdir(exist_ok=True,parents=True)
    pairs = Counter()
    measures = [None,0,-1,1,-(1<<63),(1<<63)-1,1<<48,-(1<<48)]
    for part,n in enumerate(measures):
        keys = [b'',b'\x00',b'zero',b'only-null',b'often',b'x\xff'+bytes([part]),
                b'unused'+bytes([part]),b'unused-again',b'ghost']
        rows = [(0,n),(1,0),(1,None),(2,0),(3,None),(5,n),(None,1)]
        rows.extend([(4,3)] * (part+1))
        rows.extend([(1,n)] * (part+1))
        rows.extend([(4,n)] * (15-part))
        rows.extend([(4,None),(0,0),(0,None)] * 29)
        indices, nums = zip(*rows)
        column = pa.DictionaryArray.from_arrays(pa.array(indices,pa.int32()),pa.array(keys,pa.binary()))
        table = pa.table({'s':column,'n':pa.array(nums,pa.int64())})
        f = root/f'groups-{part}.parquet'
        pq.write_table(table,f,use_dictionary=True,compression='snappy' if part&1 else 'none',
                       data_page_version='2.0' if part&2 else '1.0')
        actual = pq.read_table(f,read_dictionary=['s']).column('s').chunk(0)
        assert b'ghost' in actual.dictionary.to_pylist() and b'ghost' not in actual.to_pylist()
        pairs.update((keys[k],u) for k,u in rows if k is not None)
        print(sha256(f.read_bytes()).hexdigest(),f.name,sep='  ')
    assert len(pairs)<64 and sum(n==1 for n in pairs.values())>=8
    lines = []
    for op in ('starts_with','ne'):
        out = sorted(f"{'NULL' if n is None else n},0x{s.hex().upper()},{count}\n"
                     for (s,n),count in pairs.items() if op=='starts_with' or s)
        lines.append(f"{op} {len(out)} {sha256(''.join(out).encode()).hexdigest()}\n")
    f = root/'expected'
    f.write_text(''.join(lines))
    print(sha256(f.read_bytes()).hexdigest(),f.name,sep='  ')


if __name__ == '__main__':
    generate(Path('.build/vm-input/claim'))
