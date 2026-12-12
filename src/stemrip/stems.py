"""Demucs stem separation helper."""

import os
import platform
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from .utils import find_demucs, stems_venv_dir

STEM_RENAMES = {
    "other": "melody",
    "no_other": "no_melody",
    "no_vocals": "instrumental",
}

ONLY_STEM_ALIASES = {
    "vocal": "vocals",
    "vocals": "vocals",
    "drums": "drums",
    "bass": "bass",
    "melody": "melody",
    "other": "melody",
    "instrumental": "instrumental",
    "beat": "instrumental",
}


def _unique_dir(path: Path) -> Path:
    """Return `path` if it does not exist (or is empty), else append `_2`, `_3`, ..."""
    if not path.exists() or (path.is_dir() and not any(path.iterdir())):
        return path
    counter = 2
    while True:
        candidate = path.parent / f"{path.name}_{counter}"
        if not candidate.exists():
            return candidate
        counter += 1


def _find_demucs_output_dir(temp_root: Path, model: str, track_stem: str) -> Path | None:
    """Locate the directory where Demucs wrote the separated stem files."""
    expected = temp_root / model / track_stem
    if expected.is_dir():
        return expected
    model_dir = temp_root / model
    if model_dir.is_dir():
        subdirs = [p for p in model_dir.iterdir() if p.is_dir()]
        if len(subdirs) == 1:
            return subdirs[0]
    return None


def install_stems_runtime() -> None:
    """Install Demucs + compatible PyTorch into a persistent user venv (~/.local/share/stemrip/stems-venv)."""
    venv_path = stems_venv_dir()
    packages = ["demucs>=4.0.0", "soundfile>=0.12.0", "torch<2.9", "torchaudio<2.9"]

    env = os.environ.copy()
    ca_bundle = env.get("REQUESTS_CA_BUNDLE") or env.get("CURL_CA_BUNDLE")
    if ca_bundle and Path(ca_bundle).is_file():
        env["SSL_CERT_FILE"] = ca_bundle

    print(f"🎛️  Setting up Demucs stem separation environment in:\n   {venv_path}\n")
    venv_path.parent.mkdir(parents=True, exist_ok=True)

    uv_bin = shutil.which("uv")
    py312 = shutil.which("python3.12")

    try:
        if uv_bin:
            subprocess.run([uv_bin, "venv", "--python", "3.12", str(venv_path)], check=True, env=env)
            subprocess.run(
                [uv_bin, "pip", "install", "--python", str(venv_path / "bin" / "python"), *packages],
                check=True,
                env=env,
            )
        else:
            py_exec = py312 or sys.executable
            if sys.version_info >= (3, 13) and not py312:
                print("⚠️ Warning: Python 3.12 is recommended for PyTorch/Demucs compatibility.")
            subprocess.run([py_exec, "-m", "venv", str(venv_path)], check=True, env=env)
            subprocess.run(
                [str(venv_path / "bin" / "pip"), "install", "--upgrade", "pip", *packages],
                check=True,
                env=env,
            )
    except subprocess.CalledProcessError as e:
        print(f"\n❌ Failed to install stem separation dependencies (Exit code: {e.returncode})")
        sys.exit(e.returncode)

    print("\n✨ Demucs stem separation is ready! Try:")
    print('   stemrip --stems "https://www.youtube.com/watch?v=VIDEO_ID"\n')


def check_demucs() -> str:
    """Ensure Demucs is available when stem separation is requested."""
    demucs_bin = find_demucs()
    if not demucs_bin:
        print("\n❌ Error: 'demucs' is not installed (required for --stems).")
        print("Install it automatically with:")
        print("  stemrip --install-stems")
        print("Or with uv:")
        print('  uv tool install --python 3.12 "stemrip[stems] @ git+https://github.com/ernestpascual/stemrip.git"\n')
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
    only_stem: str | None = None,
    audio_format: str = "wav",
    device: str = "auto",
    *,
    use_direct_dir: bool = False,
) -> Path | None:
    """
    Separate an audio file into individual stems using Demucs.
    Renames Demucs's `other` stem to `melody` and `no_vocals` to `instrumental`,
    optionally keeping only a single requested stem, and writes into a fresh output folder.
    Returns the created stems directory on success, or None on failure.
    """
    demucs_bin = check_demucs()

    if not audio_path.is_file():
        print(f"\n❌ Cannot separate stems: file not found: {audio_path}")
        return None

    base_target = stems_dir if use_direct_dir else stems_dir / audio_path.stem
    target_dir = _unique_dir(base_target)

    keep_only: str | None = None
    if only_stem:
        normalized_only = ONLY_STEM_ALIASES.get(only_stem.lower(), only_stem.lower())
        keep_only = normalized_only
        if normalized_only == "instrumental":
            demucs_two_stems = "vocals"
        elif normalized_only == "melody":
            demucs_two_stems = "other"
        else:
            demucs_two_stems = normalized_only
        mode_desc = f"only {normalized_only}"
    elif two_stems:
        normalized_two = ONLY_STEM_ALIASES.get(two_stems.lower(), two_stems.lower())
        if normalized_two in {"vocals", "instrumental"}:
            demucs_two_stems = "vocals"
            mode_desc = "2-stems (vocals / instrumental)"
        elif normalized_two == "melody":
            demucs_two_stems = "other"
            mode_desc = "2-stems (melody / no_melody)"
        else:
            demucs_two_stems = normalized_two
            mode_desc = f"2-stems ({normalized_two} / no_{normalized_two})"
    else:
        demucs_two_stems = None
        mode_desc = f"4-stems (model={model})" if model != "htdemucs_6s" else f"6-stems (model={model})"

    env = os.environ.copy()
    env.setdefault("PYTORCH_ENABLE_MPS_FALLBACK", "1")
    ca_bundle = env.get("REQUESTS_CA_BUNDLE") or env.get("CURL_CA_BUNDLE")
    if ca_bundle and Path(ca_bundle).is_file():
        env["SSL_CERT_FILE"] = ca_bundle

    print(f"\n🎛️  Separating stems ({mode_desc}, format={audio_format}): {audio_path.name}")
    print(f"📁 Stems destination: {target_dir.resolve()}\n")

    try:
        with tempfile.TemporaryDirectory(prefix="ytd_demucs_") as tmp_dir:
            tmp_path = Path(tmp_dir)
            cmd = [
                demucs_bin,
                "-n", model,
                "-o", str(tmp_path),
            ]

            resolved_device = resolve_demucs_device(device)
            if resolved_device:
                cmd.extend(["-d", resolved_device])

            if demucs_two_stems:
                cmd.extend(["--two-stems", demucs_two_stems])

            if audio_format == "mp3":
                cmd.extend(["--mp3", "--mp3-bitrate", "320"])
            elif audio_format == "flac":
                cmd.append("--flac")

            cmd.append(str(audio_path))

            subprocess.run(cmd, check=True, env=env)

            src_dir = _find_demucs_output_dir(tmp_path, model, audio_path.stem)
            if not src_dir:
                print(f"\n❌ Could not locate Demucs output for {audio_path.name}")
                return None

            target_dir.mkdir(parents=True, exist_ok=True)
            for stem_file in sorted(src_dir.iterdir()):
                if not stem_file.is_file():
                    continue
                new_stem_name = STEM_RENAMES.get(stem_file.stem, stem_file.stem)
                if keep_only and new_stem_name != keep_only:
                    continue
                dest_file = target_dir / f"{new_stem_name}{stem_file.suffix}"
                shutil.move(str(stem_file), str(dest_file))

        return target_dir
    except subprocess.CalledProcessError as e:
        print(f"\n❌ Stem separation failed for {audio_path.name} (Exit code: {e.returncode})")
        return None
    except KeyboardInterrupt:
        print("\n⚠️ Stem separation canceled by user.")
        sys.exit(130)
