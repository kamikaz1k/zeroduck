"""Original TPC-H types and a scaled integer control for the next reader stage."""
from pathlib import Path
import duckdb
from decimal import Decimal

out=Path('.build/real/decimal')
out.mkdir(parents=True,exist_ok=True)
db=duckdb.connect(config={'threads':1,'memory_limit':'512MB'})
db.execute("LOAD './.build/tpch.duckdb_extension'")
db.execute('CALL dbgen(sf=1,children=100,step=0,overwrite=true)')
db.execute(f"""COPY (SELECT l_shipdate, l_extendedprice FROM lineitem)
    TO '{out/'shipdate.parquet'}' (FORMAT PARQUET, COMPRESSION SNAPPY, ROW_GROUP_SIZE 16384)""")
cases={
  'original':'l_quantity AS q, l_extendedprice AS price',
  'measure':'l_quantity::INT AS q, l_extendedprice AS price',
  'integer':'l_quantity::INT AS q, (l_extendedprice*100)::BIGINT AS price',
}
for name,cols in cases.items():
    path=out/f'{name}.parquet'
    db.execute(f"COPY (SELECT {cols} FROM lineitem) TO '{path}' (FORMAT PARQUET,COMPRESSION SNAPPY,ROW_GROUP_SIZE 16384)")
    rows,s,n=db.execute('SELECT count(*),sum(price),count(price) FROM read_parquet(?) WHERE q>=25',[str(path)]).fetchone()
    if name=='original': expected=(rows,s,n)
    assert expected==(rows,Decimal(s)/100 if name=='integer' else s,n)
    print(name,db.execute('DESCRIBE SELECT * FROM read_parquet(?)',[str(path)]).fetchall(),rows,s,n)
