"""Profile actual tag lengths on a bounded sample of existing Parquet columns."""
from pathlib import Path
import csv
import sys
from page_rows import pages, pq, Footer


def count(src, size, counts):
    cur = Footer(src,set())
    assert cur.number()==size
    i = cur.i
    pos = 0
    while i<len(src):
        guarded = len(src)-i>=65 and size-pos>=64
        tag = src[i]
        i += 1
        command = tag&3
        n = (tag>>2)+1
        distance = 0
        if command==0:
            if n>60:
                k = n-60
                n = int.from_bytes(src[i:i+k],'little')+1
                i += k
                guarded = False
            i += n
        else:
            if command==1:
                n = 4+((tag>>2)&7)
                distance = (tag>>5)*256 + src[i]
                i += 1
            else:
                k = 2 if command==2 else 4
                distance = int.from_bytes(src[i:i+k],'little')
                i += k
                if command==3:
                    guarded = False
            assert 0 < distance <= pos
            if distance<16:
                guarded = False
        pos += n
        counts[0]+=1
        counts[1]+=n
        counts[2+command]+=1
        counts[6]+=int(guarded)
        counts[7]+=int(guarded and n>16)
        counts[8]+=int(guarded and n>32)
        counts[9]+=int(guarded and 16<=distance<64)
        counts[10]+=int(command>0 and distance<16)
    assert i==len(src) and pos==size


def report():
    out = csv.writer(sys.stdout,lineterminator='\n')
    out.writerow('dataset column commands bytes literal copy1 copy2 copy4 interior gt16 gt32 near short'.split())
    for name,cols in [('hits',['URL','Title','SearchPhrase','UserID']),
                      ('sf10/balanced',['quantity','cents']),('yellow_narrow',['PULocationID','cents'])]:
        files = sorted(Path('.build/real',name).glob('*.parquet'))
        assert files
        for key in cols:
            counts = [0]*11
            for path in files:
                t = pq.ParquetFile(path)
                with path.open('rb') as f:
                    for group in range(t.num_row_groups):
                        c = t.metadata.row_group(group).column(t.schema.names.index(key))
                        assert c.compression=='SNAPPY'
                        start = c.dictionary_page_offset or c.data_page_offset
                        for k,raw,z,n,e,h in pages(path,c):
                            f.seek(start+c.total_compressed_size-h)
                            count(f.read(z),raw,counts)
                            if counts[0]>=300000:
                                break
                        if counts[0]>=300000:
                            break
                if counts[0]>=300000:
                    break
            out.writerow([name,key,*counts])


if __name__=='__main__':
    report()
