"""Read-only audit of packed decoder, schema and worker memory layout."""
import csv
from pathlib import Path
import sys
import capstone

ROOT=Path(__file__).resolve().parents[1]
def require(ok, message):
    if not ok:
        raise ValueError(message)

def validate(path, historical=False, *, compact_join=False, table=False, session=False, sql=False, external=False,
             embedded_join=None):
    require(not external or sql, 'external grouping is specific to direct SQL')
    require(not session or (table and not historical), 'sessions require the current table layout')
    require(not sql or (table and not session and not historical), 'SQL uses a separate table image')
    reader_start = 176 if sql else 120
    if embedded_join is not None:
        require(compact_join and not (table or historical) and embedded_join % 4 == 0,
                'embedded join requires the compact join layout')
        reader_start = embedded_join
    raw=Path(path).read_bytes()
    require(raw[:6]==b'\x7fELF\x02\x01' and int.from_bytes(raw[18:20],'little')==183,
            'wrong ELF layout')
    cs=capstone.Cs(capstone.CS_ARCH_ARM64,0)
    cs.detail=True
    ins={}
    # Exclude embedded constants and the non-Zstd required-page helper.
    ranges=[(3176,3516),(3528,3712),(3746,3762),(3766,4010)]
    if not historical:
        ranges.extend([(4068,4196),(4259,4332),(4623,4635)])
    for a,b in ranges:
        decoded=list(cs.disasm(raw[reader_start+a*4:reader_start+b*4],a*4))
        require(len(decoded)==b-a,f'incomplete disassembly at {a}')
        ins.update({i.address//4:i for i in decoded})
    def offset(pc,reg,op='add'):
        i=ins[pc]
        require(i.mnemonic==op and i.op_str.startswith(f'{reg}, sp, #'),f'unexpected base at {pc}')
        arg=i.operands[2]
        return arg.imm << arg.shift.value

    size=offset(3189,'sp','sub')
    require(size==offset(3268,'sp'),'unbalanced workspace')
    require(offset(3176,'sp','sub')==offset(3287,'sp')==208,'bad save frame')
    with (ROOT/'engine/zstd-map.csv').open() as f:
        regions=list(csv.DictReader(f))
    # Independent lower bounds derived from the supported bit widths.
    fse=4+4*(1<<9)
    sizes=dict(state=112, frequencies=1024, literal_lengths=fse, offsets=fse,
               match_lengths=fse, weight_fse=fse, weights=256,
               huffman=2*(1<<11), literals=128*1024)
    require(len(regions)==len(sizes) and {r['region'] for r in regions}==sizes.keys(),
            'missing, duplicate or unknown region')
    sites={3176,3189,3268,3287}
    intervals=[]
    for r in regions:
        name=r['region']
        require(int(r['size'])>=sizes[name],f'{name} reservation too small')
        bases=set()
        for site in r['sites'].split():
            pc,reg=site.split(':')
            if historical and int(pc)==4096: continue
            require(int(pc) not in sites,'duplicate base site')
            sites.add(int(pc))
            bases.add(offset(int(pc),reg))
        if name=='state': bases.add(0)
        require(len(bases)==1,f'{name} has inconsistent bases')
        base=bases.pop()
        intervals.append((base,base+int(r['size']),name,int(r['start'])))
    overlaps=[]
    for index,(a,end,name,_) in enumerate(intervals):
        for b,last,other,_ in intervals[index+1:]:
            if end>b and last>a:
                overlaps.append(f'{name} [{a},{end}) and {other} [{b},{last})')
    require(not overlaps,'overlap: '+', '.join(overlaps))
    for a,end,name,expected in intervals:
        require(0<=a<end<=size and a==expected,f'{name} outside its reserved range')
    require(int.from_bytes(raw[96:104],'little')==len(raw),'segment length mismatch')
    require(size==262144,'unexpected workspace size')
    for pc,i in ins.items():
        if pc in sites or 'sp' not in i.op_str: continue
        require(i.mnemonic in ('ldr','str','ldp','stp') and '[sp' in i.op_str and not i.writeback,
                f'unmapped stack use at {pc}')
        mem=i.operands[-1].mem
        width=16 if i.mnemonic.endswith('p') else 8
        limit=208 if pc<3189 or 3275<=pc<3287 else 112
        require(not mem.index and 0<=mem.disp<=limit-width,f'direct access outside frame at {pc}')
    for pc,expected in {3593:'cmp x5, #9',3599:'cmp x6, #0x100',3789:'mov x9, #0x20000',3790:'cmp x10, x9',
                        3834:'cmp x9, #0xff',3886:'cmp x11, #0xb',4007:'cmp x11, #0x20, lsl #12'}.items():
        i=ins[pc]
        require(i.mnemonic+' '+i.op_str==expected,f'review size bound at {pc}')
    for pc,branch in {3594:'b.hi',3600:'b.hs',3791:'b.hi',3835:'b.hs',3887:'b.hi',4008:'b.hi'}.items():
        i=ins[pc]
        require(i.mnemonic==branch and i.operands[-1].imm==3274*4,
                f'missing Zstandard error branch at {pc}')
    if not historical:
        for pc,operand in [(4098,'x1, #0x40'), (4100,'x2, #0x40'),
                           (4102,'x3, #0x40'), (4104,'x4, #0x40'), (4107,'x0, #5')]:
            require(ins[pc].mnemonic=='cmp' and ins[pc].op_str==operand and
                    ins[pc+1].mnemonic=='b.lo' and ins[pc+1].operands[-1].imm==4161*4,
                    f'unchecked four-stream refill at {pc}')
        require(ins[4133].op_str=='x18, #5' and ins[4133].mnemonic=='mov',
                'review the number of symbols per refill')
        def word(pc):
            start = reader_start + 4*pc
            return next(cs.disasm(raw[start:start+4],pc*4))
        # Queue lives beyond all eight result words. The ordinary and
        # grouped output layouts both leave the cursor at +128 untouched.
        for pc,op,args in [
            (2990,'str','x11, [x9, #0x38]'), (4435,'add','x9, x19, #0x80'),
            (4641,'str','x9, [x19, #0x80]'), (4647,'ldxr','x9, [x10]'),
            (4651,'stxr','w12, x11, [x10]'), (2535,'ldxr','x12, [x9]'),
            (2538,'stxr','w12, x11, [x9]'), (4259,'cmp','x15, #8'),
            (4632,'ldur','x1, [x26, #-8]'), (4633,'stur','x1, [x21, #-8]')]:
            i=word(pc)
            require((i.mnemonic,i.op_str)==(op,args),f'review queue or literal copy at {pc}')
        # One 32-bit reference per logical row, zero reserved for misses.
        # The final NULL slot is at 16 MiB, so offset + 1 fits in 32 bits.
        for pc,op,args in [
            (1998,'mov','x2, #0x1000000'), (2033,'sub','x1, x1, x30'),
            (2034,'add','x1, x1, #1'), (2036,'str','w1, [x13], #4'),
            (1191,'add','x3, x3, x2, lsl #2'), (1192,'sub','x30, x30, #1'),
            (2061,'ldr','w2, [x3], #4'), (2072,'add','x2, x30, x2'),
            (4377,'stp','xzr, xzr, [x13], #0x10'),
            (4378,'stp','xzr, xzr, [x13], #0x10'),
            (4676,'str','x2, [sp, #0x1a0]'), (2039,'ldr','x13, [sp, #0x1a0]'),
            (4681,'add','x13, x3, x2, lsl #2'),
            (4696,'and','x1, x1, #0x3ffff'), (4697,'add','x1, x30, x1, lsl #6'),
            (4698,'ldp','x3, x2, [x1]'), (4704,'sub','x1, x1, x30'),
            (4705,'add','x1, x1, #1'), (4707,'str','w1, [x13], #4'),
            (4711,'str','wzr, [x13], #4')]:
            i=word(pc)
            if external and pc==1191:
                # The shared physical cursor increment moved behind a
                # single load. Check both routes before following it.
                entry=19804+928-reader_start//4
                require(i.mnemonic=='b' and i.operands[-1].imm==4*entry,'wrong measure hook')
                ctrl=word(entry)
                require((ctrl.mnemonic,ctrl.op_str)==('ldr','x1, [sp, #0x3e0]'),'missing spill state')
                for delta,branch,dest in ((2,'cbnz',entry+4),(3,'b',1192)):
                    jump=word(entry+delta)
                    require(jump.mnemonic==branch and jump.operands[-1].imm==dest*4,
                            'wrong measure dispatch')
                i=word(entry+1)
            require((i.mnemonic,i.op_str)==(op,args),f'review group reference at {pc}')
        # The map includes one byte for the root. Reject counts at least
        # as large as the remaining footer before adding that byte.
        # Session readers route this mmap through the directory so that
        # cleanup can release the schema after the query child exits.
        if session:
            for pc,op,target in [(4602,'b',12228),(12229,'bl',12155),(12231,'b',4603)]:
                i=word(pc)
                require(i.mnemonic==op and i.operands[-1].imm==target*4,
                        f'review session schema wrapper at {pc}')
            for pc,op,args in [(12228,'str','x30, [sp, #-0x10]!'),(12230,'ldr','x30, [sp], #0x10')]:
                i=word(pc)
                require((i.mnemonic,i.op_str)==(op,args),f'review session return address at {pc}')
        for pc,op,args in [
            (4591,'sub','x10, x6, x0'), (4592,'cmp','x9, x10'),
            (4596,'add','x1, x9, #1'), (4598,'mov','x3, #0x22'),
            (4601,'mov','x8, #0xde'), (12155 if session else 4602,'svc','#0'),
            (4604,'str','x0, [sp, #0x180]'),
            (1534,'ldr','x5, [sp, #0x180]'), (1541,'ldr','x5, [sp, #0x180]'),
            (1099,'ldr','x9, [sp, #0x180]'), (4412,'strb','w4, [x5, x19]'),
            (1605,'sub','x11, x6, x0'), (1606,'cmp','x9, x11')]:
            i=word(pc)
            require((i.mnemonic,i.op_str)==(op,args),f'review schema storage at {pc}')
        for pc,op,target in [(4683,'tbz',4685),(4691,'tbz',4711),
                             (4699,'cbz',4855 if compact_join else 4715),(4701,'b.ne',4715),(4715,'b',2004),
                             (155,'cbz',376),(2371,'cbz',377),
                             (377,'cbnz',73),(378,'cbnz',73),
                             (4426,'b',4744),(4747,'b.eq',4427),
                             (4593,'b.hs',4397),(4603,'tbnz',4397),
                             (1607,'b.hi',7448 if table else 1617),(1611,'b.ne',7448 if table else 1617),
                             (4392,'bl',76),(4406,'bl',76),(4610,'bl',76),
                             (4260,'b.hi',4623),(4627,'b.hi',4623),
                             (4634,'b',3482),(4663,'cbz',525),(4673,'b',4588)]:
            i=word(pc)
            require(i.mnemonic==op and i.operands[-1].imm==target*4,
                    f'review checked branch at {pc}')
    print(f'{path}: {len(regions)} disjoint regions in {size} bytes, balanced save/restore')

if __name__=='__main__':
    validate(sys.argv[1],table=True)
    if len(sys.argv)>2:
        try: validate(sys.argv[2],historical=True)
        except ValueError as e:
            if 'overlap:' not in str(e) or 'huffman' not in str(e) or 'literals' not in str(e): raise
            print('Historical v6 correctly rejected:',e)
        else: raise SystemExit('missed historical v6 overlap')
