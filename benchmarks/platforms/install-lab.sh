#!/bin/bash
# Optional bootstrap for the recorded Apple Silicon + Docker Desktop lab.
set -euo pipefail
source benchmarks/platforms/env.sh
test "$(uname -sm)" = "Darwin arm64"
umask 077
mkdir -p "$ZD_PLATFORM_ROOT/bin" "$ZD_PLATFORM_ROOT/downloads" "$DOCKER_CONFIG"
.venv/bin/python -B -c 'from pathlib import Path; from space import require_space, GIB; require_space(Path.cwd(), Path.cwd(), 6 * GIB)'
uv pip install --target "$ZD_PLATFORM_ROOT/sdk" 'boto3==1.45.10' 'botocore==1.45.10'
cd "$ZD_PLATFORM_ROOT/downloads"
kindsha=ceaf40df1d1551c481fb50e3deb5c3deecad5fd599df5469626b70ddf52a1518
pkgsha=7b84acad4a3ba846d61b6c06a8031537dd61145833ae925736a641cdbab6d9b5
binsha=f508ceda0ea03a3b36052ab626471f0726381a1233371f7dbd15192d12b5b015
if [[ ! -f kind-darwin-arm64 ]]; then
    curl -fLsS --retry 2 https://github.com/kubernetes-sigs/kind/releases/download/v0.30.0/kind-darwin-arm64 -o kind-darwin-arm64
fi
echo "$kindsha  kind-darwin-arm64" | shasum -a 256 -c -
install -m 0700 kind-darwin-arm64 ../bin/kind
if [[ ! -f aws-emulator.deb ]]; then
    curl -fLsS --retry 2 https://downloads.aws.com/aws-emulator/packages/aws-emulator/LTS/latest/aws-emulator_arm64.deb -o aws-emulator.deb
fi
# The LTS URL moves. Refuse an unreviewed binary if AWS replaces it.
echo "$pkgsha  aws-emulator.deb" | shasum -a 256 -c -
ar -p aws-emulator.deb data.tar.xz | tar xJOf - ./opt/aws-emulator/bin/aws-emulator > ../bin/aws-emulator.new
echo "$binsha  ../bin/aws-emulator.new" | shasum -a 256 -c -
chmod 0755 ../bin/aws-emulator.new
mv ../bin/aws-emulator.new ../bin/aws-emulator
docker pull --platform linux/arm64 'public.ecr.aws/lambda/python@sha256:52dd585ea7dcaf2f13d7fc3c8413472c9afac1747dd56177e37bdaa94852c23a'
docker pull --platform linux/arm64 'public.ecr.aws/eks-anywhere/kubernetes-sigs/kind/node@sha256:1f4a3ba89916ee3fd2c5caadd54e862e639646801d928fe50e1fcde32258de1e'
