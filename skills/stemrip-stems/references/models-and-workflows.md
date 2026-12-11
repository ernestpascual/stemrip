# Demucs Models & DJ / Producer Workflows

## Model Comparison

| Model | Stems Produced | Speed | Best Use Case |
| :--- | :--- | :--- | :--- |
| `htdemucs` *(default)* | `vocals`, `drums`, `bass`, `melody` | Fast (~4–6x realtime on Apple Silicon MPS) | Daily DJ prep, quick acapellas, sampling |
| `htdemucs_ft` | `vocals`, `drums`, `bass`, `melody` | ~4x slower (4-model ensemble) | Studio remixing, cleanest vocal/drum isolation |
| `htdemucs_6s` | `vocals`, `drums`, `bass`, `guitar`, `piano`, `melody` | Fast | Pulling guitar riffs or piano chords for beats |

> Note: `stemrip` automatically renames Demucs's raw `other` stem to `melody` and `no_vocals` to `instrumental` for clearer DAW and DJ library organization.

## Format Guide

- **`wav` (default)**: Uncompressed lossless PCM. Best for Ableton Live, FL Studio, Logic Pro, MPC, and Rekordbox/Serato when doing further time-stretching or EQing.
- **`flac`**: Lossless compressed (~40–50% smaller than WAV). Great for archiving stems.
- **`mp3`**: 320 kbps CBR MP3. Smallest footprint; universally supported on USB sticks, CDJs, and older DJ controllers.

## Hardware Acceleration

- **Apple Silicon (`arm64` macOS)**: `--device auto` automatically selects `mps` with `PYTORCH_ENABLE_MPS_FALLBACK=1`.
- **NVIDIA GPU (Linux / Windows)**: Pass `--device cuda` (or `auto` uses CUDA by default in Demucs).
- **CPU Fallback**: Pass `--device cpu` if you encounter GPU memory limits on very long mixes (e.g., 60+ minute DJ sets).

## Practical DJ & Producer Recipes

- **Quick Live Mashup Kit**: `--2-stems --format wav` → drops `vocals.wav` + `instrumental.wav` side by side with the original `.mp3`.
- **Sample Digging (Drum Break or Melody Chop)**: `--only drums` or `--only melody` → skips writing unused stems.
- **Re-splitting an Existing Crate Track**: Pass a local `.mp3`, `.wav`, or `.flac` path directly instead of a URL; `stemrip` skips downloading and separates it straight away.
