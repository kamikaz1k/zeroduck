# Source from the project root. The worker has no need for this environment.
source benchmarks/remote_stream/env.sh
export PYTHONPATH="$PWD/benchmarks/elastic:$PWD/benchmarks/scatter:$PYTHONPATH"
export PYTHONDONTWRITEBYTECODE=1
