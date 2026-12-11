"""YouTube to 320 kbps MP3 audio download helper."""

import os
import subprocess
import sys
import tempfile
from pathlib import Path

from .utils import check_download_dependencies


def download_mp3(
    url: str,
    output_dir: Path,
    playlist_mode: str | None = None,
) -> list[Path] | None:
    """
    Download audio from the specified URL and convert it to 320 kbps MP3.
    Returns a list of downloaded file paths on success, or None on failure.
    """
    yt_dlp_bin = check_download_dependencies()

    output_dir.mkdir(parents=True, exist_ok=True)
    output_template = str(output_dir / "%(title)s" / "%(title)s.%(ext)s")

    tmp_fd, tmp_path_str = tempfile.mkstemp(prefix="yt_dlp_files_", suffix=".txt")
    os.close(tmp_fd)
    tmp_path = Path(tmp_path_str)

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

    print(f"\n🎵 Starting download: {url}")
    print(f"📁 Destination: {output_dir.resolve()}\n")

    try:
        subprocess.run(cmd, check=True)
        lines = tmp_path.read_text(encoding="utf-8").splitlines()
        return [
            Path(line.strip())
            for line in lines
            if line.strip() and Path(line.strip()).is_file()
        ]
    except subprocess.CalledProcessError as e:
        print(f"\n❌ Download failed for {url} (Exit code: {e.returncode})")
        return None
    except KeyboardInterrupt:
        print("\n⚠️ Download canceled by user.")
        sys.exit(130)
    finally:
        tmp_path.unlink(missing_ok=True)
