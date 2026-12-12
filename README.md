<div align="center">

<img src="assets/hero.svg" alt="stemrip — From YouTube to your decks, DAW, and AI agent" width="100%" />

<br />

[![License: MIT](https://img.shields.io/badge/License-MIT-14b8a6.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-18181b.svg)](https://www.python.org/)
[![Powered by yt-dlp + Demucs](https://img.shields.io/badge/Powered%20by-yt--dlp%20%2B%20Demucs-18181b.svg)](https://github.com/facebookresearch/demucs)
[![Agent Skills Ready](https://img.shields.io/badge/Agent%20Skills-Claude%20%7C%20Codex%20%7C%20ChatGPT%20%7C%20Cursor-0d9488.svg)](#ai-agent-skills)

[Features](#features) · [Installation](#installation) · [Quick Start](#quick-start) · [Studio Web UI](#studio-web-ui) · [AI Agent Skills](#ai-agent-skills) · [Options](#cli-options-reference) · [Contributing](#contributing)

<br />

<img src="assets/demo.svg" alt="stemrip local black and teal Web UI animated preview" width="100%" />

</div>

---

## Features

| Capability | What You Get |
| :--- | :--- |
| 🎧 **Club-Ready 320k MP3s** | Pulls YouTube's best audio stream and converts to **320 kbps MP3** with embedded metadata and artwork, neatly organized by track folder. |
| 🎤 **Instant Acapellas & Beats** | Use `--2-stems` (`vocals` + `instrumental`) or `--only vocals` / `--only instrumental` for fast mashups, transitions, and sample flips. |
| 🥁 **4-Stem & 6-Stem AI Splits** | Powered by [Demucs](https://github.com/facebookresearch/demucs) (`htdemucs`, `htdemucs_ft`, `htdemucs_6s`) with automatic **Apple Silicon MPS** GPU acceleration. |
| 🎬 **DJ Visuals & MP4s** | `--mp4` defaults to universally playable **H.264 + AAC** (QuickTime, macOS, iOS, Serato Video), with `--best-res` or `-q 2160` for **1440p / 4K**. |
| 🖥️ **Black Studio Web UI (`--ui`)** | Launch a zero-dependency local web app (`stemrip --ui`): paste links, toggle flags, pick your save folder with a native Finder/OS dialog, watch live output, and audition stems right in the browser. |
| 🤖 **Cross-Platform AI Skills** | Ships with modular [`skills/`](skills/) (open Agent Skills standard) + `--json` tool scripts ready for **Claude, ChatGPT, Codex, Antigravity, and Cursor**. |

---

## Prerequisites

- **Python 3.10+** *(Python **3.12** recommended when installing with `[stems]`)*
- **`ffmpeg`** installed on your system:

```bash
# macOS (Homebrew)
brew install ffmpeg

# Ubuntu / Debian
sudo apt install ffmpeg
```

---

## Installation

Install `stemrip` globally so you can run all CLI commands and the Studio Web UI (`stemrip --ui`) from any directory.

### Using Homebrew *(macOS & Linux)*

Installs `stemrip` along with `python@3.12`, `ffmpeg`, and `yt-dlp` automatically via [`Formula/stemrip.rb`](Formula/stemrip.rb):

```bash
# 1. Tap this repo, trust the formula, and install stemrip (CLI + Studio Web UI)
brew tap ernestpascual/stemrip https://github.com/ernestpascual/stemrip
brew trust --formula ernestpascual/stemrip/stemrip
brew install stemrip

# 2. (Optional) Enable AI stem separation (--stems / --2-stems / --only)
#    Installs Demucs into ~/.local/share/stemrip/stems-venv so brew upgrades keep it intact
stemrip --install-stems
```

**Run the Web UI or manage updates via Homebrew:**

```bash
# Launch on demand (opens http://127.0.0.1:8765 in your browser; Ctrl+C to stop)
stemrip --ui

# Or run continuously in the background on login via Homebrew Services
brew services start stemrip      # open http://127.0.0.1:8765 anytime
brew services stop stemrip       # stop background server

# Upgrade / uninstall
brew update && brew upgrade stemrip
brew uninstall stemrip
```

### Using `uv` *(Recommended for Python / Cross-Platform)*

```bash
# Audio (320k MP3) + Video (MP4)
uv tool install git+https://github.com/ernestpascual/stemrip.git

# With AI Stem Separation ([stems])
uv tool install --python 3.12 "stemrip[stems] @ git+https://github.com/ernestpascual/stemrip.git"
```

> [!TIP]
> If `stemrip` isn't found immediately after `uv tool install`, add `uv`'s tool bin folder (`~/.local/bin`) to your `PATH` and open a new terminal:
> ```bash
> uv tool update-shell
> ```

<details>
<summary><strong>Other install methods (local clone, pipx, pip)</strong></summary>

```bash
# From a local clone (uv)
uv tool install .                             # MP3 + MP4 only
uv tool install --python 3.12 ".[stems]"      # With AI stem separation

# Using pipx
pipx install "git+https://github.com/ernestpascual/stemrip.git"
pipx install --python python3.12 "stemrip[stems] @ git+https://github.com/ernestpascual/stemrip.git"

# Using pip (inside an active virtual environment)
pip install -e ".[stems]"
```

</details>

---

## Quick Start

> [!NOTE]
> **Zsh users (macOS):** Always wrap URLs containing `?` or `&` in quotes so `zsh` doesn't interpret `?` as a wildcard.

### 🎧 1. Rip 320 kbps MP3s *(Default)*

```bash
# Single track
stemrip "https://www.youtube.com/watch?v=VIDEO_ID"

# Multiple tracks in one shot
stemrip "https://www.youtube.com/watch?v=ID1" "https://www.youtube.com/watch?v=ID2"

# Save straight into your DJ crate folder
stemrip "https://www.youtube.com/watch?v=VIDEO_ID" -o ~/Music/Crates
```

### 🎤 2. Acapellas, Instrumentals & Stems

```bash
# 4-stem split: vocals, drums, bass, melody (lossless WAV)
stemrip --stems "https://www.youtube.com/watch?v=VIDEO_ID"

# 2-stem split: vocals + instrumental
stemrip --2-stems "https://www.youtube.com/watch?v=VIDEO_ID"

# Extract ONLY one stem (vocals, drums, bass, melody, or instrumental)
stemrip --only vocals "https://www.youtube.com/watch?v=VIDEO_ID"
stemrip --only instrumental "https://www.youtube.com/watch?v=VIDEO_ID"

# Split a track already sitting on your drive
stemrip --stems "downloads/Track Name/Track Name.mp3"

# Export 320 kbps MP3 stems or use the 6-stem model (+guitar, +piano)
stemrip --stems --stems-format mp3 --stems-model htdemucs_6s "https://www.youtube.com/watch?v=VIDEO_ID"
```

### 🎬 3. Download MP4 Video & DJ Visuals

```bash
# Universally compatible MP4 (H.264 + AAC, up to 1080p — QuickTime & Serato ready)
stemrip --mp4 "https://www.youtube.com/watch?v=VIDEO_ID"

# Maximum resolution (1440p / 4K, may use AV1/VP9)
stemrip --mp4 --best-res "https://www.youtube.com/watch?v=VIDEO_ID"

# Cap at a specific height (e.g. 720p, 1080p, 2160p)
stemrip -q 720 -o ~/Movies "https://www.youtube.com/watch?v=VIDEO_ID"
```

### 📂 4. Playlists & Interactive Mode

By default, `stemrip` **downloads only the single song** and automatically **sanitizes video URLs** by stripping `&list=`, `&index=`, and `&start_radio=` (so links copied from a YouTube Mix or playlist won't pull 50 tracks). Pass `--yes-playlist` (or `--no-sanitize-url`) when you want to keep the list parameter:

```bash
# Interactive mode (prompts for URL/file, MP3 vs MP4, and stem mode)
stemrip

# Single track only (default — automatically strips &list= from song URLs)
stemrip "https://www.youtube.com/watch?v=VIDEO_ID&list=PLAYLIST_ID"

# Download an entire playlist explicitly (automatically preserves &list=)
stemrip --yes-playlist "https://www.youtube.com/playlist?list=PLAYLIST_ID"

# Keep &list= intact without stripping
stemrip --no-sanitize-url "https://www.youtube.com/watch?v=VIDEO_ID&list=PLAYLIST_ID"
```

---

## Studio Web UI

Prefer a visual interface over typing flags? Launch the built-in black + teal studio web app locally (bound strictly to `127.0.0.1` with zero extra dependencies):

```bash
# Launch the Web UI and open it in your browser
stemrip --ui

# Custom port or launch without auto-opening a browser tab
stemrip --ui --port 9000 --no-browser

# Or from a local repo clone without global install
./download.py --ui
```

**How it works:**
1. **Paste links** (one or multiple YouTube URLs — **Sanitize links (strip `&list=`)** is on by default and can be toggled on/off anytime if you need a playlist) or click **Browse local audio** to split a file already on your machine.
2. **Choose your flags** visually — MP3 320 kbps vs. MP4 video, resolution, single song vs. entire playlist, 4-stem / 2-stem / single-stem (`--only vocals`, `--only instrumental`, etc.), Demucs model, WAV/MP3/FLAC format, and GPU/CPU device — with a live CLI command preview and optional **Run without global install** (`./download.py` / `./download-mp4.py`) toggle.
3. Click **Ready — Choose Save Folder** to pick where to save (using a native **Browse…** Finder/OS dialog or quick presets like `./downloads`, `~/Music`, `~/Downloads`, `~/Desktop`).
4. Watch **live streaming progress**, audition separated stems directly with built-in audio players, open the save folder, or save copies of individual files.

> [!NOTE]
> **Stopping the server:** The Web UI only runs while that terminal session is open. Pressing `Ctrl+C` stops both the local server and any active download/stem job immediately — nothing stays running in the background. Any tracks or stems that already finished remain saved in your chosen folder.

---

## AI Agent Skills

`stemrip` ships with three modular, self-contained **Agent Skills** under [`skills/`](skills/) following the open `SKILL.md` standard. Each skill bundles executable Python scripts in `scripts/` that your AI agent runs as tools — complete with `--json` structured output so agents can reliably verify files, inspect bitrates, and return exact paths.

### Bundled Skills

| Skill | Tool Scripts | Example Prompt to Your AI |
| :--- | :--- | :--- |
| [`stemrip-audio`](skills/stemrip-audio/SKILL.md) | [`rip_audio.py`](skills/stemrip-audio/scripts/rip_audio.py), [`inspect_audio.py`](skills/stemrip-audio/scripts/inspect_audio.py) | *"Rip this YouTube playlist as 320k MP3s into `~/Music/Crates` and verify their bitrate."* |
| [`stemrip-stems`](skills/stemrip-stems/SKILL.md) | [`split_stems.py`](skills/stemrip-stems/scripts/split_stems.py) | *"Pull just the acapella and instrumental from this track as lossless WAVs."* |
| [`stemrip-video`](skills/stemrip-video/SKILL.md) | [`rip_video.py`](skills/stemrip-video/scripts/rip_video.py) | *"Download a 1080p QuickTime/Serato-ready MP4 from this link."* |

### Install Across AI Platforms

**One command (Claude Code, Codex, Cursor, Antigravity, Gemini CLI, Windsurf):**

```bash
npx skills add ernestpascual/stemrip
```

**Or add manually to any platform:**

| AI Platform / Harness | How to Add |
| :--- | :--- |
| **Claude Code** | Run `npx skills add ernestpascual/stemrip` or copy `skills/*` into `~/.claude/skills/` (or `.claude/skills/`). |
| **Claude.ai (Web / Desktop)** | Zip any folder inside `skills/` (e.g., `skills/stemrip-stems/`) and upload it in **Settings → Capabilities → Skills**. |
| **OpenAI Codex** | Run `npx skills add ernestpascual/stemrip` or copy `skills/*` into `~/.codex/skills/` (or `.agents/skills/`). |
| **ChatGPT (Projects / Custom GPTs)** | Upload a skill's `SKILL.md` as instructions and attach its `scripts/*.py` files as tool scripts (or run locally via Codex CLI). |
| **Antigravity / Gemini CLI / Cursor** | Copy `skills/*` into `.agents/skills/` (per-project) or `~/.gemini/config/skills/` (global). |

<details>
<summary><strong>Preview: How AI agents call the bundled script tools (<code>--json</code>)</strong></summary>

```bash
# Separate stems and receive pure JSON on stdout (progress routed to stderr)
python3 skills/stemrip-stems/scripts/split_stems.py "downloads/Track/Track.mp3" --2-stems --json
```

```json
{
  "status": "ok",
  "model": "htdemucs",
  "format": "wav",
  "stems_dirs": ["/path/to/downloads/stems/Track"],
  "stem_files": [
    "/path/to/downloads/stems/Track/instrumental.wav",
    "/path/to/downloads/stems/Track/vocals.wav"
  ]
}
```

```bash
# Inspect any local track or stem via ffprobe
python3 skills/stemrip-audio/scripts/inspect_audio.py "downloads/Track/Track.mp3" --json
```

</details>

---

## CLI Options Reference

| Flag | Default | Description |
| :--- | :--- | :--- |
| `-o, --output-dir` | `./downloads` | Target folder for saved files (relative to current directory) |
| `--no-playlist` / `--yes-playlist` | `--no-playlist` | Defaults to single song only; pass `--yes-playlist` to download a full playlist |
| `--sanitize-url` / `--no-sanitize-url` | `--sanitize-url` | Strip `&list=`, `&index=`, and `&start_radio=` from video URLs by default (auto-disabled with `--yes-playlist`) |
| `--mp4` | `false` | Download MP4 video instead of extracting 320 kbps MP3 |
| `-q, --quality HEIGHT` | best | Cap video resolution height (e.g. `720`, `1080`, `2160`). Implies `--mp4` |
| `--best-res` | `false` | Prioritize max resolution (1440p/4K, AV1/VP9) over H.264. Implies `--mp4` |
| `--stems` | `false` | Run 4-stem separation (`vocals`, `drums`, `bass`, `melody`) |
| `--2-stems` | `false` | 2-stem split: `vocals` + `instrumental`. Implies `--stems` |
| `--two-stems STEM` | `None` | Split into `<stem>` + `no_<stem>` (or `vocals` + `instrumental`). Implies `--stems` |
| `--only STEM` | `None` | Keep only one stem: `vocals` (`vocal`), `drums`, `bass`, `melody`, or `instrumental` (`beat`). Implies `--stems` |
| `--stems-model` | `htdemucs` | `htdemucs` (4 stems), `htdemucs_ft` (fine-tuned 4 stems), `htdemucs_6s` (6 stems: +guitar, +piano) |
| `--stems-format` | `wav` | Output stem format: `wav` (lossless), `mp3` (320 kbps), or `flac` |
| `--stems-dir` | `<track>/stems` | Custom destination folder (defaults to `<track>/stems` for downloads, `<output-dir>/stems/<track>` for local files) |
| `--stems-device` | `auto` | `auto` (Apple Silicon `mps`), `mps`, `cpu`, or `cuda` |
| `--install-stems` | `false` | Install Demucs + PyTorch into `~/.local/share/stemrip/stems-venv` (for Homebrew / lightweight installs) |
| `--ui, --web` | `false` | Launch the local black studio Web UI in your browser |
| `--port PORT` | `8765` | Port for the local Web UI server |
| `--no-browser` | `false` | Start the Web UI without automatically opening a browser tab |
| `-V, --version` | — | Show CLI version |

<details>
<summary><strong>Note on YouTube Audio Quality & Bitrate</strong></summary>

YouTube does not serve true 320 kbps or lossless audio — standard streams peak around **~128–160 kbps Opus (48 kHz)**. `stemrip` always grabs YouTube's highest-quality audio stream (`bestaudio/best`) before encoding to **320 kbps CBR MP3** to minimize transcoding loss while keeping universal compatibility across CDJs, Rekordbox, Serato, Traktor, and DAWs. Separated stems default to **lossless WAV** to avoid any further lossy compression.

</details>

<details>
<summary><strong>Running Without Global Install (Script Mode)</strong></summary>

If you prefer running directly from a cloned repository without installing globally:

```bash
./download.py "https://www.youtube.com/watch?v=VIDEO_ID"
./download.py --stems "https://www.youtube.com/watch?v=VIDEO_ID"
./download-mp4.py "https://www.youtube.com/watch?v=VIDEO_ID"
./download.sh "https://www.youtube.com/watch?v=VIDEO_ID"
```

</details>

---

## Development & Publishing

```bash
# Local development setup (Python 3.12 + editable install with stems)
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -e ".[stems]"
.venv/bin/stemrip --help

# Build & publish to PyPI
uv build
uv publish
```

<details>
<summary><strong>Updating the Homebrew Formula for Future Releases</strong></summary>

1. Bump the version in [`pyproject.toml`](pyproject.toml) and [`src/stemrip/__init__.py`](src/stemrip/__init__.py), then tag and push:
   ```bash
   git tag v0.2.0
   git push origin v0.2.0
   ```
2. Compute the new release tarball's SHA-256 checksum:
   ```bash
   curl -sL https://github.com/ernestpascual/stemrip/archive/refs/tags/v0.2.0.tar.gz | shasum -a 256
   ```
3. Update `url` and `sha256` in [`Formula/stemrip.rb`](Formula/stemrip.rb) and push to `main`. Users can then upgrade with `brew update && brew upgrade stemrip`.
   *(Optional: copy `Formula/stemrip.rb` into a separate `github.com/ernestpascual/homebrew-tap` repo to enable the short one-liner `brew install ernestpascual/tap/stemrip`.)*

</details>

---

## Contributing

Contributions are welcome — whether it's bug fixes, new DJ/producer features (BPM/key tagging, new models/formats), docs improvements, or new cross-platform AI Agent Skills in [`skills/`](skills/).

1. Fork the repo and create a feature branch (`git checkout -b feat/my-feature`).
2. Set up the local dev environment (`uv venv --python 3.12 .venv && uv pip install --python .venv/bin/python -e ".[stems]"`).
3. Test your changes and open a Pull Request.

See **[CONTRIBUTING.md](CONTRIBUTING.md)** for full setup, testing, and PR guidelines, or browse open [Issues](https://github.com/ernestpascual/stemrip/issues) to get started.

---

## Disclaimer & License

`stemrip` is intended for personal, educational, DJ practice, and fair-use creative workflows. Please respect copyright laws and YouTube's Terms of Service.

Licensed under the [MIT License](LICENSE).
