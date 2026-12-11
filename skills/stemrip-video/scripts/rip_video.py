#!/usr/bin/env python3
"""
Agent tool script: Download YouTube videos as MP4 via stemrip (or yt-dlp fallback).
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
    if found := shutil.which("stemrip"):
        return found
    here = Path(__file__).resolve()
    for parent in [Path.cwd(), *here.parents[:5]]:
        candidate = parent / ".venv" / "bin" / "stemrip"
        if candidate.is_file() and os.access(candidate, os.X_OK):
            return str(candidate)
    return None


def find_yt_dlp_bin() -> str | None:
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
            print(f"\nDone ({len(payload.get('files', []))} video(s)):")
            for f in payload.get("files", []):
                print(f"  - {f}")
        else:
            print(f"\nError: {payload.get('error', 'Unknown error')}", file=sys.stderr)


def rip_with_yt_dlp(
    yt_dlp_bin: str,
    urls: list[str],
    output_dir: Path,
    playlist_mode: str | None,
    max_height: int | None,
    best_res: bool,
    quiet_stdout: bool,
) -> tuple[bool, list[str], str | None]:
    output_dir.mkdir(parents=True, exist_ok=True)
    output_template = str(output_dir / "%(title)s" / "%(title)s.%(ext)s")
    allow_higher_codecs = best_res or (max_height is not None and max_height > 1080)
    sort_order = (
        "res,fps,hdr:12,ext:mp4:m4a,acodec:aac"
        if allow_higher_codecs
        else "vcodec:h264,lang,quality,res,fps,hdr:12,acodec:aac"
    )
    downloaded: list[str] = []

    for url in urls:
        tmp_fd, tmp_path_str = tempfile.mkstemp(prefix="stemrip_video_", suffix=".txt")
        os.close(tmp_fd)
        tmp_path = Path(tmp_path_str)
        try:
            cmd = [
                yt_dlp_bin,
                "--merge-output-format", "mp4",
                "--remux-video", "mp4",
                "-S", sort_order,
                "--embed-metadata",
                "--embed-thumbnail",
                "--print-to-file", "after_move:filepath", str(tmp_path),
                "--output", output_template,
            ]
            if max_height is not None:
                cmd.extend([
                    "--format",
                    f"bestvideo[height<={max_height}]+bestaudio/best[height<={max_height}]/best",
                ])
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
        description="Download YouTube videos as MP4 (compatible H.264+AAC by default, or up to 4K)."
    )
    parser.add_argument("urls", nargs="+", help="One or more YouTube URLs.")
    parser.add_argument(
        "-o",
        "--output-dir",
        default="downloads",
        help="Destination folder (default: ./downloads).",
    )
    parser.add_argument(
        "-q",
        "--quality",
        type=int,
        metavar="HEIGHT",
        help="Maximum video resolution height (e.g. 2160, 1440, 1080, 720, 480).",
    )
    parser.add_argument(
        "--best-res",
        action="store_true",
        help="Prioritize max resolution (1440p/4K, may use AV1/VP9) over H.264 compatibility.",
    )
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--yes-playlist", action="store_true", help="Download entire playlist.")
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
    yt_dlp_bin = find_yt_dlp_bin()
    stemrip_bin = find_stemrip_bin()

    mode_label = (
        f"up to {args.quality}p"
        if args.quality
        else ("best-res (up to 4K)" if args.best_res else "compatible (H.264 + AAC)")
    )

    if args.json and yt_dlp_bin:
        ok, files, err = rip_with_yt_dlp(
            yt_dlp_bin,
            args.urls,
            output_dir,
            playlist_mode,
            args.quality,
            args.best_res,
            quiet_stdout=True,
        )
        if not ok:
            emit({"status": "error", "error": err, "files": files}, True)
            sys.exit(1)
        emit(
            {
                "status": "ok",
                "format": "mp4",
                "mode": mode_label,
                "output_dir": str(output_dir.resolve()),
                "files": files,
            },
            True,
        )
        return

    if stemrip_bin:
        before = set(output_dir.rglob("*.mp4")) if output_dir.exists() else set()
        cmd = [stemrip_bin, "--mp4", "-o", str(output_dir)]
        if args.quality is not None:
            cmd.extend(["-q", str(args.quality)])
        if args.best_res:
            cmd.append("--best-res")
        if args.yes_playlist:
            cmd.append("--yes-playlist")
        elif args.no_playlist:
            cmd.append("--no-playlist")
        cmd.extend(args.urls)

        result = subprocess.run(cmd, stdout=sys.stderr if args.json else None, check=False)
        if result.returncode != 0:
            emit({"status": "error", "error": f"stemrip exited with code {result.returncode}"}, args.json)
            sys.exit(result.returncode)

        after = set(output_dir.rglob("*.mp4")) if output_dir.exists() else set()
        new_files = sorted(str(p.resolve()) for p in (after - before))
        if args.json:
            emit(
                {
                    "status": "ok",
                    "format": "mp4",
                    "mode": mode_label,
                    "output_dir": str(output_dir.resolve()),
                    "files": new_files,
                },
                True,
            )
        return

    if yt_dlp_bin:
        ok, files, err = rip_with_yt_dlp(
            yt_dlp_bin,
            args.urls,
            output_dir,
            playlist_mode,
            args.quality,
            args.best_res,
            quiet_stdout=args.json,
        )
        if not ok:
            emit({"status": "error", "error": err, "files": files}, args.json)
            sys.exit(1)
        emit(
            {
                "status": "ok",
                "format": "mp4",
                "mode": mode_label,
                "output_dir": str(output_dir.resolve()),
                "files": files,
            },
            True,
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
