"""Additional dimensions for high and skewed output cardinality controls."""
from pathlib import Path
import pyarrow as pa
import pyarrow.parquet as pq
from hashlib import file_digest
root=Path('.build/join-tests/scale')
for name,size,attrs in [
    ('unique',131072,range(131072)),
    ('wide',131072,[i%16384 for i in range(131072)]),
    ('duplicate',262144,[None if i%71==0 else (i%61-30) for i in range(262144)]),
]:
    path=root/(name+'.parquet')
    pq.write_table(pa.table({'dk':pa.array([i%131072 for i in range(size)],pa.int32()),'attr':pa.array(attrs,pa.int32())}),path,
                   compression='none',use_dictionary=False,write_statistics=False,row_group_size=131072)
    with path.open('rb') as f: print(path.name,size,file_digest(f,'sha256').hexdigest())
