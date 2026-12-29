"""Execute the actual bound route through the transfer to the scan, without executing a query."""
import sys, struct, random
from pathlib import Path
from tempfile import TemporaryDirectory
import pyarrow as pa
import pyarrow.parquet as pq
from live import ROOT
sys.path.insert(0,str(ROOT/'tests/sql'))
from machine import PlanMachine, SQL, READER, STACK, words, uc
EXE=ROOT/'.build/vm-input/ml32/bound'
def packed(files):
    keys=sorted(set().union(*files))
    nw=(len(files)+31)//32
    return struct.pack('<4sIII',b'ZDI1',len(files),4+4*nw,len(keys))+b''.join(
        struct.pack('<i',k)+sum(1<<i for i,f in enumerate(files) if k in f).to_bytes(4*nw,'little') for k in keys)
def packed_pages(parts,lengths,tags):
    data=bytearray()
    masks=bytearray()
    keys=sorted(set().union(*parts))
    nw=(len(parts)+31)//32
    for k in keys:
        bits=sum(1<<i for i,p in enumerate(parts) if k in p)
        data.extend(struct.pack('<iI',k,len(masks))+bits.to_bytes(nw*4,'little'))
        masks.extend(tags[i,k] for i,p in enumerate(parts) if k in p)
    return struct.pack('<4sIII',b'ZDP1',len(parts),8+4*nw,len(keys))+bytes(data+masks)+struct.pack('<'+'H'*len(lengths),*lengths)
def probe(query,files,path,raw,col='k',opened=True,debug=False,groups=False,pages=False):
    names=[f'shard{i}' for i in range(len(files))]
    exe=EXE.with_name('paged' if pages else 'grouped') if groups else EXE
    machine=PlanMachine(query,path,files=names,executable=exe,trace=debug)
    ref=STACK+0xa0000
    machine.m.mem_write(ref,col.encode()+b':catalog\x00')
    machine.m.mem_write(STACK+32,words(ref))
    machine.inputs[ref+len(col)+1]=raw
    machine.run()
    assert machine.status is None,(query,machine.status,list(machine.trail))
    assert (len(machine.opened)==2)==opened,(query,machine.opened)
    n=machine.u64(machine.sp)
    args=[machine.text(machine.u64(machine.sp+8+8*i)) for i in range(1,n)]
    if debug:print(args, machine.calls)
    selected=[int(s[5:]) for s in args if s.startswith('shard')]
    if groups:
        pointers=[machine.u64(machine.sp+8+8*(i+1)+0x20000) for i,s in enumerate(args,1) if s.startswith('shard')]
        masks=[machine.text(v).split(',')[0] if v else '' for v in pointers]
        if pages:
            return selected,masks,[bytes(machine.m.mem_read(v+8192,len(m))) if v else b'' for v,m in zip(pointers,masks)]
        return selected,masks
    return selected
def test():
    random.seed(207)
    cases=0
    with TemporaryDirectory() as d:
        path=Path(d)/'s.parquet'
        pq.write_table(pa.table({'k':pa.array([1,2],pa.int32()),'other':pa.array([1,-3],pa.int32())}),path)
        for size in [1,2,7,8,9,16,31,32,33,64,65,96,128,129,255,256]:
            universe=[-2147483648,-11,-1,0,1,2,2147483647]+random.sample(range(4,100000),22)
            files=[set(random.sample(universe,random.randrange(6))) for _ in range(size)]
            data=packed(files)
            for j in range(18):
                keys=random.sample(universe,j%16+1)
                pred=f'k={keys[0]}' if len(keys)==1 else 'k in ('+','.join(map(str,keys))+')'
                if j%3==1:pred='other >= -10 AND '+pred
                if j%3==2:pred+=' AND other != 9'
                query='select count(*),sum(other) from t where '+pred
                expected=[i for i,f in enumerate(files) if f.intersection(keys)] or list(range(size))
                assert probe(query,files,path,data)==expected,(size,query)
                cases+=1
            for pred in ['k=2 or other=5','k=-4 and other=2 or other=0','k between 1 and 9','k=2147483648','k=-2147483649','other=7','k is null','k <> 0','k>2','k=9223372036854775807']:
                q='select count(*) from t where '+pred
                assert probe(q,files,path,data,opened=False)==list(range(size)),q
                cases+=1
            for bad in [data[:5],b'BAD!'+data[4:],data[:8]+bytes(4)+data[12:],data+b'a',packed(files+[set()])]:
                q='select count(*) from t where k=1'
                assert probe(q,files,path,bad)==list(range(size))
                cases+=1
        for lengths in ([1],[256],[17,8,47,8,1],[1]*256,[2]*128,[31,32,33,64,96],[8]*32):
            parts=[set(random.sample(universe,random.randrange(5))) for _ in range(sum(lengths))]
            raw=b'ZDG1'+packed(parts)[4:]+struct.pack('<'+'H'*len(lengths),*lengths)
            tags={(i,k):((k*97+i*53)%255)+1 for i,p in enumerate(parts) for k in p}
            pg=packed_pages(parts,lengths,tags)
            for j in range(32):
                keys=random.sample(universe,j%16+1) if j else [0x123456]
                pred=f'k={keys[0]}' if len(keys)==1 else 'k in ('+','.join(map(str,keys))+')'
                sql='select count(*), sum(other) from t where '+pred
                if j%3==2:sql+=' and other >= 0'
                pos=0;chosen=[];masks=[];expected_pages=[]
                for i,L in enumerate(lengths):
                    selector=''.join('1' if v.intersection(keys) else '0' for v in parts[pos:pos+L][::-1])
                    pos+=L
                    if '1' in selector:
                        chosen.append(i);masks.append(selector)
                        values=bytearray(L)
                        if j%3!=2:
                            for offset in range(L):
                                for k in keys:values[offset]|=tags.get((pos-1-offset,k),0)
                        expected_pages.append(bytes(values))
                default=(list(range(len(lengths))),['']*len(lengths))
                got=probe(sql,lengths,path,raw,groups=True)
                assert got==((chosen,masks) if chosen else default),(got,chosen,masks)
                got=probe(sql,lengths,path,pg,groups=True,pages=True)
                default_p=(*default,[b'']*len(lengths))
                assert got==((chosen,masks,expected_pages) if chosen else default_p),(j,sql,got,expected_pages)
                cases+=2
            for bad in [raw[:-2],raw+b'aa',raw[:-2]+bytes(2),raw[:-2]+b'\xff\xff',b'ZDI1'+raw[4:]]:
                assert probe(sql,lengths,path,bad,groups=True)==default
                cases+=1
            assert probe(sql+' or other=9',lengths,path,raw,opened=False,groups=True)==default
            cases+=1
            for bad in [pg[:16],pg[:-2]+bytes(2),pg[:-2]+b'\xff\xff',raw]:
                assert probe(sql,lengths,path,bad,groups=True,pages=True)==default_p
                cases+=1
    print(cases,'plan and route checks passed')
if __name__=='__main__':test()
