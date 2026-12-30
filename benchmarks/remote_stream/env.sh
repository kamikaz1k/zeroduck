# Source from the repository root. Only the compatibility publisher needs Iceberg.
export PYTHONPATH="$PWD/.build/census/iceberg-site:$PWD/.build/census/python:$PWD/benchmarks/movielens:$PWD/benchmarks/census:$PWD/benchmarks/remote_stream"
export PYICEBERG_MAX_WORKERS=4 WRANGLER_SEND_METRICS=false CENSUS_SILENT=1
