"""Metadata-only lower bound on the groups the page-view report must consider."""
from pathlib import Path
import csv,sys
import pyarrow.parquet as pq

w=csv.writer(sys.stdout,lineterminator='\n')
w.writerow(['file','group','rows','min_counter','max_counter','min_day','max_day','may_match_counter','url_bytes','title_bytes'])
for i in range(100):
    f=pq.ParquetFile(Path('.build/real/hits')/f'{i}.parquet')
    assert str(f.schema_arrow.field('EventDate').type)=='uint16'
    for j in range(f.num_row_groups):
        group=f.metadata.row_group(j)
        def col(name):return group.column(f.schema.names.index(name))
        c,d=col('CounterID').statistics,col('EventDate').statistics
        assert c.has_min_max and d.has_min_max
        w.writerow([i,j,group.num_rows,c.min,c.max,d.min,d.max,int(c.min<=62<=c.max),
                    col('URL').total_compressed_size,col('Title').total_compressed_size])
