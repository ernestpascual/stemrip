---
name: stemrip-audio
description: >-
  Download YouTube tracks and playlists as club-ready 320 kbps MP3s with embedded
  metadata and cover art, and inspect local audio file quality. Use this skill
  whenever the user asks to rip YouTube audio, download MP3s for a DJ crate or
  library, download a YouTube playlist as audio, or check audio bitrate, codec,
  sample rate, or duration.
---

# stemrip-audio — 320 kbps MP3 Crate Ripper

Use the bundled scripts in [`scripts/`](./scripts/) as executable tools to rip
high-bitrate MP3s from YouTube and inspect audio specs.

## Prerequisites

- `ffmpeg` installed on the system (`brew install ffmpeg` on macOS, `sudo apt install ffmpeg` on Linux).
- `stemrip` installed (`uv tool install git+https://github.com/ernestpascual/stemrip.git`), **or** `yt-dlp` available on `PATH` (used automatically as a fallback).

## Tools

| Script | Purpose |
| :--- | :--- |
| [`scripts/rip_audio.py`](./scripts/rip_audio.py) | Download one or more YouTube URLs / playlists as 320 kbps MP3 with metadata & cover art |
| [`scripts/inspect_audio.py`](./scripts/inspect_audio.py) | Inspect codec, bitrate, sample rate, channels, duration, and tags via `ffprobe` |

## Workflow

1. **Always quote URLs** containing `?` or `&` when invoking shell commands so `zsh` / `bash` does not expand `?` as a wildcard.
2. **Choose playlist behavior intentionally**:
   - Single track when URL contains `&list=...`: pass `--no-playlist`.
   - Full playlist download: pass `--yes-playlist`.
3. **Run the ripper tool** (pass `--json` to get machine-readable output with exact saved paths):

```bash
python3 scripts/rip_audio.py "https://www.youtube.com/watch?v=VIDEO_ID" --json
```

Common options:
- Custom destination folder (defaults to `./downloads`):
  ```bash
  python3 scripts/rip_audio.py "https://www.youtube.com/watch?v=VIDEO_ID" -o ~/Music/Crates --json
  ```
- Multiple URLs in one run:
  ```bash
  python3 scripts/rip_audio.py "URL_1" "URL_2" --no-playlist --json
  ```
- Entire playlist:
  ```bash
  python3 scripts/rip_audio.py "https://www.youtube.com/playlist?list=PLAYLIST_ID" --yes-playlist --json
  ```

4. **Verify output (optional / when asked about quality)**:

```bash
python3 scripts/inspect_audio.py "downloads/Track Name/Track Name.mp3" --json
```

5. **Report clearly**: Return the exact saved file path(s) (and verified bitrate/duration if inspected).

## Quality Note

YouTube does not serve true 320 kbps or lossless audio; standard streams top out
around ~128–160 kbps Opus (48 kHz). `rip_audio.py` pulls YouTube's highest-quality
audio stream (`bestaudio/best`) and encodes to 320 kbps CBR MP3 to minimize
additional transcoding loss while maintaining universal compatibility with
Rekordbox, Serato, Traktor, CDJs, and DAWs.
