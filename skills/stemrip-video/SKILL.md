---
name: stemrip-video
description: >-
  Download YouTube videos as universally compatible MP4 (H.264 + AAC up to 1080p
  for QuickTime, macOS, iOS, and Serato Video) or maximum resolution 1440p/4K MP4.
  Use this skill whenever the user asks to download a YouTube video as MP4, grab
  DJ visuals or music videos, cap video resolution (e.g. 720p or 1080p), or rip
  4K video from YouTube.
---

# stemrip-video — MP4 Video & DJ Visuals Ripper

Use [`scripts/rip_video.py`](./scripts/rip_video.py) as an executable tool to
download YouTube videos as clean MP4 files with embedded metadata and thumbnails.

## Prerequisites

- `ffmpeg` installed on the system (`brew install ffmpeg` / `sudo apt install ffmpeg`).
- `stemrip` installed (`uv tool install git+https://github.com/ernestpascual/stemrip.git`), **or** `yt-dlp` available on `PATH` (automatic fallback).

## Compatibility vs. 4K Resolution

- **Default mode (Recommended for macOS / QuickTime / Serato Video / iOS):** Downloads **H.264 + AAC MP4** up to 1080p60 so files open natively everywhere without transcoding.
- **High-resolution mode (`--best-res` or `-q 2160` / `-q 1440`):** Prioritizes maximum resolution (1440p/4K), which on YouTube uses **VP9 or AV1** inside `.mp4` (best for VLC, modern browsers, or M3+ Macs).

## Workflow

1. **Always quote URLs** containing `?` or `&` to prevent shell globbing errors.
2. **Run [`scripts/rip_video.py`](./scripts/rip_video.py)** with `--json` for structured output:

```bash
# Best universally compatible MP4 (H.264 + AAC, up to 1080p)
python3 scripts/rip_video.py "https://www.youtube.com/watch?v=VIDEO_ID" --json

# Maximum resolution available (up to 4K)
python3 scripts/rip_video.py "https://www.youtube.com/watch?v=VIDEO_ID" --best-res --json

# Cap at 720p and save to ~/Movies
python3 scripts/rip_video.py "https://www.youtube.com/watch?v=VIDEO_ID" -q 720 -o ~/Movies --json
```

3. **Report clearly**: Return the saved `.mp4` file path(s) and confirm whether H.264 compatible mode or `--best-res` (4K) mode was used.
