#!/usr/bin/env python3
"""
YouTube to MP3 (320 kbps) Downloader & Stem Separator using yt-dlp and Demucs
"""

import argparse
import os
import platform
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def check_dependencies() -> None:
    """Verify that required external tools (yt-dlp and ffmpeg) are installed."""
    missing = [tool for tool in ["yt-dlp", "ffmpeg"] if shutil.which(tool) is None]
    if missing:
        print(f"\n❌ Error: Required tool(s) not found: {', '.join(missing)}")
        print("Please install them before running:")
        print("  On macOS (Homebrew): brew install yt-dlp ffmpeg\n")
        sys.exit(1)


def find_demucs() -> str | None:
    """Locate the demucs executable (prefers project-local .venv, then PATH)."""
    script_dir = Path(__file__).resolve().parent
    local_demucs = script_dir / ".venv" / "bin" / "demucs"
    if local_demucs.is_file() and os.access(local_demucs, os.X_OK):
        return str(local_demucs)
    return shutil.which("demucs")


def check_demucs() -> str:
    """Ensure Demucs is available when stem separation is requested."""
    demucs_bin = find_demucs()
    if not demucs_bin:
        print("\n❌ Error: 'demucs' is not installed (required for --stems).")
        print("Install it in a local Python 3.12 virtual environment:")
        print('  uv venv --python 3.12 .venv')
        print('  uv pip install --python .venv/bin/python demucs soundfile "torch<2.9" "torchaudio<2.9"\n')
        sys.exit(1)
    return demucs_bin


def resolve_demucs_device(device: str) -> str | None:
    """Resolve the compute device for Demucs ('auto' uses MPS on Apple Silicon)."""
    if device != "auto":
        return device
    if sys.platform == "darwin" and platform.machine() == "arm64":
        return "mps"
    return None


def separate_stems(
    audio_path: Path,
    stems_dir: Path,
    model: str = "htdemucs",
    two_stems: str | None = None,
    audio_format: str = "wav",
    device: str = "auto",
) -> bool:
    """
    Separates an audio file into individual stems using Demucs.
    """
    demucs_bin = check_demucs()

    if not audio_path.is_file():
        print(f"\n❌ Cannot separate stems: file not found: {audio_path}")
        return False

    stems_dir.mkdir(parents=True, exist_ok=True)

    cmd = [
        demucs_bin,
        "-n", model,
        "-o", str(stems_dir),
    ]

    resolved_device = resolve_demucs_device(device)
    if resolved_device:
        cmd.extend(["-d", resolved_device])

    if two_stems:
        cmd.extend(["--two-stems", two_stems])

    if audio_format == "mp3":
        cmd.extend(["--mp3", "--mp3-bitrate", "320"])
    elif audio_format == "flac":
        cmd.append("--flac")

    cmd.append(str(audio_path))

    env = os.environ.copy()
    env.setdefault("PYTORCH_ENABLE_MPS_FALLBACK", "1")
    ca_bundle = env.get("REQUESTS_CA_BUNDLE") or env.get("CURL_CA_BUNDLE")
    if ca_bundle and Path(ca_bundle).is_file():
        env["SSL_CERT_FILE"] = ca_bundle

    mode_desc = f"2-stems ({two_stems} / no_{two_stems})" if two_stems else f"model={model}"
    print(f"\n🎛️  Separating stems ({mode_desc}, format={audio_format}): {audio_path.name}")
    print(f"📁 Stems destination: {(stems_dir / model / audio_path.stem).resolve()}\n")

    try:
        result = subprocess.run(cmd, check=True, env=env)
        return result.returncode == 0
    except subprocess.CalledProcessError as e:
        print(f"\n❌ Stem separation failed for {audio_path.name} (Exit code: {e.returncode})")
        return False
    except KeyboardInterrupt:
        print("\n⚠️ Stem separation canceled by user.")
        sys.exit(130)


def download_mp3(
    url: str,
    output_dir: Path,
    playlist_mode: str | None = None,
) -> list[Path] | None:
    """
    Downloads audio from the specified URL and converts it to 320kbps MP3.
    Returns a list of downloaded file paths on success, or None on failure.
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    output_template = str(output_dir / "%(title)s.%(ext)s")

    tmp_fd, tmp_path_str = tempfile.mkstemp(prefix="yt_dlp_files_", suffix=".txt")
    os.close(tmp_fd)
    tmp_path = Path(tmp_path_str)

    cmd = [
        "yt-dlp",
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
        downloaded = [Path(line.strip()) for line in lines if line.strip() and Path(line.strip()).is_file()]
        return downloaded
    except subprocess.CalledProcessError as e:
        print(f"\n❌ Download failed for {url} (Exit code: {e.returncode})")
        return None
    except KeyboardInterrupt:
        print("\n⚠️ Download canceled by user.")
        sys.exit(130)
    finally:
        tmp_path.unlink(missing_ok=True)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Download YouTube videos/audio as high-quality MP3 (320 kbps) using yt-dlp, with optional Demucs stem separation."
    )
    parser.add_argument(
        "urls",
        nargs="*",
        help="One or more YouTube URLs (or local audio file paths when using --stems). If omitted, you will be prompted interactively.",
    )
    parser.add_argument(
        "-o",
        "--output-dir",
        default="downloads",
        help="Target folder for saved MP3s (default: ./downloads)",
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

    stem_group = parser.add_argument_group("stem separation")
    stem_group.add_argument(
        "--stems",
        action="store_true",
        help="Run Demucs stem separation on each downloaded track (or local audio file).",
    )
    stem_group.add_argument(
        "--stems-model",
        default="htdemucs",
        help="Demucs model: htdemucs (4 stems, default), htdemucs_ft (4 stems, highest quality), htdemucs_6s (6 stems: +guitar, +piano).",
    )
    stem_group.add_argument(
        "--two-stems",
        default=None,
        metavar="STEM",
        help="Split into only STEM and no_STEM (e.g. vocals for acapella + instrumental). Implies --stems.",
    )
    stem_group.add_argument(
        "--stems-format",
        choices=["wav", "mp3", "flac"],
        default="wav",
        help="Output format for separated stems (default: wav; mp3 encodes at 320 kbps).",
    )
    stem_group.add_argument(
        "--stems-dir",
        default=None,
        help="Output folder for separated stems (default: <output-dir>/stems).",
    )
    stem_group.add_argument(
        "--stems-device",
        choices=["auto", "mps", "cpu", "cuda"],
        default="auto",
        help="Compute device for Demucs (default: auto, uses Apple Silicon MPS when available).",
    )

    args = parser.parse_args()

    run_stems = args.stems or (args.two_stems is not None)

    # Determine base output path relative to script directory or current working directory
    script_dir = Path(__file__).resolve().parent
    output_dir = Path(args.output_dir)
    if not output_dir.is_absolute():
        output_dir = script_dir / output_dir

    if args.stems_dir:
        stems_dir = Path(args.stems_dir)
        if not stems_dir.is_absolute():
            stems_dir = script_dir / stems_dir
    else:
        stems_dir = output_dir / "stems"

    playlist_mode = None
    if args.yes_playlist:
        playlist_mode = "yes"
    elif args.no_playlist:
        playlist_mode = "no"

    urls = [u.strip() for u in args.urls if u.strip()]

    # If no URL provided via CLI, prompt interactively
    if not urls:
        print("=" * 60)
        print("   YouTube to MP3 Downloader (320 kbps) + Stem Separator")
        print("=" * 60)
        user_input = input("Enter YouTube URL or local audio path (comma-separated): ").strip()
        if not user_input:
            print("No input provided. Exiting.")
            sys.exit(0)
        urls = [u.strip() for u in user_input.split(",") if u.strip()]
        if not run_stems:
            stem_reply = input("Separate stems after download? [y/N]: ").strip().lower()
            if stem_reply in {"y", "yes"}:
                run_stems = True

    has_remote_urls = any(not Path(u).expanduser().is_file() for u in urls)
    if has_remote_urls:
        check_dependencies()
    if run_stems:
        check_demucs()

    success_count = 0
    stems_success_count = 0
    stems_total_count = 0

    for item in urls:
        local_path = Path(item).expanduser()
        if local_path.is_file():
            if not run_stems:
                print(f"\n⚠️ Local file detected ({local_path}). Pass --stems to separate its stems.")
                continue
            stems_total_count += 1
            if separate_stems(
                local_path,
                stems_dir=stems_dir,
                model=args.stems_model,
                two_stems=args.two_stems,
                audio_format=args.stems_format,
                device=args.stems_device,
            ):
                stems_success_count += 1
                success_count += 1
            continue

        downloaded_files = download_mp3(item, output_dir, playlist_mode=playlist_mode)
        if downloaded_files is None:
            continue

        success_count += 1

        if run_stems:
            for audio_file in downloaded_files:
                stems_total_count += 1
                if separate_stems(
                    audio_file,
                    stems_dir=stems_dir,
                    model=args.stems_model,
                    two_stems=args.two_stems,
                    audio_format=args.stems_format,
                    device=args.stems_device,
                ):
                    stems_success_count += 1

    print("\n" + "=" * 60)
    print(f"✨ Completed: {success_count}/{len(urls)} processed successfully.")
    if has_remote_urls:
        print(f"📂 Output directory: {output_dir.resolve()}")
    if run_stems:
        print(f"🎛️  Stems separated: {stems_success_count}/{stems_total_count}")
        print(f"📂 Stems directory: {stems_dir.resolve()}")
    print("=" * 60)


if __name__ == "__main__":
    main()
