"""Run independent selection, grouping and aggregation against ordered DuckDB CSV."""
import pyarrow as pa
import pyarrow.parquet as pq

def exercise_columns(out, check):
    # Min/max can rule out a predicate, but cannot prove that columns
    # co-occur on a row. Include constant groups, NULLs, strict boundaries,
    # disjunction, a full list and secondary predicates in both orders.
    lo,hi=-(1<<63),(1<<63)-1
    for layout in (0,1):
        rows=[(d,y,i-7) for d,y in [(lo,-9),(-4,0),(0,7),(1,None),(5,-2),(hi,9),(None,2)]
              for i in range(103)]
        rows+=[(i%9-6 if i%7 else None,i%5 if i%11 else None,i-11) for i in range(103)]
        t=pa.table(dict(zip(['d','y','v'],zip(*rows))))
        t=t.set_column(1,'y',t['y'].cast(pa.int32()))
        pq.write_table(t if not layout else t.select(['y','v','d']),out/f'range{layout}.parquet',
                       write_statistics=True,compression='snappy',row_group_size=103,
                       use_dictionary=bool(layout))
    for mode in ('@','+@','^@'):
        for op,value,predicate in [
            ('ge','-4&lt1','d>=-4 AND d<1'),('gt','-4&le1','d> -4 AND d<=1'),
            ('eq','-4|eq5','d= -4 OR d=5'),('ne','1&ne5','d!=1 AND d!=5'),
            ('ge',f'{lo}&lt{hi}',f'd>={lo} AND d<{hi}'),
            ('eq',f'{hi}|eq{lo}',f'd={hi} OR d={lo}'),
            ('in',','.join(map(str,range(-8,8))),'d BETWEEN -8 AND 7'),
            ('lt','-30|nu0','d< -30 OR d IS NULL'),
            ('eq','9|gt0&lt5','(d=9 OR d>0) AND d<5'),
            ('gt','5&lt8|eq0','(d>5 AND d<8) OR d=0')]:
            check('range0 range1','d',op,value,'v',mode,predicate)
            check('range0 range1','y','ge','-2&lt9','v',mode,
                  f'(y>=-2 AND y<9) AND ({predicate})',prefix=f'--and d {op} {value}')
            check('range0 range1','d',op,value,'v',mode,
                  f'({predicate}) OR y=7',prefix='--or y eq 7')

    # Unannotated signed INT32 and small signed/unsigned logical integers
    # share a physical decoder. Keep wider unsigned values out of this path.
    for j,encode in enumerate((False,True)):
        name='narrow'+str(j)
        data=pa.table({
            'd':pa.array([None,0,15886,15887,15917,15918,32768,65535]*2051,type=pa.uint16()),
            'b':pa.array([255,128,None,1,127,0,171,222]*2051,type=pa.uint8()),
            's':pa.array([-128,-1,-127,None,0,1,126,127]*2051,type=pa.int8()),
            'u':pa.array([0,1,2,3,4,5,2**31,2**32-1]*2051,type=pa.uint32())})
        pq.write_table(data,out/f'{name}.parquet',compression='snappy',use_dictionary=encode,
                       data_page_version='2.0' if encode else '1.0',row_group_size=4099)
    for mode in ('@','+@','^@'):
        for field,op,value,measure,where in [
            ('d','ge','15887&lt15918','b','d>=15887 AND d<15918'),
            ('b','gt',127,'d','b>127'),('d','ge',32768,'s','d>=32768'),
            ('s','lt',0,'b','s<0'),('d','nu',0,'s','d IS NULL')]:
            check('narrow0 narrow1',field,op,value,measure,mode,where)
        check('narrow0 narrow1','s','ge',-128,'d',mode,'s>=-128 AND d=65535',
              prefix='--and d eq 65535')
        check('narrow0 narrow1','b','nn',0,'s',mode[:-1]+'#','b IS NOT NULL',prefix='--by d',group='d')
        check('narrow0','u','ge',0,'d',mode)
        check('narrow0','s','nn',0,'u',mode)

    for i,codec in enumerate(('snappy','none','zstd')):
        ids=range(10009)
        data=pa.table({
            's':[None if j%11==0 else ['red','blue','green',''][j%4] for j in ids],
            'k':pa.array([None if j%7==0 else j%23-11 for j in ids],type=pa.int32()),
            'v':[None if j%9==1 else j-5000 for j in ids],
            'y':[None if j%13==1 else (j*7)%101 for j in ids],
            't':['news' if j%3 else 'old' for j in ids]})
        if i==1: data=data.select(['v','t','y','k','s'])
        name='roles'+str(i)
        pq.write_table(data,out/(name+'.parquet'),compression=codec,use_dictionary=i!=1,
                       row_group_size=2501,data_page_size=512,write_batch_size=257,
                       data_page_version='2.0' if i==2 else '1.0')
        for mode in ('#','#3','+#','^#'):
            paths=name+' '+name
            def grouped(query,condition,extra='',key='k',agg='v'):
                check(paths,*query.split(),agg,mode,condition,
                      prefix=('--by '+key+' '+extra).strip(),group=key)
            grouped('s starts_with :r',"starts_with(s,'r')")
            grouped('s eq :missing',"s='missing'")
            grouped('k nu 0','k IS NULL',key='k')
            grouped('v ge 1','v>=1')
            grouped('k le 0','k<=0',key='y',agg='y')
            grouped('s in :red,blue',"s IN ('red','blue') AND y>=12 AND y<68",'--and y ge 12&lt68')
            grouped('s eq :blue',"s='blue' OR contains(t,'ew')",'--or t contains :ew')
            grouped('s contains :e',"contains(s,'e') AND k IS NULL",'--and k nu 0')
            grouped('y gt 1000','y>1000 OR v<0','--or v lt 0')
            grouped('y lt 40','y<40 OR k IS NULL','--or k nu 0')
            grouped('k ge -2','k>=-2 AND v>=0','--and v ge 0')
            grouped('v ge 0','v>=0 AND v<100','--and v lt 100')
            grouped('s eq :red',"s='red' OR s='green'",'--or s eq :green')
            grouped('s starts_with :g',"starts_with(s,'g') AND t IN ('old','news')",'--and t in :old,news')
            grouped('s eq :red',"s='red' AND y>=0 AND y<3",'--and y ge 0'+'&lt3'*15)
        for mode in ('simple','@','+','+@','^','^@'):
            for prefix,query,p in [
                ('--and s contains :ee','v lt 0',"v<0 AND contains(s,'ee')"),
                ('--or y nu 0','k gt 1000','k>1000 OR y IS NULL'),
                ('--and k nn 0','s eq :',"s='' AND k IS NOT NULL"),
                ('--or t eq :old','s eq :missing',"s='missing' OR t='old'"),
                ('--and v ge 10000','y ge 1','y>=1 AND v>=10000')]:
                check(name+' '+name,*query.split(),'v',mode,p,prefix=prefix)
    required=pa.schema([pa.field('k',pa.int32(),nullable=False),
                        pa.field('v',pa.int64()),pa.field('y',pa.int32(),nullable=False)])
    pq.write_table(pa.Table.from_arrays([[3,3,1,2],[None,None,-9,7],[1,2,3,4]],schema=required),
                   out/'roles-required.parquet',row_group_size=2)
    for mode in ('#','+#','^#'):
        check('roles-required','v','nu','0','v',mode,'v IS NULL OR y=4',
              prefix='--by k --or y eq 4',group='k')
    for prefix,mode in [('--by missing','#'),('--by k','@'),
                        ('--by k --and k eq :a','#'),
                        ('--and missing ge 1','@'),('--or s ge 1','@'),
                        ('--and k eq :r','@'),('--or y gt 1','#'),
                        ('--by k --and y ge bad','#'),('--and k ge 0'+'&lt3'*16,'@')]:
        check(name,'s','eq',':red','v',mode,prefix=prefix)

def byte_groups(out,check):
    keys=[None,b'',b'NULL',b'a,b',b'\x00',b'a\x00b',b'\xff',b'news',b'ab'*2500]
    for i,codec in enumerate(('snappy','none','zstd')):
        values=[k for n,k in enumerate(keys,1) for _ in range(n)]
        if i==1: values.reverse()
        pq.write_table(pa.table({'b':pa.array(values,type=pa.binary()),
                                 'v':[None if k==b'news' else 1 for k in values],
                                 'i':list(range(len(values)))}),
                       out/f'bytegroup{i}.parquet',compression=codec,
                       row_group_size=17,use_dictionary=i!=1,data_page_version='2.0' if i==2 else '1.0')
    paths='bytegroup0 bytegroup1 bytegroup2'
    for mode in ('#','+#','^#','#3','+#3','^#3'):
        for measure in ('*','v'):
            check(paths,'i','ge',0,measure,mode,'i>=0',prefix='--by b',group='b',binary=True)
        check(paths,'b','ne',':','*',mode,"b<>''::BLOB",prefix='--by b',group='b',binary=True)
        check(paths,'b','ne',':','*',mode,"b<>''::BLOB AND i>=0",prefix='--by b --and i ge 0',group='b',binary=True)
    for mode in ('simple','@','+','+@','^','^@'):
        check(paths,'b','contains',':a','*',mode,"contains(hex(b),'61')")
        check(paths,'i','gt',500,'*',mode,'i>500')
        check(paths,'i','ge',1,'*',mode,"i>=1 AND b=''::BLOB",prefix='--and b eq :')
    for mode in ('+#0','^#131073','+#-2'):
        check(paths,'i','ge',0,'*',mode,prefix='--by b')
    pq.write_table(pa.table({'b':[b'x'*(1048576+1)],'i':[1]}),out/'byteoversize.parquet')
    check('byteoversize','i','ge',0,'*','#',prefix='--by b')

    # Unique frequencies make ties irrelevant at both sides of the top-64 cutoff.
    # Vary prefix length through word boundaries and reuse IDs in different orders.
    words=['a'*j+'!'+str(j) for j in range(81)]
    words.extend(['z'*65535,'z'*65536,'z'*65537])
    rows=[word for i,word in enumerate(words) for _ in range(i+1)]
    for idx,ordered in enumerate([rows,list(reversed(rows))]):
        pq.write_table(pa.table({'w':ordered+[None]+([''] if idx==0 else [])}),out/f'freq{idx}.parquet',
                       use_dictionary=idx==0,compression='snappy',row_group_size=503)
    for mode in ('#1','+#10','^#64','+#65','#','#64','^#'):
        for op,literal,condition in [
                ('ne',':',"w<>''"), ('eq',':',"w=''"), ('lt',':b',"w<'b'"),
                ('ge',':z',"w>='z'"), ('in',':a!1,aa!2',"w IN ('a!1','aa!2')"),
                ('starts_with',':aa',"starts_with(w,'aa')"),
                ('contains',':!7',"contains(w,'!7')"), ('eq',':absent',"w='absent'")]:
            check('freq0 freq1', 'w',op,literal,'*',mode,condition,prefix='--by w',group='w',binary=True)
    for agg in ('*2','*4','*8','*a'):
        for mode in ('#1','+#10','^#64'):
            for op,literal,condition in [
                    ('ne',':',"w<>''"),('eq',':',"w=''"),('eq',':missing',"w='missing'"),
                    ('starts_with',':aa',"starts_with(w,'aa')"),
                    ('in',':a!1,aa!2,aaa!3',"w IN ('a!1','aa!2','aaa!3')")]:
                check('freq0 freq1','w',op,literal,agg,mode,condition,prefix='--by w',group='w',binary=True)
        for mode in ('#','+#65','^#0','@','+#d1'):
            check('freq0','w','ne',':',agg,mode,prefix='--by w')
        check('freq0','w','ne',':',agg,'#1')
        check('roles0','s','ne',':',agg,'#1',prefix='--by t')
        check('roles0','s','ne',':',agg,'#1',prefix='--by s --and k ge 0')
        check('roles0','k','ge',0,agg,'#1',prefix='--by k')

    # One-byte a and b collide in bucket zero. At cutoff three the
    # certified winner has exactly that count. At cutoff four it loses to
    # an omitted group and must trigger a complete retry before output.
    for name,n,extra in [('bound',3<<16,[]),('retry',4<<16,['omitted-winner']*4)]:
        chosen=['a']*3+['b']*2+extra
        data=chosen+[f'cold-{j:08d}' for j in range(n-len(chosen))]+[None]*70000
        pq.write_table(pa.table({'w':data}),out/f'{name}.parquet',
                       compression='snappy',use_dictionary=False,row_group_size=32768)
        for mode in ('#1','+#1','^#1'):
            check(name,'w','starts_with',':','*a',mode,'w IS NOT NULL',prefix='--by w',group='w',binary=True)
        check(name,'w','starts_with',':a','*a','+#2',"starts_with(w,'a')",prefix='--by w',group='w',binary=True)
    check('retry','w','eq',':a','*a','#1',prefix='--also w --by w')
    check('retry','w','eq',':a','*aX','#1',prefix='--by w')
    check('retry roles1','w','eq',':a','*a','+#1',prefix='--by w')

    # Distinct counts include zero, empty, signed endpoints and exact binary keys.
    # Exercise multiple data pages using the same dictionary across page flushes.
    for i in range(2):
        ints=[None,0,0,1,-1,-2**63,2**63-1,2**40,2**40+1,7]
        phrases=[None,b'',b'\x00',b'\xff',b'a'*8,b'a'*9,b'\x00x',b'b',b'a',b'q']
        ix=[(j*j+j//7+i)%10 for j in range(75007)]+[6]*47
        pq.write_table(pa.table({'n':[ints[j] for j in ix],
                                 'p':[phrases[j] for j in ix],
                                 'z':pa.nulls(len(ix),type=pa.int32())}),
                       out/f'unique{i}.parquet',compression='snappy',use_dictionary=i==0,
                       row_group_size=36000,data_page_size=4096,write_batch_size=10000)
    for mode in ('simple','@','+','+@','^','^@'):
        for query,predicate in [('n nn 0','true'),('n ne 0','n<>0'),('n ge 0','n>=0'),
                                ('n le -1','n<=-1'),('n eq 0','n=0'),('n nu 0','n IS NULL'),
                                ('p starts_with :','true'),('p ne :',"p<>''::BLOB"),
                                ('p contains :a',"contains(hex(p),'61')"),('z nn 0','true')]:
            check('unique0 unique1 unique0',*query.split(), '%',mode,predicate)
        check('roles0 roles0','k','nn',0,'%',mode,'true')
    for mode in ('#','+#','^#'):
        check('unique0 unique1 unique0','p','starts_with',':','*',mode,'p IS NOT NULL',
              prefix='--by p',group='p',binary=True)
        check('unique0','n','nn',0,'%',mode)
    check('unique0','n','ge','0&lt4','%','@')
    check('unique0','n','nn','0','%','@',prefix='--and n ne 1')

    for agg in ('%2','%4','%8'):
        for mode in ('simple','@','+@','^@'):
            for query,predicate in [('n nn 0','true'),('n lt 0','n<0'),('n eq 0','n=0'),
                                    ('n eq 99','false'),('z nn 0','true'),
                                    ('p starts_with :','true'),('p ne :',"p<>''::BLOB"),
                                    ('p in :a,b,q',"p IN ('a'::BLOB,'b'::BLOB,'q'::BLOB)")]:
                check('unique0 unique1 unique0',*query.split(),agg,mode,predicate)
        check('unique0','n','nn',0,agg,'+#')
        check('unique0','n','nn',0,agg,'@',prefix='--and n ne 1')
        check('unique0 roles0','n','nn',0,agg,'+@')
    for agg in ('%0','%3','%16','%2x'):
        check('unique0','n','nn',0,agg,'@')

    # Each key has a unique cardinality, including a group with only NULL users.
    # Same users across keys and files, NULL and zero as different keys.
    for i in range(2):
        records=[]
        for j in range(19):
            for u in range(-1,j):
                uid=None if u<0 else [0,-2**63,2**63-1,-1,2**32,-2**32][u] if u<6 else u
                records.extend([(None if j==18 else j,b'prefix'+bytes([j]),uid,1)]*(j+1))
        if i: records.reverse()
        pq.write_table(pa.table(dict(zip(['g','p','u','ok'],zip(*records)))),
                       out/f'pairs{i}.parquet',compression='snappy',use_dictionary=i==0,
                       row_group_size=501,write_batch_size=129,data_page_size=512)
    for mode in ('#d','+#d','^#d','#d4','+#d10','^#d1','#d65'):
        paths='pairs0 pairs1 pairs0'
        check(paths,'ok','eq',1,'u',mode,'true',prefix='--by g',group='g')
        check(paths,'g','nn',0,'u',mode,'g IS NOT NULL')
        check(paths,'p','ne',':','u',mode,'true',prefix='--by p',group='p',binary=True)
        check(paths,'p','ne',':','u',mode,'true',prefix='--by p --and ok eq 1',group='p',binary=True)
        check(paths,'p','eq',':none','u',mode,'false',prefix='--by p',group='p',binary=True)
    for mode in ('#d2:1','+#d2:10','^#d4:19','+#d8:64'):
        for op,value,where in [('ne',':','true'),('eq',':none','false')]:
            check('pairs0 pairs1 pairs0','p',op,value,'u',mode,where,
                  prefix='--by p',group='p',binary=True)
    for mode in ('#d2:','#d2:0','#d2:65','#d1:10','#d3:10','#d4:1x'):
        check('pairs0','p','ne',':','u',mode,prefix='--by p')
    for prefix in ('','--by g','--by p --and ok eq 1','--also ok --by p'):
        check('pairs0','p','ne',':','u','+#d2:10',prefix=prefix)
    check('pairs0','g','nn',0,'u','+#d2:10',prefix='--by p')
    for agg,mode in [('*','#d'),('%','+#d'),('u','#d0'),('u','#d-1'),('u','#dd')]:
        check('pairs0','g','nn',0,agg,mode)

    # NULL, zero and extreme groups share the same users including zero.
    # Distinct, odd total counts make the complete ordering deterministic.
    # Exercise multiple allocator refills and tails around batch boundaries.
    edge_keys=[0,None,-1,1,-2**63,2**63-1,2**32,-2**32,31]
    edge_users=[0,-1,-2**63,2**63-1]+[j<<32 for j in range(1,4112)]
    edge=[]
    for i,g in enumerate(edge_keys):
        count=4093+2*i if i+1<len(edge_keys) else 0
        edge.append((g,None,1))
        edge.extend((g,uid,1) for uid in edge_users[:count])
    for i,rg in enumerate((4095,4096,4097)):
        edge.reverse()
        pq.write_table(pa.table(dict(zip(('g','u','ok'),zip(*edge)))),
                       out/f'pair-edge{i}.parquet',row_group_size=rg,
                       compression='snappy' if i!=1 else 'none',use_dictionary=i==0,
                       data_page_version='1.0' if i!=2 else '2.0',write_page_checksum=True)
    edge_files='pair-edge0 pair-edge1 pair-edge2 '*3
    for mode in ('#d','+#d','^#d','+#d9','^#d1'):
        check(edge_files,'ok','eq',1,'u',mode,'true',prefix='--by g',group='g')
        check(edge_files,'g','nn',0,'u',mode,'g IS NOT NULL')
        check(edge_files,'g','nu',0,'u',mode,'g IS NULL')
        check(edge_files,'g','eq',0,'u',mode,'g=0')

    # Unique frequencies make every rank observable. Include colliding low
    # words, zero and NULL as separate keys, and carry repeats across files.
    records=[]
    for j,key in enumerate([b'',b'abc',b'abc\x00',b'\xff',b'abcd'*35,None]):
        for i,n in enumerate([0,None,1<<32,-(1<<32),-2**63,2**63-1]):
            records.extend([(key,n,1)]*(j*6+i+1))
    for i in range(2):
        records.reverse()
        pq.write_table(pa.table(dict(zip(['b','n','m'],zip(*records)))),
                       out/f'composite{i}.parquet',use_dictionary=bool(i),
                       row_group_size=83,compression='snappy',data_page_version='2.0' if i else '1.0')
    for mode in ('#c1','+#c10','^#c30','+#c64'):
        for op,val,pred in [('starts_with',':','b IS NOT NULL'),('ne',':',"b<>''::BLOB"),
                             ('eq',':missing','false')]:
            check('composite0 composite1 '*4,'b',op,val,'n',mode,pred,prefix='--by b')
    for mode in ('#c','#c0','+#c65','#c2:1','#c-1'):
        check('composite0','b','ne',':','n',mode,prefix='--by b')
    for prefix in ('','--by n','--by b --and m eq 1','--also m --by b'):
        check('composite0','b','ne',':','n','+#c5',prefix=prefix)
    for col in ('*','b','%','missing'):
        check('composite0','b','ne',':',col,'#c3',prefix='--by b')

    # Parquet dictionary includes entries that never appear in a row.
    d=pa.DictionaryArray.from_arrays(pa.array([0,1,None,1,0]*101,type=pa.int32()),
                                     pa.array([b'',b'x',b'unused',b'xx']))
    pq.write_table(pa.table({'b':d}),out/'unused.parquet',use_dictionary=True,compression='snappy')
    for mode in ('@','+@','^@'):
        check('unused unused','b','starts_with',':','%',mode,'true')
        check('unused unused','b','eq',':unused','%',mode,"b='unused'::BLOB")
    for agg in ('%2','%4','%8'):
        check('unused unused','b','eq',':unused',agg,'+@',"b='unused'::BLOB")

def predicate_chains(out, check):
    paths='roles0 roles1 roles2'
    # The trailing base clause starts the fold. A late OR can revive an empty mask.
    cases=[
        ('--and y ge 1&lt70 --and s ne : --and t eq :news --and v gt -10',
         "k>=0 AND y>=1 AND y<70 AND s<>'' AND t='news' AND v> -10"),
        ('--or y nu 0 --and s in :red,blue --or t eq :old',
         "((k>=0 OR y IS NULL) AND s IN ('red','blue')) OR t='old'"),
        ('--and k gt 999 --or s contains :ee --and t starts_with :n',
         "contains(s,'ee') AND starts_with(t,'n')"),
        ('--and s eq :missing --and y gt 100 --or v lt -4','v< -4'),
        ('--and s eq :missing --and k gt 50 --and y nn 0','false'),
        ('--and k lt 10 --and k gt 0 --and k in 2,3,4 --and k ne 3','k IN (2,4)'),
        ('--and k in 0,1,2,4,6,8,10 --and y in 0,5,6,19,21,32,33 --and s starts_with :b',
         "k IN (0,1,2,4,6,8,10) AND y IN (0,5,6,19,21,32,33) AND starts_with(s,'b')"),
        ('--and s eq :red --or s eq :blue --and s ne :green',
         "(k>=0 AND s='red' OR s='blue') AND s<>'green'"),
        ('--or y eq 77 --or k nu 0 --and v nu 0','(k>=0 OR y=77 OR k IS NULL) AND v IS NULL')]
    for mode in ('@','+@','^@'):
        for prefix,sql in cases:
            check(paths,'k','ge',0,'v',mode,sql,prefix=prefix)
            check(paths,'k','ge',0,'v',mode[:-1]+'#',sql,prefix='--by k '+prefix,group='k')
        check(paths,'k','ge',0,'v',mode,cases[0][1],prefix='--also y '+cases[0][0])
        check(paths,'k','gt',999,'*',mode,"y IS NULL AND s='red'",prefix='--or y nu 0 --and s eq :red')
        for extra,where in [
            ('--and y nn 0 --and s ne :',"k>=0 AND y IS NOT NULL AND s<>''"),
            ('--and y gt 10 --and s in :red,blue',"k>=0 AND y>10 AND s IN ('red','blue')"),
            ('--and v lt 200 --or s eq :red',"k>=0 AND v<200 OR s='red'"),
            ('--and t eq :old --and k lt 10',"k>=0 AND t='old' AND k<10")]:
            for limit in ('','10','65'):
                check(paths,'k','ge',0,'*',mode[:-1]+'#'+limit,where,prefix='--by s '+extra,group='s',binary=True)
        check('narrow0 narrow1','s','ge',-128,'d',mode,'s>=-128 AND d>=15887 AND d<15918 AND b=0',
              prefix='--and d ge 15887&lt15918 --and b eq 0')
    for prefix in ('--or absent eq 0','--and k eq :red','--and s eq 0','--and k eq 1.2',
                   '--and y eq bad','--and y ge 1'+'&lt4'*16,'--and k eq 0 --or absent nn 0'):
        check(paths,'k','ge',0,'v','+@',prefix=prefix+' --and v gt 0')
    # First primary page is corrupt. A middle clause on another column can rule it out.
    check('skipgroup','k','ge',-2,'v','@','false',prefix='--and v gt 20000 --and k nn 0')
    check('skipgroup','k','ge',-2,'v','@',prefix='--and v gt 20000 --or k nn 0')
    check('skipgroup','k','ge',-2,'v','@',prefix='--or v gt 20000 --and k nn 0')
    # Cross multiple mmap pages, with no fixed predicate count. Check the final slot matters.
    check('roles-required','k','ge',1,'v','@','k>=1 AND y=2',
          prefix='--and k ge 1 '*1022+'--and y eq 2')
    for mode in ('@','+@','^@'):
        check('dec15s2 dec15s2','k','ge',0,'m',mode,'k>=0 AND m>=-0.01 AND m<0.01 AND k<=3',
              prefix='--and m ge -0.01 --and m lt 0.01 --and k le 3')
    # Distinct leaves, rolled dictionary pages and a schema permutation.
    ids=range(2309)
    wide=pa.table({f'p{n}':pa.array([None if i==n+1000 else i%97 for i in ids],type=pa.int32())
                   for n in range(64)})
    for j in range(2):
        pq.write_table(wide if not j else wide.select(wide.column_names[::-1]),
                       out/f'chain-wide{j}.parquet',compression='snappy',use_dictionary=bool(j),
                       row_group_size=1024,data_page_size=512)
    check('chain-wide0 chain-wide1','p0','ge',0,'p0','+@',
          ' AND '.join(f'p{n}>={n}' for n in range(64)),
          prefix=' '.join(f'--and p{n} ge {n}' for n in range(1,64)))
    # A NULL byte key wins the ranking after a disjunction. In fully present PLAIN
    # pages, a sparse mask must stay aligned across page boundaries and byte IN probes.
    for j in range(2):
        strings=[None if not j and i%3 else ('aa','bb','cc','xx','xx','xx','xx')[i%7] for i in range(19021)]
        pq.write_table(pa.table({'s':strings,'i':range(len(strings))}),out/f'chain-key{j}.parquet',
                       row_group_size=4129,data_page_size=512,write_batch_size=113,
                       use_dictionary=False,compression='snappy',data_page_version='2.0' if j else '1.0')
    for mode in ('#1','+#1','^#1'):
        check('chain-key0','i','ge',0,'*',mode,'i>=0 AND i<17000 OR s=\'aa\'',
              prefix='--by s --and i lt 17000 --or s eq :aa',group='s',binary=True)
        check('chain-key1','i','ge',833,'*',mode,"i>=833 AND i<11001 AND s IN ('aa','bb','cc','xx')",
              prefix='--by s --and i lt 11001 --and s in :aa,bb,cc,xx',group='s',binary=True)
        check('chain-key1','i','gt',3,'*',mode,'i>3 AND i<11001 AND i<>1337',
              prefix='--by s --and i lt 11001 --and i ne 1337',group='s',binary=True)

    # Large masked pages switch to a private counter table at 8,192 logical
    # rows. Force NULLs, exact stride boundaries, and
    # more distinct references in one page than fit in the 8,192 slots.
    for j,n in enumerate((8191,8192,8193,32768)):
        strings=[None if i%7==0 else ('popular' if i%3==1 else f'{i:05}'+'x'*(i%64))
                 for i in range(n)]
        flags=[0 if i%11==1 else 1 for i in range(n)]
        name=f'combine-{n}'
        pq.write_table(pa.table({'s':strings,'gate':flags}),out/(name+'.parquet'),
                       row_group_size=n,write_batch_size=n,data_page_size=4<<20,
                       use_dictionary=False,compression='snappy',data_page_version='2.0' if j%2 else '1.0')
        for mode in ('#','+#','^#'):
            check(name+' '+name,'gate','eq',1,'*',mode,'gate=1',prefix='--by s',group='s',binary=True)
            check(name+' '+name,'gate','eq',1,'*',mode+'1',"gate=1 AND s<>''",
                  prefix='--by s --and s ne :',group='s',binary=True)
    # The three-column conjunction makes all group-key bytes in the first
    # page ineligible while later pages still contribute.
    for dictionary in (False,True):
        name=f'combine-mixed-{int(dictionary)}'
        ids=range(49152)
        t=pa.table({'s':[None if i%3==1 else ('a' if i%4 else 'b') for i in ids],
                    'a':[int(i>=16384) for i in ids],'b':[i%11 for i in ids]})
        pq.write_table(t,out/(name+'.parquet'),use_dictionary=dictionary,compression='snappy',
                       data_page_size=32768,write_batch_size=16384,row_group_size=len(ids))
        for mode in ('#','+#','^#'):
            check(name+' '+name,'a','eq',1,'*',mode,"a=1 AND b>1 AND s<>''",
                  prefix='--by s --and b gt 1 --and s ne :',group='s',binary=True)
            check(name+' '+name,'a','eq',1,'*',mode,'a=1 AND b>1',
                  prefix='--by s --and b gt 1',group='s',binary=True)
