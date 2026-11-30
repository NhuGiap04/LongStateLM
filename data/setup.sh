#!/usr/bin/env bash
set -euo pipefail

data_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
exec python3 "$data_dir/dataset.py" "$@"
