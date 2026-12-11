#!/usr/bin/env python3
"""
Backward-compatible script entry point for stemrip (MP3 + optional --stems / --mp4).
"""

import sys
from pathlib import Path

SRC_DIR = Path(__file__).resolve().parent / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from stemrip.cli import main  # noqa: E402

if __name__ == "__main__":
    main()
