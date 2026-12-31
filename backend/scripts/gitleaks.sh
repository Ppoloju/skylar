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

# SHA256 of every release asset we are willing to run, taken from the official
# gitleaks_${version}_checksums.txt. A download that does not match is deleted
# and never executed, so a tampered release or a broken mirror cannot slip in.
expected_sha256() {
  case "$1" in
    gitleaks_8.28.0_windows_x64.zip) echo da6458e8864af553807de1c46a7a8eac0880bd6b99ba56288e87e86a45af884f ;;
    gitleaks_8.28.0_linux_x64.tar.gz) echo a65b5253807a68ac0cafa4414031fd740aeb55f54fb7e55f386acb52e6a840eb ;;
    gitleaks_8.28.0_linux_arm64.tar.gz) echo eff65261156100e5d94a6b3dec313d532fddfe19ae1590bf7a2b4f2699128356 ;;
    gitleaks_8.28.0_darwin_x64.tar.gz) echo edf5a507008b0d2ef4959575772772770586409c1f6f74dabf19cbe7ec341ced ;;
    gitleaks_8.28.0_darwin_arm64.tar.gz) echo d942f3ad147250c9edbaab3fed9e482f98d3b59ba10ae97b8d75647e3ade492c ;;
    *) return 1 ;;
  esac
}

sha256_of() {
  if command -v sha256sum >/dev/null 2>&1; then
    sha256sum "$1" | cut -d' ' -f1
  elif command -v shasum >/dev/null 2>&1; then
    shasum -a 256 "$1" | cut -d' ' -f1
  else
    python -c "import hashlib,sys;print(hashlib.sha256(open(sys.argv[1],'rb').read()).hexdigest())" "$1"
  fi
}

if [ ! -x "$bin" ]; then
  mkdir -p "$bin_dir"
  asset="gitleaks_${version}_${os}_${arch}"
  base="https://github.com/gitleaks/gitleaks/releases/download/v${version}"
  case "$os" in
    windows) archive="$asset.zip" ;;
    *) archive="$asset.tar.gz" ;;
  esac

  expected="$(expected_sha256 "$archive")" || {
    echo "No pinned checksum for $archive on this platform; refusing to download." >&2
    echo "Add it from the official gitleaks_${version}_checksums.txt first." >&2
    exit 1
  }

  tmp="$(mktemp -d)"
  trap 'rm -rf "$tmp"' EXIT
  echo "Downloading gitleaks ${version} (${os}/${arch}) ..." >&2
  curl -fsSL --retry 3 -o "$tmp/$archive" "$base/$archive"

  actual="$(sha256_of "$tmp/$archive")"
  if [ "$actual" != "$expected" ]; then
    echo "Checksum mismatch for $archive" >&2
    echo "  expected $expected" >&2
    echo "  actual   $actual" >&2
    echo "Refusing to run a binary that does not match the published release." >&2
    exit 1
  fi
  echo "Checksum verified." >&2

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

project_root="$(cd "$repo_root/.." && pwd)"
config_file="$project_root/.gitleaks.toml"
if [ -f "$config_file" ]; then
  case " $* " in
    *" --config "*) ;;
    *) set -- --config "$config_file" "$@" ;;
  esac
fi

exec "$bin" "$@"
