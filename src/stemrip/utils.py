"""Shared dependency lookup and URL sanitization utilities."""

import os
import shutil
import sys
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

_YOUTUBE_HOSTS = {
    "youtube.com",
    "www.youtube.com",
    "m.youtube.com",
    "music.youtube.com",
    "youtu.be",
    "www.youtu.be",
}
_PLAYLIST_QUERY_KEYS = {"list", "index", "start_radio"}


def sanitize_youtube_url(url: str) -> str:
    """
    Remove playlist/radio query parameters (`list`, `index`, `start_radio`) from
    YouTube single-video URLs while preserving pure `/playlist?list=...` links.
    """
    try:
        parts = urlsplit(url)
    except ValueError:
        return url

    host = (parts.hostname or "").lower()
    if host not in _YOUTUBE_HOSTS or not parts.query:
        return url

    params = parse_qsl(parts.query, keep_blank_values=True)
    param_keys = {k.lower() for k, _ in params}
    if not (param_keys & _PLAYLIST_QUERY_KEYS):
        return url

    # Only strip playlist params when the URL actually targets a specific video
    is_video_url = (
        "v" in param_keys
        or host.endswith("youtu.be")
        or parts.path.startswith(("/shorts/", "/live/", "/embed/"))
    )
    if not is_video_url:
        return url

    cleaned_params = [(k, v) for k, v in params if k.lower() not in _PLAYLIST_QUERY_KEYS]
    new_query = urlencode(cleaned_params, doseq=True)
    return urlunsplit((parts.scheme, parts.netloc, parts.path, new_query, parts.fragment))


def stems_venv_dir() -> Path:
    """Persistent user-level virtual environment for Demucs (survives brew upgrades)."""
    xdg_data = os.environ.get("XDG_DATA_HOME")
    base = Path(xdg_data).expanduser() if xdg_data else (Path.home() / ".local" / "share")
    return base / "stemrip" / "stems-venv"


def _find_in_env_or_path(binary: str) -> str | None:
    """Locate an executable in active Python env, stems venv, project .venv, or PATH."""
    candidates = [
        Path(sys.executable).resolve().parent / binary,
        stems_venv_dir() / "bin" / binary,
        Path.cwd() / ".venv" / "bin" / binary,
        Path(__file__).resolve().parents[2] / ".venv" / "bin" / binary,
    ]
    for candidate in candidates:
        if candidate.is_file() and os.access(candidate, os.X_OK):
            return str(candidate)

    return shutil.which(binary)


def find_yt_dlp() -> str | None:
    """Locate the yt-dlp executable."""
    return _find_in_env_or_path("yt-dlp")


def find_demucs() -> str | None:
    """Locate the demucs executable."""
    return _find_in_env_or_path("demucs")


def check_download_dependencies() -> str:
    """Verify yt-dlp and ffmpeg are available; return yt-dlp path."""
    yt_dlp_bin = find_yt_dlp()
    ffmpeg_bin = shutil.which("ffmpeg")

    missing = []
    if not yt_dlp_bin:
        missing.append("yt-dlp")
    if not ffmpeg_bin:
        missing.append("ffmpeg")

    if missing:
        print(f"\n❌ Error: Required tool(s) not found: {', '.join(missing)}")
        print("Please install them before running:")
        print("  macOS (Homebrew): brew install yt-dlp ffmpeg")
        print("  Ubuntu/Debian:    sudo apt install ffmpeg && pip install yt-dlp\n")
        sys.exit(1)

    return yt_dlp_bin
