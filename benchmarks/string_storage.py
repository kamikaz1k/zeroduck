"""Same DuckDB client and engine for local Parquet versus persistent storage."""
from pathlib import Path
from time import perf_counter_ns
import duckdb,csv,sys,platform,tempfile
import pyarrow.parquet as pq
root=Path('.build/real/hits')
out=Path(sys.argv[1])
out.mkdir(exist_ok=True,parents=True)
print(platform.platform(),duckdb.__version__)
cols='URL,Title,SearchPhrase,MobilePhoneModel,UTMSource,ResolutionWidth'
queries={'url_empty':"URL=''::BLOB",'url_nonempty':"URL<>''::BLOB",'title_empty':"Title=''::BLOB",'title_nonempty':"Title<>''::BLOB",'model':"MobilePhoneModel='iPad'::BLOB",'source':"UTMSource='ad_cpamarketin'::BLOB",'phrase':"SearchPhrase<>''::BLOB",'prefix':"starts_with(decode(URL),'http://')",'membership':"MobilePhoneModel IN ('iPad'::BLOB,'iPhone'::BLOB)",'contains':"contains(decode(URL),'news')"}
def ms(t):return (perf_counter_ns()-t)/1e6
with (out/'storage.csv').open('w') as file, tempfile.TemporaryDirectory(dir='.build') as tmp:
    w=csv.writer(file);w.writerow(['threads','query','source','run','ms','matches'])
    for n in [1,8]:
        paths=sorted(str(root/f'{i}.parquet') for i in range(n))
        parquet=f'read_parquet({paths})'
        db=Path(tmp)/f't{n}.duckdb'
        con=duckdb.connect(str(db),config={'threads':n})
        t=perf_counter_ns()
        con.execute(f'create table hits as select {cols} from {parquet}')
        con.execute('checkpoint')
        con.close()
        load=ms(t)
        size=sum(c.total_compressed_size for path in paths for m in [pq.ParquetFile(path).metadata] for i in range(m.num_row_groups) for r in [m.row_group(i)] for j in range(r.num_columns) for c in [r.column(j)] if c.path_in_schema in cols.split(','))
        print(n,'load_ms',round(load,2),'projected_chunk_bytes',size,'database_bytes',db.stat().st_size,flush=True)
        con=duckdb.connect(str(db),read_only=True,config={'threads':n})
        print(con.execute("select column_name,compression,count(*) from pragma_storage_info('hits') group by all order by 1,2").fetchall(),flush=True)
        # Control for the wide source schema, file count and row group layout.
        arms=[('parquet',parquet),('native','hits')]
        for codec in ('snappy','uncompressed'):
            path=Path(tmp)/f'{n}-{codec}.parquet'
            t=perf_counter_ns()
            con.execute(f"copy (select {cols} from {parquet}) to '{path}' (format parquet,compression {codec},row_group_size 122880)")
            print(n,codec,'write_ms',round(ms(t),2),'projected_bytes',path.stat().st_size,flush=True)
            arms.append((codec,f"read_parquet('{path}')"))
        for name,condition in queries.items():
            ref=None
            for i in range(9):
                j=i%len(arms)
                for label,source in arms[j:]+arms[:j]:
                    sql=f'select count(*),sum(ResolutionWidth),count(ResolutionWidth),min(ResolutionWidth),max(ResolutionWidth) from {source} where {condition}'
                    t=perf_counter_ns();a=con.execute(sql).fetchone();elapsed=ms(t)
                    if ref is None:ref=a
                    assert a==ref,(sql,ref,a)
                    w.writerow([n,name,label,i,round(elapsed,3),a[0]])
            file.flush()
        con.close()
