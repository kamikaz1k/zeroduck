"""Verify the parent diagnostic's instructions against all three baseline images."""
from hashlib import sha256
from pathlib import Path
import sys
from capstone import Cs, CS_ARCH_ARM64
from check import HEAD, LIMIT


def check(folder):
    arm=Cs(CS_ARCH_ARM64,0)
    for width in (1,4,8):
        stem="buffered-policy-"+str(width)
        base=folder if width>1 else folder/"scale"
        pins={n:h for h,n,_ in (line.split() for line in (base/"readers.txt").read_text().splitlines())}
        before=(base/stem).read_bytes()
        assert sha256(before).hexdigest()==pins[stem]
        raw=(folder/"partials"/stem).read_bytes()
        assert raw==bytes.fromhex(" ".join(line.partition(";")[0] for line in
                         (folder/"partials"/(stem+".hex")).read_text().splitlines()))
        assert len(before)==LIMIT and len(raw)==LIMIT+48
        assert int.from_bytes(raw[96:104],"little")==int.from_bytes(raw[104:112],"little")==len(raw)
        assert {i for i in range(0,LIMIT,4) if raw[i:i+4]!=before[i:i+4]}=={96,104,HEAD+3015*4}
        def instruction(buf,k):
            ins,=arm.disasm(buf[HEAD+k*4:HEAD+k*4+4],k*4)
            return f"{ins.mnemonic} {ins.op_str}".strip()
        assert instruction(before,3015)=="ldr x23, [x19, #0x38]"
        assert instruction(raw,3015)==f"b #{5368*4:#x}"
        assert instruction(raw,3016)=="ldr x20, [x19]"
        assert [instruction(raw,i) for i in range(5368,5380)]==[
            "stp x0, x1, [sp, #-0x20]!","stp x2, x8, [sp, #0x10]",
            "mov x0, #2","mov x1, x19","mov x2, #8","mov x8, #0x40","svc #0",
            "ldp x2, x8, [sp, #0x10]","ldp x0, x1, [sp], #0x20",
            instruction(before,3015),f"b #{3016*4:#x}","nop"]
        print(sha256(raw).hexdigest(),stem,len(raw))


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    check(Path(sys.argv[1]))
