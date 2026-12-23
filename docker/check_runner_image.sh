#!/usr/bin/env bash
# Checks a built runner image: check_runner_image.sh <image>
# Run from the repository root on Linux. It needs Docker, and sudo for the directories it mounts.
set -euo pipefail

image="$1"
work="$(mktemp -d)"

echo "== the CLI starts as a non-root user"
docker run --rm "$image" --help > /dev/null
[[ "$(docker run --rm --entrypoint id "$image" -u)" == "65532" ]]

echo "== the smoke action file runs in Chromium and writes its reports"
mkdir -p "$work/run/actions" "$work/run/reports"
cp examples/ci/image/smoke.json "$work/run/actions/"
sudo chown -R 65532:65532 "$work/run"  # the user of the image
docker run --rm --shm-size=1g -v "$work/run:/work" "$image" \
  -d actions --report reports/smoke --report-format json,junit --fail-fast
[[ -s "$work/run/reports/smoke_success.json" ]]
[[ -s "$work/run/reports/smoke_junit.xml" ]]

echo "== a failing action file fails the container"
mkdir -p "$work/failing/actions"
printf '[["WR_fail", {"message": "meant to fail"}]]\n' > "$work/failing/actions/fail.json"
sudo chown -R 65532:65532 "$work/failing"
if docker run --rm -v "$work/failing:/work" "$image" -d actions; then
  echo "a failing action file did not fail the container" >&2
  exit 1
fi
echo "== all checks passed"
