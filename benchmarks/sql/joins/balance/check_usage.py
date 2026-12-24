"""Check that only the wait syscall is redirected and every path restores SP."""
from hashlib import sha256
from pathlib import Path
import sys
from capstone import Cs, CS_ARCH_ARM64

from check import HEAD, LIMIT, SOURCES


def check(folder):
    arm = Cs(CS_ARCH_ARM64,0)
    expected = {n:h for h,n,_ in (line.split() for line in SOURCES.read_text().splitlines())}
    for mode in ("files","files-codec","buffered-policy"):
        key=mode+"-8"
        before=(folder/key).read_bytes()
        assert sha256(before).hexdigest()==expected[mode]
        raw=(folder/"usage"/key).read_bytes()
        assert raw==bytes.fromhex(" ".join(s.partition(";")[0] for s in
                              (folder/"usage"/(key+".hex")).read_text().splitlines()))
        assert len(raw)==LIMIT+64
        assert int.from_bytes(raw[96:104],"little")==int.from_bytes(raw[104:112],"little")==len(raw)
        assert {i for i in range(0,LIMIT,4) if raw[i:i+4]!=before[i:i+4]}=={96,104,HEAD+4*2502}
        def disasm(pos):
            ins, = arm.disasm(raw[HEAD+4*pos:HEAD+4*pos+4],pos*4)
            return f"{ins.mnemonic} {ins.op_str}".strip()
        assert disasm(2502)==f"b #{5368*4:#x}"
        assert [disasm(n) for n in range(5368,5384)]==[
            "sub sp, sp, #0xa0","mov x3, sp","svc #0",f"tbnz x0, #0x3f, #{5381*4:#x}",
            "mov x0, #2","mov x1, sp","mov x2, #0x90","mov x8, #0x40",
            "svc #0","cmp x0, x2",f"b.ne #{5381*4:#x}","add sp, sp, #0xa0",
            f"b #{2504*4:#x}","add sp, sp, #0xa0",f"b #{2511*4:#x}","nop"]
        print(sha256(raw).hexdigest(),key,len(raw))


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    check(Path(sys.argv[1]))
