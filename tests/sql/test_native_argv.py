"""Enter at the Linux ELF entry, inspect the original SQL ABI before binding."""
from itertools import permutations
import struct
import unittest

from machine import BASE, REGISTER, SQL, STACK, arm, uc, words
from native_layout import IMAGE

QUERY = "SELECT count(*) FROM t WHERE region = 'a ; $x'\n"


class Arguments(unittest.TestCase):
    def setUp(self):
        self.vm = vm = uc.Uc(uc.UC_ARCH_ARM64, uc.UC_MODE_ARM)
        data = IMAGE.read_bytes()
        self.entry = struct.unpack_from("<Q", data, 24)[0]
        vm.mem_map(BASE, 0x20000, uc.UC_PROT_READ | uc.UC_PROT_EXEC)
        vm.mem_write(BASE, data)
        vm.mem_map(STACK - 0x100000, 0x100000, uc.UC_PROT_READ | uc.UC_PROT_WRITE)
        # Make the starting frame and the strings read-only. Put the final
        # NUL at the edge of a mapping to catch accidental option overreads.
        vm.mem_map(STACK, 0x200000, uc.UC_PROT_READ)
        vm.hook_add(uc.UC_HOOK_INTR, self.syscall)

    def syscall(self, vm, interrupt, _):
        number = vm.reg_read(REGISTER[8])
        if number == 64:
            fd, buf, size = (vm.reg_read(r) for r in REGISTER[:3])
            self.writes.append((fd, bytes(vm.mem_read(buf, size))))
            vm.reg_write(REGISTER[0], size)
        else:
            self.assertEqual(number, 93)
            self.status = vm.reg_read(REGISTER[0])
            vm.emu_stop()

    def invoke(self, args, expected=None, *, status=None):
        vm = self.vm
        self.status, self.writes = None, []
        args = ["reader", *args]
        blob = b"".join(a.encode() + b"\0" for a in args)
        addr = STACK + 0x200000 - len(blob)
        vm.mem_write(addr, blob)
        refs = []
        for arg in args:
            refs.append(addr)
            addr += len(arg.encode()) + 1
        vm.mem_write(STACK, words(len(args), *refs, 0))
        vm.reg_write(arm.UC_ARM64_REG_SP, STACK)
        vm.emu_start(self.entry, SQL, count=2_000_000)
        self.assertEqual(self.status, status)
        if status is not None:
            self.assertEqual(len(self.writes), 1)
            fd, usage = self.writes[0]
            self.assertEqual(fd, 1 if status == 0 else 2)
            self.assertTrue(usage.startswith(b"Usage: zeroduck ") and usage.endswith(b"\n"))
            return
        self.assertEqual(self.writes, [])
        self.assertEqual(vm.reg_read(arm.UC_ARM64_REG_PC), SQL)
        sp = vm.reg_read(arm.UC_ARM64_REG_SP)
        self.assertEqual(sp % 16, 0)
        query, budget, dimension, paths = expected
        argc = 5 + len(paths)
        frame = struct.unpack(f"<{argc+2}Q", vm.mem_read(sp, (argc+2)*8))
        self.assertEqual((frame[0], frame[1], frame[-1]), (argc, refs[0], 0))
        for ptr, arg in zip(frame[2:6], ("--sql", query, budget, dimension), strict=True):
            raw = arg.encode() + b"\0"
            self.assertEqual(vm.mem_read(ptr, len(raw)), raw)
        self.assertEqual(args[-len(paths):], paths)
        self.assertEqual(list(frame[6:-1]), refs[-len(paths):])

    def test_binding(self):
        for alias in ("--sql", "-q"):
            for sep in ([], ["--"]):
                self.invoke([alias, QUERY, *sep, "f"], (QUERY, "256", "", ["f"]))
        paths = ["-q", "file with spaces", "文件", "file with spaces"]
        for order in permutations((["-q", QUERY], ["--dimension", "-d"],
                                   ["--scratch-mib", "000"], ["--max-replays", "010"])):
            self.invoke([*sum(order, []), "--", *paths], (QUERY, "0,10", "-d", paths))

    def test_budgets(self):
        for flags, budget in (
            (["--max-replays", "0"], "256,0"),
            (["--spill-rows", "1048576"], "256,0/1048576"),
            (["--scratch-mib", "0" * 200 + "1"], "1"),
            (["--scratch-mib", "8796093022207"], "8796093022207"),
            (["--spill-rows", "3", "--max-replays", "2", "--scratch-mib", "64"], "64,2/3"),
            # The core rejects oversized numbers. Check the largest possible
            # assembled buffer first, independently of the numeric parser.
            (["--spill-rows", "1"*20, "--max-replays", "2"*20, "--scratch-mib", "3"*20],
             "3"*20 + "," + "2"*20 + "/" + "1"*20),
        ):
            self.invoke([*flags, "-q", QUERY, "f"], (QUERY, budget, "", ["f"]))

    def test_file_limit(self):
        paths = ["f"] * 65535
        self.invoke(["-q", QUERY, *paths], (QUERY, "256", "", paths))
        self.invoke(["-q", QUERY, *paths, "g"], status=2)

    def test_help_and_rejections(self):
        for flag in ("-h", "--help"):
            self.invoke([flag], status=0)
        for args in ([], ["-q"], ["--sq"], ["--sql", QUERY], ["--", "f"], ["-q", "", "f"],
                     ["-q", QUERY, "--"], ["--dimension", "d", "-h"], ["--help", "f"],
                     ["--scratch-mib"], ["-q", QUERY, "--max-replays"]):
            self.invoke(args, status=2)
        for bad in (["--sql", QUERY], ["--dimension", ""], ["--dimension", "d", "--spill-rows", "1"],
                    ["--spill-rows", "01"], ["--spill-rows", "1", "--scratch-mib", "00"],
                    ["--scratch-mib", "1", "--scratch-mib", "2"], ["--dimension", "a", "--dimension", "b"],
                    ["--sqlx"], ["--file"], ["--files-from", "list"], ["--", ""], ["--help"]):
            self.invoke(["-q", QUERY, *bad, "f"], status=2)
        for option in ("--scratch-mib", "--max-replays", "--spill-rows"):
            for value in ("", "-1", "+1", "1,0", "2/1", "x", " 3", "3 ", "1"*21):
                self.invoke([option, value, "-q", QUERY, "f"], status=2)


if __name__ == "__main__":
    unittest.main()
