"""Reorder intact data pages only. Keep page sizes, checksums and the footer."""
import pyarrow as pa
import pyarrow.parquet as pq
from metadata_order import Footer


class DataHeader(Footer):
    def value(self,t,path):
        if path in ((3,), (5,2), (8,4)):
            at=self.i
            self.fields[path]=self.number()//2
            self.i=at
        return super().value(t,path)


def move_ids(source,target,index,split=False):
    raw=source.read_bytes()
    col=pq.ParquetFile(source).metadata.row_group(0).column(index)
    cursor=DataHeader(raw,set())
    cursor.i=col.data_page_offset
    end=col.dictionary_page_offset+col.total_compressed_size
    plain=[]
    ids=[]
    while cursor.i<end:
        at=cursor.i
        cursor.fields={}
        cursor.value(12,())
        cursor.i+=cursor.fields[(3,)]
        encoding=cursor.fields.get((5,2),cursor.fields.get((8,4)))
        assert encoding in (0,2,8)
        (ids if encoding else plain).append(raw[at:cursor.i])
    assert cursor.i==end and ids and len(plain)>1
    pages=plain[:1]+ids+plain[1:] if split else plain+ids
    target.write_bytes(raw[:col.data_page_offset]+b''.join(pages)+raw[end:])
    assert len(raw)==target.stat().st_size
    return len(plain),len(ids)


def mixed_pages(out,check):
    n=19307
    for version in ('1.0','2.0'):
        for codec in ('SNAPPY','NONE','ZSTD'):
            name='revisit-'+version+'-'+codec
            path=out/(name+'.parquet')
            rows=pa.table({
                's':[None if i%17==0 else '' if i%3==2 else f'id-{i:06d}' for i in range(n)],
                'k':pa.array([i%37 for i in range(n)],pa.int32()),
                'v':[None if i%13==0 else i*31-11000 for i in range(n)]})
            pq.write_table(rows,path,compression=codec,data_page_size=4096,
                           dictionary_pagesize_limit=2048,write_batch_size=257,
                           write_page_checksum=True,use_dictionary=['s','v'],
                           data_page_version=version)
            for j in (0,2):
                move_ids(path,path,j,split=(j==2))
            actual=pq.read_table(path,page_checksum_verification=True)
            assert len(actual)==n and not actual['s'].equals(rows['s'])
            assert not actual['v'].equals(rows['v'])
            for prefix in ('','+','^'):
                names=' '.join([name]*3)
                check(names,'s','ne',':','*',prefix+'@',"s<>''")
                check(names,'k','ge',9,'v',prefix+'@','k>=9')
                check(names,'v','gt',-17,'v',prefix+'@','v > -17')
                check(names,'s','ne',':','v',prefix+'#',"s<>''",
                      prefix='--by k',group='k')
                check(names,'k','lt',17,'*',prefix+'#',"k<17 AND s<>''",
                      prefix='--by s --and s ne :',group='s',binary=True)
