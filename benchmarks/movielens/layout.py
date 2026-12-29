"""Structural gates for the experimental ELFs, fixed branches and scratch maps."""
from hashlib import sha256
import csv
import struct
import capstone
from live import ROOT, RESULTS, write
BIN=ROOT/'.build/vm-input/ml32'
HEADER=176
READER=74204
SQL=(48816-HEADER)//4
SUFFIX=(READER-HEADER)//4
ARM=capstone.Cs(capstone.CS_ARCH_ARM64,0)
ARM.detail=True
TOOLS={'build':1076,'probe':656,'fold':1156,'pbuild':1072,'delta':816,'ingest':800}
READERS={'groups':74460,'bound':75036,'segments':74572,'grouped':75452,'capped':75532,
         'cut':74764,'paged':75868,'one':74572,'cut-one':74764,'keys':74572}
def word(data,p):
    begin=HEADER+4*p
    return data[begin:begin+4]
def decode(data,p):
    ins,=ARM.disasm(word(data,p),p*4)
    assert ins.mnemonic not in ('br','blr','udf','brk','hlt','smc','hvc','adr','adrp')
    if ins.group(capstone.CS_GRP_JUMP) or ins.mnemonic=='bl':
        q=ins.operands[-1].imm
        assert q%4==0 and 0<=q<len(data)-HEADER
        return q//4
def validate(name,data,baseline):
    assert len(data)=={**TOOLS,**READERS}[name]
    assert data[:8]==b'\x7fELF\x02\x01\x01\0'
    assert struct.unpack_from('<HHIQQ',data,16)==(2,183,1,0x400000+(48816 if name in READERS else HEADER),64)
    assert struct.unpack_from('<HHH',data,52)==(64,56,2)
    assert struct.unpack_from('<IIQQQQQQ',data,64)==(1,5,0,0x400000,0x400000,len(data),len(data),4096)
    assert struct.unpack_from('<IIQQQQQQ',data,120)==(0x6474e551,6,0,0,0,0,0,16)
    stop=(len(data)-HEADER)//4
    start=0
    if name in READERS:
        start=SUFFIX
        edges={}
        exits={}
        if name!='bound':
            edges.update({SQL+1612:0,SQL+1637:12,298:32,2642:52})
            exits.update({9:SQL+1613,30:SQL+1638,48:10459,50:73,60:1241,61:4940})
        if name in ('segments','cut','one','cut-one','keys'):
            edges[2165]=64
            exits.update({64+26:2192,64+27:73})
        if name in ('capped','paged'):
            edges[4748]=312
            exits.update({328:4635,331:4749})
        if name in ('cut','paged','cut-one'):
            hook=332 if name=='paged' else 92
            edges[10679]=hook
            exits.update({hook+45:8815,hook+47:8784})
        if name=='paged':
            for src,dst in [(64+158,332+48),(64+222,332+72),(332+60,64+192),
                            (332+71,64+170),(332+81,64+223)]:
                assert decode(data,SUFFIX+src)==SUFFIX+dst
        if name in ('bound','grouped','capped','paged'):
            at=0 if name=='bound' else 64
            edges[SQL+1604]=at
            assert decode(data,SQL+1604)==SUFFIX+at
            for i in range(66,104):
                if name=='paged' and i==88:continue
                ref=word((BIN/'probe').read_bytes(),i)
                assert word(data,SUFFIX+at+136+i-66)==(bytes.fromhex('1f2003d5') if i==70 else ref)
        extra=set()
        if name=='keys':
            base=(BIN/'one').read_bytes()
            assert {i for i in range(stop) if word(data,i)!=word(base,i)}=={5309,2159}
            assert decode(data,5309)==13891 and decode(data,2159)==5316
            extra.update((4748,5309,2159))
        if name in ('one','cut-one'):
            extra.add(4748)
            assert word(data,4748)==bytes.fromhex('df0600f1')
            base=(BIN/('segments' if name=='one' else 'cut')).read_bytes()
            changed={i for i in range(stop) if word(data,i)!=word(base,i)}
            assert changed==({4748} if name=='one' else {4748,18571,18574})
            if name=='cut-one':assert decode(data,18574)==18585
        assert {i for i in range(start) if word(data,i)!=word(baseline,i)}==edges.keys()|extra
        for src,dest in edges.items():assert decode(data,src)==start+dest
        assert data[:96]==baseline[:96] and data[112:HEADER]==baseline[112:HEADER]
    if name=='fold':
        base=(BIN/'build').read_bytes()
        assert {i for i in range((len(base)-HEADER)//4) if word(data,i)!=word(base,i)}=={59}
        assert decode(data,59)==225
    if name=='ingest':
        expected={9:16,14:20,22:128,26:16,27:32,31:16,36:100,38:128,40:46,45:49,51:40,
                  59:57,65:74,73:64,80:76,83:93,92:82,93:100,97:56,105:120,107:110,
                  109:104,111:16,116:104,126:144,131:16,132:137,135:128,139:16,141:17,
                  148:16,151:144,152:20}
        assert {i:j for i in range(stop) if (j:=decode(data,i)) is not None}==expected
        assert word(data,30).hex()=='3f0309eb' # validity length compared with ceil(n/8)
        assert 4*1048576+131072<=0x440000
        assert 0x440000+max(4*1048576,8+4*131072)<=0x840000
        assert 0x840000+4*65536<=0x900000
        reference=(BIN/'build').read_bytes()
        assert {i for i in range(48) if word(data,52+i)!=word(reference,128+i)}=={20,32,36,39}
    if name=='delta':
        expected={9:16,15:20,22:140,27:80,28:16,31:16,34:140,41:64,42:64,47:72,
                  53:62,58:64,61:52,63:46,74:36,75:124,81:16,86:16,91:16,93:16,
                  94:112,97:140,102:16,107:112,111:135,113:118,130:16,133:126,134:20,
                  136:106,137:16,143:16,144:149,147:140,151:17,152:16}
        assert {i:j for i in range(stop) if (j:=decode(data,i)) is not None}==expected
        assert 72+8*256<=0x900 and 0x900+32<=4096
        assert 32*256==8192 and 4+4*131072<=0x81000
        assert 8192+256*0x81000<=0x8200000 and 0x8200000+0x81000<=0x8300000
    found={}
    for i in range(start,stop):
        j=decode(data,i)
        if j is not None and j<start:found[i-start]=j
    if start:assert found==exits,(name,found,exits)
    return dict(bytes=len(data),sha256=sha256(data).hexdigest(),checked_words=stop-start)
def main():
    assert __debug__
    baseline=(ROOT/'.build/zeroduck-shared').read_bytes()
    assert sha256(baseline).hexdigest()=='16aedd848f3efb77f071e56a34ada2ffb1bb60ad0cce89edafd17b5c09897a63'
    checks={}
    for name in [*TOOLS,*READERS]:
        raw=(BIN/name).read_bytes()
        checks[name]=validate(name,raw,baseline)
        print(name,checks[name]['checked_words'],'new instruction words checked')
    # 2 MiB SQL context. Prove disjointness against both registered layouts.
    for name in ['engine/sql/memory.csv','engine/sql/join/memory.csv']:
        regions=list(csv.DictReader((ROOT/name).open()))
        assert max(int(z['end']) for z in regions)<=0x1f0000
    assert 0x1f0000+256*8<=0x1f1000 and 0x1f1000+256+256+1<=0x1f2000
    assert 0x1f2000+256<=0x1f3000 and 0x1f3000+256+256+1<=2**21
    # 256 occurrences and at most 2048 four-pointer terms including the first.
    # Stack space consumed by synthetic argv stays below the shadow array.
    assert 16*((17+256+2048*4)//2)<0x20000
    assert 2*(1<<27)+(1<<18)+16+(1<<24)*40<=992<<20
    assert (992<<20)+(1<<24)<=(1<<30)
    write(RESULTS/'layout.json',checks)
if __name__=='__main__':main()
