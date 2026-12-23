"""Check V1 byte statistics against the actual rows, outside the latency runs."""
import csv
from collections import Counter
from pathlib import Path
import sys
import pyarrow.compute as pc
import pyarrow.parquet as pq
from page_rows import Footer


class Headers(Footer):
    def value(self,t,path):
        start = self.i
        data = super().value(t,path)
        if path in ((1,), (3,), (5,1), (5,2), (5,5,3)):
            num = Footer(self.raw,set())
            num.i = start
            self.fields[path] = num.number()//2
        elif path in ((5,5,5), (5,5,6)):
            num = Footer(self.raw,set())
            num.i = start
            length = num.number()
            self.fields[path] = self.raw[num.i:num.i+length]
        elif path in ((5,5,7), (5,5,8)):
            self.fields[path] = t==1
        return data


def inspect(path,column):
    start = column.dictionary_page_offset or column.data_page_offset
    with path.open('rb') as f:
        f.seek(start)
        raw = f.read(column.total_compressed_size)
    h = Headers(raw, set())
    while h.i < len(raw):
        h.fields = {}
        h.value(12, ())
        h.i += h.fields[(3,)]
        yield h.fields
    assert h.i == len(raw)


def inventory():
    report = csv.writer(sys.stdout,lineterminator='\n')
    cols = 'pages rows compressed dict_bytes known_empty known_nonempty proved_pages proved_plain proved_ids proved_bytes plain_bytes'.split()
    report.writerow(['source','key','shards']+cols)
    for folder, shards in [('projected-snappy',8),('hits',8),('hits',100)]:
        for name in ('URL','Title','MobilePhoneModel'):
            total = Counter()
            for i in range(shards):
                path = Path('.build/real')/folder/f'{i}.parquet'
                p = pq.ParquetFile(path)
                for j in range(p.num_row_groups):
                    col = p.metadata.row_group(j).column(p.schema.names.index(name))
                    values = p.read_row_group(j,columns=[name],use_threads=False)[name].combine_chunks()
                    pos = 0
                    for d in inspect(path,col):
                        total['compressed'] += d[(3,)]
                        if d[(1,)]==2:
                            total['dict_bytes'] += d[(3,)]
                            continue
                        assert d[(1,)]==0
                        n = d[(5,1)]
                        plain = d[(5,2)]==0
                        total['pages'] += 1
                        total['rows'] += n
                        if plain:
                            total['plain_bytes'] += d[(3,)]
                        part = values.slice(pos,n)
                        pos += n
                        if d.get((5,5,3)) != 0:
                            continue
                        assert part.null_count==0
                        lo, hi = d.get((5,5,6)), d.get((5,5,5))
                        if lo is None or hi is None or lo>hi:
                            continue
                        if not (d.get((5,5,7),True) and d.get((5,5,8),True)):
                            continue
                        if not lo and hi:
                            continue
                        lengths = pc.binary_length(part)
                        assert (pc.min(lengths).as_py()>0 if lo else pc.max(lengths).as_py()==0)
                        total['known_nonempty' if lo else 'known_empty'] += n
                        total['proved_pages'] += 1
                        total['proved_plain' if plain else 'proved_ids'] += 1
                        total['proved_bytes'] += d[(3,)]
                    assert pos==len(values)
            report.writerow([folder,name,shards]+[total[k] for k in cols])
            sys.stdout.flush()


if __name__=='__main__':
    inventory()
