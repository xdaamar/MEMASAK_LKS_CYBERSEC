#!/usr/bin/env python3
"""Bangun ulang seluruh artefak lab secara deterministik.

Usage:
    python3 scripts/build_labs.py [--force] [--only <challenge-id>]
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from labs import builder  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Build artefak lab BELAJAR_MEMASAK_LKS_CYBER")
    parser.add_argument("--force", action="store_true", help="Bangun ulang semua artefak")
    parser.add_argument("--only", action="append", default=None, help="Hanya challenge id tertentu")
    args = parser.parse_args()
    only = set(args.only) if args.only else None
    built = builder.build_all(force=args.force, only=only)
    if built:
        print(f"Built {len(built)} challenge: {', '.join(built)}")
    else:
        print("Semua artefak sudah mutakhir.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
