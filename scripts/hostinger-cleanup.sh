#!/usr/bin/env bash
# Remove all sibling releases, manually or after a verified deployment.
set -euo pipefail

if (( $# < 1 || $# > 2 )); then
  echo 'Usage: hostinger-cleanup.sh WEB_ROOT [EXPECTED_RUN]' >&2
  exit 1
fi
root="$1"
expected="${2-}"
if (( $# == 2 )); then
  [[ "$expected" =~ ^[0-9]+-[0-9]+$ ]]
fi

validate_live() {
  [[ "$root" =~ ^/([a-zA-Z0-9_.-]+/)+public_html$ && "$root" != *..* ]]
  [[ -d "$root" && ! -L "$root" && "$(realpath -e -- "$root")" == "$root" ]]
  if [[ -n "$expected" ]]; then
    [[ -f "$root/deployment-version.json" && ! -L "$root/deployment-version.json" ]]
    # The workflow emits this compact JSON. Match the run field, not a substring ID.
    if ! grep -Eq "\"run\"[[:space:]]*:[[:space:]]*\"$expected\"([[:space:]]*[,}])" "$root/deployment-version.json"; then
      echo 'Live build no longer matches the verified deployment; refusing cleanup.' >&2
      return 1
    fi
  fi
}

validate_live
shopt -s nullglob
for release in "${root%/*}"/.static-release-*; do
  [[ -d "$release" && ! -L "$release" ]] || continue
  validate_live
  rm -rf --one-file-system -- "$release"
  printf 'Removed old release: %s\n' "${release##*/}"
done
