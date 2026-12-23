"""Keep Arrow rows, row groups and PLAIN encoding fixed while changing the codec."""
from pathlib import Path
import pyarrow.parquet as pq
root=Path('.build/real')
p=pq.ParquetFile(root/'hits/0.parquet')
data=p.read(columns=['URL','Title','ResolutionWidth'])
for codec in ('none','snappy'):
    path=root/f'string-{codec}.parquet'
    pq.write_table(data,path,row_group_size=p.metadata.row_group(0).num_rows,use_dictionary=False,
                   compression=codec,write_statistics=False,data_page_size=1024*1024)
    assert pq.read_table(path).equals(data)
    print(path,len(data),path.stat().st_size)
