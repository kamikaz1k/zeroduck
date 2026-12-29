"""Transport of eligible Parquet INT32 dictionaries for membership only.

A dictionary page contains PLAIN values before compression. Emit its
unchanged compressed body under a required PLAIN column header in a
temporary file. Only the existing ZeroLang reader decodes these values.
This is not the file on which a user's SQL predicate is evaluated.
"""
from struct import pack
from zlib import crc32
from common import PER_FILE
from remote_data import natural

class Unsupported(ValueError):pass

def require(ok):
    if not ok:raise Unsupported('unexpected Parquet metadata or page')

class Cursor:
    # Compact Protocol subset for this pinned corpus. Reject unknown types,
    # duplicates and excessive lengths before attempting to use the shortcut.
    def __init__(self,body):
        self.body=body
        self.at=0
    def take(self,n):
        require(0<=n<=len(self.body)-self.at)
        self.at+=n
        return self.body[self.at-n:self.at]
    def byte(self):return self.take(1)[0]
    def number(self):
        n=0
        for i in range(0,70,7):
            b=self.byte()
            n|=(b&127)<<i
            if b<128:
                require(n<1<<64)
                return n
        raise Unsupported('overlong number')
    def zigzag(self):
        n=self.number()
        return n//2 if n%2==0 else -(n//2)-1
    def read(self,kind=12,depth=0):
        require(depth<=15)
        if kind==12:
            last=0
            fields={}
            while (header:=self.byte()):
                fid=last+(header>>4) if header>>4 else self.zigzag()
                require(1<=fid<=32767 and fid not in fields)
                last=fid
                fields[fid]=self.read(header&15,depth+1)
            return fields
        if kind==9:
            tag=self.byte()
            n=tag>>4
            if n==15:n=self.number()
            require(n<=65536 and n<=len(self.body)-self.at)
            return [self.read(tag&15,depth+1) for _ in range(n)]
        if kind in (1,2):return kind==1
        if kind==3:return self.byte()
        if kind in (4,5,6):return self.zigzag()
        if kind==7:return self.take(8)
        if kind==8:return self.take(self.number())
        raise Unsupported('unsupported field')

def all_encoded(stats):
    if type(stats) is not list:return False
    dictionary=data=0
    for row in stats:
        if type(row) is not dict or any(type(row.get(k)) is not int for k in (1,2,3)):return False
        page,enc,n=row[1],row[2],row[3]
        if n<=0:return False
        if page==2 and enc==0:dictionary+=n
        elif page in (0,3) and enc in (2,8):data+=n
        else:return False
    return dictionary==1 and data>0

def spans(footer,parts,size,*,partial=False):
    """Return dictionary intervals or None for an unsupported footer.

    With partial=True, a None *entry* requires scanning that entire group.
    A mixed column's dictionary cannot account for its PLAIN data pages.
    """
    try:
        require(footer[-4:]==b'PAR1' and int.from_bytes(footer[-8:-4],'little')==len(footer)-8)
        c=Cursor(footer[:-8])
        doc=c.read()
        require(c.at==len(c.body) and len(doc[4])==len(parts))
        schema=doc[2]
        require(schema[0][5]==3 and len(schema)==4 and schema[2][4]==b'feature_id')
        require(schema[2][1]==1 and schema[2][3] in (0,1) and not set(schema[2])&{5,6,7,8,10})
        out=[]
        for group,p in zip(doc[4],parts,strict=True):
            chunk=group[1][1]
            require(not set(chunk)&{1,8,9})
            col=chunk[3]
            require(col[1]==1 and col[3]==[b'feature_id'] and col[4]==1)
            require(col[5]==group[3] and group[3]>0)
            require(col.get(11,col[9])==p.lo and p.hi==p.lo+col[7] and p.hi<=size-len(footer))
            require(4<=p.lo<=col[9]<p.hi)
            if partial and (11 not in col or not all_encoded(col.get(13))
                            or col.get(12,{}).get(3)==group[3]):
                out.append(None)
                continue
            require(11 in col)
            require(4<=p.lo<col[9]<p.hi and all_encoded(col.get(13)))
            out.append((p.lo,col[9]))
        return out
    except (Unsupported,KeyError,TypeError,IndexError):return None

def page(block):
    c=Cursor(block)
    header=c.read()
    try:
        n=header[7][1]
        require(header[1]==2 and header[7][2]==0 and 1<=n<=131072)
        require(header[2]==4*n and 0<header[3]==len(block)-c.at)
        compressed=block[c.at:]
        if 4 in header:require(crc32(compressed)==header[4]&0xffffffff)
        return n,compressed
    except (KeyError,TypeError,IndexError) as e:
        raise Unsupported('bad dictionary page') from e

def struct_fields(*args):
    out=bytearray()
    prev=0
    for fid,kind,b in args:
        require(1<=fid-prev<=15)
        out.append((fid-prev)*16+kind)
        prev=fid
        out+=b
    out.append(0)
    return bytes(out)

def seq(kind,blocks):
    n=len(blocks)
    return bytes([min(15,n)*16+kind])+(natural(n) if n>=15 else b'')+b''.join(blocks)

def binary(s):return natural(len(s))+s
def value(v):return natural(v*2)
def i32(i,v):return i,5,value(v)
def i64(i,v):return i,6,value(v)

def as_column(blocks):
    require(0<len(blocks)<=PER_FILE)
    key=b'feature_id'
    schema=[struct_fields((4,8,binary(b'schema')),i32(5,1)),
            struct_fields(i32(1,1),i32(3,0),(4,8,binary(key)))]
    data=bytearray(b'PAR1')
    groups=[]
    total=0
    for block in blocks:
        n,raw=page(block)
        total+=n
        at=len(data)
        ph=struct_fields(i32(1,n),i32(2,0),i32(3,3),i32(4,3))
        header=struct_fields(i32(1,0),i32(2,4*n),i32(3,len(raw)),(5,12,ph))
        data.extend(header)
        data.extend(raw)
        size=len(data)-at
        logical=len(header)+4*n
        st=struct_fields(i32(1,0),i32(2,0),i32(3,1))
        meta=struct_fields(i32(1,1),(2,9,seq(5,[value(0),value(3)])),(3,9,seq(8,[binary(key)])),
                           i32(4,1),i64(5,n),i64(6,logical),i64(7,size),i64(9,at),(13,9,seq(12,[st])))
        chunk=struct_fields(i64(2,0),(3,12,meta))
        groups.append(struct_fields((1,9,seq(12,[chunk])),i64(2,logical),i64(3,n),i64(6,size)))
    footer=struct_fields(i32(1,2),(2,9,seq(12,schema)),i64(3,total),(4,9,seq(12,groups)))
    data.extend(footer)
    data.extend(pack('<I',len(footer)))
    data.extend(b'PAR1')
    return data
