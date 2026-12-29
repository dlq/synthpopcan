#!/bin/sh
set -eu

if [ "$#" -gt 1 ] || { [ "$#" -eq 1 ] && [ "$1" != "--web-only" ]; }; then
  echo "Usage: sh scripts/check-wheel.sh [--web-only]" >&2
  exit 2
fi
mode=${1:-}
root=$(pwd -P)
dist=${SYNTHPOPCAN_DIST_DIR:-dist}
case "$dist" in
  /*) ;;
  *) dist="$root/$dist" ;;
esac
version=$(uv run --locked --no-dev python -c 'import tomllib; print(tomllib.load(open("pyproject.toml", "rb"))["project"]["version"])')
uv run --locked --no-dev python scripts/build_release_evidence.py \
  --check-source-version \
  --version "$version"

set -- "$dist"/synthpopcan-*.whl
if [ "$#" -ne 1 ] || [ ! -f "$1" ]; then
  echo "dist/ must contain exactly one SynthPopCan wheel. Checked $dist" >&2
  exit 1
fi
wheel=$1
case ${wheel##*/} in
  synthpopcan-"$version"-*.whl) ;;
  *)
    echo "Wheel filename does not match project version $version: $wheel" >&2
    exit 1
    ;;
esac

set -- "$dist"/synthpopcan-*.tar.gz
if [ "$#" -ne 1 ] || [ ! -f "$1" ]; then
  echo "dist/ must contain exactly one SynthPopCan sdist. Checked $dist" >&2
  exit 1
fi
sdist=$1
case ${sdist##*/} in
  synthpopcan-"$version".tar.gz) ;;
  *)
    echo "Sdist filename does not match project version $version: $sdist" >&2
    exit 1
    ;;
esac

if tar -tzf "$sdist" | grep -Eq '^[^/]+/generated_images(/|$)'; then
  echo "Source distribution must not contain local generated images." >&2
  exit 1
fi
if tar -tzf "$sdist" | grep -Eq '^[^/]+/release-[^/]*\.xml$'; then
  echo "Publish release test reports separately from the source distribution." >&2
  exit 1
fi

smoke_dir=$(mktemp -d "${TMPDIR:-/tmp}/synthpopcan-wheel-smoke.XXXXXX")
if [ "$mode" = "--web-only" ]; then
  trap 'rm -rf "$smoke_dir"' EXIT
  # Keep the browser job on locked core dependencies and serve only the wheel.
  UV_PROJECT_ENVIRONMENT="$smoke_dir/venv" uv sync --locked --no-dev --no-install-project
  python="$smoke_dir/venv/bin/python"
  uv pip install --python "$python" --no-deps "$wheel"
  uv pip check --python "$python"
  cd "$smoke_dir"
  "$python" -I "$root/scripts/check_web_distribution.py" "$wheel" "$sdist"
  exit 0
fi
sdist_smoke_dir=$(mktemp -d "${TMPDIR:-/tmp}/synthpopcan-sdist-smoke.XXXXXX")
model_smoke_dir=$(mktemp -d "${TMPDIR:-/tmp}/synthpopcan-model-build-smoke.XXXXXX")
performance_smoke_dir=$(mktemp -d "${TMPDIR:-/tmp}/synthpopcan-performance-smoke.XXXXXX")
case_study_smoke_dir=$(mktemp -d "${TMPDIR:-/tmp}/synthpopcan-case-study-smoke.XXXXXX")
trap 'rm -rf "$smoke_dir" "$sdist_smoke_dir" "$model_smoke_dir" "$performance_smoke_dir" "$case_study_smoke_dir"' EXIT
cp scripts/wheel_smoke.py "$smoke_dir/wheel_smoke.py"
cd "$smoke_dir"
UV_CACHE_DIR="${SYNTHPOPCAN_WHEEL_CACHE:-/tmp/synthpopcan-wheel-cache}" \
  SYNTHPOPCAN_EXPECTED_VERSION="$version" \
  SYNTHPOPCAN_SOURCE_ROOT="$root" \
  uv run --isolated --with "$wheel" python wheel_smoke.py
echo "Installed wheel smoke command completed."

cp "$root/scripts/wheel_smoke.py" "$sdist_smoke_dir/distribution_smoke.py"
cd "$sdist_smoke_dir"
UV_CACHE_DIR="${SYNTHPOPCAN_WHEEL_CACHE:-/tmp/synthpopcan-wheel-cache}" \
  SYNTHPOPCAN_EXPECTED_VERSION="$version" \
  SYNTHPOPCAN_SOURCE_ROOT="$root" \
  uv run --isolated \
    --with "synthpopcan @ file://$sdist" \
    python distribution_smoke.py
echo "Installed sdist smoke command completed."

cp "$root/scripts/model_build_smoke.py" "$model_smoke_dir/model_build_smoke.py"
cd "$model_smoke_dir"
UV_CACHE_DIR="${SYNTHPOPCAN_WHEEL_CACHE:-/tmp/synthpopcan-wheel-cache}" \
  SYNTHPOPCAN_EXPECTED_VERSION="$version" \
  SYNTHPOPCAN_SOURCE_ROOT="$root" \
  uv run --isolated \
    --with "synthpopcan[model-build] @ file://$wheel" \
    python model_build_smoke.py
echo "Installed model-build smoke command completed."

cp "$root/scripts/performance_smoke.py" "$performance_smoke_dir/performance_smoke.py"
cd "$performance_smoke_dir"
UV_CACHE_DIR="${SYNTHPOPCAN_WHEEL_CACHE:-/tmp/synthpopcan-wheel-cache}" \
  SYNTHPOPCAN_EXPECTED_VERSION="$version" \
  SYNTHPOPCAN_SOURCE_ROOT="$root" \
  OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1 \
  NUMBA_NUM_THREADS=1 POLARS_MAX_THREADS=2 \
  uv run --isolated \
    --with "synthpopcan[performance] @ file://$wheel" \
    python performance_smoke.py
echo "Installed performance-extra smoke command completed."

cp "$root/scripts/case_study_wheel_smoke.py" \
  "$case_study_smoke_dir/case_study_wheel_smoke.py"
cd "$case_study_smoke_dir"
UV_CACHE_DIR="${SYNTHPOPCAN_WHEEL_CACHE:-/tmp/synthpopcan-wheel-cache}" \
  SYNTHPOPCAN_EXPECTED_VERSION="$version" \
  SYNTHPOPCAN_SOURCE_ROOT="$root" \
  uv run --isolated \
    --with "synthpopcan @ file://$wheel" \
    python case_study_wheel_smoke.py
echo "Installed-wheel fictional case-study interface smoke command completed."
