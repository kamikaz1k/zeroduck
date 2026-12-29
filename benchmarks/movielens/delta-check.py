"""Wire-level properties for the resident file directory."""
import hashlib, random, struct
from prepare import TARGET
from live import WORK, write
DIR=TARGET/'directory'
def run():
    DIR.mkdir(parents=True,exist_ok=True)
    rng=random.Random(24917)
    slots={};history=[]
    frames=bytearray();answers=bytearray()
    def put(token,keys,empty=False):
        slot=token&255
        before=slots.get(slot,(0,None))[0]
        assert before<token
        keys=sorted(set(keys))
        data=b'' if empty else b'ZDK1'+struct.pack('<'+'i'*len(keys),*keys)
        packet=struct.pack('<IIQ56x',17,len(data),token)+data
        frames.extend(packet)
        answers.extend(struct.pack('<QQQQ',token,len(keys),before,0))
        slots[slot]=token,set(keys)
        history.append(token)
        return packet
    def query(tokens,keys):
        f=struct.pack('<II16i',len(keys),len(tokens),*keys,*([0]*(16-len(keys))))
        frames.extend(f+struct.pack('<'+'Q'*len(tokens),*tokens))
        mask=0
        for i,t in enumerate(tokens):
            actual,known=slots.get(t&255,(0,None))
            if not t or actual!=t or known.intersection(keys):mask|=1<<i
        answers.extend(mask.to_bytes(32,'little'))
    extremes=[-2147483648,-1,0,1,2147483647]
    query([0,1,256,1,257],[-1])
    big=put(256,range(-65536,65536))
    for k in [-65537,-65536,-1,0,1,65535,65536]:query([256],[k])
    p=put(257,extremes)
    put(258,[],True)
    put(259,[])
    for i in range(4,256):put(256+i,[i])
    for k in range(256):query(list(range(256,512)),[k])
    for i in range(6400):
        if i%4==0:
            slot=rng.randrange(256)
            new=rng.sample(range(-1000,1000),rng.randrange(50))
            if i%20==0:new+=extremes
            put(((i+2)<<8)+slot,new)
        terms=i%17
        keys=rng.choices(extremes+list(range(-100,100)),k=terms)
        tokens=[]
        for j in range(rng.choice([1,3,8,31,32,33,64,128,255,256])):
            slot=rng.randrange(256)
            tokens.append(rng.choice(history) if j%5==0 else slots[slot][0])
        query(tokens,keys)
    (DIR/'requests').write_bytes(frames)
    sha=hashlib.sha256(answers).hexdigest()
    (DIR/'expected').write_text(sha+'  actual\n')
    invalid=[p[:3],p[:-1],p+p,p+struct.pack('<IIQ56x',17,0,1),
        p[:72]+b'BAD!'+p[76:],p[:76]+bytes(20),
        struct.pack('<IIQ56x',17,0,0),struct.pack('<IIQ56x',17,524296,1),big[:128],
        struct.pack('<IIQ56x',17,5,1),struct.pack('<II64x',18,1),
        struct.pack('<II64x',2,257),struct.pack('<II64x',3,0),struct.pack('<II64x',3,1)]
    for i,b in enumerate(invalid):(DIR/f'bad{i:02d}').write_bytes(b)
    out=dict(commands=len(answers)//32,updates=len(history),invalid=len(invalid),sha256=sha)
    write(WORK/'delta-oracle.json',out)
    print(out)
if __name__=='__main__':run()
