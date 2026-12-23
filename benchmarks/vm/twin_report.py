"""Compare two ways to reduce the same four 64-bit words without timing a query."""
import csv
from pathlib import Path
import sys
import numpy as np

from vector_report import cases,vector


def counts(rows):
    return (len(rows), min(int(r['buckets']) for r in rows), max(int(r['peak']) for r in rows),
            sum(int(r['tags'])<int(r['keys']) for r in rows),
            sum(int(r['hashes'])<int(r['keys']) for r in rows),
            sum(int(r['keys'])-int(r['hashes']) for r in rows))


def repeated():
    # Independent holdout patterns. Vary the number of identical words and
    # whether the final load overlaps the previous load. One value per key.
    words = np.arange(65536, dtype='<u4').view('u1').reshape(-1,4)
    for n in (32,33,47,64,65,79,128,129,257):
        for pattern in ('repeat','mirror'):
            word=words if pattern=='repeat' else np.hstack([words,words[:,::-1]])
            keys=np.tile(word,(1,(n+word.shape[1]-1)//word.shape[1]))[:,:n]
            for separate in (False,True):
                h=vector(keys,separate)
                buckets=np.unique(h&0x3fffff,return_counts=True)[1]
                yield dict(length=n, pattern=pattern, reader='twin-wide' if separate else 'vector-wide',
                           keys=len(h), buckets=len(buckets), peak=int(max(buckets)),
                           tags=len(np.unique(h&0x7ffffff)), hashes=len(np.unique(h)))


def emit(path,rows):
    with path.open('w') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def report(source,dest,holdout):
    with source.open() as f:
        old=list(csv.DictReader(f))
    new=list(cases(separate=True))
    for a,b in zip(old,new,strict=True):
        assert a['reader']=='vector-wide' and b['reader']=='twin-wide'
        assert all(a[k]==str(b[k]) for k in ('length','width','order','offset','keys'))
    extra=list(repeated())
    assert len(extra)==36 and len(new)==6158
    emit(dest,new)
    emit(holdout,extra)
    print('# Keeping both halves of the long-key hash until finalization\n')
    print('The two readers use identical vector blocks and differ only in the final '
          'combination. Single takes the exclusive OR of both blocks and runs the '
          'scalar mixing step once. Double uses that step on each half in turn. '
          'Each position varies 4,096 keys, in both byte orders, for three widths. '
          'The separate checks use 65,536 repeated or mirrored words per case. '
          'The tag comparison includes the first slot. The last column counts '
          'the excess keys that share a full hash with an earlier key within each '
          'test. A repeated hash can increase work but all matches still require '
          'exact byte equality.\n')
    print('| Cases | Finalization | Tests | Fewest slots | Peak | With repeated tag | With repeated hash | Excess keys |')
    print('|---|---|---:|---:|---:|---:|---:|---:|')
    for minimum in (32,64,128):
        for label,data in (('Single',old),('Double',new)):
            subset=[r for r in data if int(r['length'])>=minimum]
            print(f'| ≥{minimum} B | {label} | '+' | '.join(f'{v:,}' for v in counts(subset))+' |')
    for pattern in ('repeat','mirror'):
        for label,name in (('Single','vector-wide'),('Double','twin-wide')):
            subset=[r for r in extra if r['reader']==name and r['pattern']==pattern]
            print(f'| {pattern.title()} | {label} | '+' | '.join(f'{v:,}' for v in counts(subset))+' |')
    print(f'\n[Single]({source.name}) · [Double]({dest.name}) · [Repeated words]({holdout.name}) · '
          '[Scalar reference](../../vm/vector_data.py) · [Packed checks](../../../tests/check_twin_hash.py)')


if __name__ == '__main__':
    assert __debug__
    report(*(Path(s) for s in sys.argv[1:]))
