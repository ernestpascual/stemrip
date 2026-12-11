#!/usr/bin/env python3
"""
Agent tool script: Download YouTube audio as 320 kbps MP3 via stemrip (or yt-dlp fallback).
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def find_stemrip_bin() -> str | None:
    """Find the stemrip executable in PATH, CWD .venv, or ancestor repo .venv."""
    if found := shutil.which("stemrip"):
        return found

    candidates = [Path.cwd() / ".venv" / "bin" / "stemrip"]
    here = Path(__file__).resolve()
    for parent in here.parents[:5]:
        candidates.append(parent / ".venv" / "bin" / "stemrip")

    for candidate in candidates:
        if candidate.is_file() and os.access(candidate, os.X_OK):
            return str(candidate)
    return None


def find_yt_dlp_bin() -> str | None:
    """Find yt-dlp executable in PATH or local .venv."""
    if found := shutil.which("yt-dlp"):
        return found
    here = Path(__file__).resolve()
    for parent in [Path.cwd(), *here.parents[:5]]:
        candidate = parent / ".venv" / "bin" / "yt-dlp"
        if candidate.is_file() and os.access(candidate, os.X_OK):
            return str(candidate)
    return None


def emit(payload: dict, as_json: bool) -> None:
    if as_json:
        print(json.dumps(payload, indent=2))
    else:
        if payload.get("status") == "ok":
            print(f"\nDone ({len(payload.get('files', []))} file(s)):")
            for f in payload.get("files", []):
                print(f"  - {f}")
        else:
            print(f"\nError: {payload.get('error', 'Unknown error')}", file=sys.stderr)


def rip_with_yt_dlp(
    yt_dlp_bin: str,
    urls: list[str],
    output_dir: Path,
    playlist_mode: str | None,
    quiet_stdout: bool,
) -> tuple[bool, list[str], str | None]:
    output_dir.mkdir(parents=True, exist_ok=True)
    output_template = str(output_dir / "%(title)s" / "%(title)s.%(ext)s")
    downloaded: list[str] = []

    for url in urls:
        tmp_fd, tmp_path_str = tempfile.mkstemp(prefix="stemrip_audio_", suffix=".txt")
        os.close(tmp_fd)
        tmp_path = Path(tmp_path_str)
        try:
            cmd = [
                yt_dlp_bin,
                "--extract-audio",
                "--audio-format", "mp3",
                "--audio-quality", "320k",
                "--embed-metadata",
                "--embed-thumbnail",
                "--print-to-file", "after_move:filepath", str(tmp_path),
                "--output", output_template,
            ]
            if playlist_mode == "yes":
                cmd.append("--yes-playlist")
            elif playlist_mode == "no":
                cmd.append("--no-playlist")
            cmd.append(url)

            result = subprocess.run(
                cmd,
                stdout=sys.stderr if quiet_stdout else None,
                check=False,
            )
            if result.returncode != 0:
                return False, downloaded, f"yt-dlp exited with code {result.returncode} for {url}"

            for line in tmp_path.read_text(encoding="utf-8").splitlines():
                p = line.strip()
                if p and Path(p).is_file():
                    downloaded.append(str(Path(p).resolve()))
        finally:
            tmp_path.unlink(missing_ok=True)

    return True, downloaded, None


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Download YouTube audio as 320 kbps MP3 with metadata and cover art."
    )
    parser.add_argument("urls", nargs="+", help="One or more YouTube URLs.")
    parser.add_argument(
        "-o",
        "--output-dir",
        default="downloads",
        help="Destination folder (default: ./downloads).",
    )
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--yes-playlist", action="store_true", help="Download full playlist.")
    group.add_argument("--no-playlist", action="store_true", help="Download single video only.")
    parser.add_argument(
        "--json",
        action="store_true",
        help="Print structured JSON output to stdout (progress routed to stderr).",
    )
    args = parser.parse_args()

    if shutil.which("ffmpeg") is None:
        emit(
            {
                "status": "error",
                "error": "ffmpeg is not installed. Install with: brew install ffmpeg (macOS) or sudo apt install ffmpeg (Linux).",
            },
            args.json,
        )
        sys.exit(1)

    output_dir = Path(args.output_dir).expanduser()
    if not output_dir.is_absolute():
        output_dir = Path.cwd() / output_dir

    playlist_mode = "yes" if args.yes_playlist else ("no" if args.no_playlist else None)

    # Prefer yt-dlp directly when --json is requested so we get exact after_move file paths,
    # otherwise prefer the stemrip CLI if available.
    yt_dlp_bin = find_yt_dlp_bin()
    stemrip_bin = find_stemrip_bin()

    if args.json and yt_dlp_bin:
        ok, files, err = rip_with_yt_dlp(
            yt_dlp_bin, args.urls, output_dir, playlist_mode, quiet_stdout=True
        )
        if not ok:
            emit({"status": "error", "error": err, "files": files}, True)
            sys.exit(1)
        emit(
            {
                "status": "ok",
                "format": "mp3",
                "bitrate_kbps": 320,
                "output_dir": str(output_dir.resolve()),
                "files": files,
            },
            True,
        )
        return

    if stemrip_bin:
        before = set(output_dir.rglob("*.mp3")) if output_dir.exists() else set()
        cmd = [stemrip_bin, "-o", str(output_dir)]
        if args.yes_playlist:
            cmd.append("--yes-playlist")
        elif args.no_playlist:
            cmd.append("--no-playlist")
        cmd.extend(args.urls)

        result = subprocess.run(cmd, stdout=sys.stderr if args.json else None, check=False)
        if result.returncode != 0:
            emit({"status": "error", "error": f"stemrip exited with code {result.returncode}"}, args.json)
            sys.exit(result.returncode)

        after = set(output_dir.rglob("*.mp3")) if output_dir.exists() else set()
        new_files = sorted(str(p.resolve()) for p in (after - before))
        if args.json:
            emit(
                {
                    "status": "ok",
                    "format": "mp3",
                    "bitrate_kbps": 320,
                    "output_dir": str(output_dir.resolve()),
                    "files": new_files,
                },
                True,
            )
        return

    if yt_dlp_bin:
        ok, files, err = rip_with_yt_dlp(
            yt_dlp_bin, args.urls, output_dir, playlist_mode, quiet_stdout=args.json
        )
        if not ok:
            emit({"status": "error", "error": err, "files": files}, args.json)
            sys.exit(1)
        emit(
            {
                "status": "ok",
                "format": "mp3",
                "bitrate_kbps": 320,
                "output_dir": str(output_dir.resolve()),
                "files": files,
            },
            args.json,
        )
        return

    emit(
        {
            "status": "error",
            "error": "Neither 'stemrip' nor 'yt-dlp' was found. Install stemrip: uv tool install git+https://github.com/ernestpascual/stemrip.git",
        },
        args.json,
    )
    sys.exit(1)


if __name__ == "__main__":
    main()
