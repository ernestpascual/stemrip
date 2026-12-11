#!/usr/bin/env python3
"""
Agent tool script: Inspect audio/media file properties (codec, bitrate, sample rate, duration, tags) via ffprobe.
"""

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path


def inspect_file(path: Path) -> dict:
    cmd = [
        "ffprobe",
        "-v", "error",
        "-show_format",
        "-show_streams",
        "-of", "json",
        str(path),
    ]
    result = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if result.returncode != 0:
        return {"file": str(path.resolve()), "status": "error", "error": result.stderr.strip() or "ffprobe failed"}

    raw = json.loads(result.stdout)
    fmt = raw.get("format", {})
    audio_stream = next((s for s in raw.get("streams", []) if s.get("codec_type") == "audio"), {})
    video_stream = next((s for s in raw.get("streams", []) if s.get("codec_type") == "video"), None)

    bit_rate_raw = audio_stream.get("bit_rate") or fmt.get("bit_rate")
    bitrate_kbps = round(int(bit_rate_raw) / 1000, 1) if bit_rate_raw and str(bit_rate_raw).isdigit() else None
    duration_sec = round(float(fmt["duration"]), 2) if fmt.get("duration") else None
    size_mb = round(path.stat().st_size / (1024 * 1024), 2)

    info = {
        "file": str(path.resolve()),
        "status": "ok",
        "format": fmt.get("format_name"),
        "size_mb": size_mb,
        "duration_sec": duration_sec,
        "audio_codec": audio_stream.get("codec_name"),
        "bitrate_kbps": bitrate_kbps,
        "sample_rate_hz": int(audio_stream["sample_rate"]) if audio_stream.get("sample_rate") else None,
        "channels": audio_stream.get("channels"),
        "tags": fmt.get("tags", {}),
    }
    if video_stream and video_stream.get("disposition", {}).get("attached_pic") != 1:
        info["video_codec"] = video_stream.get("codec_name")
        info["resolution"] = f"{video_stream.get('width')}x{video_stream.get('height')}"
    return info


def main() -> None:
    parser = argparse.ArgumentParser(description="Inspect audio/video file specs using ffprobe.")
    parser.add_argument("files", nargs="+", help="One or more audio or video files to inspect.")
    parser.add_argument("--json", action="store_true", help="Output structured JSON.")
    args = parser.parse_args()

    if shutil.which("ffprobe") is None:
        msg = "ffprobe is not installed (bundled with ffmpeg). Install with: brew install ffmpeg"
        if args.json:
            print(json.dumps({"status": "error", "error": msg}, indent=2))
        else:
            print(f"Error: {msg}", file=sys.stderr)
        sys.exit(1)

    results = []
    has_error = False
    for raw_file in args.files:
        p = Path(raw_file).expanduser()
        if not p.is_file():
            has_error = True
            results.append({"file": str(p), "status": "error", "error": "File not found"})
            continue
        info = inspect_file(p)
        if info["status"] != "ok":
            has_error = True
        results.append(info)

    if args.json:
        print(json.dumps({"status": "error" if has_error else "ok", "results": results}, indent=2))
    else:
        for r in results:
            if r["status"] != "ok":
                print(f"❌ {r['file']}: {r['error']}")
                continue
            print(f"🎧 {Path(r['file']).name}")
            print(f"   Codec:       {r.get('audio_codec')} ({r.get('bitrate_kbps')} kbps)")
            print(f"   Sample rate: {r.get('sample_rate_hz')} Hz ({r.get('channels')} ch)")
            print(f"   Duration:    {r.get('duration_sec')} s | Size: {r.get('size_mb')} MB")
            if r.get("video_codec"):
                print(f"   Video:       {r.get('video_codec')} ({r.get('resolution')})")

    if has_error:
        sys.exit(1)


if __name__ == "__main__":
    main()
