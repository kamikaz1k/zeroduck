"""Property checks on the hand-authored, single-process page reader."""
from random import Random
from struct import pack
import os,unittest
from ice_guest import page_session
from ice_pages import check_bytes

def vector(n,records,rng):
    words=(n+31)//32
    terms={-(1<<31),(1<<31)-1,0,-1,1}
    while len(terms)<records:terms.add(rng.randint(-(1<<31),(1<<31)-1))
    ref={k:rng.getrandbits(n)|(1<<(n-1)) for k in sorted(terms)}
    raw=pack('<4sIII',b'ZDI1',n,4+4*words,len(ref))+b''.join(
        pack('<i',k)+v.to_bytes(words*4,'little') for k,v in ref.items())
    assert check_bytes(raw,len(raw))[0]==n
    return ref,raw

def properties(child):
    rng=Random(1720)
    pages={}
    checked=0
    for slot in range(256):
        n=slot+1
        pages[slot],raw=vector(n,2048 if slot==255 else rng.randint(5,90),rng)
        child.load_page(slot,raw)
    for turn in range(120):
        if turn and turn%4==0:
            slot=rng.randrange(256)
            child.drop_page(slot)
            pages[slot],raw=vector(rng.randint(1,256),rng.randint(5,150),rng)
            child.load_page(slot,raw)
        active=rng.sample(range(256),256 if turn<8 else rng.randint(1,256))
        choices=[-(1<<31),-1,0,1,(1<<31)-1,rng.choice(list(pages[active[0]])),rng.randrange(1<<24)]
        key=choices[turn%len(choices)]
        want=[pages[s].get(key,0) for s in active]
        got=child.probe_pages(active,key)
        if got!=want:raise ValueError('slot or signed-key result mismatch')
        checked+=len(want)
    for i in range(256):child.drop_page(i)
    return checked

class VectorTests(unittest.TestCase):
    @unittest.skipUnless(os.getenv('ML_TEST_LOCAL_BINDING')=='1','offline guest')
    def test_exact(self):
        with page_session() as child:n=properties(child)
        self.assertGreater(n,12000)
        print(n,'independent masks across all group widths and cache slots')

if __name__=='__main__':unittest.main()
