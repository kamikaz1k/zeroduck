"""Project generated lineitem into integer columns and two shard layouts."""
from pathlib import Path
import hashlib
import duckdb
root=Path('.build/real')
for sf in (1,10):
    dest=root/f'sf{sf}'
    dest.mkdir(exist_ok=True)
    db=duckdb.connect(config={'threads':4,'memory_limit':'3GB'})
    db.execute("LOAD './.build/tpch.duckdb_extension'")
    db.execute('CREATE TABLE projected(quantity INTEGER, cents BIGINT, discount INTEGER)')
    for step in range(10):
        db.execute(f'CALL dbgen(sf={sf},children=10,step={step},overwrite=true)')
        db.execute('INSERT INTO projected SELECT l_quantity::INTEGER,(l_extendedprice*100)::BIGINT,(l_discount*100)::INTEGER FROM lineitem')
        for table in ("lineitem","orders","customer","supplier","part","partsupp","nation","region"):
            db.execute("DROP TABLE "+table)
    n=db.execute('select count(*) from projected').fetchone()[0]
    print(duckdb.__version__,sf,n,flush=True)
    assert n=={1:6001215,10:59986052}[sf]
    for layout,weights in [('balanced',[1]*12),('skew',[9,1,1,1,1,1,1,1,1,1,1,1])]:
        folder=dest/layout
        folder.mkdir(exist_ok=True)
        start=0
        for i in range(len(weights)):
            end=n*sum(weights[:i+1])//sum(weights)
            path=folder/f'{i:02}.parquet'
            db.execute(f"COPY (SELECT * FROM projected WHERE rowid>={start} AND rowid<{end}) TO '{path}' (FORMAT PARQUET, COMPRESSION SNAPPY, ROW_GROUP_SIZE 122880)")
            with path.open('rb') as f: print(path,end-start,path.stat().st_size,hashlib.file_digest(f,'sha256').hexdigest(),flush=True)
            start=end
    db.close()
