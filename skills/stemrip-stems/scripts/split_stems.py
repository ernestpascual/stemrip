#!/usr/bin/env python3
"""
Agent tool script: Separate YouTube tracks or local audio files into stems using stemrip (Demucs).
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

DEST_LINE_RE = re.compile(r"Stems destination:\s*(.+)$")


def find_stemrip_cmd() -> list[str] | None:
    """Locate the stemrip CLI binary or fall back to running src/stemrip from a local repo."""
    if found := shutil.which("stemrip"):
        return [found]

    here = Path(__file__).resolve()
    search_roots = [Path.cwd(), *here.parents[:5]]
    for root in search_roots:
        venv_bin = root / ".venv" / "bin" / "stemrip"
        if venv_bin.is_file() and os.access(venv_bin, os.X_OK):
            return [str(venv_bin)]

    return None


def emit(payload: dict, as_json: bool) -> None:
    if as_json:
        print(json.dumps(payload, indent=2))
    else:
        if payload.get("status") == "ok":
            print(f"\nSeparated {len(payload.get('stem_files', []))} stem file(s):")
            for f in payload.get("stem_files", []):
                print(f"  - {f}")
        else:
            print(f"\nError: {payload.get('error', 'Unknown error')}", file=sys.stderr)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Separate YouTube tracks or local audio files into stems via stemrip."
    )
    parser.add_argument(
        "inputs",
        nargs="+",
        help="One or more YouTube URLs or local audio file paths.",
    )
    parser.add_argument(
        "-o",
        "--output-dir",
        default="downloads",
        help="Base output folder for downloaded tracks (default: ./downloads).",
    )
    parser.add_argument(
        "--stems-dir",
        default=None,
        help="Custom output folder for separated stems.",
    )
    parser.add_argument(
        "--model",
        default="htdemucs",
        help="Demucs model: htdemucs (default, 4 stems), htdemucs_ft (4 stems, higher quality), htdemucs_6s (6 stems).",
    )
    mode_group = parser.add_mutually_exclusive_group()
    mode_group.add_argument(
        "--2-stems",
        dest="two_stems_vocal_inst",
        action="store_true",
        help="Split into vocals + instrumental.",
    )
    mode_group.add_argument(
        "--two-stems",
        default=None,
        metavar="STEM",
        help="Split into STEM + no_STEM (e.g. vocals, drums, bass, melody).",
    )
    mode_group.add_argument(
        "--only",
        choices=["vocals", "vocal", "drums", "bass", "melody", "instrumental", "beat"],
        default=None,
        metavar="STEM",
        help="Keep only a single stem.",
    )
    parser.add_argument(
        "--format",
        dest="stems_format",
        choices=["wav", "mp3", "flac"],
        default="wav",
        help="Output stem format (default: wav; mp3 encodes at 320 kbps).",
    )
    parser.add_argument(
        "--device",
        choices=["auto", "mps", "cpu", "cuda"],
        default="auto",
        help="Compute device (default: auto, uses Apple Silicon MPS when available).",
    )
    playlist_group = parser.add_mutually_exclusive_group()
    playlist_group.add_argument("--yes-playlist", action="store_true", help="Download entire playlist.")
    playlist_group.add_argument("--no-playlist", action="store_true", help="Download single video only.")
    parser.add_argument(
        "--json",
        action="store_true",
        help="Print structured JSON output to stdout (progress routed to stderr).",
    )
    args = parser.parse_args()

    stemrip_cmd = find_stemrip_cmd()
    if not stemrip_cmd:
        emit(
            {
                "status": "error",
                "error": (
                    "stemrip CLI not found. Install with stem separation support: "
                    'uv tool install --python 3.12 "stemrip[stems] @ git+https://github.com/ernestpascual/stemrip.git"'
                ),
            },
            args.json,
        )
        sys.exit(1)

    cmd = [
        *stemrip_cmd,
        "--stems",
        "-o", args.output_dir,
        "--stems-model", args.model,
        "--stems-format", args.stems_format,
        "--stems-device", args.device,
    ]
    if args.stems_dir:
        cmd.extend(["--stems-dir", args.stems_dir])
    if args.two_stems_vocal_inst:
        cmd.append("--2-stems")
    elif args.two_stems:
        cmd.extend(["--two-stems", args.two_stems])
    elif args.only:
        cmd.extend(["--only", args.only])

    if args.yes_playlist:
        cmd.append("--yes-playlist")
    elif args.no_playlist:
        cmd.append("--no-playlist")

    cmd.extend(args.inputs)

    if not args.json:
        result = subprocess.run(cmd, check=False)
        sys.exit(result.returncode)

    # In --json mode, capture stdout so stdout stays pure JSON while forwarding logs to stderr
    proc = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=sys.stderr,
        text=True,
        bufsize=1,
    )
    stem_dirs: list[Path] = []
    assert proc.stdout is not None
    for line in proc.stdout:
        sys.stderr.write(line)
        match = DEST_LINE_RE.search(line.strip())
        if match:
            stem_dirs.append(Path(match.group(1).strip()))

    returncode = proc.wait()
    stem_files: list[str] = []
    existing_dirs: list[str] = []
    for d in stem_dirs:
        if d.is_dir():
            existing_dirs.append(str(d.resolve()))
            for f in sorted(d.iterdir()):
                if f.is_file():
                    stem_files.append(str(f.resolve()))

    if returncode != 0:
        emit(
            {
                "status": "error",
                "error": f"stemrip exited with code {returncode}",
                "stems_dirs": existing_dirs,
                "stem_files": stem_files,
            },
            True,
        )
        sys.exit(returncode)

    emit(
        {
            "status": "ok",
            "model": args.model,
            "format": args.stems_format,
            "stems_dirs": existing_dirs,
            "stem_files": stem_files,
        },
        True,
    )


if __name__ == "__main__":
    main()
