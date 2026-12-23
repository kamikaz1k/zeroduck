"""Test every tag inside the guarded region as well as both sides of its bounds."""
import pyarrow.parquet as pq
from snappy_commands import copy, literal, parquet

def interior(out, check):
    seed = bytes((i*37+19) % 256 for i in range(2048))
    def valid(name, commands, data):
        assert len(data) % 4 == 0
        path = out/(name+'.parquet')
        path.write_bytes(parquet(commands,len(data),byte_array=True))
        assert pq.read_table(path)['k'][0].as_py()==data
        check(name,'k','ne',':','*','#','k IS NOT NULL',prefix='--by k',group='k',binary=True)

    data=bytearray(seed)
    commands=bytearray(literal(seed))
    tags=set()
    for n in range(1,61):
        part=literal(seed[:n])
        tags.add(part[0])
        commands+=part
        data+=seed[:n]
    for width in (1,2,4):
        for n in (range(4,12) if width==1 else range(1,65)):
            for d in ([16+256*k for k in range(8)] if width==1 else [1,15,16,17,63,64,511]):
                part=copy(width,n,d)
                tags.add(part[0])
                commands+=part
                for _ in range(n): data.append(data[-d])
    for width in range(1,5):
        # A long literal with a legal, nonminimal little-endian length.
        part=bytes([(59+width)<<2])+(68).to_bytes(width,'little')+seed[:69]
        commands+=part
        tags.add(part[0])
        data+=seed[:69]
    assert len(tags)==256
    tail=seed[:128+(-len(data))%4]
    valid('interior-tags',commands+literal(tail),data+tail)
    for n in range(58,68):
        # Move the last copy across the 65-byte input threshold.
        head=seed[:128+(-n)%4]
        valid(f'interior-in-{n}',literal(head)+copy(2,16,16)+literal(seed[:n]),
              head+head[-16:]+seed[:n])
        # A 4-byte length field puts compressed bytes above the guard.
        part=b'\xfc'+(n-5).to_bytes(4,'little')+seed[:n-4]
        valid(f'interior-out-{n}',literal(head)+copy(2,4,16)+part,
              head+head[-16:-12]+seed[:n-4])
    for width in (1,2,4):
        for dist in (0,37):
            bad=f'interior-bad-{width}-{dist}'
            (out/(bad+'.parquet')).write_bytes(parquet(
                literal(seed[:32])+copy(width,4,dist)+literal(seed[:160]),196,byte_array=True))
            check(bad,'k','ne',':','*','#',prefix='--by k')
    # The first command in the stream is the byte-array length. Complete
    # the first pair with a 32-byte literal, then exercise both positions.
    # The second copy can depend on bytes produced by the first one.
    for first in (0,1):
        prefix = literal(seed[:32])
        if first:
            prefix += copy(2,16,16)
        for width in (1,2,4):
            for dist in (0,37+16*first):
                bad=f'pair-bad-{first}-{width}-{dist}'
                (out/(bad+'.parquet')).write_bytes(parquet(
                    prefix+copy(width,4,dist)+literal(seed[:192]),228+16*first,byte_array=True))
                check(bad,'k','ne',':','*','#',prefix='--by k')
    for n in range(116,134):
        head=seed[:36+(-n)%4]
        for dist in (16,17,31,32,33):
            data=bytearray(head)
            commands=literal(head)+copy(2,16,dist)+copy(2,16,dist)
            for _ in range(32):
                data.append(data[-dist])
            valid(f'pair-in-{n}-{dist}',commands+literal(seed[:n]),data+seed[:n])
        # Padding with single-byte literals keeps input above the guard.
        data=head+head[-16:]+head[-16:]+seed[:n-32]
        commands=literal(head)+copy(2,16,16)*2+b''.join(literal(bytes([v])) for v in seed[:n-32])
        valid(f'pair-out-{n}',commands,data)
    for d in (16,17,31,32,33,47,48,49,63,64):
        data=bytearray(seed[:32]*2)
        commands=literal(seed[:32])+copy(2,32,32)
        for n in (64,64,1,7,11,12,16,17,48,62,63,64):
            commands+=copy(2,n,d)
            for _ in range(n):
                data.append(data[-d])
        tail=seed[:192+(-len(data))%4]
        valid(f'pair-near-{d}',commands+literal(tail),data+tail)

    # A stream can switch between sparse long commands and a dense block.
    # Verify every output byte across transitions and after an overlapping
    # scalar copy. Finish one version with a late invalid distance.
    for k in (0, 1, 15, 16, 17, 32, 64, 256):
        data = bytearray(seed[:128])
        commands = bytearray(literal(data))
        for n in [5, 8, 16, 17, 31, 32] * 5 + [33, 64] * k + [32, 33, 4, 15] * 24:
            commands += copy(2, n, 81)
            data += data[-81:-81+n]
        commands += copy(2, 64, 3)
        for _ in range(64):
            data.append(data[-3])
        for n in (31, 32, 33, 60, 61, 7, 32, 17, 32, 1):
            commands += literal(seed[:n])
            data += seed[:n]
        tail = seed[:240+(-len(data))%4]
        valid(f'interior-density-{k}', commands+literal(tail), data+tail)
        bad = f'interior-density-bad-{k}'
        invalid = commands+copy(2, 32, 0)+literal(tail)
        (out/(bad+'.parquet')).write_bytes(parquet(invalid, len(data)+32+len(tail), byte_array=True))
        check(bad, 'k', 'ne', ':', '*', '#', prefix='--by k')
