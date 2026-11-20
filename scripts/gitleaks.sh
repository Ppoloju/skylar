#!/usr/bin/env bash
# Ensure a gitleaks binary is available in .tools/gitleaks, then run it.
#
#   scripts/gitleaks.sh                # scan staged changes (what the pre-commit hook does)
#   scripts/gitleaks.sh version        # print the version, downloading if needed
#   scripts/gitleaks.sh git --redact --verbose   # scan the whole history (CI)
#
# The official prebuilt binary is downloaded once per machine and cached in
# .tools/, which is git-ignored. Nothing is installed system-wide.
set -euo pipefail

version="8.28.0"
repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
bin_dir="$repo_root/.tools/gitleaks"

case "$(uname -s)" in
  MINGW* | MSYS* | CYGWIN*) os="windows"; exe=".exe" ;;
  Darwin) os="darwin"; exe="" ;;
  *) os="linux"; exe="" ;;
esac

case "$(uname -m)" in
  x86_64 | amd64) arch="x64" ;;
  arm64 | aarch64) arch="arm64" ;;
  *) arch="x64" ;;
esac

bin="$bin_dir/gitleaks$exe"

if [ ! -x "$bin" ]; then
  mkdir -p "$bin_dir"
  asset="gitleaks_${version}_${os}_${arch}"
  base="https://github.com/gitleaks/gitleaks/releases/download/v${version}"
  case "$os" in
    windows) archive="$asset.zip" ;;
    *) archive="$asset.tar.gz" ;;
  esac

  tmp="$(mktemp -d)"
  trap 'rm -rf "$tmp"' EXIT
  echo "Downloading gitleaks ${version} (${os}/${arch}) ..." >&2
  curl -fsSL --retry 3 -o "$tmp/$archive" "$base/$archive"

  if [ "$os" = "windows" ]; then
    python -c "import sys, zipfile; zipfile.ZipFile(sys.argv[1]).extractall(sys.argv[2])" \
      "$tmp/$archive" "$tmp"
  else
    tar -xzf "$tmp/$archive" -C "$tmp"
  fi

  mv "$tmp/gitleaks$exe" "$bin"
  chmod +x "$bin"
fi

if [ "$#" -eq 0 ]; then
  set -- git --pre-commit --redact --staged --verbose
fi

exec "$bin" "$@"
