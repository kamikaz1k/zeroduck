"""Differential tests for positional byte predicates. Called by table_fixtures."""
import pyarrow as pa
import pyarrow.parquet as pq

def exercise(out,check):
    values=[None,'','a','aa','aaa','aaaab','aab','ab','abc','a,b','b','ababa','aba','a:b',
            'zürich','ü','Zürich','咖啡','café','café','xyz','%_','a|b','a&b',"it's",'http://site/a',
            'http://','foo/abc','0','red','blue','news','newsnews','new','n','common'*40+'x']
    def sqlstr(x):return "'"+x.replace("'","''")+"'"
    def test(name,op,s,mode='@'):
        if op=='in': predicate='$ IN ('+','.join(map(sqlstr,s.split(',')))+')'
        else: predicate=op+'($,'+sqlstr(s)+')'
        check(name,'s',op,':'+s,'v',mode,predicate)
    for codec in ['snappy','uncompressed','zstd']:
        for kind in ['dict','plain']:
            name='strings'+codec+kind
            for op in ['starts_with','contains','in']:
                for text in ['', 'a', 'aa', 'blue', 'ü', 'longer than any value', 'zürich']:
                    test(name,op,text)
            for text in ['blue,red','a,aa,a','a,,blue',',','zürich,ü','missing,zzzzzzzz']:
                test(name,'in',text)
    for ver in ['1.0','2.0']:
        for style in ['dict','plain','mixed']:
            name='byte-'+style+ver
            rows=values*320
            if style=='mixed': rows+=[f'prefix {i}/news' for i in range(5000)]
            table=pa.table({'s':rows,'v':pa.array([None if i%9==0 else i-5000 for i in range(len(rows))],type=pa.int64())})
            pq.write_table(table,out/(name+'.parquet'),use_dictionary=style!='plain',compression='snappy',
                           data_page_version=ver,dictionary_pagesize_limit=1024 if style=='mixed' else 1048576,
                           data_page_size=4096,row_group_size=20000)
            for op,text in [('starts_with',''),('starts_with','aaa'),('starts_with','http://'),('starts_with','咖'),
                            ('contains',''),('contains','aab'),('contains','aba'),('contains','%_'),('contains','a,b'),
                            ('contains','ü'),('contains','é'),('contains',"it's"),('contains','a&b'),('contains','common'*41),
                            ('in','abc,ab,aa'),('in',',a,aa,'),('in','red,red,blue'),('in','a|b,咖啡,café'),('in','a:b,0')]:
                test(name,op,text)
            for mode in ['simple','+','+@','^','^@']:
                for op,s in [('starts_with','a'),('in','a,aa,blue'),('contains','aba')]:
                    test(name+' '+name,op,s,mode)
    for op in ['starts_with','contains','in']:
        check(name,'s',op,':x','v','#')
        check(name,'v',op,':x','v','@')
    for op in ['starts_with','contains','starts','containsX','Starts_with']:
        check(name,'s',op,'42','v','@')
    for op in ['starts','starts_withX','contain','containsX','Contains']:
        check(name,'s',op,':a','v','@')
    # Force repeated and irregular payloads across the Snappy vector boundaries.
    from random import Random
    rng=Random(501)
    patterns=[''.join(rng.choices('abcdefghijklmnopqrstuvwxyz',k=n))
              for n in (15,16,17,31,32,33,47,48,49,63,64,65,256)]
    rows=[p*5+'!' for p in patterns]+patterns+[None,'']
    table=pa.table({'s':rows*128,'v':list(range(len(rows)*128))})
    pq.write_table(table,out/'byte-tails.parquet',compression='snappy',
                   use_dictionary=False,data_page_size=4096,write_batch_size=32)
    for s in rows[:-2]:
        check('byte-tails','s','eq',':'+s,'v','@', '$='+sqlstr(s))

    # Every byte lane, overlapping starts, zero bytes in the payload and
    # short suffixes. A match in a neighboring row must not count.
    needles=['z','ab','aba','aab','a'*18+'b','é','咖啡','http',';=', 'xy',
             'a'*64+'b', 'aaab', 'ababa', 'µ£', 'aab'*16+'q']
    values=[None,'','x','y','a'*257,'z'*129,'x\0y','zab\0aba']
    for i in range(99):
        for word in needles:
            values += ['a'*i+word, 'q'*i+word+'r'*(99-i), 'a'*i+word[:-1],
                       'a'*i+word[:-1]+'z'+word, 'x'*i+word[:2]+'0'+word]
    for dictionary in [True,False]:
        table=pa.table({'s':values,'v':list(range(len(values)))})
        file='string-windows-'+str(int(dictionary))
        pq.write_table(table,out/(file+'.parquet'),use_dictionary=dictionary,
                       compression='snappy',data_page_size=8192,row_group_size=751)
        for word in needles:
            test(file,'contains',word)
            check(file,'v','ge',7,'v','@','v>=7 AND contains(s,'+sqlstr(word)+')',
                  prefix='--and s contains :'+word)

    # Exercise the standalone COUNT(*) loop too. A nullable page or a
    # numeric measure can bypass that loop even with the same literals.
    literals=needles+['', 'aa', 'abcda', '%D0', 'a'*128+'X']
    for variant,strings in [('found',values[1:]),('absent',
            ['a' * i + 'axxya' + 'q' * (99-i) for i in range(100)]*4+
            ['a'*160, 'ab', 'cda', 'ab\0da', '', 'é'*80])]:
        name='count-windows-'+variant
        for part in range(2):
            path=out/f'{name}-{part}.parquet'
            pq.write_table(pa.table({'s':strings[::1 if part else -1]}), path,
                           use_dictionary=False, compression='snappy' if part else 'none',
                           data_page_version='2.0' if part else '1.0',
                           row_group_size=739, data_page_size=4096, write_batch_size=41)
        for word in literals:
            for mode in ('@','+@','^@'):
                check(name+'-0 '+name+'-1','s','contains',':'+word,'*',mode,
                      'contains(s,'+sqlstr(word)+')')

    # Long lists deliberately populate many filter slots. Verify every returned
    # count against exact membership, including hits after empty and repeated items.
    words=['prefix-'+str(i).zfill(5) for i in range(8192)]+['','µ',None]
    for i in range(2):
        pq.write_table(pa.table({'s':words,'t':words[::-1],'v':list(range(len(words)))}),
                       out/f'membership{i}.parquet',row_group_size=1024,use_dictionary=i==0)
    terms=words[:4096:2]+['µ','','µ']
    literal=':'+','.join(terms)
    sql='s IN ('+','.join(map(sqlstr,terms))+')'
    for mode in ('@','+@','^@'):
        check('membership0 membership1','s','in',literal,'%',mode,sql)
        check('membership0 membership1','s','in',literal,'v',mode,
              sql+" OR t IN ('prefix-08000','µ','')",prefix='--or t in :prefix-08000,µ,')
        check('membership0 membership1','s','in',literal,'v',mode,
              sql+" AND t IN ('prefix-08100','prefix-08000')",prefix='--and t in :prefix-08100,prefix-08000')

    # These 8 and 72 byte values, and the empty string, all land in
    # bucket zero. Force misses, first/middle/last hits and length aliases.
    short=[23950,35674,46858,50886,57966,62287,64027,74988,110228,126083,
           127247,130475,136311,164913,168756,174780,176823,190229]
    long=[10668,27607,30035,34813,36751,68316,90669,107586,119849,135234,
          164467,187587,199848,200568,219995,220735,225957,231901]
    mask=(1<<64)-1
    def bucket(s):
        data=s.encode()
        value=len(data)
        assert value%8==0
        for i in range(0,len(data),8):
            value=((value>>17)|((value<<47)&mask))^int.from_bytes(data[i:i+8],'little')
        value=((value^(value>>29))*0x9e3779b97f4a7c15)&mask
        return (value^(value>>32))&8191
    collide=[f'k{i:07}' for i in short]+['q'*64+f'k{i:07}' for i in long]
    assert all(bucket(s)==0 for s in collide+[''])
    lengths=['r'*n for n in (1,2,31,32,33,63,64,65,71,72,73,127,128,129,255,256,257,4095)]
    rows=(collide+lengths+['','a\0b','r'*2048,None])*35
    for i in range(2):
        pq.write_table(pa.table({'s':rows,'t':rows[::-1],'v':list(range(len(rows)))}),
                       out/f'buckets{i}.parquet',row_group_size=451,use_dictionary=i==1,
                       data_page_version='1.0' if i else '2.0',write_page_checksum=True)
    names='buckets0 buckets1'
    for mode in ('@','+@','^@'):
        for members in [collide[::2],collide[1::2][::-1],collide[:2],['',''],
                        ['','咖啡',*collide[:-1],''],[*lengths[::2],*collide[2::3]],
                        [lengths[-1],lengths[-1]],['r'*63,'r'*127,'r'*255,'r'*4095]]:
            test(names,'in',','.join(members),mode)
        # Cross a 16-bit element count and finish the list with an empty key.
        check(names,'s','in',':'+','*65536+collide[0]+',','v',mode,
              "$ IN ('',"+sqlstr(collide[0])+")")
        left=collide[::2]
        right=collide[1::2]
        check(names,'s','in',':'+','.join(left),'v',mode,
              's IN ('+','.join(map(sqlstr,left))+') OR t IN ('+','.join(map(sqlstr,right))+')',
              prefix='--or t in :'+','.join(right))
