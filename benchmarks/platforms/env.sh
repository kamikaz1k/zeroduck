# Source from the repository root in a fresh shell dedicated to the lab.
export ZD_PLATFORM_ROOT="$PWD/.build/platforms"
export PYTHONPATH="$ZD_PLATFORM_ROOT/sdk:$PWD/benchmarks/platforms:$PWD/benchmarks/elastic:$PWD/benchmarks/scatter:$PWD/benchmarks/remote_stream:$PWD/benchmarks/movielens"
export PATH="$ZD_PLATFORM_ROOT/bin:$PATH"
export PYTHONDONTWRITEBYTECODE=1 AWS_EC2_METADATA_DISABLED=true
export AWS_CONFIG_FILE=/dev/null AWS_SHARED_CREDENTIALS_FILE=/dev/null
export DOCKER_HOST="unix://$HOME/.docker/run/docker.sock"
export DOCKER_CONFIG="$ZD_PLATFORM_ROOT/clean-docker"
export DOCKER_DEFAULT_PLATFORM=linux/arm64 DOCKER_BUILDKIT=0
unset DOCKER_CONTEXT
export KIND_EXPERIMENTAL_PROVIDER=docker KUBECONFIG="$ZD_PLATFORM_ROOT/kube.config"
