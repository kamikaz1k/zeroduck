"""The same task envelope and bounds apply to every delivery method."""

from dataclasses import dataclass

from r2_pages import integer

VERSION = "ZDS1"
MAX_FILES = 8
MAX_BODY = 1_000_000
MAX_ATTEMPTS = 4
MAX_READERS = 16


@dataclass(frozen=True)
class Pool:
    readers: int = 2
    batch_files: int = 4
    attempts: int = 2
    partial_mib: int = 32
    exchange_mib: int = 512

    def __post_init__(self):
        integer(self.readers, 1, MAX_READERS)
        integer(self.batch_files, 1, MAX_FILES)
        integer(self.attempts, 1, MAX_ATTEMPTS)
        integer(self.partial_mib, 1, 4096)
        integer(self.exchange_mib, 1, (1 << 43) - 1)
