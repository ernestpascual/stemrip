"""YouTube to MP4 video download helper."""

import subprocess
import sys
from pathlib import Path

from .utils import check_download_dependencies


def download_mp4(
    url: str,
    output_dir: Path,
    playlist_mode: str | None = None,
    max_height: int | None = None,
    best_res: bool = False,
) -> bool:
    """Download video from the specified URL and save it as an MP4 file."""
    yt_dlp_bin = check_download_dependencies()

    output_dir.mkdir(parents=True, exist_ok=True)
    output_template = str(output_dir / "%(title)s" / "%(title)s.%(ext)s")

    # YouTube only serves H.264 up to 1080p; allow VP9/AV1 if >1080p is requested.
    allow_higher_codecs = best_res or (max_height is not None and max_height > 1080)

    if allow_higher_codecs:
        sort_order = "res,fps,hdr:12,ext:mp4:m4a,acodec:aac"
    else:
        # Matches yt-dlp's `-t mp4` preset for universal QuickTime/macOS/iOS playback
        sort_order = "vcodec:h264,lang,quality,res,fps,hdr:12,acodec:aac"

    cmd = [
        yt_dlp_bin,
        "--merge-output-format", "mp4",
        "--remux-video", "mp4",
        "-S", sort_order,
        "--embed-metadata",
        "--embed-thumbnail",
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

    quality_label = (
        f"up to {max_height}p"
        if max_height
        else ("highest (up to 4K)" if best_res else "best compatible (H.264 + AAC)")
    )
    print(f"\n🎬 Starting MP4 download ({quality_label}): {url}")
    print(f"📁 Destination: {output_dir.resolve()}\n")

    try:
        result = subprocess.run(cmd, check=True)
        return result.returncode == 0
    except subprocess.CalledProcessError as e:
        print(f"\n❌ Download failed for {url} (Exit code: {e.returncode})")
        return False
    except KeyboardInterrupt:
        print("\n⚠️ Download canceled by user.")
        sys.exit(130)
