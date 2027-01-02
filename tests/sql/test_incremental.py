"""Exercise the packed spill code, including a lost reservation on the last page."""

from collections import deque
from struct import unpack
import unittest

from machine import arm, BASE, READER, REGISTER, STACK, uc, words
from native_layout import IMAGE

I = BASE + 85976
QUEUE, PAIRS, BUFFER, TARGET = 0x2000000, 0x3000000, 0x4000000, 0x5000000
C = QUEUE + 2048
MIB = 1 << 20


class Spill(unittest.TestCase):
    def setUp(self):
        self.vm = vm = uc.Uc(uc.UC_ARCH_ARM64, uc.UC_MODE_ARM)
        vm.mem_map(BASE, 0x20000, uc.UC_PROT_READ | uc.UC_PROT_EXEC)
        vm.mem_write(BASE, IMAGE.read_bytes())
        for addr, size in ((STACK-4096, 8192), (QUEUE, 8*4096), (PAIRS, 4096),
                           (BUFFER + 4*MIB, 4*MIB), (TARGET, 4*4096)):
            vm.mem_map(addr, size, uc.UC_PROT_READ | uc.UC_PROT_WRITE)
        vm.reg_write(arm.UC_ARM64_REG_SP, STACK)
        vm.mem_write(STACK + 0x3f0, words(QUEUE))
        vm.mem_write(C, words(4, 32 * MIB))
        vm.mem_write(PAIRS + 0x98, words(BUFFER))
        vm.hook_add(uc.UC_HOOK_INTR, self.syscall)
        self.disk = bytearray()
        self.faults = deque()
        self.status = None

    def syscall(self, vm, interrupt, _):
        nr, fd, buf, n, start = (self.get(r) for r in (8, 0, 1, 2, 3))
        if nr == 93:
            self.status = fd
            vm.emu_stop()
            return
        if nr == 260:
            self.put(0, -10)
            return
        if nr == 64:
            self.assertEqual(fd, 1)
            take = min(n, self.faults.popleft()) if self.faults else n
            if take > 0:
                self.disk.extend(vm.mem_read(buf, take))
            self.put(0, take)
            return
        self.assertIn(nr, (67, 68))
        self.assertEqual(fd, 3)
        take = min(n, self.faults.popleft()) if self.faults else n
        if take > 0:
            if nr == 67:
                raw = self.disk[start:start + take]
                take = len(raw)
                if take:
                    vm.mem_write(buf, bytes(raw))
            else:
                self.assertLessEqual(start + take, self.nums(C+8, 1)[0])
                if start + take > len(self.disk):
                    self.disk.extend(bytes(start + take - len(self.disk)))
                self.disk[start:start + take] = vm.mem_read(buf, take)
        self.put(0, take)

    def put(self, i, val):
        self.vm.reg_write(REGISTER[i], val & ((1 << 64)-1))

    def get(self, i):
        return self.vm.reg_read(REGISTER[i])

    def nums(self, addr, n):
        return unpack("<" + "Q"*n, self.vm.mem_read(addr, n*8))

    def execute(self, pc, args=(), stop=I, status=None):
        for i, value in enumerate(args):
            self.put(i, value)
        self.put(30, stop)
        self.vm.emu_start(I + 4*pc, stop, count=2_000_000)
        self.assertEqual(status, self.status)
        if status is None:
            self.assertEqual(self.vm.reg_read(arm.UC_ARM64_REG_PC), stop)
            self.assertEqual(self.vm.reg_read(arm.UC_ARM64_REG_SP), STACK)

    def reserve(self, p, n):
        self.execute(36, [C, p, n])
        return self.get(3), self.get(4)

    def test_csv_retry(self):
        row = b"1234567890123456789," * 700 + b"NULL\n"
        self.vm.mem_write(TARGET, row)
        for pc in (1716, 3012):
            for failures, status in (([-4, 4096, -4, 1, 53], 0), ([27, 0], 2), ([27, -5], 2)):
                self.disk.clear()
                self.faults.extend(failures)
                self.status = None
                self.execute(12204 + pc - 21494, [0, TARGET, len(row)], status=status)
                self.assertEqual(self.disk, row if not status else row[:27])

    def test_combined_quota_and_reversed_completion(self):
        self.vm.mem_write(C+8, words(96))
        self.assertEqual(self.reserve(13, 16), (32, 0))
        self.assertEqual(self.reserve(59, 16), (64, 0))
        self.assertEqual(self.reserve(13, 16), (96, 32))
        self.assertEqual(self.reserve(59, 8)[0], 0)
        self.assertEqual(self.nums(C+16, 1), (96,))
        self.assertEqual(self.nums(C+256+16*59, 1), (64,))
        self.faults.extend([-4, 2, 3, -4, 1])
        for i, prev in ((96, 32), (32, 0), (64, 0)):
            self.vm.mem_write(TARGET, words(i, i+2))
            self.execute(64, [C, TARGET, 16, i, prev])
        self.assertEqual(len(self.disk), 96)
        self.faults.extend([-4, 1, 8, -4, 4])
        self.put(19, QUEUE)
        self.execute(264, [0, TARGET, 96, 0])
        self.assertEqual(self.nums(TARGET, 12), (32,34,0,16,64,66,0,16,96,98,32,16))

    def test_per_partition_limit(self):
        self.assertEqual(self.reserve(0, 8*MIB), (8*MIB+16, 0))
        self.assertEqual(self.reserve(0, 8)[0], 0)
        self.assertEqual(self.reserve(1, 8), (8*MIB+40, 0))
        self.assertEqual(self.nums(C+256, 2), (8*MIB+16, 8*MIB))

    def test_eof(self):
        self.put(19, QUEUE)
        self.execute(264, [0, TARGET, 8, 0], status=2)

    def test_write_failure(self):
        self.faults.extend([3, -28])
        self.execute(64, [C, TARGET, 8, 24, 0], status=2)

    def test_failed_exclusive_store_recomputes_partition(self):
        # r11123 writes status 1 into w15 on contention. On retry, r11121
        # sees a full log, even if the original hash designated partition 63.
        # Drive that exact transition for all producer/partition combinations.
        for worker in range(8):
            self.vm.mem_write(STACK+0x3a8, words(QUEUE+worker*4096))
            for p in range(64):
                self.put(1, PAIRS)
                self.put(4, (1 << 60) | p)
                self.put(15, 1)
                self.execute(184, stop=READER+4*11130)
                expected = BUFFER + 4*MIB + (worker*64 + p)*8192
                self.assertEqual(self.get(10), expected)
                end, prev = self.nums(expected + 4096 + 32, 2)
                self.assertEqual(end, (worker*64+p+1)*4112)
                self.assertEqual(prev, end-64*4112 if worker else 0)
                self.assertEqual(self.nums(C+256+16*p, 1), (end,))
        self.assertFalse(self.disk)
        self.put(19, QUEUE)
        self.vm.mem_write(PAIRS+144, words(1))
        self.execute(240, [PAIRS], stop=READER+4*10255)
        self.assertEqual(len(self.disk), 512*4112)
        for j in range(512):
            self.assertEqual(self.disk[j*4112+4096:(j+1)*4112], words((j-63)*4112 if j>=64 else 0, 4096))

    def test_gather_either_kind(self):
        # All 64 reservations can complete out of order. The end of a
        # predecessor can exceed the current end. File order is irrelevant.
        self.disk[:] = words(33,44,64,16,55,66,0,16)
        self.vm.mem_write(C+16, words(64))
        self.vm.mem_write(C+256, words(32))
        self.put(19, QUEUE)
        self.put(24, 0)
        self.put(25, PAIRS)
        self.put(26, TARGET - 33*MIB)
        self.vm.mem_write(PAIRS+152, words(TARGET+4096-8*MIB))
        self.vm.mem_write(TARGET+4096, words(11,22))
        for scalar, stop in ((False, 11159), (True, 10295)):
            self.put(12, 16)
            self.put(23, TARGET+4096)
            self.vm.mem_write(STACK+0x640, words(int(scalar)))
            self.execute(280, stop=READER+4*stop)
            self.assertEqual(self.get(0), TARGET)
            self.assertEqual(self.get(12), 48)
            self.assertEqual(self.nums(TARGET, 6), (11,22,33,44,55,66))

    def test_bad_extent(self):
        self.disk[:] = words(0, 8*MIB+1)
        self.vm.mem_write(C+16, words(16))
        self.vm.mem_write(C+256, words(16))
        self.put(12, 8)
        self.put(19, QUEUE)
        self.put(23, TARGET+4096)
        self.put(26, TARGET-33*MIB)
        self.vm.mem_write(STACK+0x640, words(1))
        self.execute(280, status=2)


if __name__ == "__main__":
    unittest.main()
