"""Write exact byte patterns and malformed Snappy copies for differential testing."""
from collections import Counter
from pathlib import Path
import sys
import pyarrow.parquet as pq

from snappy_commands import copy, literal, parquet


def make(folder):
    folder.mkdir(parents=True,exist_ok=True)
    all_keys = Counter()
    invalid = 0

    def check(commands, data):
        dest=folder/f'ok-{sum(all_keys.values())}.parquet'
        dest.write_bytes(parquet(commands,len(data),byte_array=True))
        key=bytes(data)
        assert pq.read_table(dest)['k'][0].as_py()==key
        all_keys[key]+=1

    def extend(commands, data, width, n, d):
        commands+=copy(width,n,d)
        for _ in range(n):
            data.append(data[-d])

    seed=bytes((i*71)%256 for i in range(160))
    for width in (1,2,4):
        data=bytearray(seed[:16])
        commands=bytearray(literal(data))
        for d in range(1,18):
            for n in (range(4,12) if width==1 else range(1,65)):
                key=seed[n:n+17]
                commands+=literal(key)
                data+=key
                extend(commands,data,width,n,d)
        check(commands+literal(seed),data+seed)

        # Force first-copy and suffix checks rather than relying on a specific
        # compressor to use a particular distance. The key starts after the
        # four-byte length field, which is part of the uncompressed prefix.
        for d in (1,2,3,5,8,9,13,15,16):
            for before,after in ((11,16),(12,14),(12,15),(16,0),(16,63),(16,64)):
                prefix=seed[:max(before,d)]
                n=11 if width==1 else (49 if after else 64)
                data=bytearray(prefix)
                commands=bytearray(literal(data))
                extend(commands,data,width,n,d)
                if after:
                    data+=seed[:after]
                    commands+=literal(seed[:after])
                check(commands,data)

        for d in (1,3,7,15):
            length=10 if width==1 else 64
            for bad,output in [(copy(width,length,0),length),
                               (copy(width,length,21),length),
                               (copy(width,length,d)[:-1],length),
                               (copy(width,length,d),length-1)]:
                dest=folder/f'bad-{invalid}.parquet'
                dest.write_bytes(parquet(literal(seed[:16])+bad,16+output,byte_array=True))
                invalid+=1

    oracle=sorted(f'0x{key.hex().upper()},{n}\n' for key,n in all_keys.items())
    (folder/'expected.txt').write_text(''.join(oracle))
    print(sum(all_keys.values()),'pages,',len(oracle),'keys,',invalid,'invalid pages')


if __name__=='__main__':
    make(Path(sys.argv[1]))
