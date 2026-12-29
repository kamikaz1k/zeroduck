"""Bind the cold and warm reader checks to the exact standalone ELF.

Use the ZeroLang 0.17 ELF and syscall checker on the packed source, then
execute that same image with short reads/writes and simulated Linux mappings.
This is structural verification plus bounded tests, not an all-input proof.
"""
import argparse,hashlib,json,subprocess,sys,tempfile
from pathlib import Path
from struct import pack
import capstone
from common import ROOT,SHARED,WORK,write

SHA='02f08a083e5e2ced57c42ea004ba0880dfd3bff6165450896291527f1d313a63'
TEXT=4096
CALLS={63:'read',64:'write',93:'exit',215:'munmap',222:'mmap'}

def check(zero,binary):
    raw=binary.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==SHA and len(raw)==4752
    dis=capstone.Cs(capstone.CS_ARCH_ARM64,capstone.CS_MODE_LITTLE_ENDIAN)
    dis.detail=True
    ops=list(dis.disasm(raw[TEXT:],0))
    assert len(ops)==164 and all(i.address==4*j for j,i in enumerate(ops))
    # No indirect control flow. Declare only the actual direct destinations.
    targets={i.operands[-1].imm for i in ops if i.mnemonic in ('b','cbz','cbnz','tbnz') or i.mnemonic.startswith('b.')}
    assert targets=={4*i for i in (4,8,9,12,15,32,52,58,60,64,70,74,84,96,97,104,112,124,140,144,160)}
    assert not {i.mnemonic for i in ops}&{'bl','ret','br','blr'}
    ranges=[]
    for off in range(0,len(raw)-TEXT,256):
        size=min(256,len(raw)-TEXT-off)
        edges=sorted(j-off for j in targets if off<=j<off+size)
        ranges.append(dict(range_id=f"cache_{off}",file_offset=TEXT+off,
                           capacity=size,used_length=size,allowed_edges=edges))
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)
        subprocess.run([zero,'pack','--file',ROOT/'engine/index/cache.hex','--out',p/'app'],
                       stdout=subprocess.PIPE,check=True)
        assert (p/'app').read_bytes()==raw
        (p/'tests').mkdir()
        (p/'intent.md').write_text('Validate executable coverage and declared Linux syscalls.\n')
        write(p/'tests/public.json',dict(cases=[]))
        write(p/'project.json',dict(schema='zerolang-project-v1',target='linux-aarch64',
              abi='zerolang-neon-arm64-v1',ranges=ranges,allowed_syscalls=sorted(CALLS.values())))
        r=json.loads(subprocess.check_output([zero,'verify-elf','--elf',p/'app','--project',p,
                                               '--layout','standalone','--json'],cwd=p))
    assert r['ok'] and r['elf']['sha256']=='sha256:'+SHA
    assert r['elf']['hardening']['wx'] and r['elf']['hardening']['nx_stack']
    assert all(x['allowed'] for x in r['syscalls'])
    assert {x['syscall_number']:x['syscall_name'] for x in r['syscalls']}==CALLS
    return raw,dict(sha=SHA,bytes=len(raw),code=r['code'],syscalls=sorted(CALLS.values()),
                    instructions=len(ops),coverage=sum(r['used_length'] for r in ranges))

def emulate(raw):
    sys.path.insert(0,str(ROOT/'.tools/proof-python'))
    import unicorn as uc
    from unicorn import arm64_const as a
    regs=[getattr(a,'UC_ARM64_REG_X'+str(i)) for i in range(9)]
    def run(data,cap,status,expected=b''):
        m=uc.Uc(uc.UC_ARCH_ARM64,uc.UC_MODE_ARM)
        m.mem_map(0x400000,4096,uc.UC_PROT_READ)
        m.mem_map(0x401000,4096,uc.UC_PROT_READ|uc.UC_PROT_EXEC)
        m.mem_map(0x700000,16384,uc.UC_PROT_READ|uc.UC_PROT_WRITE)
        m.reg_write(a.UC_ARM64_REG_SP,0x704000)
        m.mem_write(0x400000,raw)
        cursor=0
        mappings={}
        output=bytearray()
        exited=None
        def syscall(cpu,intr,user):
            nonlocal cursor,exited
            x,y,n,flags,fd,off,_,_,op=map(cpu.reg_read,regs)
            assert op in CALLS
            if op==63:
                assert x==0 and n
                buf=data[cursor:cursor+min(n,cap)]
                size=len(buf)
                if size:cpu.mem_write(y,buf)
                cursor+=size
            elif op==64:
                assert x==1 and n
                size=min(n,cap)
                output.extend(cpu.mem_read(y,size))
            elif op==222:
                assert (x,n,flags,fd,off)==(0,3,34,(1<<64)-1,0) and 16<=y<=73744
                size=0x1000000+cursor*0x20000
                cpu.mem_map(size,(y+4095)&~4095,uc.UC_PROT_READ|uc.UC_PROT_WRITE)
                mappings[size]=y
            elif op==215:
                assert mappings.pop(x)==y
                cpu.mem_unmap(x,(y+4095)&~4095)
                size=0
            else:
                exited=x
                cpu.emu_stop()
                return
            cpu.reg_write(regs[0],size)
        m.hook_add(uc.UC_HOOK_INTR,syscall)
        m.emu_start(0x401000,0x402000,count=2000000)
        assert exited==status and output==expected
        if status==0:assert not mappings and cursor==len(data)
    def frame(op,slot,n):return pack('<III',op,slot,n)
    ack=pack('<I',1)
    page=pack('<4sIIIiII',b'ZDI1',33,12,1,-3,1234,1)
    load=frame(1,255,len(page))+page
    drop=frame(2,255,0)
    probe=frame(3,0xfffffffd,1)+b'\xff'
    val=pack('<II',1234,1)+b'\0'*24
    for n in (1,3,7,13,80):
        run((load+probe+drop)*2,n,0,(ack+val+pack('<I',2))*2)
    for i in range(1,len(load)):run(load[:i],5,2)
    for invalid in [drop,probe,frame(1,256,16),frame(3,0,0),frame(3,0,257),frame(1,0,73745),
                    frame(1,0,15),frame(1,0,16)+b'\0'*16,
                    frame(1,0,16)+pack('<4sIII',b'ZDI1',257,8,0),
                    frame(1,0,16)+pack('<4sIII',b'ZDI1',1,36,0),
                    frame(1,0,16)+pack('<4sIII',b'ZDI1',1,8,1)]:
        run(invalid,3,2)
    run(load+load,5,2,ack)
    run(load+drop+probe,3,2,ack+pack('<I',2))
    return dict(short_io=5,truncated=len(load)-1,invalid=13)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--zero',type=Path,default=ROOT/'.tools/zero-0.17.0/zero-darwin-arm64')
    p.add_argument('--save',action='store_true')
    args=p.parse_args()
    raw,result=check(args.zero.resolve(),SHARED/'cache')
    result.update(emulate(raw))
    print(result)
    if args.save:write(WORK/'guard/check.json',result)
