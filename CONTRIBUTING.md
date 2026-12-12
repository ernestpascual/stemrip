# Contributing to `stemrip`

Thanks for your interest in contributing to **stemrip**! Whether you're a DJ, producer, Python developer, or AI workflow builder, bug reports, feature ideas, new Agent Skills, and pull requests are all welcome.

---

## Ways to Contribute

- **Report bugs** — Open an [issue](https://github.com/ernestpascual/stemrip/issues) with your OS, Python version, `ffmpeg` version, the command you ran, and the error output.
- **Suggest features** — Ideas for DJ/DAW workflows (e.g., BPM/key detection, Rekordbox/Serato metadata helpers, new output formats, additional Demucs options).
- **Improve or add AI Agent Skills** — Enhance the skills in [`skills/`](skills/) or add new workflow skills and `--json` tool scripts following the open `SKILL.md` standard.
- **Submit pull requests** — Fix bugs, improve docs, or implement features.

---

## Local Development Setup

### Prerequisites
- **Python 3.10+** *(Python **3.12** recommended for `[stems]`)*
- **`ffmpeg`** (`brew install ffmpeg` on macOS, `sudo apt install ffmpeg` on Ubuntu/Debian)
- **[`uv`](https://docs.astral.sh/uv/)** (recommended) or `pip`

### 1. Fork & Clone

```bash
git clone https://github.com/<your-fork>/stemrip.git
cd stemrip
```

### 2. Create a Virtual Environment & Editable Install

```bash
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -e ".[stems]"
```

Verify the CLI works:

```bash
.venv/bin/stemrip --version
.venv/bin/stemrip --help
```

---

## Project Structure

```text
stemrip/
├── src/stemrip/            # Core CLI package (cli.py, audio.py, video.py, stems.py, web.py, web_ui.py, utils.py)
├── Formula/stemrip.rb      # Homebrew formula (CLI + Studio Web UI + brew services)
├── skills/                 # Cross-platform AI Agent Skills (SKILL.md + scripts/*.py)
│   ├── stemrip-audio/
│   ├── stemrip-stems/
│   └── stemrip-video/
├── assets/                 # Animated SVG hero banner & terminal demo for README
├── download.py             # Backward-compatible audio/stems script wrapper
├── download-mp4.py         # Backward-compatible MP4 script wrapper
├── download.sh             # Shell wrapper
├── pyproject.toml          # Packaging, dependencies & CLI entry point
└── README.md               # Documentation
```

---

## Before Opening a Pull Request

1. **Create a focused branch** from `main`:
   ```bash
   git checkout -b feat/your-feature-name
   ```
2. **Verify syntax and CLI behavior**:
   ```bash
   python3 -m py_compile src/stemrip/*.py skills/*/scripts/*.py download.py download-mp4.py
   .venv/bin/stemrip --help
   ```
3. **Test skill scripts if modified** (ensure `--json` prints pure valid JSON to `stdout` and routes progress logs to `stderr`):
   ```bash
   python3 skills/stemrip-audio/scripts/inspect_audio.py --help
   python3 skills/stemrip-stems/scripts/split_stems.py --help
   ```
4. **Validate SVGs if touching `assets/`**:
   ```bash
   python3 -c "import xml.etree.ElementTree as ET; ET.parse('assets/hero.svg'); ET.parse('assets/demo.svg')"
   ```
5. **Keep docs in sync**:
   - If you add or change CLI flags in `src/stemrip/cli.py`, update the options table in [README.md](README.md) and any affected `skills/*/SKILL.md` files.
6. **Keep commits clean**:
   - Never commit downloaded audio/video files (`downloads/`), `.venv/`, or temporary test artifacts (already covered by `.gitignore`).

---

## Pull Request Guidelines

- Keep PRs small and focused on one change or feature.
- Describe **what** changed, **why**, and **how you tested it** in the PR description.
- Follow standard Python typing and clean formatting consistent with existing modules in `src/stemrip/`.

---

## Code of Conduct & Legal Note

Be kind, constructive, and respectful in all issues and discussions. Please keep contributions aligned with personal, educational, DJ practice, and fair-use workflows — do not add features designed to bypass DRM or violate copyright law.
