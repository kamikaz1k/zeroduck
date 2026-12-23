"""Re-encode two original taxi columns to FLOAT solely to test binary32."""
from pathlib import Path
import pyarrow as pa
import pyarrow.parquet as pq
base=Path('.build/real')
out=base/'taxi-float'
out.mkdir(exist_ok=True)
for f in sorted((base/'yellow').glob('0[1-8].parquet')):
    table=pq.read_table(f,columns=['PULocationID','trip_distance','fare_amount','tip_amount'])
    for i in (1,2):
        table=table.set_column(i,table.column_names[i],table.column(i).cast(pa.float32()))
    pq.write_table(table,out/f.name,row_group_size=122880,compression='snappy')
    print(f.name,table.num_rows)
