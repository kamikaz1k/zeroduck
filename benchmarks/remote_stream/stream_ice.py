"""Iceberg v2 manifest adapter. Read one bounded Avro block at a time.

Use the installed PyIceberg schemas and resolution rules. Its convenience
API materializes an entire Avro file and lists of records. This path keeps
one block and its cursor, including for the list of manifests.
"""

import zlib
from dataclasses import dataclass
from hashlib import sha256

from ice_catalog import check_snapshot, check_table
from pyiceberg.avro.decoder import StreamingBinaryDecoder, new_decoder
from pyiceberg.avro.file import AvroFile
from pyiceberg.avro.resolver import resolve_reader
from pyiceberg.manifest import (
    DEFAULT_READ_VERSION,
    MANIFEST_ENTRY_SCHEMAS,
    MANIFEST_LIST_FILE_SCHEMAS,
    DataFile,
    DataFileContent,
    FileFormat,
    ManifestContent,
    ManifestEntry,
    ManifestEntryStatus,
    ManifestFile,
    PartitionFieldSummary,
)
from r2_pages import DATA_CAP, check, integer
from writer_limits import AVRO_BLOCK, HEADER, MAX_RECORDS

HINTS = ("total-data-files", "total-records", "total-files-size")


class Measured:
    def __init__(self, file, counters):
        self.raw = file
        self.counters = counters
        self.hash = sha256()
        self.limit = HEADER

    def read(self, n):
        integer(n, 0, self.limit)
        raw = self.raw.read(n)
        self.hash.update(raw)
        self.counters["manifest_bytes"] += len(raw)
        self.limit -= len(raw)
        return raw

    def tell(self):
        return self.raw.tell()

    def seek(self, *args):
        raise ValueError("non-streaming Avro access")


def avro(table, location, counters, *, listing=False, expected=None):
    obj = table.io.new_input(location)
    size = integer(len(obj), 1)
    if hasattr(obj, "wire"):
        # Our R2 binding verifies each whole metadata object before
        # exposing the first block and limits each one to 16 MB.
        check(size <= 16_000_000, "binding metadata limit")
    check(expected is None or size == expected, "manifest length differs")
    schema, types, enums = (
        (
            MANIFEST_LIST_FILE_SCHEMAS,
            {-1: ManifestFile, 508: PartitionFieldSummary},
            {517: ManifestContent},
        )
        if listing
        else (
            MANIFEST_ENTRY_SCHEMAS,
            {-1: ManifestEntry, 2: DataFile},
            {0: ManifestEntryStatus, 101: FileFormat, 134: DataFileContent},
        )
    )
    with obj.open() as f:
        counters["manifest_opens"] += 1
        stream = Measured(f, counters)
        decoder = StreamingBinaryDecoder(stream)
        reader = AvroFile(obj)
        reader.decoder = decoder
        header = reader._read_header()
        check(header.magic == b"Obj\x01", "unknown Avro container")
        codec = header.meta.get("avro.codec", "null")
        check(codec in ("null", "deflate"), "streaming Avro codec")
        record = resolve_reader(
            header.get_schema(), schema[DEFAULT_READ_VERSION], types, enums
        )
        while stream.tell() < size:
            stream.limit = AVRO_BLOCK + 36
            count = integer(decoder.read_int(), 1, MAX_RECORDS)
            length = integer(decoder.read_int(), 1, AVRO_BLOCK)
            data = decoder.read(length)
            if codec == "deflate":
                d = zlib.decompressobj(-15)
                data = d.decompress(data, AVRO_BLOCK + 1)
                check(
                    len(data) <= AVRO_BLOCK and d.eof and not d.unconsumed_tail,
                    "Avro block overflow",
                )
                # PyIceberg 0.12 leaves the first three Adler-32 bytes in
                # its raw DEFLATE stream. Also accept standard bare streams.
                check(
                    d.unused_data in (b"", zlib.adler32(data).to_bytes(4, "big")[:3]),
                    "unexpected Avro suffix",
                )
            check(decoder.read(16) == header.sync, "broken Avro sync")
            counters["max_block"] = max(counters["max_block"], len(data))
            block = new_decoder(data)
            for _ in range(count):
                yield record.read(block)
            check(block.tell() == len(data), "trailing Avro records")
        check(stream.tell() == size, "truncated manifest")
        if listing:
            counters["manifest_sha"] = stream.hash.hexdigest()


@dataclass(frozen=True)
class Descriptor:
    path: str
    size: int
    rows: int
    offsets: tuple

    @classmethod
    def parse(cls, f):
        check(
            f.content == DataFileContent.DATA and f.file_format == FileFormat.PARQUET,
            "unsupported data entry",
        )
        p = f.file_path
        check(
            isinstance(p, str) and 1 <= len(p.encode()) <= 4096 and "\0" not in p,
            "file name",
        )
        size = integer(f.file_size_in_bytes, 13, DATA_CAP)
        offsets = tuple(f.split_offsets or ())
        integer(len(offsets), 1, 64)
        prior = 3
        for offset in offsets:
            prior = integer(offset, prior + 1, size - 1)
        return cls(p, size, integer(f.record_count, len(offsets)), offsets)


def snapshot_counts(snapshot):
    check(snapshot.summary is not None, "missing snapshot totals")
    out = []
    for k in HINTS:
        value = snapshot.summary[k]
        check(
            str(value).isascii() and str(value).isdecimal(), "invalid snapshot summary"
        )
        out.append(integer(int(value), 0))
    return tuple(out)


def descriptors(table, snap, counters, *, changes=False):
    check(table.snapshot_by_id(snap.snapshot_id) == snap, "unknown snapshot")
    check_table(table)
    check_snapshot(table, snap)
    for m in avro(table, snap.manifest_list, counters, listing=True):
        counters["manifests"] += 1
        check(
            m.content == ManifestContent.DATA
            and m.partition_spec_id == table.metadata.default_spec_id,
            "delete files and partition changes require a different reader",
        )
        if changes and m.added_snapshot_id != snap.snapshot_id:
            continue
        seen = [0, 0, 0]
        rows = [0, 0, 0]
        for entry in avro(table, m.manifest_path, counters, expected=m.manifest_length):
            status = entry.status
            i = integer(status.value, 0, 2)
            seen[i] += 1
            f = entry.data_file
            rows[i] += integer(f.record_count, 1)
            counters["entries"] += 1
            if changes:
                sid = (
                    entry.snapshot_id
                    if entry.snapshot_id is not None
                    else m.added_snapshot_id
                )
                if status == ManifestEntryStatus.EXISTING or sid != snap.snapshot_id:
                    continue
            elif status == ManifestEntryStatus.DELETED:
                continue
            yield status == ManifestEntryStatus.DELETED, Descriptor.parse(f)
        for i, kind in enumerate(("existing", "added", "deleted")):
            for suffix, actual in (("files", seen[i]), ("rows", rows[i])):
                expected = getattr(m, f"{kind}_{suffix}_count")
                check(
                    expected is None or actual == expected, "incorrect manifest counts"
                )
