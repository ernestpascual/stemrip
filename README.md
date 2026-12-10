# YouTube to MP3 / MP4 Downloader

A lightweight, high-quality audio and video downloader utilizing [`yt-dlp`](https://github.com/yt-dlp/yt-dlp) and [`ffmpeg`](https://ffmpeg.org/).

## Features

- **High Bitrate Audio (`download.py`)**: Extracts and converts audio to MP3 at **320 kbps**.
- **Stem Separation (`--stems`)**: Splits downloaded tracks or local audio files into individual stems (**vocals, drums, bass, other** — or 6 stems with guitar & piano) using [`demucs`](https://github.com/facebookresearch/demucs) with Apple Silicon MPS GPU acceleration.
- **High Quality Video (`download-mp4.py`)**: Downloads videos as **MP4** (defaults to universally compatible H.264 + AAC up to 1080p, with optional `--best-res` or `-q 2160` for 1440p/4K).
- **Metadata & Thumbnails**: Automatically embeds track/video metadata and thumbnails.
- **Flexible Input**: Pass URLs directly as CLI arguments or launch interactively without arguments.
- **Batch & Playlist Support**: Supports multiple URLs or full YouTube playlists.
- **Custom Output Folder**: Default saves to `./downloads`, configurable via `-o`.

---

## Prerequisites

Both `yt-dlp` and `ffmpeg` must be installed. (Already detected on your system via Homebrew):

```bash
brew install yt-dlp ffmpeg
```

For optional stem separation (`--stems`), Demucs is installed in the project-local `.venv` (Python 3.12 via `uv`):

```bash
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python demucs soundfile "torch<2.9" "torchaudio<2.9"
```

---

## Usage

### 1. Interactive Mode

Run the script without arguments. You will be prompted to paste a URL:

```bash
./download.py
# or
./download.sh
```

### 2. Single or Multiple URLs via Command Line

```bash
./download.py "https://www.youtube.com/watch?v=VIDEO_ID"
```

Or download multiple links at once:

```bash
./download.py "https://www.youtube.com/watch?v=ID1" "https://www.youtube.com/watch?v=ID2"
```

### 3. Custom Output Directory

Specify where to save the files:

```bash
./download.py "https://www.youtube.com/watch?v=VIDEO_ID" -o ~/Music
```

### 4. Playlists

To download an entire playlist:

```bash
./download.py --yes-playlist "https://www.youtube.com/playlist?list=PLAYLIST_ID"
```

To download only a single video when the link includes a playlist ID:

```bash
./download.py --no-playlist "https://www.youtube.com/watch?v=VIDEO_ID&list=PLAYLIST_ID"
```

### 5. Downloading MP4 Videos (`download-mp4.py`)

Download the best universally compatible MP4 (H.264 + AAC, up to 1080p — plays natively in QuickTime/macOS/iOS):

```bash
./download-mp4.py "https://www.youtube.com/watch?v=VIDEO_ID"
```

Interactive mode:

```bash
./download-mp4.py
```

Download maximum resolution (1440p/4K, may use AV1/VP9):

```bash
./download-mp4.py --best-res "https://www.youtube.com/watch?v=VIDEO_ID"
```

Cap at a specific resolution (e.g., `720`, `1080`, `2160`):

```bash
./download-mp4.py -q 720 "https://www.youtube.com/watch?v=VIDEO_ID"
```

All other flags (`-o`, `--yes-playlist`, `--no-playlist`, and multiple URLs) work the same as `download.py`.

### 6. Stem Separation (`--stems`)

Download a YouTube track and split it into 4 lossless WAV stems (`vocals`, `drums`, `bass`, `other`) saved under `./downloads/stems/htdemucs/<track>/`:

```bash
./download.py --stems "https://www.youtube.com/watch?v=VIDEO_ID"
```

Separate an already-downloaded local audio file directly:

```bash
./download.py --stems "downloads/song.mp3"
```

Split into 2 stems only (e.g., vocals + instrumental `no_vocals`):

```bash
./download.py --two-stems vocals "https://www.youtube.com/watch?v=VIDEO_ID"
```

Output 320 kbps MP3 stems instead of WAV, or use the 6-stem model (`htdemucs_6s`, adds `guitar` and `piano`) or higher-quality fine-tuned 4-stem model (`htdemucs_ft`):

```bash
./download.py --stems --stems-format mp3 --stems-model htdemucs_6s "https://www.youtube.com/watch?v=VIDEO_ID"
```

| Flag | Default | Description |
| :--- | :--- | :--- |
| `--stems` | `false` | Run Demucs stem separation after downloading (or on local files) |
| `--stems-model` | `htdemucs` | `htdemucs` (4 stems), `htdemucs_ft` (higher quality 4 stems), `htdemucs_6s` (6 stems) |
| `--two-stems` | `None` | Separate into only `<stem>` + `no_<stem>` (e.g. `vocals`, `drums`, `bass`). Implies `--stems` |
| `--stems-format` | `wav` | Output format: `wav` (lossless), `mp3` (320 kbps), or `flac` |
| `--stems-dir` | `<output-dir>/stems` | Custom destination folder for separated stems |
| `--stems-device` | `auto` | `auto` (Apple Silicon `mps`), `mps`, `cpu`, or `cuda` |
