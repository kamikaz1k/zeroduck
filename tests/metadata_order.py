"""Re-encode Compact Protocol field headers in test files only. Leave page bytes intact."""
from pathlib import Path
import pyarrow as pa
import pyarrow.parquet as pq
import duckdb

def uint(n):
    b=bytearray()
    while n>127:
        b.append(128|(n&127))
        n>>=7
    b.append(n)
    return bytes(b)

class Footer:
    def __init__(self, raw, targets, malformed=None):
        self.raw=raw
        self.i=0
        self.targets=targets
        self.malformed=malformed
    def byte(self):
        self.i+=1
        return self.raw[self.i-1]
    def number(self):
        n=shift=0
        while True:
            b=self.byte()
            n|=(b&127)<<shift
            if b<128: return n
            shift+=7
    def value(self,t,path):
        start=self.i
        if t in (1,2): pass
        elif t==3:self.i+=1
        elif t in (4,5,6):self.number()
        elif t==7:self.i+=8
        elif t==8:
            n=self.number()
            self.i+=n
        elif t==9:
            h=self.byte()
            n=h>>4
            if n==15:n=self.number()
            return self.raw[start:self.i]+b''.join(self.value(h&15,path) for _ in range(n))
        elif t==12:
            last=0
            fields=[]
            while (header:=self.byte()):
                fid=last+(header>>4) if header>>4 else self.number()//2
                last=fid
                fields.append((fid,header&15,self.value(header&15,path+(fid,))))
            rewrite=path in self.targets
            if rewrite and self.malformed!='explicit-only': fields.reverse()
            last=0
            out=bytearray()
            for i,(fid,typ,data) in enumerate(fields):
                if rewrite and self.malformed and i==1:
                    if self.malformed=='duplicate':fid=last
                    if self.malformed=='zero':fid=0
                    if self.malformed=='negative':fid=-1
                if 1<=fid-last<=15 and not (rewrite and self.malformed in ('all-explicit','explicit-only')):
                    out.append((fid-last)*16+typ)
                else:
                    out.append(typ)
                    out.extend(uint(2*fid if fid>=0 else -2*fid-1))
                out.extend(data)
                last=fid
            return bytes(out)+b'\0'
        else: raise ValueError(t)
        return self.raw[start:self.i]

def rewrite(source,dest,targets,malformed=None):
    raw=source.read_bytes()
    size=int.from_bytes(raw[-8:-4],'little')
    original=raw[-8-size:-8]
    reader=Footer(original,targets,malformed)
    footer=reader.value(12,())
    assert reader.i==size and (not targets or footer!=original)
    dest.write_bytes(raw[:-8-size]+footer+len(footer).to_bytes(4,'little')+b'PAR1')

SCHEMA=(2,)
RG=(4,)
CHUNK=(4,1)
META=(4,1,3)
ALL={SCHEMA,RG,CHUNK,META,(),META+(12,)}
def fixtures(out):
    out.mkdir(exist_ok=True,parents=True)
    db=duckdb.connect(config={'threads':1})
    for writer in ['arrow','duck']:
        name='order-'+writer
        source=out/(name+'.parquet')
        sql="""SELECT i AS id, if(i%11=0,NULL,(i%19)::INTEGER) k,
                if(i%13=3,NULL,i-2400) v, CASE WHEN i%7=0 THEN NULL WHEN i%5=0 THEN 'blue'
                WHEN i%3=1 THEN 'red' ELSE '' END s FROM range(6789) t(i)"""
        rows=db.sql(sql).to_arrow_table()
        if writer=='arrow':
            pq.write_table(rows,source,row_group_size=1171,compression='snappy',data_page_version='2.0',write_page_checksum=True)
        else:
            db.execute(f"COPY ({sql}) TO '{source}' (FORMAT PARQUET,COMPRESSION SNAPPY,ROW_GROUP_SIZE 2048)")
        for label,targets in [('schema',{SCHEMA}),('chunk',{CHUNK}),('meta',{META}),('group',{RG}),('all',ALL),('explicit',ALL),('ordered',ALL)]:
            dest=out/f'{name}-{label}.parquet'
            rewrite(source,dest,targets,{'explicit':'all-explicit','ordered':'explicit-only'}.get(label))
            assert pq.read_table(dest,page_checksum_verification=True).equals(rows)
            assert db.sql('select * from read_parquet(?) order by id',params=[str(dest)]).to_arrow_table().equals(rows)
        for label in ('duplicate','zero','negative'):
            rewrite(source,out/f'{name}-{label}.parquet',{META},label)
        if writer=='arrow':
            # Unselected id changes width, while selected fields stay identical.
            changed=out/'order-width.parquet'
            pq.write_table(rows.set_column(0,'id',rows['id'].cast(pa.int32())),changed)
            rewrite(changed,out/'order-width-reordered.parquet',ALL)
        raw=source.read_bytes()
        n=int.from_bytes(raw[-8:-4],'little')
        footer=raw[-8-n:-8]
        for label,body in {
            'trailing':footer+b'\0',
            'bool-list':b'\x19\xf1'+uint(2**40)+footer,
            'oversize':b'\x19\xfc'+uint(2**40)+footer,
            'depth':b'\x1c'*32+footer+b'\0'*32,
            'truncated':b'\x0c\x80',
            'field32':b'\x05\x40\x00'+footer,
            'wide-gap':footer[:-1]+b'\x05\x3e\x00\x00',
        }.items():
            (out/f'{name}-{label}.parquet').write_bytes(raw[:-8-n]+body+len(body).to_bytes(4,'little')+b'PAR1')
    db.close()

if __name__=='__main__':
    fixtures(Path('.build/order'))
