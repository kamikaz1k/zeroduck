"""Small synthetic inputs for the two-sample driver. Never read real data."""
from pathlib import Path
import sys
import pyarrow as pa
import pyarrow.parquet as pq
from sample_lists import SAMPLES


def make(sample,index):
    # Eight mandatory leaders with eighteen tied contenders in one set.
    # Every rank has a different count in the other set.
    groups=[(key,r) for key in range(26)
            for r in range(30-key if sample=='spaced' or key<8 else 5)]
    rows=[]
    for j,(key,r) in enumerate(groups):
        number=(index<<32)+j
        label=f'group-{key:02d}'.encode()
        url=(b'https://' if key%2 else b'http://')+label
        rows.append((key-13,r%6,number,b'lng'+bytes([key]),None if r==2 else label,
                     label,label,label,url,key%7,label,-index*10000+j,
                     (b'www.' if key%3 else b'x.')+label))
    rows.extend([(None,None,None,None,None,None,None,None,None,None,None,None,None),
                 (None,0,0,b'',b'',b'',b'',b'',b'',None,b'',0,b'')])
    names=('OS UserAgent UserID BrowserLanguage UTMSource Title BrowserCountry UserAgentMinor '
           'OriginalURL SearchEngineID UTMCampaign ClientIP Referer').split()
    types={'OS':pa.int32(),'UserAgent':pa.int32(),'UserID':pa.int64(),'SearchEngineID':pa.int32(),'ClientIP':pa.int32()}
    schema=pa.schema([(name,types.get(name,pa.binary())) for name in names])
    return pa.Table.from_arrays(list(zip(*rows,strict=True)),schema=schema)


if __name__=='__main__':
    folder=Path(sys.argv[1])
    assert folder.name=='sample-fixtures' and folder.parent.name=='vm-input'
    hits=folder/'hits'
    hits.mkdir(parents=True,exist_ok=True)
    for sample,ids in SAMPLES.items():
        total=0
        for i,index in enumerate(ids):
            table=make(sample,index)
            pq.write_table(table,hits/f'{index}.parquet',use_dictionary=i%2==0,
                           compression='snappy' if i%4<2 else 'NONE',row_group_size=173)
            total+=len(table)
        print(sample,total)
