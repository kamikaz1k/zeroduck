"""Page CRCs, root labels and permutation compatibility on flat schemas."""
import pyarrow as pa
import pyarrow.parquet as pq


def exercise_writer(out,check):
    from snappy_commands import exercise_snappy
    exercise_snappy(out,check)
    from metadata_order import fixtures
    fixtures(out)
    for writer in ('arrow','duck'):
        base='order-'+writer
        for variant in ('schema','chunk','group','meta','all','explicit','ordered'):
            name=base+'-'+variant
            check(name,'k','ge',3,'v','@',"s<>'' AND k>=3",prefix='--and s ne :')
            check(name,'id','ge',0,'v','#','id>=0',prefix='--by id',group='id')
        for mode in ('@','+@','^@'):
            for suffixes in (['','meta','all','explicit','schema'],['explicit','group','','all','chunk','explicit']):
                files=' '.join((base+'-'+suffix).rstrip('-') for suffix in suffixes)
                check(files,'k','ge',3,'v',mode,"s<>'' AND k>=3",prefix='--and s ne :')
                check(files,'k','ge',1,'v',mode[:-1]+'#',"v>=-100 AND s<>'' AND k>=1",
                      prefix='--also id --by k --and v ge -100 --and s ne :',group='k')
                check(files,'k','ge',3,'*',mode[:-1]+'#',"s<>'' AND k>=3",
                      prefix='--by s --and s ne :',group='s',binary=True)
            for label in ('zero','negative','duplicate','trailing','bool-list','oversize','depth','truncated','wide-gap','field32'):
                check(base+'-all '+base+'-'+label,'k','ge',3,'v',mode)

    for mode in ('@','+@','^@'):
        check('order-arrow-all order-arrow-ordered order-width-reordered','k','ge',1,'v',mode)
        check('sample root-0 root-1 sample','amount','ge',50,'amount',mode,'amount>=50')
        check('roles0 roles1 roles2 roles1 roles0','s','eq',':red','v',mode,
              "s='red' AND k>=-3",prefix='--also y --and k ge -3')
        check('roles0 roles1 roles2','s','eq',':red','v',mode[:-1]+'#',
              "s='red' OR t='news'",prefix='--also y --by k --or t eq :news',group='k')
    for n in (15,128,1024):
        wide=pa.table({f'field{i}':[i,-i,None,i*11] for i in range(n)})
        for kind,data in [('a',wide),('b',wide.select(list(reversed(range(n))))),
                          ('drift',wide.set_column(3,'field3',pa.array([1,2,3,4],type=pa.int32())))]:
            pq.write_table(data,out/f'perm{n}-{kind}.parquet')
        for mode in ('@','+@','^@'):
            check(f'perm{n}-a perm{n}-b perm{n}-a',f'field{n-1}','ge',0,'field1',mode,'$>=0')
            check(f'perm{n}-a perm{n}-drift','field1','ge',0,'field2',mode)
    data=pa.table({'k':[1,2,3,None]*8193,'m':[None,-100,42,55]*8193})
    for version in ('1.0','2.0'):
        for dictionary in (True,False):
            for codec in ('snappy','zstd','none'):
                name=f'crc-{version}-{dictionary}-{codec}'
                path=out/f'{name}.parquet'
                pq.write_table(data,path,write_page_checksum=True,data_page_version=version,
                               use_dictionary=dictionary,compression=codec,data_page_size=4096)
                assert pq.read_table(path,page_checksum_verification=True).equals(data)
                for mode in ('@','+@','^@'):
                    check(name+' '+name,'k','ge',1,'m',mode,'k>=1')
                raw=path.read_bytes()
                field=pq.ParquetFile(path).metadata.row_group(0).column(1)
                for page,start in [('data',field.data_page_offset),('dict',field.dictionary_page_offset)]:
                    if start is None: continue
                    # Change only the encoded checksum. Preserve the varint length.
                    pos=start
                    for _ in range(3):
                        assert raw[pos]==0x15
                        pos+=1
                        while raw[pos]&128: pos+=1
                        pos+=1
                    assert raw[pos]==0x15
                    changed=bytearray(raw)
                    changed[pos+1]^=2
                    bad=name+'-bad-'+page
                    (out/f'{bad}.parquet').write_bytes(changed)
                    check(bad,'k','ge',1,'m','@')
                    check(name+' '+bad,'k','ge',1,'m','+@')
