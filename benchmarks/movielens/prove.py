"""Prove local invariants over actual packed instructions. No whole-program claim."""
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from live import ROOT, RESULTS, WORK, write
sys.path.insert(0,str(ROOT/'verification'))
from cases import Case,U64
from images import invoke,digest,require
from toolchain import zero,proof_env,ZERO_VERSION
from proofs import command,stage,evaluate
from specs import integer,obligation,buf,param,result,byte,eq,le,lt,band,bor,add,sub,mul,shl,shr,wide,load,lit
from receipts import check_receipt

BIN=ROOT/'.build/vm-input/ml32'
# Offsets in 4-byte instructions, relative to the end of the ELF headers.
def checks():
    lo,hi,mid=param('lo'),param('hi'),result('mid')
    yield ('probe',78,80,'midpoint',[('lo','x10'),('hi','x11')],dict(mid='x12'),
        [eq(mid,shr(add(lo,hi),1)),le(lo,mid),lt(mid,hi)],
        [lt(lo,hi),le(hi,0xffffffff)],
        [Case(dict(lo=a,hi=b),dict(mid=(a+b)//2)) for a,b in [(0,1),(1,2),(2,7),(0xfffffffe,0xffffffff),(7,0xffffffff)]])
    n=param('units')
    yield ('probe',40,43,'stride',[('units','x21')],dict(words='x9'),
        [eq(result('words'),add(shr(add(n,31),5),1)),le(2,result('words')),le(result('words'),9)],
        [le(1,n),le(n,256)],[Case(dict(units=i),dict(words=1+(i+31)//32)) for i in range(1,257)])
    a,b,union=param('left'),param('right'),result('union')
    yield ('probe',95,96,'union',[('left','x17'),('right','x14')],dict(union='x17'),
        [eq(union,bor(a,b)),eq(band(union,a),a),eq(band(union,b),b)],
        [le(a,0xffffffff),le(b,0xffffffff)],
        [Case(dict(left=x,right=y),dict(union=x|y)) for x in (0,1,0xffff0000,0xffffffff) for y in (0,1,0x80000000,255)])
    k,base=param('slot'),param('base')
    yield ('build',193,198,'ordinal',[('slot','x15'),('base','x10')],dict(addr='x16',bit='x14'),
        [eq(result('addr'),add(base,shr(k,3))),lt(result('addr'),add(base,32)),
         eq(result('bit'),shl(1,band(k,7))),le(1,result('bit')),le(result('bit'),128)],
        [lt(k,256),le(base,U64-36)],
        [Case(dict(slot=i,base=200),dict(addr=200+i//8,bit=1<<(i%8))) for i in range(256)])
    # First half of the per-group iteration. Read the correct word for all
    # 256 positions and select the bit with the same numbering as the builder.
    bit=band(shr(byte('mask',shr(k,3)),band(k,7)),1)
    head=(74204-176)//4+64
    mask=bytes((i*79)%256 for i in range(32))
    yield ('grouped',head+217,head+221,'membership',[(buf('mask',32),'x24'),('slot','x10')],dict(bit='x13'),
        [eq(result('bit'),bit),le(result('bit'),1)],[lt(k,256)],
        [Case(dict(mask=mask,slot=i),dict(bit=(mask[i//8]>>(i%8))&1)) for i in range(256)])
    yield ('pbuild',25,28,'posting-stride',[('units','x24')],dict(words='x9'),
        [eq(result('words'),add(shr(add(n,31),5),2)),le(3,result('words')),le(result('words'),10)],
        [le(1,n),le(n,256)],[Case(dict(units=i),dict(words=2+(i+31)//32)) for i in range(1,257)])
    tag=shr(k,8)
    yield ('pbuild',210,213,'page-bit',[('slot','x15')],dict(bit='x6',tag='x15'),
        [eq(result('tag'),tag),eq(result('bit'),shl(1,tag)),le(1,result('bit')),le(result('bit'),128)],
        [lt(k,2048)],[Case(dict(slot=i),dict(bit=1<<(i>>8),tag=i>>8)) for i in range(2048)])
    # The following tbnz tests bit zero. This does not prove that the page
    # metadata itself is well formed or that the chosen bucket is correct.
    bits=param('bits')
    yield ('paged',18860,18861,'page-test',[('bits','x4'),('slot','x14')],dict(check='x4'),
        [eq(result('check'),shr(bits,k)),eq(band(result('check'),1),shr(band(bits,shl(1,k)),k))],
        [lt(k,8),lt(bits,256)],
        [Case(dict(bits=b,slot=i),dict(check=b>>i)) for i in range(8) for b in range(256)])

    yield ('delta',37,39,'slot-address',[('token','x9'),('base','x19')],dict(addr='x10'),
        [eq(result('addr'),add(base,shl(band(param('token'),255),5))),
         le(base,result('addr')),le(result('addr'),add(base,8160))],
        [le(base,U64-8192)],
        [Case(dict(token=v,base=4096),dict(addr=4096+32*(v&255))) for v in (0,1,255,256,U64)])
    yield ('delta',54,56,'live-midpoint',[('lo','x15'),('hi','x16')],dict(mid='x17'),
        [eq(mid,shr(add(lo,hi),1)),le(lo,mid),lt(mid,hi)],
        [lt(lo,hi),le(hi,131072)],
        [Case(dict(lo=a,hi=b),dict(mid=(a+b)//2)) for a,b in [(0,1),(0,65537),(131071,131072)]])
    # Both a match and unavailable coverage enter this basic block. Check
    # the entire read/modify/write on an arbitrary existing response mask.
    # The contract begins at the mark block, not at the lookup dispatch.
    off=shr(k,3)
    before=byte('mask',off)
    after=wide(load('mask',off,8,'post'))
    bit=shl(1,band(k,7))
    examples=[]
    for original in (bytes(32),mask,bytes([255])*32):
        for pos in range(256):
            updated=bytearray(original)
            updated[pos//8]|=1<<(pos%8)
            examples.append(Case(dict(mask=original,slot=pos),dict(marked=updated[pos//8]),
                                 post=dict(mask=bytes(updated))))
    yield ('delta',64,72,'mark-candidate',[(buf('mask',32,'readwrite'),'x21'),('slot','x25')],
        dict(marked='x11'),[dict(op='frame_outside',ptr='mask',off=off,len=lit(1)),
        eq(after,bor(before,bit)),eq(result('marked'),after),eq(band(after,bit),bit),
        eq(band(after,before),before)],[lt(k,256)],examples)
    n,v,base=param('rows'),param('bitmap'),param('base')
    count=result('bytes')
    yield ('ingest',28,30,'validity-width',[('rows','x24')],dict(bytes='x9'),
        [eq(count,shr(add(n,7),3)),le(n,mul(count,8)),lt(mul(count,8),add(n,8)),le(count,131072)],
        [le(n,1048576)],[Case(dict(rows=i),dict(bytes=(i+7)//8)) for i in (0,1,7,8,9,1048576)])
    yield ('ingest',33,36,'decoded-frame',[('rows','x24'),('bitmap','x25'),('base','x19')],
        dict(bytes='x2',addr='x26'),[eq(count,add(shl(n,2),v)),eq(result('addr'),add(base,shl(n,2))),
        le(add(base,count),add(base,0x440000)),le(result('addr'),add(base,count))],
        [le(n,1048576),le(v,131072),le(base,U64-0x900000)],
        [Case(dict(rows=i,bitmap=j,base=65536),dict(bytes=4*i+j,addr=65536+4*i))
         for i in (0,9,1048576) for j in (0,(i+7)//8)])
    key=param('key')
    yield ('ingest',47,48,'signed-order',[('key','x10')],dict(biased='x10'),
        [eq(result('biased'),band(add(key,0x80000000),0xffffffff))],
        [le(key,0xffffffff)],[Case(dict(key=i),dict(biased=i^0x80000000))
         for i in (0,1,0x7fffffff,0x80000000,0xffffffff)])

def prove(tmp,z,env,check,negative=False):
    image,start,end,name,registers,outputs,post,pre,cases=check
    if negative:
        assert name=='midpoint'
        name='wrong-midpoint'
        post=[lt(param('lo'),result('mid'))]
    inputs=[(integer(arg) if isinstance(arg,str) else arg,reg) for arg,reg in registers]
    readonly=not any(p.get('access')=='readwrite' for p,_ in inputs)
    o=obligation(name,inputs,outputs,post,requires=pre,bounds=(start,end),exits=(end,),readonly=readonly)
    source=ROOT/'engine/index'/(image+'.hex') if image in ('probe','build','delta','ingest') else WORK/(image+'.hex')
    raw=(BIN/image).read_bytes()
    off=176+start*4
    code=raw[off:176+end*4]
    folder=tmp/name
    stage(folder,o)
    if not negative:evaluate(z,folder,cases)
    (folder/'smt2').mkdir()
    args=command(z,'prove',folder)+['--hex',source,'--offset',hex(off),'--length',str(len(code)),
        '--hints',folder/'hints.json','--no-cache','--jobs','1','--solver','z3','--smt-only',
        '--timeout-ms','60000','--crosscheck-solver',f'--fragment-exit={len(code)}','--emit-smt2',folder/'smt2']
    r=invoke(args,folder,env=env,output=folder/'receipt.json',ok=not negative)
    print(image,name,r['verdict'],flush=True)
    info=dict(image=image,name=name,sha256=digest(raw),offset=off,bytes=len(code),verdict=r['verdict'])
    if negative:
        require(r['verdict']=='REFUTED' and r['code_sha256']==digest(code) and r['counterexample']['unweakened'],'expected an original counterexample')
    else:
        info.update(cases=len(cases),solver=r['solver_version'],secondary=r['secondary_solver_version'],
                    **check_receipt(r,code,folder,'smt-only',True))
    return info

if __name__=='__main__':
    z=zero()
    env=proof_env(True)
    with TemporaryDirectory(dir=WORK) as temp:
        tmp=Path(temp)
        checks=list(checks())
        data=[prove(tmp,z,env,check) for check in checks]
        bad=prove(tmp,z,env,checks[0],True)
        write(RESULTS/'proofs.json',dict(zero=ZERO_VERSION,local=data,negative_control=bad))
