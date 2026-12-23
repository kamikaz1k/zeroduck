"""Put one backreference on each side of the previous transfer's boundary."""
from hashlib import sha256
from pathlib import Path
import sys
import pyarrow.parquet as pq

sys.path.insert(0,'tests')
from snappy_commands import copy, literal, parquet


def build(root):
    root.mkdir(exist_ok=True, parents=True)
    expected = []
    paths = set()
    start = bytes((k*37+19)%251+1 for k in range(257))
    tail = start[24:216]
    for size, n, width in ((1,1,2),(7,4,1),(16,11,1),(17,16,2),(31,32,2),
                           (32,63,2),(33,64,2),(60,60,2),(61,1,2),(64,64,2)):
        for delta in (-1,0,1):
            distance = n+size+delta
            value = bytes([253])*size
            left = literal(value)
            if size > 60:
                left = copy(2, size, 191)
                value = start[-191:-191+size]
            body = start+value
            right = body[len(body)-distance:len(body)-distance+n]
            assert len(right) == n
            body += right + tail
            encoded = literal(start) + left + copy(width,n,distance) + literal(tail)
            name = f'copy-{width}-{size}-{n}-{delta+1}'
            file = root/(name+'.parquet')
            file.write_bytes(parquet(encoded, len(body), byte_array=True))
            assert pq.read_table(file, use_threads=False)['k'][0].as_py() == body
            paths.add(file)
            answer = '0x'+body.hex().upper()+',1\n'
            expected.append(f'{name} {int(delta<0)} '+sha256(answer.encode()).hexdigest())
    assert set(root.glob('*.parquet')) == paths and len(paths) == 30
    table = root/'expected'
    table.write_text('\n'.join(expected)+'\n')
    for path in sorted([table, *paths]):
        print(sha256(path.read_bytes()).hexdigest(), path.name, sep='  ')


if __name__ == '__main__':
    build(Path('.build/vm-input/sources'))
