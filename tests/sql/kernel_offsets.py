"""Map historical join source positions for tests and local proof fragments only."""
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DIR = ROOT/"engine/sql/join/compact"
KERNEL = 61104
TEXT = "50a899f2cd4547e80e772ba1a09252e87fcc7a542f97b655343fc5e73194d107"
BUFFERED = "b6b6f4f7a2abbc151942f8616f14164e37f998ee26e4cf3eb56487b6093ef9e6"
COMPACT = {
    78404: ("decoder", "6ec822a8dc02c9e0d25372bb0cd9adddc7843d1c9f8d92327cfef570bce9af1b"),
    74204: ("shared", "16aedd848f3efb77f071e56a34ada2ffb1bb60ad0cce89edafd17b5c09897a63"),
}


def positions(name):
    # Use only the omission list. Never take branch targets from the source.
    source = DIR/("common.hex" if name == "shared" else name+".hex")
    omitted = set()
    for line in source.read_text().splitlines():
        if line.startswith("; omit "):
            _, _, part, *items = line.split()
            assert part == "k" and items
            for item in items:
                left, _, right = item.partition("-")
                low, high = int(left), int(right) if right else int(left)+1
                assert 0 <= low < high <= 5368 and omitted.isdisjoint(range(low, high))
                omitted.update(range(low, high))
    return {old: new for new, old in enumerate(i for i in range(5368) if i not in omitted)}


class Kernel:
    """Addressing of retained words. A missing source site must fail loudly."""
    def __init__(self, image):
        length = image.stat().st_size
        if length in COMPACT:
            self.name, expected = COMPACT[length]
            digest = sha256(image.read_bytes()).hexdigest()
            assert digest == expected or (self.name == "shared" and digest == TEXT)
            # The text reader shares the kernel layout. A proof still
            # has to reconstruct the exact source for the entire ELF.
            self.source = "text" if digest == TEXT else self.name
            self.index = positions(self.name)
            assert KERNEL + len(self.index)*4 == length
            self.words = 5368
        else:
            assert length >= KERNEL and (length-KERNEL)%4 == 0
            self.name = None
            self.source = None
            self.words = (length-KERNEL)//4
            self.index = None

    def offset(self, site):
        return KERNEL + 4*(self.index[site] if self.index is not None else site)
