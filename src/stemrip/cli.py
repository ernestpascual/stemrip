"""Unified command-line interface for stemrip."""

import argparse
import sys
from pathlib import Path

from . import __version__
from .audio import download_mp3
from .stems import check_demucs, install_stems_runtime, separate_stems
from .utils import check_download_dependencies, sanitize_youtube_url
from .video import download_mp4


def _resolve_dir(raw_dir: str, base_dir: Path) -> Path:
    path = Path(raw_dir).expanduser()
    return path if path.is_absolute() else base_dir / path


def build_parser(default_mp4: bool = False) -> argparse.ArgumentParser:
    description = (
        "Download YouTube videos as high-quality MP4 using yt-dlp."
        if default_mp4
        else "Download YouTube audio (320 kbps MP3) or video (MP4) using yt-dlp, with optional Demucs stem separation."
    )
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument(
        "-V",
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )
    parser.add_argument(
        "urls",
        nargs="*",
        help="One or more YouTube URLs (or local audio file paths when using --stems). If omitted, runs interactively.",
    )
    parser.add_argument(
        "-o",
        "--output-dir",
        default="downloads",
        help="Target folder for saved files (default: ./downloads)",
    )

    playlist_group = parser.add_mutually_exclusive_group()
    playlist_group.add_argument(
        "--yes-playlist",
        action="store_true",
        help="Download the entire playlist when a URL includes both a video and playlist ID.",
    )
    playlist_group.add_argument(
        "--no-playlist",
        action="store_true",
        help="Download only the single video when a URL includes a playlist ID (default).",
    )
    parser.add_argument(
        "--sanitize-url",
        action=argparse.BooleanOptionalAction,
        default=True,
        help="Strip &list= / &index= / &start_radio= from video URLs (default: on; pass --no-sanitize-url to keep them).",
    )

    video_group = parser.add_argument_group("video options")
    video_group.add_argument(
        "--mp4",
        action="store_true",
        default=default_mp4,
        help="Download video as MP4 instead of extracting MP3 audio.",
    )
    video_group.add_argument(
        "-q",
        "--quality",
        type=int,
        metavar="HEIGHT",
        help="Maximum video resolution height (e.g. 2160, 1440, 1080, 720, 480). Implies --mp4.",
    )
    video_group.add_argument(
        "--best-res",
        action="store_true",
        help="Prioritize maximum resolution (1440p/4K, may use AV1/VP9) over universal H.264 compatibility. Implies --mp4.",
    )

    stem_group = parser.add_argument_group("stem separation")
    stem_group.add_argument(
        "--stems",
        action="store_true",
        help="Run Demucs 4-stem separation (vocals, drums, bass, melody) on each downloaded track or local audio file.",
    )
    stem_group.add_argument(
        "--stems-model",
        default="htdemucs",
        help="Demucs model: htdemucs (4 stems, default), htdemucs_ft (4 stems, highest quality), htdemucs_6s (6 stems: +guitar, +piano).",
    )
    stem_mode_group = stem_group.add_mutually_exclusive_group()
    stem_mode_group.add_argument(
        "--2-stems",
        dest="two_stems_vocal_inst",
        action="store_true",
        help="2-stem mode: split into vocals and instrumental. Implies --stems.",
    )
    stem_mode_group.add_argument(
        "--two-stems",
        default=None,
        metavar="STEM",
        help="Split into STEM and no_STEM (e.g. vocals -> vocals + instrumental, or drums, bass, melody). Implies --stems.",
    )
    stem_mode_group.add_argument(
        "--only",
        choices=["vocals", "vocal", "drums", "bass", "melody", "instrumental", "beat"],
        default=None,
        metavar="STEM",
        help="Extract only a single stem: vocals (or vocal), drums, bass, melody, or instrumental (or beat). Implies --stems.",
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
        help="Output folder for separated stems (default: <track-folder>/stems for downloads, or <output-dir>/stems/<track> for local files).",
    )
    stem_group.add_argument(
        "--stems-device",
        choices=["auto", "mps", "cpu", "cuda"],
        default="auto",
        help="Compute device for Demucs (default: auto, uses Apple Silicon MPS when available).",
    )
    stem_group.add_argument(
        "--install-stems",
        action="store_true",
        help="Install Demucs + PyTorch into ~/.local/share/stemrip/stems-venv (recommended after Homebrew install).",
    )

    ui_group = parser.add_argument_group("web ui")
    ui_group.add_argument(
        "--ui",
        "--web",
        dest="ui",
        action="store_true",
        help="Launch the local black studio Web UI in your browser.",
    )
    ui_group.add_argument(
        "--port",
        type=int,
        default=8765,
        help="Port for the local Web UI server (default: 8765).",
    )
    ui_group.add_argument(
        "--no-browser",
        action="store_true",
        help="Start the Web UI server without automatically opening a browser tab.",
    )

    return parser


def run_cli(argv: list[str] | None = None, *, default_mp4: bool = False) -> None:
    parser = build_parser(default_mp4=default_mp4)
    args = parser.parse_args(argv)

    if args.install_stems:
        install_stems_runtime()
        return

    if args.ui:
        from .web import serve_web_ui

        serve_web_ui(port=args.port, open_browser=not args.no_browser)
        return

    video_mode = args.mp4 or (args.quality is not None) or args.best_res
    two_stems = "vocals" if args.two_stems_vocal_inst else args.two_stems
    only_stem = args.only
    run_stems = args.stems or (two_stems is not None) or (only_stem is not None)

    base_dir = Path.cwd()
    output_dir = _resolve_dir(args.output_dir, base_dir)
    custom_stems_dir = _resolve_dir(args.stems_dir, base_dir) if args.stems_dir else None
    local_stems_dir = custom_stems_dir or (output_dir / "stems")

    playlist_mode = "yes" if args.yes_playlist else "no"
    should_sanitize = args.sanitize_url and (playlist_mode != "yes")

    inputs = [u.strip() for u in args.urls if u.strip()]

    if not inputs:
        title = (
            "stemrip — MP4 Video Downloader"
            if video_mode
            else "stemrip — 320k MP3 / MP4 / Stems"
        )
        print("=" * 60)
        print(f"{title:^60}")
        print("=" * 60)
        user_input = input("Enter YouTube URL or local audio path (comma-separated): ").strip()
        if not user_input:
            print("No input provided. Exiting.")
            sys.exit(0)
        inputs = [u.strip() for u in user_input.split(",") if u.strip()]

        if not video_mode and not run_stems and not default_mp4:
            mode_reply = input("Format — [1] MP3 320 kbps (default) or [2] MP4 video? ").strip()
            if mode_reply == "2":
                video_mode = True
            else:
                stem_reply = input("Separate stems after download? [y/N]: ").strip().lower()
                if stem_reply in {"y", "yes"}:
                    run_stems = True
                    print("Stem mode:")
                    print("  [1] 4 stems: vocals, drums, bass, melody (default)")
                    print("  [2] 2 stems: vocals + instrumental")
                    print("  [3] Only vocals")
                    print("  [4] Only drums")
                    print("  [5] Only bass")
                    print("  [6] Only melody")
                    print("  [7] Only instrumental")
                    stem_choice = input("Choose [1-7]: ").strip()
                    if stem_choice == "2":
                        two_stems = "vocals"
                    elif stem_choice == "3":
                        only_stem = "vocals"
                    elif stem_choice == "4":
                        only_stem = "drums"
                    elif stem_choice == "5":
                        only_stem = "bass"
                    elif stem_choice == "6":
                        only_stem = "melody"
                    elif stem_choice == "7":
                        only_stem = "instrumental"

    has_remote_urls = any(not Path(u).expanduser().is_file() for u in inputs)
    if has_remote_urls:
        check_download_dependencies()
    if run_stems:
        check_demucs()

    success_count = 0
    stems_success_count = 0
    stems_total_count = 0
    created_stem_dirs: list[Path] = []

    for item in inputs:
        local_path = Path(item).expanduser()
        if local_path.is_file():
            if not run_stems:
                print(f"\n⚠️ Local file detected ({local_path}). Pass --stems to separate its stems.")
                continue
            stems_total_count += 1
            result_dir = separate_stems(
                local_path,
                stems_dir=local_stems_dir,
                model=args.stems_model,
                two_stems=two_stems,
                only_stem=only_stem,
                audio_format=args.stems_format,
                device=args.stems_device,
            )
            if result_dir:
                stems_success_count += 1
                success_count += 1
                created_stem_dirs.append(result_dir)
            continue

        target_url = sanitize_youtube_url(item) if should_sanitize else item
        if target_url != item:
            print(f"🧹 Sanitized URL (removed playlist params): {target_url}")

        if video_mode:
            if download_mp4(
                target_url,
                output_dir=output_dir,
                playlist_mode=playlist_mode,
                max_height=args.quality,
                best_res=args.best_res,
            ):
                success_count += 1
            continue

        downloaded_files = download_mp3(target_url, output_dir, playlist_mode=playlist_mode)
        if downloaded_files is None:
            continue

        success_count += 1

        if run_stems:
            for audio_file in downloaded_files:
                stems_total_count += 1
                if custom_stems_dir is not None:
                    result_dir = separate_stems(
                        audio_file,
                        stems_dir=custom_stems_dir,
                        model=args.stems_model,
                        two_stems=two_stems,
                        only_stem=only_stem,
                        audio_format=args.stems_format,
                        device=args.stems_device,
                    )
                else:
                    result_dir = separate_stems(
                        audio_file,
                        stems_dir=audio_file.parent / "stems",
                        model=args.stems_model,
                        two_stems=two_stems,
                        only_stem=only_stem,
                        audio_format=args.stems_format,
                        device=args.stems_device,
                        use_direct_dir=True,
                    )
                if result_dir:
                    stems_success_count += 1
                    created_stem_dirs.append(result_dir)

    print("\n" + "=" * 60)
    print(f"✨ Completed: {success_count}/{len(inputs)} processed successfully.")
    if has_remote_urls:
        print(f"📂 Output directory: {output_dir.resolve()}")
    if run_stems:
        print(f"🎛️  Stems separated: {stems_success_count}/{stems_total_count}")
        if len(created_stem_dirs) == 1:
            print(f"📂 Stems directory: {created_stem_dirs[0].resolve()}")
        elif created_stem_dirs:
            print("📂 Stems directories:")
            for stem_dir in created_stem_dirs:
                print(f"   - {stem_dir.resolve()}")
        else:
            print(f"📂 Stems directory: {local_stems_dir.resolve()}")
    print("=" * 60)


def main() -> None:
    """Default CLI entry point (`stemrip`)."""
    run_cli(default_mp4=False)


def main_mp4() -> None:
    """MP4-default CLI entry point (used by download-mp4.py)."""
    run_cli(default_mp4=True)
