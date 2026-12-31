"""Publisher limits shared by Iceberg ingestion and the offline workspace audit."""

MIB = 1 << 20
AVRO_BLOCK = 16 * MIB
HEADER = MIB
MAX_RECORDS = 65536
MAX_PARENTS = 4096
DEFAULT_DISK = 8192
DEFAULT_RESERVE = 28 * 1024
