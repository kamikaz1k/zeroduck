"""Distinguish the shared byte allocator from actual vector-copy instructions."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import csv
import sys

sys.path.insert(0,'tests')
from packed_image import Image
from paired_lists import LABELS, ALTERNATE, alternate_oracle
from workload_sweep import BIN, DUCK, REFERENCE, TRACES
from goal_report import load


def collect(reader,words,answers):
    ordinary=Image(BIN/reader,words)
    sample=BIN/('profile47' if reader=='v47' else 'profile-'+reader)
    n=(sample.stat().st_size-120)//4
    image=Image(sample,n)
    pcs={5671,*range(10133,10143)}
    assert not pcs & image.diff(ordinary)
    image.expect({5671:'str w5, [x2, #0x10]',10137:'ldr q0, [x0, x14]',10138:'str q0, [x5, x14]'})
    path=TRACES/f'combined48-{reader}-profile.csv'
    lines=[l.split() for l in path.with_suffix('.log').read_text().splitlines()]
    assert [line[0] for line in lines[:3]]==[sha256(ordinary.raw).hexdigest(),DUCK,sha256(image.raw).hexdigest()]
    data=defaultdict(Counter)
    with path.open() as f:
        for row in csv.DictReader(f):
            pc,rem=divmod(int(row['pc'])-0x400078,4)
            key=row['case']
            assert not rem and 0<=pc<n and pc not in data[key] and int(row['samples'])>0
            data[key][pc]=int(row['samples'])
    assert lines[3:]==[[k,str(sum(c.values())*8),answers[k],'-'] for k,c in data.items()]
    return data


def main():
    assert __debug__
    answers=load(REFERENCE,'table',True)[1]
    answers.update(alternate_oracle(TRACES/'alternate47.log'))
    profiles={reader:collect(reader,n,answers) for reader,n in
              [('v47',12155),('direct-index',12197),('direct-index-next',12206)]}
    assert all(list(p)==list(profiles['v47']) for p in profiles.values())
    print('# Where the byte record samples land\n')
    print('These are instruction samples across the reader and all workers, collected separately '
          'from the timing trials. The three builds use identical instructions here. Each output '
          'digest agrees with the archived DuckDB comparison. The denominator is the entire '
          'query, including unrelated execution. The integer cases have no samples in these '
          'two regions.\n')
    print('The store at 5671 writes the length of the unused tail following an allocation. '
          'It can be the first write to a page and incur kernel work. The vector copy at '
          '10133–10142 moves each new payload of at least 16 bytes into the record, with '
          'the short-key branch included. The final column is the part of that loop spent at '
          'the load and store. A sample location does not identify the latency of the instruction '
          'or predict the effect of eliminating it. See [the earlier test](gap47-profile.md) '
          'where moving the first write shifted the samples to the vector store.\n')
    print('| Query | Reader | Samples | Tail store | Copy loop | Load and store |')
    print('|---|---|---:|---:|---:|---:|')
    for k in profiles['v47']:
        for reader,p in profiles.items():
            c=p[k]
            n=sum(c.values())
            copies=sum(c[i] for i in range(10133,10143))
            ops=c[10137]+c[10138]
            assert 0<=ops<=copies<=n-c[5671]
            if k not in ('report-Q11-100','report-Q9-100','check-minor'):
                print(f'| {LABELS[k]} | [{reader}](combined48-{reader}-profile.csv) | {n:,} | '
                      f'{c[5671]/n:.1%} | {copies/n:.1%} | {ops/n:.1%} |')
            else:
                assert c[5671]==copies==0


if __name__=='__main__':
    main()
