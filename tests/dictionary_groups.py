"""Observed dictionary entries, collisions, mixed pages and NULL-only measures."""
import random
import pyarrow as pa
import pyarrow.parquet as pq

from metadata_order import Footer


def dictionary_groups(out, check):
    for bits in (32, 64):
        kind = pa.int32() if bits == 32 else pa.int64()
        low = -(1 << (bits - 1))
        high = (1 << (bits - 1)) - 1
        # The shared low bits collide under the primary integer-table index.
        values = [low,high] + [i << (bits-6) for i in range(-25,26)]
        names = []
        for shard in range(5):
            name = f'int-refs-{bits}-{shard}'
            names.append(name)
            rows = []
            for rank, key in enumerate(values):
                block = [(key, low + j + 1) for j in range(rank)] or [(key,None)]
                rows.extend(block*11)
            if shard in (1, 3):
                rows.extend([(None,j) for j in range(75)])
            if shard in (0,1,4):
                random.Random(7123+shard).shuffle(rows)
            table = pa.Table.from_arrays(list(zip(*rows)), schema=pa.schema([
                ('k',kind), ('u',pa.int64())]))
            path = out/(name+'.parquet')
            pq.write_table(table,path,use_dictionary=shard!=4,
                           data_page_version='1.0' if shard%2 else '2.0',
                           compression='none' if shard in (1,2,4) else 'snappy',
                           data_page_size=1079 if shard in (1,3) else 1<<18,
                           row_group_size=8191,write_batch_size=127,write_page_checksum=True)
            assert pq.read_table(path,page_checksum_verification=True).equals(table)
            assert pq.ParquetFile(path).metadata.row_group(0).column(0).has_dictionary_page == (shard!=4)
        for paths in (names[0],names[2],' '.join(names+names[::-1])):
            for mode in ('#d','+#d','^#d'):
                for op,value,sql in [('nn','0','$ IS NOT NULL'),('gt','0','$>0'),
                                     ('ne','0','$<>0'),('le',str(low),'$='+str(low)),
                                     ('lt','1|gt7','$<1 OR $>7'),('eq','11','$=11')]:
                    check(paths,'k',op,value,'u',mode,sql)

        # Two complete groups of eight IDs. Preserve the unused fifth
        # dictionary entry and vary the last ID between valid and invalid.
        schema = pa.schema([pa.field('k',kind,nullable=False),
                            pa.field('u',pa.int64(),nullable=False)])
        keys = [low,-1,0,high,low,0,high,-1,1,low,0,high,low,high,high,high]
        users = [1,1,1,1,1,2,2,2,1,1,3,3,1,4,4,4]
        path = out/f'int-refs-{bits}-source.parquet'
        pq.write_table(pa.Table.from_arrays([keys,users],schema=schema),path,
                       use_dictionary=['k'],compression='none',data_page_version='1.0')
        data = bytearray(path.read_bytes())
        page = Footer(data,set())
        page.i = pq.ParquetFile(path).metadata.row_group(0).column(0).data_page_offset
        page.value(12,())
        assert data[page.i:page.i+2] == bytes([3,5])
        assert data[page.i+5]&7 == 4
        data[page.i+5] &= 0xf8
        unused = f'int-refs-{bits}-unused'
        (out/(unused+'.parquet')).write_bytes(data)
        observed = pq.read_table(out/(unused+'.parquet'))['k'].to_pylist()
        assert observed==keys[:8]+[low]+keys[9:]
        broken = f'int-refs-{bits}-bad'
        data[page.i+7] |= 0xe0
        (out/(broken+'.parquet')).write_bytes(data)
        for mode in ('#d','+#d','^#d'):
            check(unused,'k','nn','0','u',mode,'true')
            check(unused+' '+broken,'k','nn','0','u',mode)
            check(broken,'k','eq','77','u',mode)


if __name__ == '__main__':
    import hashlib
    from pathlib import Path

    root = Path('.build/vm-input/int-refs')
    root.mkdir(exist_ok=True,parents=True)
    dictionary_groups(root,lambda *args,**kwargs: None)
    for path in sorted(root.glob('int-refs-*.parquet')):
        print(hashlib.sha256(path.read_bytes()).hexdigest(), ' ' + path.name)
