"""Byte page bounds, including files for which the reader must walk the values."""
from random import Random

import pyarrow as pa
import pyarrow.parquet as pq

from metadata_order import Footer, rewrite


def page_bounds(out, check):
    rng = Random(8023)
    words = ['', 'A', 'a', 'a\0', 'a\0x', 'aA', 'aaa', 'b', 'é', 'Я', '雪',
             'aaaaaaaa'*20, 'aaaaaaaa'*20+'b', 'aaaaaaaa'*20+'x']
    files = []
    # Complete, partial and mixed pages. Vary the number of leaves across
    # the compact list boundary, dictionary use, codec and header format.
    for i in range(10):
        vals = []
        for j, word in enumerate(words):
            block = [word, word, words[(j+1) % len(words)]] if j%2 else [word]
            vals += [rng.choice(block) for _ in range(520+j)]
        if i in (1,4,7):
            vals[100:600] = [None]*500
            vals[3000:8000:37] = [None]*len(vals[3000:8000:37])
        name = f'page-proofs-{i}'
        file = out/(name+'.parquet')
        files.append(name)
        t = pa.table({'s':vals, 'k':list(range(len(vals))),
                      **{f'x{j}':[j]*len(vals) for j in range(15 if i==3 else 0)}})
        if i in (2,3):
            t = t.cast(t.schema.set(0,pa.field('s',pa.string(),False)))
        pq.write_table(t,file,compression={6:'NONE',7:'ZSTD'}.get(i,'SNAPPY'),
                       use_dictionary=i==4,write_statistics=i!=8,write_page_checksum=i%2==0,
                       data_page_size=1024,write_batch_size=53,row_group_size=1401+i,
                       data_page_version='2.0' if i==5 else '1.0')
        if i==9:
            rewrite(file,file,{()},'explicit-only')
        assert pq.read_table(file,page_checksum_verification=True)['s'].to_pylist()==vals
    # The reader checks all leaves, including their declared nullability.
    check(' '.join(files[:3]),'s','gt',':a','*','+@')
    for names in (' '.join(files[:2]+files[4:]+files[:2]),files[2],files[3]):
        for op,sign in [('eq','='),('ne','<>'),('lt','<'),('le','<='),('gt','>'),('ge','>=')]:
            for j,cut in enumerate(['','A','a','aa','z','Я','雪','a'*160,'a'*161]):
                check(names,'s',op,':'+cut,'*',('@','+@','^@')[j%3],f"s{sign}'{cut}'")
        for cut in ('','a','雪','a'*160):
            check(names,'s','starts_with',':'+cut,'*','+@',f"starts_with(s,'{cut}')")
        for mode in ('@','+@','^@'):
            for op in ('nu','nn'):  # Numeric predicates on a byte column are rejected.
                check(names,'s',op,0,'*',mode)
            check(names,'s','lt',':a','*',mode,"s<'a' OR k>1000",prefix='--or k gt 1000')
            check(names,'s','gt',':a','*',mode,"s>'a' AND k<1000",prefix='--and k lt 1000')
            check(names,'s','gt',':a','k',mode,"s>'a'")
            check(names,'s','gt',':a','%',mode,"s>'a'")

    for crc in (False,True):
        source = out/'probe-proof.parquet'
        values = ['a','z']*401
        pq.write_table(pa.table({'s':values}),source,compression='SNAPPY',
                       use_dictionary=False,write_page_checksum=crc)
        raw = source.read_bytes()
        h = Footer(raw,set())
        h.i = pq.ParquetFile(source).metadata.row_group(0).column(0).data_page_offset
        h.value(12,())
        payload = h.i
        key = bytes.fromhex('1c 36 00 28 01 7a 18 01 61 11 11 00 00 00')
        assert raw[:payload].endswith(key)
        damaged = bytearray(raw)
        damaged[payload+(5 if crc else 0)] ^= 1
        # CRC covers the stored bytes. Without CRC the Snappy length
        # must still agree with the declared page size, even on a skip.
        name = 'bad-proof-'+str(int(crc))
        (out/(name+'.parquet')).write_bytes(damaged)
        for mode in ('@','+@','^@'):
            check(name,'s','ne',':','*',mode)
        assert raw[4:7]==b'\x15\0\x15' and raw[7]&1==0
        invalid = bytearray(raw)
        invalid[7] |= 1  # Same unsigned magnitude after shifting, negative ZigZag.
        name = 'negative-page-size-'+str(int(crc))
        (out/(name+'.parquet')).write_bytes(invalid)
        check(name,'s','ne',':','*','+@')
        if not crc:
            continue
        false_header = key.replace(b'z',b'c')
        size = int.from_bytes(raw[-8:-4],'little')
        body,footer = raw[:-8-size],raw[-8-size:-8]
        assert footer.endswith(bytes.fromhex('19 1c 1c 00 00 00'))
        # Deliberately implausible page statistics. The true footer spans
        # a..z. Make each of the requirements fail separately. A reader
        # using either false bound for a cutoff of 'm' returns zero.
        for case,header,meta in [
            ('absent-orders',false_header,footer[:-6]+b'\0'),
            ('no-null-count',false_header.replace(b'\x36\0\x28',b'\x46\0\x18'),footer),
            ('bad-min',false_header.replace(b'a',b'd'),footer),
            ('inexact-min',false_header.replace(b'\x11\x11',b'\x11\x12'),footer),
            ('inexact-max',false_header.replace(b'\x11\x11',b'\x12\x11'),footer),
            ('obsolete',false_header.replace(b'\x28',b'\x18'),footer)]:
            name = 'disable-proof-'+case
            path = out/(name+'.parquet')
            path.write_bytes(body[:payload-len(key)]+header+body[payload:]+meta+
                             len(meta).to_bytes(4,'little')+b'PAR1')
            assert pq.read_table(path,page_checksum_verification=True)['s'].to_pylist()==values
            # DuckDB can also trust a deliberately false maximum on
            # pushed-down predicates. Filter the decoded bytes here.
            for mode in ('@','+@','^@'):
                check(name,'s','gt',':m','*',mode,"s>'m'",materialize=True)
            check('probe-proof '+name+' probe-proof','s','gt',':m','*','@',"s>'m'",
                  materialize=True)
