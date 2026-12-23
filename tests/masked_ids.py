"""A bad 17–24 bit dictionary ID must fail even in a rejected group of four."""
import hashlib
from pathlib import Path

import pyarrow.parquet as pq

from wide_ids import column


def masked_ids(out, check):
    for bits in (32, 64):
        for width in range(17,25):
            # Both halves of the first group are rejected. Later groups have
            # a mix of good and rejected values, then a partial packed tail.
            ids = list(range(8)) + [0,1,7,2,7,2,4,5,7,7,2,0,5,6,7,7,7,7,1]
            labels = [b'']*8 + [b'a',b'',b'a',b'a',b'a',b'',b'',b'',
                                 b'a',b'a',b'a',b'',b'',b'',b'',b'',b'a',b'a',b'']
            name = f'wide-id-mask-{bits}-{width}'
            raw, wanted = column(bits,width,ids,labels=labels)
            path = out/(name+'.parquet')
            path.write_bytes(raw)
            assert pq.read_table(path).to_pydict() == {'k':wanted,'s':labels}
            for mode in ('#d', '+#d', '^#d', '+#c10', '^#c10'):
                check(name,'s','ne',':','k',mode,"s<>''::BLOB",
                      prefix='--by s',group='s',binary=True)
            for lane in range(8):
                badname = f'{name}-bad-{lane}'
                bad,_ = column(bits,width,ids,lane,labels=labels)
                (out/(badname+'.parquet')).write_bytes(bad)
                check(name+' '+badname,'s','ne',':','k','+#d',prefix='--by s')
                check(badname,'s','ne',':','k','^#c10',prefix='--by s')


if __name__ == '__main__':
    root = Path('.build/vm-input/masked-ids')
    root.mkdir(exist_ok=True,parents=True)
    masked_ids(root,lambda *args,**kwargs: None)
    for path in sorted(root.glob('wide-id-mask-*.parquet')):
        print(hashlib.sha256(path.read_bytes()).hexdigest(), ' ' + path.name)
