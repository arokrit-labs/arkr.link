#!/usr/bin/env bash
# Executed remotely by Bash; Hostinger does not need Python or a compiler.
set -euo pipefail

(( $# == 2 )) || { echo 'Usage: hostinger-preflight.sh WEB_ROOT RUNNER_ARCH' >&2; exit 1; }
root="$1"
[[ "$root" =~ ^/([a-zA-Z0-9_.-]+/)+public_html$ && "$root" != *..* ]]
[[ -d "$root" && ! -L "$root" && "$(realpath -e -- "$root")" == "$root" ]]
[[ -w "$root" && -w "${root%/*}" ]]
runner_arch="$2"
server_arch="$(uname -m)"
case "$runner_arch" in
  x86_64|aarch64) ;;
  *) echo "Unsupported runner architecture: $runner_arch" >&2; exit 1 ;;
esac
if [[ "$server_arch" != "$runner_arch" ]]; then
  echo "Static executable architecture mismatch: runner=$runner_arch server=$server_arch" >&2
  exit 1
fi
echo "Document root validated; server and runner architecture match: $server_arch"
