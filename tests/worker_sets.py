"""Multi-file exact sets, worker scratch and dictionary membership."""
import pyarrow as pa
import pyarrow.parquet as pq
from metadata_order import Footer


def worker_sets(out,check):
    paths = []
    for j in range(12):
        n = 9277+11*j
        shared = [-(1<<63),(1<<63)-1,0,-1,1,None]
        values = [shared[i%6] if i%7<4 else (i+100003*j)*1000000007 for i in range(n)]
        # Include an embedded zero, empty string, shared hot values and
        # equal prefixes followed by long differing tails.
        strings = [None if v is None else '' if v==0 else
                   '雪\0'+('x'*(i%67))+'-'+str(v) for i,v in enumerate(values)]
        cols = {'k':pa.array(values,type=pa.int64()),'s':strings,
                'z':pa.array([None if i%31==0 else (i+3*j)%257-128 for i in range(n)],
                             type=pa.int32())}
        order = ('ksz','zsk','skz','kzs')[j%4]
        path = f'workers-{j}'
        paths.append(path)
        pq.write_table(pa.table({k:cols[k] for k in order}),out/(path+'.parquet'),
                       compression='SNAPPY' if j%5 else 'NONE',
                       use_dictionary=j%3!=1,data_page_version=('1.0','2.0')[j%2],
                       dictionary_pagesize_limit=(4096 if j%3==2 else 1048576),
                       write_page_checksum=True,write_batch_size=71,
                       row_group_size=6979,data_page_size=2047)
    names = ' '.join(paths+paths[::-1])
    for mode in ('@','+@','^@'):
        for col,op,arg,sql in (('k','nn',0,'$ IS NOT NULL'),('k','lt',0,'$<0'),
                               ('k','ge',77777,'$>=77777'),('z','gt',-77,'$> -77'),
                               ('z','eq',77,'$=77'),('s','in',':,雪,asdf',"s IN ('','雪','asdf')"),
                               ('s','starts_with',':','s IS NOT NULL'),
                               ('s','contains',':xxx',"contains(s,'xxx')"),
                               ('s','ne',':',"s<>''")):
            check(names,col,op,arg,'%',mode,sql)
        # Integer lists and compound predicates are outside scalar %.
        check(names,'z','in','0,77,-55','%',mode)
    check(names,'k','ge','-1&lt20','%','+@')
    check(names,'k','nn',0,'%2','+@','$ IS NOT NULL')
    check(names,'s','ne',':','%2','+@',"s<>''")
    # The footer remains valid. Require the parent to propagate an error
    # from scanning a later file, including repeated parallel invocations.
    good = out/'workers-6.parquet'
    data = bytearray(good.read_bytes())
    pg = pq.ParquetFile(good)
    for key in ('k','s'):
        col = pg.metadata.row_group(1).column(pg.schema.names.index(key))
        cursor = Footer(data,set())
        cursor.i = col.data_page_offset
        cursor.value(12,())
        data[cursor.i+3] ^= 1
    (out/'workers-corrupt.parquet').write_bytes(data)
    for mode in ('+@','^@'):
        check(names+' workers-corrupt','k','nn',0,'%',mode)
        check(names+' workers-corrupt','s','ne',':','%',mode)

    # Write a nine-entry dictionary but make four entries unreachable.
    # The length of this all-packed page is unchanged.
    name = 'workers-subset'
    path = out/(name+'.parquet')
    t = pa.Table.from_arrays([pa.array([i%9 for i in range(64)],type=pa.int32())],
                             schema=pa.schema([pa.field('k',pa.int32(),nullable=False)]))
    pq.write_table(t,path,compression='NONE',use_dictionary=True)
    c = pq.ParquetFile(path).metadata.row_group(0).column(0)
    raw = path.read_bytes()
    x = Footer(raw,set())
    x.i = c.data_page_offset
    x.value(12,())
    assert raw[x.i:x.i+2]==bytes([4,17])
    ids = [(i%5)*2 for i in range(64)]
    body = bytes([4,17]+[a+16*b for a,b in zip(ids[::2],ids[1::2])])
    assert x.i+len(body)==c.dictionary_page_offset+c.total_compressed_size
    path.write_bytes(raw[:x.i]+body+raw[x.i+len(body):])
    assert pq.read_table(path)['k'].to_pylist()==ids
    for mode in ('@','+@','^@'):
        check(' '.join([name]*9),'k','nn',0,'%',mode,'$ IS NOT NULL')
        check(' '.join([name]*9),'k','gt',3,'%',mode,'$>3')
