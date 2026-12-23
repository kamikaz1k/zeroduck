"""Validate page-level byte counts, dictionary membership and fallback paths."""
import pyarrow as pa
import pyarrow.parquet as pq
from metadata_order import Footer


def byte_counts(out, check):
    words = ['', 'a', 'aa', 'aaa', 'aaab', '雪', 'ab\0aa', 'aba'*8, 'x'*17, 'aaa雪aaa']
    rows = [words[(i//71 if i%211<144 else i*7) % len(words)] for i in range(13199)]
    sparse = [None if i%7<2 else s for i,s in enumerate(rows)]
    unused = pa.DictionaryArray.from_arrays(
        pa.array([0,2,2,None,0,3,2]*1021,type=pa.int32()),
        pa.array(['', 'unused', 'a', '雪', 'never']))
    mix = rows[:2048]+[str(i)+'-aaa' for i in range(1024)]+rows
    paths = []
    for i,(values,enc,version) in enumerate([
            (rows,True,'1.0'), (sparse,True,'2.0'), (unused,True,'1.0'),
            (rows,False,'2.0'), (sparse,False,'1.0'), (mix,True,'1.0'),
            (rows,False,'1.0'), (mix,True,'2.0')]):
        name = f'bytes-{i}'
        paths.append(name)
        path = out/(name+'.parquet')
        pq.write_table(pa.table({'s':values,'k':pa.array([j%3 for j in range(len(values))])}),
                       path,use_dictionary=enc,compression='NONE' if i in (1,6) else 'SNAPPY',
                       data_page_version=version,write_page_checksum=True,write_batch_size=257,
                       data_page_size=1024,dictionary_pagesize_limit=2048,row_group_size=6911)
        expected = unused.to_pylist() if i==2 else values
        assert pq.read_table(path)['s'].to_pylist()==expected
    names = ' '.join(paths+paths[::-1])
    group = dict(prefix='--by s',group='s',binary=True)
    ops = [('eq',':',"s=''"), ('ne',':',"s<>''"), ('eq',':unused',"s='unused'"),
           ('lt',':aa',"s<'aa'"), ('ge',':aaa',"s>='aaa'"),
           ('starts_with',':','s IS NOT NULL'), ('starts_with',':aa',"starts_with(s,'aa')"),
           ('in',':,a,雪',"s IN ('','a','雪')"), ('contains',':','s IS NOT NULL'),
           ('contains',':aab',"contains(s,'aab')"), ('contains',':雪',"contains(s,'雪')"),
           ('contains',':abaabaabaabaabaab',"contains(s,'abaabaabaabaabaab')")]
    for op,arg,sql in ops:
        for mode in ('', '+', '^'):
            check(names,'s',op,arg,'*',mode+'@',sql)
            check(names,'s',op,arg,'%',mode+'@',sql)
            check(names,'s',op,arg,'*',mode+'#',sql,**group)
        check(names,'s',op,arg,'%2','+@',sql)
        check(names,'s',op,arg,'*','+@','('+sql+') AND k>=1',prefix='--and k ge 1')
        check(names,'s',op,arg,'*','^#','('+sql+') AND k>=1',
              prefix='--by s --and k ge 1',group='s',binary=True)

    # One large packed run, with ID widths on either side of byte boundaries.
    for keys in (1,3,257,4097,65537):
        name = f'byte-width-{keys}'
        path = out/(name+'.parquet')
        strings = [f'x{j:05d}' for j in range(keys)]
        values = strings*3+strings[:1]*555+strings[-1:]*32
        pq.write_table(pa.table({'s':values}),path,compression='SNAPPY',use_dictionary=True,
                       data_page_size=4<<20,dictionary_pagesize_limit=4<<20,write_page_checksum=True)
        assert pq.ParquetFile(path).metadata.row_group(0).column(0).has_dictionary_page
        for op,arg,sql in [('starts_with',':x',"starts_with(s,'x')"),
                           ('ne',':x00000',"s<>'x00000'")]:
            check(name,'s',op,arg,'*','@',sql)
            check(name,'s',op,arg,'%','@',sql)
        check(name,'s','starts_with',':x','*','+#1',"s IS NOT NULL",**group)
        check(name,'s','starts_with',':x','*2','+#1',"s IS NOT NULL",**group)

    schema = pa.schema([pa.field('s',pa.string(),nullable=False)])
    for form in ('rle','packed','plain'):
        path = out/('bytes-'+form+'.parquet')
        t = pa.Table.from_arrays([pa.array(['abc'[(i//32 if form=='rle' else i)%3]
                                            for i in range(96)])],schema=schema)
        pq.write_table(t,path,compression='NONE',use_dictionary=form!='plain')
        col = pq.ParquetFile(path).metadata.row_group(0).column(0)
        raw = path.read_bytes()
        x = Footer(raw,set())
        x.i = col.data_page_offset
        x.value(12,())
        if form=='plain':
            assert raw[x.i:x.i+4]==b'\x01\0\0\0'
            damages = [(0,b'\xff'*4),(95*5,b'\x02')]
        else:
            assert raw[x.i:x.i+2]==bytes([2,64 if form=='rle' else 25])
            damages = [(1,b'\0'),(2,b'\x03')]
        for j,(start,damage) in enumerate(damages):
            name = f'invalid-byte-{form}-{j}'
            data = bytearray(raw)
            data[x.i+start:x.i+start+len(damage)] = damage
            (out/(name+'.parquet')).write_bytes(data)
            check(name,'s','ne',':','*','@')
            check(name,'s','contains',':a','*','@')
            check(name,'s','starts_with',':','%','@')
            check(name,'s','starts_with',':','*','+#',**group)
    long_keys(out,check)


def long_keys(out,check):
    # 97 different 16-byte pairs produce the same first mix, including
    # the length. The same suffix preserves that collision for long keys.
    # Equality must distinguish an early, late or interior byte.
    collisions = []
    for n in (16,32,33,47,48,79,128):
        for i in range(97):
            a = (i+1)*0x0210_0000_0000_003
            v = a+n
            b = ((v<<23)|(v>>41)) & ((1<<64)-1)
            assert ((b>>23)|((b&0x7fffff)<<41)) == v
            collisions.append(a.to_bytes(8,'little')+b.to_bytes(8,'little')+b'x'*(n-16))
    edges = []
    for n in list(range(1,35))+[63,64,65,127,128,129,1023,1024,1025]:
        for i in {0,n//2,n-1}:
            edges.append(b'a'*i+b'\x00'+b'a'*(n-1-i))
    keys = collisions+edges
    assert len(keys)==len(set(keys))
    files = []
    for i,size in enumerate((8191,8192,8193,32777)):
        name = 'word-span-'+str(size)
        files.append(name)
        # A long burst of one key, then empty and scattered keys. Include
        # both present and absent empty keys. One page per row group.
        rows = [keys[0] if j<size//2 else b'' if i and j%3==1 else keys[(j*37+i)%len(keys)]
                for j in range(size)]
        schema = pa.schema([pa.field('s',pa.binary())])
        pq.write_table(pa.Table.from_arrays([pa.array(rows)],schema=schema),
                       out/(name+'.parquet'),use_dictionary=False,
                       data_page_size=8<<20,write_page_checksum=True,
                       data_page_version=('1.0','2.0')[i%2],
                       compression='NONE' if i<2 else 'SNAPPY')
    for i,values in enumerate(([b'']*12291,[None,b'',b'x']*3701,keys*3)):
        name = f'word-span-mixed-{i}'
        files.append(name)
        pq.write_table(pa.table({'s':values}),out/(name+'.parquet'),use_dictionary=i==2,
                       write_page_checksum=True,compression='SNAPPY')
    names = ' '.join(files+files[::-1])
    for mode in ('', '+', '^'):
        for op,sql in [('ne',"s<>''::BLOB"),('starts_with','s IS NOT NULL')]:
            check(names,'s',op,':','%',mode+'@',sql)
            check(names,'s',op,':','*',mode+'#',sql,prefix='--by s',group='s',binary=True)
        for agg in ('*','*2','*a'):
            check(names,'s','ne',':',agg,mode+'#1',"s<>''::BLOB",
                  prefix='--by s',group='s',binary=True)
    required = pa.schema([pa.field('s',pa.binary(),nullable=False)])
    pq.write_table(pa.Table.from_arrays([pa.array(keys*12)],schema=required),
                   out/'word-span-required.parquet',use_dictionary=False,compression='SNAPPY')
    check('word-span-required','s','ne',':','%','@',"s<>''::BLOB")
    # A required shard and an optional shard intentionally have different schemas.
    check(names+' word-span-required','s','ne',':','%','+@')
    # A corrupt page in the final shard must invalidate any provisional counts.
    path = out/(files[1]+'.parquet')
    raw = bytearray(path.read_bytes())
    x = Footer(raw,set())
    x.i = pq.ParquetFile(path).metadata.row_group(0).column(0).data_page_offset
    x.value(12,())
    raw[x.i+10]^=1
    (out/'word-span-bad.parquet').write_bytes(raw)
    for _ in range(5):
        check(names+' word-span-bad','s','ne',':','*','+#',prefix='--by s')
        check(names+' word-span-bad','s','starts_with',':','%','+@')
