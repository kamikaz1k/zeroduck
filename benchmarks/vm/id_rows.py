"""Measure RLE and packed ID coverage on the original integer filters."""
from collections import Counter
from pathlib import Path
import csv
import sys

from page_rows import Footer, pages, pa, pq


def summarize():
    out = csv.writer(sys.stdout, lineterminator='\n')
    out.writerow('column width pages rows present repeated runs packed packs largest_run'.split())
    counts = {}
    paths = list(Path('.build/real/hits').glob('*.parquet'))
    assert len(paths) == 100
    for path in sorted(paths):
        t = pq.ParquetFile(path)
        with path.open('rb') as f:
            for i in range(t.num_row_groups):
                g = t.metadata.row_group(i)
                stats = g.column(t.schema.names.index('CounterID')).statistics
                for key in ['AdvEngineID','CounterID','EventDate','IsRefresh','DontCountHits']:
                    if key != 'AdvEngineID' and not (stats.min<=62<=stats.max):
                        continue
                    c = g.column(t.schema.names.index(key))
                    assert c.compression=='SNAPPY' and c.dictionary_page_offset is not None
                    nrows = ndef = 0
                    for k, size, stored, n, enc, span in pages(path,c):
                        if k==2:
                            continue
                        assert enc in (2,8)
                        f.seek(c.dictionary_page_offset + c.total_compressed_size - span)
                        raw = pa.decompress(f.read(stored),size,codec='snappy').to_pybytes()
                        x = Footer(raw, set())
                        x.i = 4 + int.from_bytes(raw[:4],'little')
                        width = x.byte()
                        a = counts.setdefault((key,width), Counter())
                        a.update(pages=1,rows=n)
                        nrows += n
                        todo = n
                        while x.i<len(raw):
                            word = x.number()
                            m = word>>1
                            if word&1:
                                x.i += m*width
                                m = min(todo,8*m)
                                a.update(packed=m,packs=1)
                            else:
                                x.i += (width+7)//8
                                a.update(repeated=m,runs=1)
                                a['largest_run'] = max(a['largest_run'],m)
                            assert 0<m<=todo
                            todo -= m
                        assert x.i==len(raw)
                        ndef += n-todo
                        a['present'] += n-todo
                    assert nrows==g.num_rows and ndef==nrows-c.statistics.null_count
    for (key, width), a in sorted(counts.items()):
        out.writerow([key,width] + [a[n] for n in 'pages rows present repeated runs packed packs largest_run'.split()])


if __name__=='__main__':
    summarize()
