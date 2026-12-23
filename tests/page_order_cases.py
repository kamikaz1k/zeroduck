"""One chunk begins with dictionary IDs and falls back to PLAIN byte pages."""
from pathlib import Path
import sys
import pyarrow as pa
import pyarrow.parquet as pq

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'benchmarks/vm'))
from byte_stats import inspect


def write(folder):
    folder.mkdir(parents=True,exist_ok=True)
    strings=[f'{i:05d}-example.test/path/{i*i:08x}' for i in range(16384)]
    for name in ('mixed','plain','nostats','dict','nullable','empty','checked','v2'):
        vals = strings[:]
        if name=='nullable':
            vals[::7] = [None]*len(vals[::7])
        if name=='empty':
            vals[::7] = ['']*len(vals[::7])
        dest = folder/f'{name}.parquet'
        pq.write_table(pa.table({'s':vals}),dest,
                       data_page_version='2.0' if name=='v2' else '1.0',
                       write_page_checksum=name=='checked',
                       data_page_size=16384,write_batch_size=256,
                       dictionary_pagesize_limit=2**20 if name=='dict' else 4096,
                       compression='SNAPPY',use_dictionary=name!='plain',
                       write_statistics=name!='nostats')
        p=pq.ParquetFile(dest)
        assert p.num_row_groups==1
        assert p.read()['s'].to_pylist()==vals
        headers=list(inspect(dest,p.metadata.row_group(0).column(0)))
        tags=[h[(5,2)] for h in headers if h[(1,)]==0]
        if name=='v2':
            assert any(h[(1,)]==3 for h in headers)
            print(name,len(headers)-1,'V2 pages')
            continue
        if name=='plain':
            assert set(tags)=={0}
        elif name=='dict':
            assert set(tags)=={8}
        else:
            assert tags[0]==8 and tags[-1]==0
        ready = sum(h.get((5,2))==0 and bool(h.get((5,5,6))) for h in headers)
        assert (ready>0)==(name not in ('nostats','empty','dict'))
        print(name, tags.count(8), 'ID pages,', tags.count(0), 'PLAIN,', ready, 'positive lower bounds')


if __name__=='__main__':
    write(Path(sys.argv[1]))
