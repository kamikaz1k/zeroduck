"""Same multiset per shard, two physical orders. No dictionary, compression or stats."""
import duckdb,hashlib
import pyarrow.parquet as pq
from pathlib import Path
root=Path('.build/join-tests/scale')
root.mkdir(parents=True,exist_ok=True)
db=duckdb.connect(config={'threads':1})
def emit(name,sql):
    path=root/(name+'.parquet')
    db.execute(f"COPY ({sql}) TO '.build/scale-tmp.parquet' (FORMAT PARQUET)")
    data=pq.read_table('.build/scale-tmp.parquet')
    pq.write_table(data,path,compression='none',use_dictionary=False,write_statistics=False,row_group_size=131072)
    with path.open('rb') as f:
        print(name,len(data),path.stat().st_size,hashlib.file_digest(f,'sha256').hexdigest(),flush=True)
for n in (256,4096,32768,131072):
    emit(f'd{n}',f'SELECT i::INTEGER dk, CASE WHEN i%41=0 THEN NULL ELSE (i%97-48)::INTEGER END attr FROM range({n}) t(i)')
    for layout in ('random','ordered','miss','hot'):
        if n not in (131072,) and layout not in ('random','ordered'): continue
        for part in range(8):
            k=f'hash(i)%{n*2 if layout=="miss" else n}'
            if layout=='hot': k=f'if(i%10=0,{k},hash(i)%256)'
            start=part*524288
            sql=f'SELECT ({k})::INTEGER fk, CASE WHEN i%31=0 THEN NULL ELSE (i%1001-500)::BIGINT END amount FROM range({start},{start+524288}) t(i)'
            if layout=='ordered': sql+=' ORDER BY fk, i'
            emit(f'{layout}{n}-{part}',sql)
