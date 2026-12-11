---
name: stemrip-stems
description: >-
  Separate YouTube tracks or local audio files into isolated stems (vocals/acapella,
  instrumental/beat, drums, bass, melody, guitar, piano) using Demucs via stemrip.
  Use this skill whenever the user asks to extract an acapella or instrumental,
  remove vocals, isolate drums/bass/melody, or split a song into 2, 4, or 6 stems
  for DJing, remixing, sampling, or DAW production.
---

# stemrip-stems — AI Stem Separator for DJs & Producers

Use [`scripts/split_stems.py`](./scripts/split_stems.py) as an executable tool to
separate YouTube links or local audio files into clean stems (lossless WAV by
default, or 320 kbps MP3 / FLAC) with automatic Apple Silicon MPS acceleration.

For model comparisons, hardware guidance, and DAW/DJ workflow tips, read
[`references/models-and-workflows.md`](./references/models-and-workflows.md).

## Prerequisites

- `ffmpeg` installed on the system (`brew install ffmpeg` / `sudo apt install ffmpeg`).
- `stemrip` installed with the `[stems]` extra (Python 3.12 recommended):
  ```bash
  uv tool install --python 3.12 "stemrip[stems] @ git+https://github.com/ernestpascual/stemrip.git"
  ```

## Choosing the Right Mode

Map the user's request directly to tool flags:

| User Request | Flag(s) | Output Files |
| :--- | :--- | :--- |
| Full stems / 4 stems (default) | *(none)* | `vocals`, `drums`, `bass`, `melody` |
| Acapella + instrumental / 2 stems | `--2-stems` | `vocals`, `instrumental` |
| Vocals / acapella only | `--only vocals` | `vocals` |
| Beat / instrumental only (karaoke) | `--only instrumental` | `instrumental` |
| Drums / bass / melody only | `--only drums` / `--only bass` / `--only melody` | `<stem>` |
| 6 stems (includes guitar & piano) | `--model htdemucs_6s` | `vocals`, `drums`, `bass`, `guitar`, `piano`, `melody` |
| Highest quality 4-stem split (slower) | `--model htdemucs_ft` | `vocals`, `drums`, `bass`, `melody` |
| Smaller DJ-ready MP3 stems (320 kbps) | `--format mp3` | `*.mp3` (default is lossless `*.wav`) |

## Workflow

1. **Always quote YouTube URLs** containing `?` or `&` to prevent shell glob expansion.
2. **Run [`scripts/split_stems.py`](./scripts/split_stems.py)** with `--json` so stdout returns structured paths:

```bash
# 4-stem split from YouTube (lossless WAV)
python3 scripts/split_stems.py "https://www.youtube.com/watch?v=VIDEO_ID" --json

# Instant acapella + instrumental (2-stem)
python3 scripts/split_stems.py "https://www.youtube.com/watch?v=VIDEO_ID" --2-stems --json

# Extract ONLY the acapella from a local audio file
python3 scripts/split_stems.py "downloads/Track Name/Track Name.mp3" --only vocals --json

# 6-stem split exported as 320 kbps MP3
python3 scripts/split_stems.py "https://www.youtube.com/watch?v=VIDEO_ID" --model htdemucs_6s --format mp3 --json
```

3. **Verify & report**:
   - Confirm `"status": "ok"` and non-empty `"stem_files"` in the JSON output.
   - Present the exact paths of every generated stem file to the user.
   - Note that repeated runs on the same track automatically create a fresh folder (`stems_2`, `stems_3`, …) so previous stems are never overwritten.
