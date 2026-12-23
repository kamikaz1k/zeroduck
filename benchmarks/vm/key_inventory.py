"""Count physical keys and ID reuse offline on the original ClickBench files."""
from collections import Counter
import csv
from pathlib import Path
import sys
import pyarrow.compute as pc
import pyarrow.parquet as pq
from page_rows import pages


def inventory():
    files = sorted(Path('.build/real/hits').glob('*.parquet'),key=lambda p:int(p.stem))
    assert len(files)==100
    output = csv.writer(sys.stdout,lineterminator='\n')
    columns = ('rows','dict_entries','dict_pages','id_rows','id_pages','page_unique',
               'plain_rows','plain_pages','plain_page_unique','plain_empty','plain_bytes',
               'compressed','expanded')
    output.writerow(('column','shard',*columns))
    for key in ('SearchPhrase','UserID'):
        for path in files:
            reader = pq.ParquetFile(path)
            stats = Counter()
            for i in range(reader.num_row_groups):
                col = reader.metadata.row_group(i).column(reader.schema.names.index(key))
                keys = reader.read_row_group(i,columns=[key],use_threads=False)[key].combine_chunks()
                assert not keys.null_count
                pos = 0
                stats['rows']+=len(keys)
                for kind,size,stored,n,encoding,_ in pages(path,col):
                    stats['compressed']+=stored
                    stats['expanded']+=size
                    if kind==2:
                        stats['dict_pages']+=1
                        stats['dict_entries']+=n
                        continue
                    values = keys.slice(pos,n)
                    pos+=n
                    if encoding in (2,8):
                        stats['id_pages']+=1
                        stats['id_rows']+=n
                        stats['page_unique']+=pc.count_distinct(values).as_py()
                    else:
                        assert encoding==0
                        stats['plain_pages']+=1
                        stats['plain_rows']+=n
                        stats['plain_page_unique']+=pc.count_distinct(values).as_py()
                        if key=='SearchPhrase':
                            lengths = pc.binary_length(values)
                            stats['plain_empty']+=pc.sum(pc.equal(lengths,0)).as_py()
                            stats['plain_bytes']+=pc.sum(lengths).as_py()
                        else:
                            stats['plain_bytes']+=n*8
                assert pos==len(keys)
            output.writerow((key,path.stem,*(stats[col] for col in columns)))


if __name__ == '__main__':
    inventory()
