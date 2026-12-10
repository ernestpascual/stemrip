#!/usr/bin/env python3
"""
YouTube to MP4 Video Downloader using yt-dlp
"""

import argparse
import shutil
import subprocess
import sys
from pathlib import Path


def check_dependencies() -> None:
    """Verify that required external tools (yt-dlp and ffmpeg) are installed."""
    missing = [tool for tool in ["yt-dlp", "ffmpeg"] if shutil.which(tool) is None]
    if missing:
        print(f"\n❌ Error: Required tool(s) not found: {', '.join(missing)}")
        print("Please install them before running:")
        print("  On macOS (Homebrew): brew install yt-dlp ffmpeg\n")
        sys.exit(1)


def download_mp4(
    url: str,
    output_dir: Path,
    playlist_mode: str | None = None,
    max_height: int | None = None,
    best_res: bool = False,
) -> bool:
    """
    Downloads video from the specified URL and saves it as an MP4 file.
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    output_template = str(output_dir / "%(title)s.%(ext)s")

    # YouTube only serves H.264 up to 1080p; allow VP9/AV1 if >1080p is requested.
    allow_higher_codecs = best_res or (max_height is not None and max_height > 1080)

    if allow_higher_codecs:
        sort_order = "res,fps,hdr:12,ext:mp4:m4a,acodec:aac"
    else:
        # Matches yt-dlp's `-t mp4` preset for universal QuickTime/macOS/iOS playback
        sort_order = "vcodec:h264,lang,quality,res,fps,hdr:12,acodec:aac"

    cmd = [
        "yt-dlp",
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

    quality_label = f"up to {max_height}p" if max_height else ("highest (up to 4K)" if best_res else "best compatible (H.264 + AAC)")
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


def main() -> None:
    check_dependencies()

    parser = argparse.ArgumentParser(
        description="Download YouTube videos as high-quality MP4 using yt-dlp."
    )
    parser.add_argument(
        "urls",
        nargs="*",
        help="One or more YouTube URLs. If omitted, you will be prompted interactively.",
    )
    parser.add_argument(
        "-o",
        "--output-dir",
        default="downloads",
        help="Target folder for saved MP4s (default: ./downloads)",
    )
    parser.add_argument(
        "-q",
        "--quality",
        type=int,
        metavar="HEIGHT",
        help="Maximum video resolution height, e.g. 2160, 1440, 1080, 720, 480.",
    )
    parser.add_argument(
        "--best-res",
        action="store_true",
        help="Prioritize maximum resolution (1440p/4K, may use AV1/VP9) over universal H.264 compatibility.",
    )
    group = parser.add_mutually_exclusive_group()
    group.add_argument(
        "--yes-playlist",
        action="store_true",
        help="Download the entire playlist if the URL contains a playlist ID.",
    )
    group.add_argument(
        "--no-playlist",
        action="store_true",
        help="Download only the specific video if URL contains both video and playlist IDs.",
    )

    args = parser.parse_args()

    script_dir = Path(__file__).resolve().parent
    output_dir = Path(args.output_dir)
    if not output_dir.is_absolute():
        output_dir = script_dir / output_dir

    playlist_mode = None
    if args.yes_playlist:
        playlist_mode = "yes"
    elif args.no_playlist:
        playlist_mode = "no"

    urls = [u.strip() for u in args.urls if u.strip()]

    if not urls:
        print("=" * 60)
        print("            YouTube to MP4 Video Downloader")
        print("=" * 60)
        user_input = input("Enter YouTube URL (or comma-separated URLs): ").strip()
        if not user_input:
            print("No URL provided. Exiting.")
            sys.exit(0)
        urls = [u.strip() for u in user_input.split(",") if u.strip()]

    success_count = 0
    for url in urls:
        if download_mp4(
            url,
            output_dir,
            playlist_mode=playlist_mode,
            max_height=args.quality,
            best_res=args.best_res,
        ):
            success_count += 1

    print("\n" + "=" * 60)
    print(f"✨ Completed: {success_count}/{len(urls)} downloaded successfully.")
    print(f"📂 Output directory: {output_dir.resolve()}")
    print("=" * 60)


if __name__ == "__main__":
    main()

