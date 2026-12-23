"""Sample logical duplicate opportunities before writing grouped DISTINCT logs.

This is a data diagnostic, independent of address placement in an actual run.
A direct-mapped slot here uses Python's integer tuple hash with a stable ID
per byte string in each block. This never supplies answers to the reader.
"""
import csv
from pathlib import Path
import sys

import pyarrow.parquet as pq


def study(paths, group, measure, strings=False):
    total = defined = adjacent = last64 = last4k = block_repeats = 0
    for path in paths:
        source = pq.ParquetFile(path)
        # Bound the work and memory independently of the input file size.
        for index, batch in enumerate(source.iter_batches(batch_size=65536,columns=[group,measure],
                                                          use_threads=False)):
            if index>=8:
                break
            previous = None
            seen, labels = set(), {}
            small, large = [None]*64, [None]*4096
            for k,v in zip(batch.column(0).to_pylist(),batch.column(1).to_pylist()):
                total+=1
                if k is None or (strings and not k) or v is None:
                    continue
                defined+=1
                if strings:
                    k = labels.setdefault(k,len(labels))
                pair = k,v
                if pair==previous:
                    adjacent+=1
                    continue
                previous = pair
                h = hash(pair)
                i,j = h&63, h&4095
                last64 += small[i]==pair
                last4k += large[j]==pair
                small[i] = large[j] = pair
                block_repeats += pair in seen
                seen.add(pair)
    logged = defined-adjacent
    assert logged and 0<=last64<=last4k<=block_repeats<=logged
    return (total,defined,adjacent,logged,last64,last4k,block_repeats)


def main():
    root=Path('.build/real')
    hits=[root/'hits'/f'{i}.parquet' for i in (0,33,66,99)]
    fan=Path('.build/vm-input/holdout/fanout')
    samples=[
        ('region-users',hits,'RegionID','UserID',False),
        ('engine-users',hits,'SearchEngineID','UserID',False),
        ('counter-users',hits,'CounterID','UserID',False),
        ('refresh-users',hits,'IsRefresh','UserID',False),
        ('model-users',hits,'MobilePhoneModel','UserID',True),
        ('phrase-users',hits,'SearchPhrase','UserID',True),
        ('taxi',sorted((root/'yellow_narrow').glob('*.parquet'))[::3],'PULocationID','cents',False),
        ('quantity',sorted((root/'sf10/balanced').glob('*.parquet'))[:4],'quantity','cents',False),
        ('narrow',sorted((root/'hits_narrow').glob('*.parquet'))[:4],'RegionID','width_px',False)]
    for name in ('runs','shuffled'):
        samples.append((name,sorted((root/'reuse').glob(name+'-*.parquet')),'k','u',False))
    for name in ('wide','hot','sparse','one'):
        samples.append((name,sorted(fan.glob(name+'-*.parquet')),'s','u',True))
    output=csv.writer(sys.stdout,lineterminator='\n')
    output.writerow(['case','rows','eligible','immediate','remaining','hits_64','hits_4096','repeated_in_block'])
    for name,*args in samples:
        output.writerow([name,*study(*args)])
        sys.stdout.flush()


if __name__=='__main__':
    main()
