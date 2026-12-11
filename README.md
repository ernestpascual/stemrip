# 🎛️ stemrip

> **From YouTube to your decks and DAW in one command.**  
> Rip **320 kbps MP3s**, **MP4 visuals**, and **AI-separated stems** (`vocals`, `drums`, `bass`, `melody`, `instrumental`) straight from your terminal — built for **DJs, beatmakers, and producers**.

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB.svg)](https://www.python.org/)
[![Powered by yt-dlp & Demucs](https://img.shields.io/badge/Powered%20by-yt--dlp%20%2B%20Demucs-ff4b4b.svg)](https://github.com/facebookresearch/demucs)

---

## Why `stemrip`?

Prepping a DJ set or flipping a sample shouldn't take three websites and a browser full of ads. `stemrip` wraps [`yt-dlp`](https://github.com/yt-dlp/yt-dlp), [`ffmpeg`](https://ffmpeg.org/), and [`demucs`](https://github.com/facebookresearch/demucs) into one fast, clean CLI:

- **🎧 Club-Ready 320 kbps MP3s** — Automatically embeds track metadata and cover art, organized cleanly by track folder.
- **🎤 Instant Acapellas & Instrumentals (`--2-stems` / `--only`)** — Pull clean vocals, beats, drums, bass, or melody for live mashups, edits, and sampling.
- **🥁 Full 4-Stem & 6-Stem Splits (`--stems`)** — Lossless WAV (or 320k MP3 / FLAC) stems powered by Demucs with automatic **Apple Silicon MPS** GPU acceleration.
- **🎬 DJ Visuals & Video (`--mp4`)** — Downloads universally compatible **H.264 + AAC MP4** (QuickTime / macOS / iOS / Serato Video ready) or up to **4K** with `--best-res`.
- **⚡ Works on Links or Local Files** — Rip straight from YouTube URLs, full playlists, or split audio files already sitting on your drive.

---

## Prerequisites

- **Python 3.10+** (Python **3.12** recommended when installing with `[stems]`)
- **`ffmpeg`** installed on your system:

```bash
# macOS (Homebrew)
brew install ffmpeg

# Ubuntu / Debian
sudo apt install ffmpeg
```

---

## Installation

Install `stemrip` globally so you can run it from anywhere in your terminal.

### Using `uv` (Recommended)

**Audio + Video only (lightweight):**
```bash
uv tool install git+https://github.com/<your-username>/stemrip.git
```

**With AI Stem Separation (`[stems]`):**
```bash
uv tool install --python 3.12 "stemrip[stems] @ git+https://github.com/<your-username>/stemrip.git"
```

**From a local clone:**
```bash
# Lightweight (320k MP3 + MP4)
uv tool install .

# With AI stem separation
uv tool install --python 3.12 ".[stems]"
```

> **Tip:** If `stemrip` isn't found right after installing, add `uv`'s bin directory to your `PATH`:
> ```bash
> uv tool update-shell
> ```

### Using `pipx` or `pip`

```bash
# With pipx (isolated global install)
pipx install "git+https://github.com/<your-username>/stemrip.git"
# Or with stems:
pipx install --python python3.12 "stemrip[stems] @ git+https://github.com/<your-username>/stemrip.git"

# With pip (inside an active virtual environment)
pip install -e ".[stems]"
```

---

## Quick Start

> **Zsh tip (macOS):** Always wrap URLs containing `?` or `&` in quotes so `zsh` doesn't treat `?` as a wildcard.

### 1. Rip 320 kbps MP3s (Default)

```bash
# Single track
stemrip "https://www.youtube.com/watch?v=VIDEO_ID"

# Multiple tracks at once
stemrip "https://www.youtube.com/watch?v=ID1" "https://www.youtube.com/watch?v=ID2"

# Save straight to your DJ library folder
stemrip "https://www.youtube.com/watch?v=VIDEO_ID" -o ~/Music/Crates
```

### 2. Grab Instant Acapellas, Instrumentals & Stems

```bash
# 4-stem split: vocals, drums, bass, melody (lossless WAV)
stemrip --stems "https://www.youtube.com/watch?v=VIDEO_ID"

# 2-stem split: vocals + instrumental
stemrip --2-stems "https://www.youtube.com/watch?v=VIDEO_ID"

# Extract ONLY one stem (vocals, drums, bass, melody, or instrumental)
stemrip --only vocals "https://www.youtube.com/watch?v=VIDEO_ID"
stemrip --only instrumental "https://www.youtube.com/watch?v=VIDEO_ID"

# Split a local track you already have on disk
stemrip --stems "downloads/Track Name/Track Name.mp3"

# Export 320 kbps MP3 stems or use the 6-stem model (+guitar, +piano)
stemrip --stems --stems-format mp3 --stems-model htdemucs_6s "https://www.youtube.com/watch?v=VIDEO_ID"
```

### 3. Download MP4 Video (`--mp4`)

```bash
# Universally compatible MP4 (H.264 + AAC, up to 1080p — QuickTime & Serato ready)
stemrip --mp4 "https://www.youtube.com/watch?v=VIDEO_ID"

# Maximum resolution (1440p / 4K, may use AV1/VP9)
stemrip --mp4 --best-res "https://www.youtube.com/watch?v=VIDEO_ID"

# Cap at a specific height (e.g. 720p, 1080p, 2160p)
stemrip -q 720 -o ~/Movies "https://www.youtube.com/watch?v=VIDEO_ID"
```

### 4. Playlists & Interactive Mode

```bash
# Interactive mode (prompts for URL, format, and stem options)
stemrip

# Download an entire playlist
stemrip --yes-playlist "https://www.youtube.com/playlist?list=PLAYLIST_ID"

# Download only the single video when a link also includes a playlist ID
stemrip --no-playlist "https://www.youtube.com/watch?v=VIDEO_ID&list=PLAYLIST_ID"
```

---

## Output Layout

Downloaded tracks are neatly grouped so stems stay alongside the full mix:

```text
downloads/
└── Artist - Track Title/
    ├── Artist - Track Title.mp3
    └── stems/
        ├── vocals.wav
        ├── drums.wav
        ├── bass.wav
        └── melody.wav
```

---

## CLI Options Reference

| Flag | Default | Description |
| :--- | :--- | :--- |
| `-o, --output-dir` | `./downloads` | Target folder for saved files (relative to current directory) |
| `--yes-playlist` / `--no-playlist` | auto | Force full playlist or single video when URL includes a playlist ID |
| `--mp4` | `false` | Download MP4 video instead of extracting 320 kbps MP3 |
| `-q, --quality HEIGHT` | best | Cap video resolution height (e.g. `720`, `1080`, `2160`). Implies `--mp4` |
| `--best-res` | `false` | Prioritize max resolution (1440p/4K, AV1/VP9) over H.264. Implies `--mp4` |
| `--stems` | `false` | Run 4-stem separation (`vocals`, `drums`, `bass`, `melody`) |
| `--2-stems` | `false` | 2-stem split: `vocals` + `instrumental`. Implies `--stems` |
| `--two-stems STEM` | `None` | Split into `<stem>` + `no_<stem>` (or `vocals` + `instrumental`). Implies `--stems` |
| `--only STEM` | `None` | Keep only one stem: `vocals`, `drums`, `bass`, `melody`, or `instrumental`. Implies `--stems` |
| `--stems-model` | `htdemucs` | `htdemucs` (4 stems), `htdemucs_ft` (fine-tuned 4 stems), `htdemucs_6s` (6 stems) |
| `--stems-format` | `wav` | Output stem format: `wav` (lossless), `mp3` (320 kbps), or `flac` |
| `--stems-dir` | `<track>/stems` | Custom destination folder (defaults to `<track>/stems` for downloads, `<output-dir>/stems/<track>` for local files) |
| `--stems-device` | `auto` | `auto` (Apple Silicon `mps`), `mps`, `cpu`, or `cuda` |
| `-V, --version` | — | Show CLI version |

---

## Running Without Global Install (Script Mode)

If you prefer running directly from a cloned repo:

```bash
./download.py "https://www.youtube.com/watch?v=VIDEO_ID"
./download.py --stems "https://www.youtube.com/watch?v=VIDEO_ID"
./download-mp4.py "https://www.youtube.com/watch?v=VIDEO_ID"
```

---

## Development & Publishing

```bash
# Local dev setup with stems
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -e ".[stems]"
.venv/bin/stemrip --help

# Build & publish to PyPI
uv build
uv publish
```

---

## Disclaimer & License

`stemrip` is intended for personal, educational, DJ practice, and fair-use creative workflows. Please respect copyright laws and YouTube's Terms of Service.

Licensed under the [MIT License](LICENSE).
