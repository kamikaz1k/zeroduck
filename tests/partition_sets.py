"""Stress exact membership across private reducers and the shared fallback."""
from pathlib import Path
import pyarrow as pa
import pyarrow.parquet as pq


def generate(root):
    def write(name, vals, dictionary=True, key=pa.int64(), codec='SNAPPY'):
        file = root/(name+'.parquet')
        pq.write_table(pa.table({'k':pa.array(vals, type=key)}),file,
                       row_group_size=len(vals),data_page_size=1<<20,
                       use_dictionary=dictionary,dictionary_pagesize_limit=1<<20,
                       compression=codec,write_page_checksum=True)
        col = pq.ParquetFile(file).metadata.row_group(0).column(0)
        assert (col.dictionary_page_offset is not None)==dictionary

    # An arithmetic progression with correlated high and low words.
    vals = [(i<<40)+(i<<8) for i in range(1<<15)]
    write('bin-same', vals)
    write('bin-edge', [0, 1<<40 | 1<<8, -1, None, 0, 1<<40 | 1<<8])
    # Distinct signed integers sharing the first local slot in one bin.
    # After 128 unsuccessful probes the local count is discarded and
    # every key in this partition must be counted through the shared set.
    mask = (1<<64)-1
    scale = 0x9e3779b1
    def slot_key(slot, shift=32):
        x = ((slot ^ (slot>>shift))*pow(scale,-1,1<<64)) & mask
        x ^= x>>32
        check = ((x ^ (x>>32))*scale) & mask
        assert check ^ (check>>shift) == slot
        return x - (1<<64) if x>>63 else x
    write('bin-chain', [slot_key(i<<22) for i in range(4200)] + [0,-99,1,None])
    write('bin-collide', [slot_key(i<<22,47) for i in range(4200)] + [0,-99,1,None])
    # 32768 unique keys enter the same partition. With 64 partitions,
    # 32 copies reach capacity and 33 trigger the shared fallback.
    write('bin-skew', [slot_key(i<<6,47) for i in range(1<<15)])
    for j in range(8):
        common = [None,0,-1,1,-(1<<63),(1<<63)-1]
        source = [common[i%6] if i%9<3 else (j*31013+i)*1000000007-1913
                  for i in range(80000+j)]
        write(f'bin-scatter{j}', source,codec='NONE' if j%2 else 'SNAPPY')
        if j<2:
            write(f'bin-plain{j}', source, False)
            # Without a compressed span, the next page starts at the
            # advanced physical data cursor, including an all-present page.
            write(f'bin-raw{j}',source if j else [i*73871 for i in range(90000)],False,codec='NONE')
        # Different cardinality and distribution, with duplicates between workers.
        write(f'bin-signed{j}', [((i*691+j*1351)%122209)-30931 for i in range(60000)],
              key=pa.int32())


def partition_sets(out, check):
    generate(out)
    shards = ' '.join('bin-scatter'+str(i) for i in range(8))
    for mode in ('+@','^@'):
        for n in (8,32,33,65):
            check(' '.join(['bin-same']*n+['bin-edge']), 'k','nn',0,'%',mode,'$ IS NOT NULL')
        for n in (31,32,33,65):
            check(' '.join(['bin-skew']*n),'k','nn',0,'%',mode,'$ IS NOT NULL')
        check('bin-collide','k','nn',0,'%',mode,'$ IS NOT NULL')
        for names in ('bin-raw0', 'bin-raw1', 'bin-raw0 bin-raw1 '+shards):
            check(names,'k','nn',0,'%',mode,'$ IS NOT NULL')
        for names in ('bin-chain', 'bin-chain bin-edge', shards, shards+' bin-plain0 bin-plain1',
                      'bin-plain1 '+shards,' '.join('bin-signed'+str(i) for i in range(8))):
            check(names,'k','nn',0,'%',mode,'$ IS NOT NULL')
        check(shards,'k','gt',-1,'%',mode,'$ > -1')
        check(shards,'k','eq',0,'%',mode,'$ = 0')
        check(shards,'k','nn',0,'%2',mode,'$ IS NOT NULL')
    check('bin-chain','k','nn',0,'%','@','$ IS NOT NULL')


if __name__=='__main__':
    root = Path('.build/runtime-bin/partition-sets')
    root.mkdir(exist_ok=True, parents=True)
    generate(root)
    # Additional holdouts for the cost of staging PLAIN pages.
    for j in range(8):
        for name, e in [
            ('cycle', lambda i: (i*19+j)%89),
            ('runs', lambda i: (i//1024+j)%109),
            ('unique', lambda i: (i+250000*j)*713378129),
            ('hot', lambda i: 10 if i%10 else i*3141592+j),
        ]:
            pq.write_table(pa.table({'k':pa.array([e(i) for i in range(250000)], type=pa.int64())}),
                           root/f'bin-{name}{j}.parquet', row_group_size=125000,
                           use_dictionary=False, compression='SNAPPY')
