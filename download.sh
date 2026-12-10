#!/usr/bin/env bash
# YouTube to MP3 (320 kbps) Downloader shell script wrapper

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PYTHON_EXEC="$(which python3 || echo "python3")"

exec "$PYTHON_EXEC" "$SCRIPT_DIR/download.py" "$@"

