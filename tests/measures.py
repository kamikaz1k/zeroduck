"""Check the shared selection against one SQL query with both aggregates."""

def exercise_measures(out,db,check):
    db.execute(f"""COPY (SELECT i::INT AS k,
        if(i%3=0,NULL,(i-37)::DECIMAL(9,2)/100)::DECIMAL(9,2) a,
        if(i%7=0,NULL,'-99999999999.9999999'::DECIMAL(18,7)) b
        FROM range(10003) t(i)) TO '{out/'two-scales.parquet'}'
        (FORMAT PARQUET, ROW_GROUP_SIZE 2048)""")
    def both(mode,paths,query,first,second,where,extra=''):
        check(paths,*query.split(),first,mode,where,prefix=('--also '+second+' '+extra).strip())

    for mode in ('@','+@','^@'):
        for path in ('roles0 roles2','roles1 roles1','roles2','roles0'):
            both(mode,path,'s eq :red','v','y',"s='red'")
            both(mode,path,'s eq :missing','v','y','false')
            both(mode,path,'s starts_with :b','k','v',"starts_with(s,'b') AND y<25",'--and y lt 25')
            both(mode,path,'s eq :red','y','v',"s='red' OR contains(t,'ew')",'--or t contains :ew')
            both(mode,path,'k nu 0','v','k','k IS NULL')
            both(mode,path,'v ge -10','v','v','v>=-10')
            both(mode,path,'y nn 0','v','y','y IS NOT NULL AND v IS NULL','--and v nu 0')
        both(mode,'roles-required','v nu 0','y','v','v IS NULL')
        both(mode,'roles-required','v nn 0','v','y','v IS NOT NULL')
        both(mode,'days','d ge 0','v','v',"d>=date '1970-01-01'")
        both(mode,'dec-wide dec-wide','k gt 0','k','m','true')
        both(mode,'dec-wide dec-wide','k gt 0','m','m','true')
        both(mode,'two-scales two-scales','k ge 0','a','b','true')
        both(mode,'two-scales','a lt 0','b','a','a<0')
        both(mode,'two-scales','k eq 0','b','a','k=0')
        both(mode,'arrow-wide','p4095 nu 0','p4088','p4094','p4095 IS NULL')
        for path,col,first,second in [('roles0','k','v','s'),('roles0','k','v','missing'),
                                      ('roles0','k','*','v'),('roles0','k','%','v'),
                                      ('days','v','v','d'),('dec-odd','k','k','m'),
                                      ('roles0 days','k','v','y')]:
            check(path,col,'ge',0,first,mode,prefix='--also '+second)
    for mode in ('#','+#','^#','simple','+','^'):
        check('roles0','k','ge',0,'v',mode,prefix='--also y')

    for mode in ('@','+@','^@'):
        for query,condition in [('ge -0.20&lt0.21','a>=-0.20 AND a<0.21'),
                                ('eq -0.00|eq0.01','a=0 OR a=0.01'),
                                ('in 0.1,0.02,-0.01','a IN (0.1,0.02,-0.01)'),
                                ('ge -0.31'+'&lt5.4'*15,'a>=-0.31 AND a<5.4')]:
            both(mode,'two-scales two-scales','a '+query,'a','b',condition)
        both(mode,'two-scales','k ge 1','a','b','k>=1 AND a<0.10','--and a lt 0.10')
        both(mode,'two-scales','a ge 0.11','a','b','a>=0.11 AND a<4.5','--and a lt 4.5')
        both(mode,'two-scales','a lt 0.11','a','b','a<0.11 OR b=-99999999999.9999999',
             '--or b eq -99999999999.9999999')
        both(mode,'two-scales','b gt -100000000000.0','a','b','b>-100000000000.0 AND a>=-0.1 AND a<2.11',
             '--and a ge -0.1&lt2.11')
        both(mode,'two-scales','a ge 0.02','k','a','a>=0.02 AND b<1.1','--and b lt 1.1')
        check('two-scales','a','ge','-0.20','b',mode[0:-1]+'#3','a>=-0.20 AND b<0.0',
              prefix='--by k --and b lt 0.0',group='k')
        check('dec18s18','m','ge','0.000000000000000001','m',mode,'m>=0.000000000000000001')
        check('dec18s18','m','lt','-0.000000000000000001','m',mode,'m< -0.000000000000000001')
        for value in ['0.001','0.000','1.','-.1','.1','1.2.3','1.3e4','1.2&lt1.234',
                      '92233720368547758.1','-92233720368547758.1','1.1'+'&gt1.0'*16]:
            check('two-scales','a','ge',value,'b',mode)
        for query in ('--and a lt 1.123','--or k gt 0.0','--and b gt 1.00000000'):
            check('two-scales','k','ge',1,'a',mode,prefix=query)
        check('two-scales','k','ge','1.0','a',mode)
        check('days','d','eq','0.1','v',mode)
        check('stamp','v','ge',0,'v',mode,prefix='--also ts')
        check('stamp','ts','ge',0,'v',mode,"ts>=timestamp '1970-01-01'",prefix='--also v')
        check('dec18s18','m','gt','0.0000000000000000001','m',mode)

    # A page can end at any position in a mask word. Null rows consume no
    # physical value. Mix both signs and require carries in each sum.
    import pyarrow as pa
    import pyarrow.parquet as pq
    ids=range(2049)
    for n in [7,8,9,15,16,17,65]:
        path=f'mask-{n}'
        data=pa.table({'flag':[int(i%n==n-1 or i%47==15) for i in ids],
                       'a':[None if i%5 in (0,1) else (2**63-1 if i%3 else -2**63) for i in ids],
                       'b':[None if i%7 in (1,2,6) else (-2**63 if i%3 else 2**63-1) for i in ids]})
        pq.write_table(data,out/f'{path}.parquet',row_group_size=n,use_dictionary=n%2==0,
                       data_page_version='1.0' if n%2 else '2.0',compression='snappy')
        for mode in ('@','+@','^@'):
            both(mode,path,'flag eq 1','a','b','flag=1')
            both(mode,path,'flag eq 0','b','a','flag=0')

    for mode in ('#','+#','^#','#3','+#3','^#3'):
        for names in ('roles0 roles2','roles1 roles1'):
            check(names,'s','eq',':red','v',mode,"s='red' OR t='news'",
                  prefix='--also y --by k --or t eq :news',group='k')
            check(names,'k','nn',0,'y',mode,'k IS NOT NULL',
                  prefix='--also k --by k',group='k')
        check('bytegroup0 bytegroup1 bytegroup2','i','ge',0,'v',mode,'i>=0',
              prefix='--also i --by b',group='b',binary=True)
        check('two-scales two-scales','a','lt','1.3','a',mode,'a<1.3',
              prefix='--also b --by k',group='k')
        check('dec-wide dec-wide','k','gt',0,'m',mode,'k>0',
              prefix='--also m --by k',group='k')

    # Force the paired worker lists and merge tables right up to capacity.
    # Include the independent NULL slot and repeat every key across files.
    db.execute(f"""COPY (SELECT nullif(i,-1)::BIGINT AS g, i AS v, -i AS y
        FROM range(-1,131073) t(i)) TO '{out/'group-bound.parquet'}'
        (FORMAT PARQUET, ROW_GROUP_SIZE 8192)""")
    for mode in ('#5','+#5','^#5'):
        check('group-bound group-bound','v','lt',131072,'v',mode,'v<131072',
              prefix='--also y --by g',group='g')
        check('group-bound group-bound','v','lt',131073,'v',mode,
              prefix='--also y --by g',group='g')
