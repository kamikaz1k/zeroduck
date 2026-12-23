"""Offline V1 page inventory and selection oracle for the original reports."""
from pathlib import Path
import csv
import sys
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'tests'))
from metadata_order import Footer

def pages(path, column):
    start = column.dictionary_page_offset or column.data_page_offset
    with path.open('rb') as f:
        f.seek(start)
        raw = f.read(column.total_compressed_size)
    cursor = Footer(raw, set())
    while cursor.i < len(raw):
        at = cursor.i
        fields = []
        for _ in range(3):
            assert cursor.byte() == 0x15
            fields.append(cursor.number()//2)
        kind, size, stored = fields
        assert kind in (0,2) and cursor.byte() == (0x2c if kind==0 else 0x4c)
        assert cursor.byte()==0x15
        n = cursor.number()//2
        assert cursor.byte()==0x15
        encoding = cursor.number()//2
        cursor.i = at
        cursor.value(12, ())
        payload = cursor.i
        cursor.i += stored
        yield kind, size, stored, n, encoding, len(raw)-payload
    assert cursor.i == len(raw)

def selected(parquet, group):
    t = parquet.read_row_group(group,columns=['CounterID','EventDate','DontCountHits','IsRefresh'],use_threads=False)
    date = t['EventDate']
    conditions = [pc.equal(t['CounterID'],62), pc.greater_equal(date,15887),pc.less(date,15918),
                  pc.equal(t['DontCountHits'],0),pc.equal(t['IsRefresh'],0)]
    mask = conditions[0]
    for part in conditions[1:]:
        mask = pc.and_(mask,part)
    return pc.fill_null(mask.combine_chunks(),False)

def inventory():
    out = csv.writer(sys.stdout,lineterminator='\n')
    out.writerow('case file group group_rows page kind span raw stored rows mask_hits nonempty unique_used dictionary_entries'.split())
    files = sorted(Path('.build/real/hits').glob('*.parquet'))
    assert len(files)==100
    totals = {'original37':0,'original38':0}
    for path in files:
        reader = pq.ParquetFile(path)
        for i in range(reader.num_row_groups):
            g = reader.metadata.row_group(i)
            stats = g.column(reader.schema.names.index('CounterID')).statistics
            if not stats.min<=62<=stats.max:
                continue
            mask = selected(reader,i)
            for case,name in (('original37','URL'), ('original38','Title')):
                col = g.column(reader.schema.names.index(name))
                entries = 0
                pos = 0
                keys = reader.read_row_group(i, columns=[name],use_threads=False)[name].combine_chunks()
                assert not keys.null_count
                used = set()
                for index,(kind,size,stored,n,enc,span) in enumerate(pages(path,col)):
                    assert col.compression == 'SNAPPY'
                    if kind==2:
                        assert not entries and index==0
                        entries=n
                        out.writerow([case,path.stem,i,len(keys),index,'dict',span,size,stored,n,0,0,0,n])
                        continue
                    assert enc in (0,2,8)
                    part = keys.slice(pos,n).filter(mask.slice(pos,n))
                    chosen = part.filter(pc.not_equal(part,b''))
                    nonempty = len(chosen)
                    unique = 0
                    if enc:
                        before=len(used)
                        used.update(pc.unique(chosen).to_pylist())
                        assert len(used)<=entries
                        unique=len(used)-before
                    out.writerow([case,path.stem,i,len(keys),index,'ids' if enc else 'plain',span,size,stored,n,len(part),nonempty,unique,entries])
                    pos+=n
                    totals[case]+=nonempty
                assert pos==len(keys)
    assert totals=={'original37':671505,'original38':660343}, totals

if __name__=='__main__':
    inventory()
