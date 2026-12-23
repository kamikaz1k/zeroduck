"""Matched normal vs. explicitly tagged and reordered footers."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tests'))
from metadata_order import rewrite, ALL
import duckdb
import pyarrow.parquet as pq

out=Path('.build/real/writer')
out.mkdir(exist_ok=True)
db=duckdb.connect(config={'threads':1})
for writer in ('arrow','duck'):
    for i in range(8):
        src=out/f'{writer}-normal-{i}.parquet'
        dest=out/f'{writer}-reordered-{i}.parquet'
        q=f"""SELECT j+{250000*i} AS id, (j%19)::INTEGER k, if(j%13=0,NULL,j) v,
              if(j%5=0,'','alpha') s FROM range(250000) t(j)"""
        t=db.sql(q).to_arrow_table()
        if writer=='arrow':
            pq.write_table(t,src,compression='snappy',row_group_size=8192,data_page_version='2.0')
        else:
            db.execute(f"COPY ({q}) TO '{src}' (FORMAT PARQUET, COMPRESSION SNAPPY, ROW_GROUP_SIZE 8192)")
        rewrite(src,dest,ALL,'all-explicit')
        normal=pq.read_table(src)
        assert pq.read_table(dest).equals(normal)
        assert all(normal[k].equals(t[k]) for k in t.schema.names)
        print(src.name,src.stat().st_size,dest.stat().st_size)
