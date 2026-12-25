"""Prepare benchmark data only. Never used by the reader."""
import hashlib
import subprocess
import sys
from pathlib import Path
import duckdb
import pyarrow.parquet as pq

root=Path('.build/real')
db=duckdb.connect(config={'threads':1})
def digest(f):
    with f.open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()
def record(f,url):
    m=pq.ParquetFile(f).metadata
    print(f.relative_to(root),m.num_rows,m.num_columns,m.num_row_groups,f.stat().st_size,
          m.row_group(0).column(0).compression,digest(f),m.created_by,url,sep='\t')
    return m.num_rows
print('path','rows','fields','groups','bytes','first_codec','sha256','writer','source',sep='\t')
# The hosted SQL panel doesn't use the 12 for-hire vehicle shards.
for name in (('yellow','hits') if sys.argv[1:]==['--sql-only'] else ('fhv','yellow','hits')):
    files=[]
    for i in (range(8) if name=='hits' else range(1,13)):
        url=(f'https://datasets.clickhouse.com/hits_compatible/athena_partitioned/hits_{i}.parquet'
             if name=='hits' else f'https://d37ci6vzurychx.cloudfront.net/trip-data/{name}_tripdata_2024-{i:02}.parquet')
        f=root/name/(str(i) + '.parquet' if name=='hits' else f'{i:02}.parquet')
        f.parent.mkdir(parents=True,exist_ok=True)
        if not f.exists():
            tmp=f.with_suffix('.part')
            subprocess.run(['curl','-fsSL','--retry','3',url,'-o',tmp],check=True)
            pq.ParquetFile(tmp)
            tmp.replace(f)
        n=record(f,url)
        if name=='fhv': continue
        if name=='yellow':
            if db.execute(f"SELECT count(*) FROM '{f}' WHERE abs(fare_amount*100-round(fare_amount*100))>1e-6").fetchone()[0]:
                raise ValueError('sub-cent fares')
            fields='PULocationID, round(fare_amount*100)::BIGINT cents'
        else:
            fields='RegionID::INTEGER RegionID, ResolutionWidth::INTEGER width_px'
        dst=root/(name+'_narrow')/f.name
        dst.parent.mkdir(exist_ok=True)
        # Materialize each projection before writing to keep required/optional tags uniform.
        db.execute(f"CREATE OR REPLACE TEMP TABLE projected AS SELECT {fields} FROM '{f}'")
        db.execute(f"COPY projected TO '{dst}' (FORMAT PARQUET, COMPRESSION SNAPPY, ROW_GROUP_SIZE 122880)")
        if record(dst,str(f))!=n: raise ValueError(f)
        files.append(str(dst))
    if files:
        dst=root/(name+'_one.parquet')
        db.execute(f"COPY (SELECT * FROM read_parquet({files})) TO '{dst}' (FORMAT PARQUET, COMPRESSION SNAPPY, ROW_GROUP_SIZE 122880)")
        record(dst,name+'_narrow')
