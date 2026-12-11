"""Shared dependency lookup utilities."""

import os
import shutil
import sys
from pathlib import Path


def _find_in_env_or_path(binary: str) -> str | None:
    """Locate an executable in the active Python env, project .venv, or PATH."""
    env_bin = Path(sys.executable).resolve().parent / binary
    if env_bin.is_file() and os.access(env_bin, os.X_OK):
        return str(env_bin)

    cwd_venv_bin = Path.cwd() / ".venv" / "bin" / binary
    if cwd_venv_bin.is_file() and os.access(cwd_venv_bin, os.X_OK):
        return str(cwd_venv_bin)

    # Check repo root .venv when running from source checkout
    repo_root = Path(__file__).resolve().parents[2]
    repo_venv_bin = repo_root / ".venv" / "bin" / binary
    if repo_venv_bin.is_file() and os.access(repo_venv_bin, os.X_OK):
        return str(repo_venv_bin)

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
