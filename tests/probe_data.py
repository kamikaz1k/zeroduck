"""Permute dense IDs into signed 64-bit keys. Keep rows, measures and NULLs identical."""
import duckdb, hashlib
from pathlib import Path
import pyarrow.parquet as pq
root=Path('.build/join-tests/scale')
db=duckdb.connect(config={'threads':1})
for source,target,key in [('d131072','sparse','dk')]+[(f'random131072-{i}',f'sparse-{i}','fk') for i in range(8)]:
    # Odd multiplication permutes residues modulo 2^64, then center at zero.
    data=db.execute(f"""SELECT * REPLACE (((({key}::HUGEINT * 6364136223846793005)
        % 18446744073709551616) - 9223372036854775808)::BIGINT AS {key})
        FROM read_parquet(?)""",[str(root/(source+'.parquet'))]).to_arrow_table()
    path=root/(target+'.parquet')
    pq.write_table(data,path,compression='none',use_dictionary=False,write_statistics=False,row_group_size=131072)
    with path.open('rb') as f: print(path.name,len(data),hashlib.file_digest(f,'sha256').hexdigest())
