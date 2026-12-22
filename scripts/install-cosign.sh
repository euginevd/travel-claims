#!/usr/bin/env bash
# Installs cosign for a workflow job: a pinned release, checked against its published SHA-256, onto the job's PATH.
# A download rather than sigstore/cosign-installer, which protect-main.sh's list of allowed actions doesn't include.
# Bump the version and both sums together, from the release's cosign_checksums.txt (AGENTS.md rule 24: 7 days old).
set -euo pipefail

version=v3.1.6
case "$(uname -m)" in
  x86_64) arch=amd64; sum=318a99ade4156a0c4113aa983b46c0a0830fa7896a096c63121ee47b610a94c6 ;;
  aarch64 | arm64) arch=arm64; sum=bbb2ebc765f483cf9fac42da8763dddc2b55b350ee12ea0c44a520a6d6d52334 ;;
  *) echo "::error::No pinned cosign for $(uname -m)"; exit 1 ;;
esac

bin="${RUNNER_TEMP:-/tmp}/cosign-bin"
mkdir -p "$bin"
curl -fsSL --retry 3 -o "$bin/cosign" "https://github.com/sigstore/cosign/releases/download/$version/cosign-linux-$arch"
echo "$sum  $bin/cosign" | sha256sum -c --quiet - || { echo "::error::cosign $version doesn't match its pinned SHA-256"; exit 1; }
chmod +x "$bin/cosign"
if [ -n "${GITHUB_PATH:-}" ]; then echo "$bin" >> "$GITHUB_PATH"; fi
echo "cosign $version installed in $bin"
