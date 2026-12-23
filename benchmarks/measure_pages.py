"""Offline profile of page boundaries on flat columns. Trusted fixtures only."""
import csv
import sys
from pathlib import Path
import duckdb
import pyarrow.compute as pc
import pyarrow.parquet as pq

root=Path('.build/real')
def number(f,signed=True):
    n=shift=0
    while shift<70:
        b=f.read(1)[0]
        n|=(b&127)<<shift
        if b<128:
            return (n>>1)^-(n&1) if signed else n
        shift+=7
    raise ValueError('oversized compact integer')

def header(f):
    # Only the compact field types in these page headers and statistics.
    fields={}
    key=0
    while True:
        tag=f.read(1)[0]
        if not tag:
            return fields
        key=key+(tag>>4) if tag>>4 else number(f)
        kind=tag&15
        if kind in (1,2):
            value=kind==1
        elif kind in (4,5,6):
            value=number(f)
        elif kind==8:
            length=number(f,signed=False)
            assert length>=0
            f.seek(length,1)
            value=None
        elif kind==12:
            value=header(f)
        else:
            raise ValueError((kind,key))
        fields[key]=value

def spans(f,column):
    f.seek(column.data_page_offset)
    row=0
    while row<column.num_values:
        page=header(f)
        assert page[1] in (0,3) and page[3]>=0
        count=page[5][1] if page[1]==0 else page[8][3]
        assert count>0 and row+count<=column.num_values
        yield row,count,page[3]
        row+=count
        f.seek(page[3],1)

def profile(name,paths,key,condition,measure):
    groups=empty=pages=skips=payload=saved=total=hits=0
    for path in paths:
        src=pq.ParquetFile(path)
        idx=src.schema.names.index(measure)
        with path.open('rb') as f:
            for i in range(src.num_row_groups):
                mask=pc.fill_null(condition(src.read_row_group(i,columns=[key])[key]),False)
                groups+=1
                total+=len(mask)
                hits+=pc.sum(mask).as_py()
                if not pc.any(mask).as_py():
                    empty+=1
                    continue
                for row,count,size in spans(f,src.metadata.row_group(i).column(idx)):
                    pages+=1
                    payload+=size
                    if not pc.any(mask.slice(row,count)).as_py():
                        skips+=1
                        saved+=size
    writer.writerow([name,total,hits,groups,empty,pages,skips,payload,saved])

def controls():
    out=root/'selectivity'
    out.mkdir(exist_ok=True)
    con=duckdb.connect(config={'threads':1})
    # Same filter cardinality. Place the selected run at the start of each
    # group or distribute the matches throughout every page.
    for name,expr in [('clustered','i%122880<120'),('scattered','i%1024=0'),('dense','i%10<>0')]:
        con.execute(f"""COPY (SELECT ({expr})::INT AS k,
                    ((i*7919)%123457-60000)::INT AS v,
                    if(i%11=0,NULL,i-1000000)::BIGINT AS w
                    FROM range(3932160) t(i)) TO '{out/(name+'.parquet')}'
                    (FORMAT PARQUET, COMPRESSION SNAPPY, ROW_GROUP_SIZE 122880,
                     DATA_PAGE_SIZE_LIMIT 32768)""")
    con.close()

if __name__=='__main__':
    controls()
    writer=csv.writer(sys.stdout,lineterminator='\n')
    writer.writerow('case,rows,selected,groups,empty_groups,remaining_pages,empty_pages,payload_bytes,skippable_bytes'.split(','))
    hits=sorted(root.glob('hits/[0-7].parquet'))
    taxi=sorted(root.glob('yellow/0[1-8].parquet'))
    profile('hits-search',hits,'SearchPhrase',lambda x:pc.not_equal(x,b''),'ResolutionWidth')
    profile('hits-rare',hits,'RegionID',lambda x:pc.equal(x,1),'UserID')
    profile('taxi-airport',taxi,'PULocationID',lambda x:pc.equal(x,132),'passenger_count')
    profile('taxi-rare',taxi,'PULocationID',lambda x:pc.equal(x,1),'passenger_count')
    profile('tpch',sorted(root.glob('sf1/balanced/*.parquet')),'quantity',lambda x:pc.equal(x,1),'cents')
    for path in sorted(root.glob('selectivity/*.parquet')):
        profile(path.stem,[path],'k',lambda x:pc.equal(x,1),'v')
