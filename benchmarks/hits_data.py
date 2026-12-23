"""Fetch and validate the published ClickBench partition set, keeping original bytes."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import hashlib,subprocess
import pyarrow.parquet as pq
root=Path('.build/real/hits')
root.mkdir(exist_ok=True,parents=True)
def fetch(i):
    path=root/f'{i}.parquet'
    url=f'https://datasets.clickhouse.com/hits_compatible/athena_partitioned/hits_{i}.parquet'
    tmp=path.with_suffix('.part')
    if not path.exists():
        subprocess.run(['curl','-fsSL','--retry','3','--max-time','180',url,'-o',tmp],check=True)
        pq.ParquetFile(tmp)
        tmp.replace(path)
    m=pq.ParquetFile(path).metadata
    with path.open('rb') as f:
        digest=hashlib.file_digest(f,'sha256').hexdigest()
    return (path.name,m.num_rows,m.num_columns,m.num_row_groups,path.stat().st_size,digest,m.created_by,url)
print('file','rows','columns','groups','bytes','sha256','writer','url',sep='\t')
with ThreadPoolExecutor(max_workers=5) as pool:
    for meta in pool.map(fetch,range(100)):
        print(*meta,sep='\t',flush=True)
