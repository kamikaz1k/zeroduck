"""Inventory the original public files and the matched storage controls."""
import hashlib
from pathlib import Path
import pyarrow.parquet as pq
base=Path('.build/real')
sets={'hits':sorted((base/'hits').glob('*.parquet')),
      'taxi':sorted((base/'yellow_narrow').glob('*.parquet')),
      'decode':sorted((base/'decode').glob('*.parquet')),
      'projected':sorted(Path('.build/runtime-bin/projected').glob('*.parquet'))}
out=Path('benchmarks/results/vm')
with (out/'inventory.csv').open('w') as inv,(out/'files.sha256').open('w') as hashes:
    print('dir,files,rows,bytes',file=inv)
    for name,paths in sets.items():
        assert len(paths)=={'hits':100,'taxi':12,'decode':48,'projected':100}[name]
        n=sum(pq.ParquetFile(p).metadata.num_rows for p in paths)
        if name in ('hits','projected'): assert n==99_997_497
        print(name,len(paths),n,sum(p.stat().st_size for p in paths),sep=',',file=inv,flush=True)
        for f in paths:
            h=hashlib.sha256()
            with f.open('rb') as src:
                for block in iter(lambda:src.read(2**20),b''): h.update(block)
            print(h.hexdigest(),f' {name}/{f.name}',file=hashes)
