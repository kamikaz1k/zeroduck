"""Create two generations with overlapping strings, new lengths and different winners."""
from hashlib import sha256
from pathlib import Path
import pyarrow as pa
import pyarrow.parquet as pq


def fixture(root):
    def label(j,rev):
        if j==0:
            return b''
        if j==1:
            return None
        if j==2:
            return b'only-nulls'
        # Some prefixes overlap. Include binary data and the stride boundaries.
        n=(0,1,3,4,5,6,11,12,13,15,16,17,28,29,31,32,33,65,231,801)[j%20]
        return (j+rev*(j%3)*1000).to_bytes(4,'little')+b'\x80'*n
    for revision,name in enumerate(('a','b')):
        folder=root/name
        folder.mkdir(parents=True,exist_ok=True)
        groups=(257,63)[revision]
        for i in range(8):
            keys=[]
            measures=[]
            for j in range(groups):
                k=label(j,revision)
                count=1301 if j==10+revision else 2+(j*7+i*29+revision)%47
                for p in range(count):
                    keys.append(k)
                    if j==10+revision:
                        value=[-(1<<63),(1<<63)-1][revision]
                    else:
                        value=None if j==2 or p%7==2 else (p%13-7)*(1<<34)+i
                    measures.append(value)
            arrow=pa.table(dict(s=pa.array(keys,pa.binary()),n=pa.array(measures,pa.int64())))
            path=folder/f'{i}.parquet'
            pq.write_table(arrow,path,row_group_size=1021,compression='snappy' if i&1 else 'none',
                           use_dictionary=bool((i+revision)&2),data_page_size=8192,
                           data_page_version='2.0' if i&4 else '1.0',write_page_checksum=True)
            assert arrow.equals(pq.read_table(path,use_threads=False,page_checksum_verification=True))
            print(sha256(path.read_bytes()).hexdigest(),path.relative_to(root),sep='  ')


if __name__=='__main__':
    fixture(Path('.build/vm-input/session-data'))
