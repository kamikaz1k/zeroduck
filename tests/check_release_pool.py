"""Protect release query equivalence from an accidental change to a benchmark driver."""
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from shutil import copytree
import sys
sys.path.insert(0,'benchmarks/vm')
from release_pool import EXPANDED, SUITE, TRACES, combine, release_code


def code(tag):
    root=TRACES/(tag+'-drivers')
    a,b=((TRACES/(tag+suffix+'-drivers.sha256')).read_text() for suffix in ('-expanded','-direct'))
    assert a==b
    return release_code(root,a,EXPANDED)


def must_reject(action):
    try:
        action()
    except AssertionError:
        return
    raise AssertionError('accepted damaged driver or duplicate campaign')


def check():
    tags=['v47','v47-repeat','v47-third']
    reference=code(tags[0])
    assert all(code(tag)==reference for tag in tags)
    must_reject(lambda:combine('v47',['v47','v47']))
    manifest=(TRACES/'v47-third-direct-drivers.sha256').read_text()
    root=TRACES/'v47-third-drivers'
    for example in ('equal-none-border-exact','degree-single','short-le16-exact'):
        must_reject(lambda:release_code(root,manifest,[*SUITE,example]))
    with TemporaryDirectory() as temp:
        clone=Path(temp)/'copy'
        copytree(root,clone)
        for line in manifest.splitlines():
            digest,name=line.split()
            target=clone/name
            raw=target.read_bytes()
            variants=[raw+b'\n']
            if name.endswith('scan_cases.sh'):
                # Even a new change inside the excluded branch must be reviewed.
                assert b'equal-*' in raw
                variants.append(raw.replace(b'equal-*',b'equal-*|taxi',1))
            for candidate in variants:
                target.write_bytes(candidate)
                must_reject(lambda:release_code(clone,manifest,EXPANDED))
                new=manifest.replace(digest,sha256(candidate).hexdigest())
                assert release_code(clone,new,EXPANDED)!=reference
            target.write_bytes(raw)
    docs=combine('v47',tags)
    for name,text in docs.items():
        assert (TRACES/name).read_text()==text
    print('Rechecked 3 campaigns, rejected changed driver code, unknown exclusions and duplicate input')


if __name__=='__main__':
    assert __debug__
    check()
