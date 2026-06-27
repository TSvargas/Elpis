#!/bin/sh
set -eu

repo_root="$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)"
export CODEX_HOME="$repo_root/.codex"

exec codex "$@"
