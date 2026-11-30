#!/usr/bin/env bash
set -euo pipefail

data_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
if (( $# == 0 )); then
    set -- all --with-archives
fi
exec python3 "$data_dir/dataset.py" "$@"
