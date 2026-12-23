"""First byte-index buckets on structured keys. No query execution or timing."""
from collections import Counter
import csv
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from short_inputs import columns

MASK = (1 << 64) - 1
MUL = 0x9e3779b1


def bucket(key, variant):
    """Mirror only the distribution at PC 10532, before probing."""
    n = h = len(key)
    i = 0
    if variant=='gate-narrow' and n in (2,3):
        h = (key[0]<<8 | key[1]) ^ (n<<18)
        if n==3:
            h ^= key[2]<<16
    elif n >= 16:
        while True:
            a = int.from_bytes(key[i:i+8], 'little')
            b = int.from_bytes(key[i+8:i+16], 'little')
            h = (((h+a) ^ ((b>>23) | (b<<41))) * MUL) & MASK
            h ^= h >> 29
            if i+16 == n:
                break
            i = min(i+16, n-16)
    else:
        if n >= 8:
            h = ((h ^ int.from_bytes(key[:8], 'little')) * MUL) & MASK
            h ^= h >> 29
            h ^= h >> 32
            i = 8
        if variant == 'tail-pack' and n-i >= 4:
            a = int.from_bytes(key[i:i+4], 'little')
            b = int.from_bytes(key[-4:], 'little')
            h = (((h+a) ^ ((b>>23) | (b<<41))) * MUL) & MASK
            h ^= h >> 29
            h ^= h >> 32
        else:
            factor = {'v45': 33, 'tail-wide': 257}.get(variant, MUL)
            for b in key[i:]:
                h = ((h * factor) ^ b) & MASK
    return (h ^ (h >> 8)) & 0x3fffff


def main():
    out = csv.writer(sys.stdout,lineterminator='\n')
    out.writerow(['case','reader','keys','occupied','max_at_one_bucket','min_slot','max_slot','front_pages'])
    cases = dict(columns())
    cases['city'] = [b'city'+i.to_bytes(3, 'big') for i in range(100003)]
    for name, keys in cases.items():
        for trial in ('v45','tail-mul','tail-pack','tail-wide','gate-narrow'):
            slots = Counter(bucket(key,trial) for key in keys)
            pages = {i//1024 for i in slots}
            out.writerow([name,trial,len(keys),len(slots),max(slots.values()),min(slots),max(slots),len(pages)])
            if name == 'collisions':
                assert len(slots) == 1
            if name == 'city' and trial == 'v45':
                assert len(slots) == 13056
    # Any two varying bytes should occupy different initial slots,
    # including a fixed byte in the middle rather than either end.
    # The map is XOR-linear at each length, so the value of that fixed
    # byte (held here at 0xa5) cannot affect these distinct counts.
    for fixed in range(-1,3):
        def key(i):
            b = i.to_bytes(2,'big')
            return b if fixed<0 else b[:fixed]+b'\xa5'+b[fixed:]
        slots = {bucket(key(i),'gate-narrow') for i in range(65536)}
        assert len(slots)==65536, fixed
        out.writerow([f'vary-two-{fixed}', 'gate-narrow', 65536, len(slots),
                      1, min(slots), max(slots), len({i//1024 for i in slots})])


if __name__ == '__main__':
    main()
