"""Wide dictionary IDs with exact run boundaries and ineligible padding."""
from pathlib import Path

import pyarrow.parquet as pq

from metadata_order import uint
from snappy_commands import num


def column(bits, width, ids, damage=None, *, mixed=False, labels=None):
    # One required signed column. Keep the dictionary small, but deliberately
    # use every high bit in invalid logical IDs or ignored packed padding.
    values = [-(1 << (bits-1)), -15, -1, 0, 3, 8, 1 << (bits-2), (1 << (bits-1))-1]
    if mixed:
        # Real IDs above 65535. Mix packed groups and RLE around NULLs.
        values.extend(range(9, 65541))
    physical = num(1 if bits == 32 else 2)
    dictionary = b''.join(n.to_bytes(bits//8, 'little', signed=True) for n in values)
    page = b'\x15\x04\x15'+num(len(dictionary))+b'\x15'+num(len(dictionary))
    page += b'\x4c\x15'+num(len(values))+b'\x15\x00\x00\x00'+dictionary
    fill = (1 << width)-1
    assert len(values) <= fill
    logical = [values[i] for i in ids]
    padded = ids.copy()
    if mixed and damage == 8:
        padded[8:20] = [fill]*12
    elif isinstance(damage, int):
        padded[damage] = fill
    data = bytearray()
    if mixed:
        levels = bytearray()
        for run, level in [(2,0),(9,1),(2,0),(len(ids)-9,1),(3,0)]:
            levels += uint(run*2) + bytes([level])
        data += len(levels).to_bytes(4,'little') + levels
        logical = [None]*2 + logical[:9] + [None]*2 + logical[9:] + [None]*3
    data.append(width)
    if mixed:
        assert len(set(padded[8:20])) == 1
        data += uint(3)
        data += sum(v << (width*i) for i,v in enumerate(padded[:8])).to_bytes(width,'little')
        data += uint(24) + padded[8].to_bytes((width+7)//8,'little')
        padded = padded[20:]
    n = (len(padded)+7)//8
    padded += [fill] * (-len(padded) % 8)
    data.extend(uint(2*n+1))
    for j in range(0, 8*n, 8):
        group = sum(v << (width*i) for i,v in enumerate(padded[j:j+8]))
        data.extend(group.to_bytes(width, 'little'))
    if damage == 'short':
        data.pop()
    rows = num(len(logical))
    header = b'\x15\x00\x15'+num(len(data))+b'\x15'+num(len(data))
    header += b'\x2c\x15'+rows+b'\x15\x10\x15\x06\x15\x06\x00\x00'
    payload = page+header+data
    size = num(len(payload))
    schema = b'\x48\x04root\x15\x02\x00\x15'+physical+b'\x25'+num(int(mixed))+b'\x18\x01k\x00'
    meta = b'\x15'+physical+b'\x19\x35\x00\x06\x10\x19\x18\x01k\x15\x00\x16'+rows
    meta += b'\x16'+size+b'\x16'+size+b'\x26'+num(4+len(page))+b'\x26\x08\x00'
    chunk = b'\x26\x00\x1c'+meta+b'\x00'
    if labels is not None:
        assert len(labels) == len(logical)
        # A PLAIN predicate in a separate chunk. The physical measure still
        # has its original dictionary and data offsets, even when damaged.
        values = b''.join(len(s).to_bytes(4,'little')+s for s in labels)
        head = b'\x15\x00\x15'+num(len(values))+b'\x15'+num(len(values))
        head += b'\x2c\x15'+rows+b'\x15\x00\x15\x06\x15\x06\x00\x00'
        length = num(len(head)+len(values))
        schema = schema.replace(b'root\x15\x02', b'root\x15\x04')
        schema += b'\x15\x0c\x25\x00\x18\x01s\x00'
        meta = b'\x15\x0c\x19\x25\x00\x06\x19\x18\x01s\x15\x00\x16'+rows
        meta += b'\x16'+length+b'\x16'+length+b'\x26'+num(4+len(payload))+b'\x00'
        chunk += b'\x26\x00\x1c'+meta+b'\x00'
        payload += head+values
    count = 1 + (labels is not None)
    group = b'\x19'+bytes([16*count+12])+chunk+b'\x16'+num(len(payload))+b'\x16'+rows+b'\x00'
    footer = b'\x15\x02\x19'+bytes([16*(count+1)+12])+schema+b'\x16'+rows+b'\x19\x1c'+group+b'\x00'
    raw = b'PAR1'+payload+footer+len(footer).to_bytes(4,'little')+b'PAR1'
    return raw, logical


def wide_ids(out, check):
    for bits in (32, 64):
        for width in range(15, 25):
            names = []
            for n in (8, 16 + (width % 8), 33 - (width % 8)):
                name = f'wide-id-{bits}-{width}-{n}'
                ids = [(i*3 + i//7 + width) % 8 for i in range(n)]
                path = out / (name+'.parquet')
                raw, wanted = column(bits, width, ids)
                path.write_bytes(raw)
                assert pq.read_table(path)['k'].to_pylist() == wanted
                names.append(name)
            # Force the generic value decoder to gather the signed dictionary.
            for mode in ('@', '+@', '^@'):
                check(' '.join(names), 'k', 'nn', 0, 'k', mode, 'k IS NOT NULL')
            for lane in (*range(8), len(ids)-1, 'short'):
                name = f'wide-id-bad-{bits}-{width}-{lane}'
                bad, _ = column(bits, width, ids, lane)
                (out / (name+'.parquet')).write_bytes(bad)
                check(' '.join(names + [name]), 'k', 'nn', 0, 'k', '+@')
            if width > 16:
                high = [65538, 0, 65539, 1, 3, 65536, 7, 65537]
                ids = high + [65536]*12 + high[::-1] + high + high[:width % 8]
                name = f'wide-id-mixed-{bits}-{width}'
                path = out / (name+'.parquet')
                raw, wanted = column(bits, width, ids, mixed=True)
                path.write_bytes(raw)
                assert pq.read_table(path)['k'].to_pylist() == wanted
                for mode in ('@', '+@', '^@'):
                    check(name, 'k', 'nn', 0, 'k', mode, 'k IS NOT NULL')
                    check(name, 'k', 'ge', 65537, '*', mode, 'k>=65537')
                # Bad IDs on both sides of the run transition, including
                # the RLE value itself, are never padding.
                for lane in (7, 8, 20, len(ids)-1, 'short'):
                    badname = f'{name}-bad-{lane}'
                    bad, _ = column(bits, width, ids, lane, mixed=True)
                    (out / (badname+'.parquet')).write_bytes(bad)
                    check(name + ' ' + badname, 'k', 'nn', 0, 'k', '+@')


if __name__ == '__main__':
    root = Path('.build/query-tests')
    wide_ids(root, lambda *args: None)
