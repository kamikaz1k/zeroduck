"""Write SF1 with original price, quantity, tax and discount DECIMAL types."""
from pathlib import Path
import duckdb

folder=Path('.build/real/measure-decimal')
folder.mkdir(exist_ok=True)
db=duckdb.connect(config={'threads':1,'memory_limit':'768MB'})
db.execute("LOAD './.build/tpch.duckdb_extension'")
for step in range(10):
    db.execute(f'CALL dbgen(sf=1,children=10,step={step},overwrite=true)')
    path=folder/f'{step}.parquet'
    db.execute(f"""COPY (SELECT l_extendedprice AS price, l_quantity AS quantity,
        l_tax AS tax, l_discount AS discount FROM lineitem)
        TO '{path}' (FORMAT PARQUET, COMPRESSION SNAPPY, ROW_GROUP_SIZE 122880)""")
    for table in ('lineitem','orders','customer','supplier','part','partsupp','nation','region'):
        db.execute('DROP TABLE '+table)
assert db.execute(f"SELECT count(*) FROM read_parquet('{folder}/*.parquet')").fetchone()==(6001215,)
