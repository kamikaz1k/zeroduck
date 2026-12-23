"""Offline physical row and selection counts for the four grouped reports."""
from collections import Counter, defaultdict
import csv
from pathlib import Path
import sys

import pyarrow.compute as pc
from page_rows import Footer, pages, pa, pq


def inventory(root):
    paths=sorted(Path(root).glob('*.parquet'),key=lambda p:int(p.stem))
    assert len(paths)==100
    totals=defaultdict(Counter)
    total_rows=0
    for path in paths:
        reader=pq.ParquetFile(path)
        total_rows+=reader.metadata.num_rows
        with path.open('rb') as stream:
            for i in range(reader.num_row_groups):
                meta=reader.metadata.row_group(i)
                data=reader.read_row_group(i,columns=['SearchPhrase','MobilePhoneModel','RegionID'],use_threads=False)
                assert data.num_rows==meta.num_rows
                masks={'Q9':pc.is_valid(data['RegionID'])}
                for key,name in [('Q11','MobilePhoneModel'),('Q14','SearchPhrase')]:
                    masks[key]=pc.fill_null(pc.greater(pc.binary_length(data[name]),0),False)
                masks['Q15']=masks['Q14']
                for column,reports in [('UserID',('Q9','Q11','Q14')),('SearchEngineID',('Q15',))]:
                    desc=meta.column(reader.schema.names.index(column))
                    assert desc.compression=='SNAPPY' and desc.statistics.null_count==0
                    offset=desc.dictionary_page_offset or desc.data_page_offset
                    pos=0
                    for kind,size,stored,n,enc,span in pages(path,desc):
                        if kind==2:
                            continue
                        info=Counter(rows=n,pages=1)
                        width=0
                        if enc in (2,8):
                            stream.seek(offset+desc.total_compressed_size-span)
                            raw=pa.decompress(stream.read(stored),size,codec='snappy').to_pybytes()
                            p=Footer(raw,set())
                            p.i=4+int.from_bytes(raw[:4],'little')
                            width=p.byte()
                            assert 0<width<=24
                            runs=packed=repeated=0
                            while p.i<len(raw):
                                header=p.number()
                                count=header>>1
                                assert count>0
                                if header&1:
                                    p.i+=count*width
                                    packed+=min(8*count,n-repeated-packed)
                                else:
                                    p.i+=(width+7)//8
                                    repeated+=count
                                    runs+=1
                            assert p.i==len(raw) and repeated+packed==n
                            info.update(runs=runs,packed=packed,repeated=repeated)
                        else:
                            assert enc==0
                            info['plain']=n
                        for key in reports:
                            counter=totals[key,width]
                            counter.update(info)
                            counter['kept']+=pc.sum(masks[key].slice(pos,n)).as_py()
                        pos+=n
                    assert pos==meta.num_rows
    out=csv.writer(sys.stdout,lineterminator='\n')
    fields='pages rows kept plain repeated runs packed'.split()
    out.writerow(['report','width',*fields])
    for (key,width),counts in sorted(totals.items(),key=lambda k:(int(k[0][0][1:]),k[0][1])):
        assert counts['rows']==counts['plain']+counts['repeated']+counts['packed']
        assert counts['kept']<=counts['rows']
        out.writerow([key,width,*(counts[field] for field in fields)])
    for key in masks:
        assert sum(c['rows'] for (report,w),c in totals.items() if report==key)==total_rows


if __name__=='__main__':
    inventory('.build/real/hits')
