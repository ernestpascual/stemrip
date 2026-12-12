"""Localhost studio Web UI server for `stemrip --ui` (zero external dependencies)."""

from __future__ import annotations

import json
import mimetypes
import os
import queue
import secrets
import shutil
import subprocess
import sys
import threading
import webbrowser
from dataclasses import dataclass, field
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from . import __version__
from .utils import find_demucs, find_yt_dlp, sanitize_youtube_url
from .web_ui import UI_HTML

AUDIO_EXTS = {".mp3", ".wav", ".flac", ".m4a", ".ogg", ".opus"}
MEDIA_EXTS = AUDIO_EXTS | {".mp4", ".mkv", ".mov", ".webm"}


@dataclass
class Job:
    job_id: str
    cmd: list[str]
    output_dir: Path
    status: str = "running"
    process: subprocess.Popen | None = None
    events: list[dict] = field(default_factory=list)
    subscribers: list[queue.Queue] = field(default_factory=list)
    lock: threading.Lock = field(default_factory=threading.Lock)
    files: list[dict] = field(default_factory=list)
    open_dir: str | None = None
    canceled: bool = False

    def publish(self, event: dict) -> None:
        with self.lock:
            self.events.append(event)
            for q in list(self.subscribers):
                q.put(event)

    def subscribe(self) -> tuple[list[dict], queue.Queue]:
        q: queue.Queue = queue.Queue()
        with self.lock:
            backlog = list(self.events)
            self.subscribers.append(q)
        return backlog, q

    def unsubscribe(self, q: queue.Queue) -> None:
        with self.lock:
            if q in self.subscribers:
                self.subscribers.remove(q)


class StemripWebState:
    def __init__(self, base_dir: Path) -> None:
        self.base_dir = base_dir
        self.token = secrets.token_urlsafe(24)
        self.jobs: dict[str, Job] = {}
        self.served_files: dict[str, Path] = {}
        self.allowed_open_dirs: set[Path] = set()
        self.lock = threading.Lock()

    def register_file(self, path: Path) -> str:
        file_id = secrets.token_urlsafe(12)
        with self.lock:
            self.served_files[file_id] = path.resolve()
        return file_id

    def get_file(self, file_id: str) -> Path | None:
        with self.lock:
            return self.served_files.get(file_id)

    def allow_open_dir(self, path: Path) -> None:
        with self.lock:
            self.allowed_open_dirs.add(path.resolve())

    def is_allowed_open_dir(self, path: Path) -> bool:
        resolved = path.resolve()
        with self.lock:
            return resolved in self.allowed_open_dirs


def _pick_folder_native() -> tuple[str | None, bool, str | None]:
    """Open a native OS folder chooser dialog. Returns (path, canceled, error)."""
    if sys.platform == "darwin":
        script = 'POSIX path of (choose folder with prompt "Choose where to save stemrip files")'
        res = subprocess.run(["osascript", "-e", script], capture_output=True, text=True, check=False)
        if res.returncode == 0:
            chosen = res.stdout.strip().rstrip("/")
            return chosen or "/", False, None
        if "User canceled" in res.stderr or "-128" in res.stderr:
            return None, True, None
        return None, False, res.stderr.strip() or "Could not open folder picker."

    # Cross-platform fallback via tkinter subprocess (avoids main-thread GUI issues)
    tk_code = (
        "import tkinter as tk, tkinter.filedialog as fd; "
        "r = tk.Tk(); r.withdraw(); "
        "print(fd.askdirectory(title='Choose where to save stemrip files') or '')"
    )
    res = subprocess.run([sys.executable, "-c", tk_code], capture_output=True, text=True, check=False)
    if res.returncode != 0:
        return None, False, "Native folder picker unavailable; please type a folder path directly."
    chosen = res.stdout.strip()
    return (chosen, False, None) if chosen else (None, True, None)


def _pick_file_native() -> tuple[str | None, bool, str | None]:
    """Open a native OS audio file chooser dialog. Returns (path, canceled, error)."""
    if sys.platform == "darwin":
        script = (
            'POSIX path of (choose file with prompt "Select an audio file to split into stems" '
            'of type {"public.audio", "public.mp3", "com.microsoft.waveform-audio", "org.xiph.flac", "public.mpeg-4-audio"})'
        )
        res = subprocess.run(["osascript", "-e", script], capture_output=True, text=True, check=False)
        if res.returncode == 0:
            return res.stdout.strip(), False, None
        if "User canceled" in res.stderr or "-128" in res.stderr:
            return None, True, None
        return None, False, res.stderr.strip() or "Could not open file picker."

    tk_code = (
        "import tkinter as tk, tkinter.filedialog as fd; "
        "r = tk.Tk(); r.withdraw(); "
        "print(fd.askopenfilename(title='Select audio file', filetypes=[('Audio', '*.mp3 *.wav *.flac *.m4a *.ogg')]) or '')"
    )
    res = subprocess.run([sys.executable, "-c", tk_code], capture_output=True, text=True, check=False)
    if res.returncode != 0:
        return None, False, "Native file picker unavailable; please paste the file path directly."
    chosen = res.stdout.strip()
    return (chosen, False, None) if chosen else (None, True, None)


def _open_folder_native(path: Path) -> None:
    if sys.platform == "darwin":
        subprocess.Popen(["open", str(path)])
    elif sys.platform.startswith("linux"):
        subprocess.Popen(["xdg-open", str(path)])
    elif sys.platform == "win32":
        os.startfile(str(path))  # type: ignore[attr-defined]


def _find_local_script(base_dir: Path, filename: str) -> Path | None:
    """Locate download.py or download-mp4.py in CWD or repo checkout root."""
    for root in (base_dir, Path(__file__).resolve().parents[2]):
        candidate = root / filename
        if candidate.is_file():
            return candidate
    return None


def _build_cli_args(payload: dict, output_dir: Path, *, script_is_mp4: bool = False) -> list[str]:
    args: list[str] = ["-o", str(output_dir)]
    playlist_mode = payload.get("playlist_mode")
    if playlist_mode == "yes":
        args.append("--yes-playlist")
    else:
        args.append("--no-playlist")

    sanitize_url = bool(payload.get("sanitize_url", True)) and playlist_mode != "yes"
    if not sanitize_url:
        args.append("--no-sanitize-url")

    if payload.get("mp4"):
        if not script_is_mp4:
            args.append("--mp4")
        if payload.get("best_res"):
            args.append("--best-res")
        quality = payload.get("quality")
        if isinstance(quality, int) and quality > 0:
            args.extend(["-q", str(quality)])
    elif payload.get("stems"):
        if payload.get("two_stems_vocal_inst"):
            args.append("--2-stems")
        elif payload.get("only_stem"):
            args.extend(["--only", str(payload["only_stem"])])
        else:
            args.append("--stems")

        model = payload.get("stems_model") or "htdemucs"
        fmt = payload.get("stems_format") or "wav"
        device = payload.get("stems_device") or "auto"
        args.extend(["--stems-model", str(model)])
        args.extend(["--stems-format", str(fmt)])
        args.extend(["--stems-device", str(device)])

    raw_inputs = [str(x).strip() for x in payload.get("inputs", []) if str(x).strip()]
    inputs = [sanitize_youtube_url(u) if sanitize_url else u for u in raw_inputs]
    args.extend(inputs)
    return args


def _snapshot_media(directory: Path) -> dict[Path, float]:
    if not directory.is_dir():
        return {}
    snap: dict[Path, float] = {}
    for p in directory.rglob("*"):
        if p.is_file() and p.suffix.lower() in MEDIA_EXTS:
            try:
                snap[p.resolve()] = p.stat().st_mtime
            except OSError:
                pass
    return snap


def _run_job_thread(state: StemripWebState, job: Job) -> None:
    before = _snapshot_media(job.output_dir)
    env = os.environ.copy()
    env["PYTHONUNBUFFERED"] = "1"
    src_dir = str(Path(__file__).resolve().parents[1])
    existing_py = env.get("PYTHONPATH", "")
    env["PYTHONPATH"] = f"{src_dir}{os.pathsep}{existing_py}" if existing_py else src_dir

    try:
        proc = subprocess.Popen(
            job.cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            env=env,
        )
        job.process = proc
        assert proc.stdout is not None

        buf = bytearray()
        replace_next = False
        while True:
            ch = proc.stdout.read(1)
            if not ch:
                if buf:
                    text = buf.decode("utf-8", errors="replace")
                    job.publish({"type": "log", "text": text, "replace": replace_next})
                break
            if ch in (b"\n", b"\r"):
                text = buf.decode("utf-8", errors="replace")
                buf.clear()
                if text or ch == b"\n":
                    job.publish({"type": "log", "text": text, "replace": replace_next})
                replace_next = ch == b"\r"
            else:
                buf.extend(ch)

        returncode = proc.wait()
        after = _snapshot_media(job.output_dir)
        changed = [
            p for p, mtime in after.items()
            if p not in before or mtime > before[p]
        ]
        changed.sort(key=lambda p: (p.parent.as_posix(), p.name.lower()))

        file_entries: list[dict] = []
        for p in changed:
            fid = state.register_file(p)
            try:
                rel = str(p.relative_to(job.output_dir.resolve()))
            except ValueError:
                rel = p.name
            size_mb = round(p.stat().st_size / (1024 * 1024), 2)
            file_entries.append({
                "id": fid,
                "name": p.name,
                "rel_path": rel,
                "ext": p.suffix.lstrip("."),
                "size_mb": size_mb,
                "is_audio": p.suffix.lower() in AUDIO_EXTS,
            })

        job.files = file_entries
        open_target = job.output_dir.resolve()
        if changed:
            parents = {p.parent for p in changed}
            if len(parents) == 1:
                open_target = next(iter(parents))
        if open_target.exists():
            state.allow_open_dir(open_target)
            job.open_dir = str(open_target)

        if job.canceled:
            job.status = "canceled"
        elif returncode == 0:
            job.status = "ok"
        else:
            job.status = "error"

        job.publish({
            "type": "done",
            "status": job.status,
            "returncode": returncode,
            "files": job.files,
            "open_dir": job.open_dir,
        })
    except Exception as exc:  # noqa: BLE001
        job.status = "error"
        job.publish({"type": "log", "text": f"\n❌ Unexpected error: {exc}", "replace": False})
        job.publish({"type": "done", "status": "error", "files": [], "open_dir": None})


def _make_handler(state: StemripWebState) -> type[BaseHTTPRequestHandler]:
    rendered_html = (
        UI_HTML.replace("__TOKEN__", state.token).replace("__VERSION__", __version__).encode("utf-8")
    )

    class StemripHandler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, format: str, *args) -> None:  # noqa: A002
            # Silence default per-request stderr noise
            return

        def _send_json(self, payload: dict, status: int = HTTPStatus.OK) -> None:
            body = json.dumps(payload).encode("utf-8")
            self.close_connection = True
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("Connection", "close")
            self.end_headers()
            self.wfile.write(body)

        def _drain_body(self) -> bytes:
            length_raw = self.headers.get("Content-Length", "0") or "0"
            try:
                length = max(0, int(length_raw))
            except ValueError:
                length = 0
            return self.rfile.read(length) if length > 0 else b""

        def _check_token(self) -> bool:
            provided = self.headers.get("X-Stemrip-Token", "")
            if not secrets.compare_digest(provided, state.token):
                self._send_json(
                    {"error": "Session expired (server was restarted). Please refresh this page."},
                    HTTPStatus.FORBIDDEN,
                )
                return False
            return True

        def _parse_json_bytes(self, raw: bytes) -> dict | None:
            if not raw:
                return {}
            try:
                parsed = json.loads(raw.decode("utf-8"))
                return parsed if isinstance(parsed, dict) else {}
            except (UnicodeDecodeError, json.JSONDecodeError):
                self._send_json({"error": "Invalid JSON payload."}, HTTPStatus.BAD_REQUEST)
                return None

        def do_GET(self) -> None:  # noqa: N802
            parsed = urlparse(self.path)
            path = parsed.path

            if path == "/" or path == "/index.html":
                self.close_connection = True
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(rendered_html)))
                self.send_header("Cache-Control", "no-store")
                self.send_header("Connection", "close")
                self.end_headers()
                self.wfile.write(rendered_html)
                return

            if path == "/api/info":
                home = Path.home()
                quick_dirs = [
                    {"label": "./downloads", "path": str((state.base_dir / "downloads").resolve())},
                ]
                for folder_name in ("Music", "Downloads", "Desktop", "Movies"):
                    candidate = home / folder_name
                    if candidate.is_dir():
                        quick_dirs.append({"label": f"~/{folder_name}", "path": str(candidate)})

                self._send_json({
                    "version": __version__,
                    "default_output_dir": str((state.base_dir / "downloads").resolve()),
                    "quick_dirs": quick_dirs,
                    "has_ffmpeg": shutil.which("ffmpeg") is not None,
                    "has_yt_dlp": find_yt_dlp() is not None,
                    "has_demucs": find_demucs() is not None,
                    "has_global_stemrip": shutil.which("stemrip") is not None,
                    "has_local_scripts": _find_local_script(state.base_dir, "download.py") is not None,
                })
                return

            if path.startswith("/api/jobs/") and path.endswith("/stream"):
                parts = path.strip("/").split("/")
                if len(parts) != 4:
                    self._send_json({"error": "Invalid job stream path."}, HTTPStatus.BAD_REQUEST)
                    return
                job_id = parts[2]
                job = state.jobs.get(job_id)
                if not job:
                    self._send_json({"error": "Job not found."}, HTTPStatus.NOT_FOUND)
                    return

                self.close_connection = True
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", "text/event-stream; charset=utf-8")
                self.send_header("Cache-Control", "no-cache")
                self.send_header("Connection", "close")
                self.end_headers()

                backlog, q = job.subscribe()
                try:
                    for ev in backlog:
                        self._write_sse(ev)
                        if ev.get("type") == "done":
                            return
                    while True:
                        try:
                            ev = q.get(timeout=15)
                        except queue.Empty:
                            self.wfile.write(b": keepalive\n\n")
                            self.wfile.flush()
                            continue
                        self._write_sse(ev)
                        if ev.get("type") == "done":
                            return
                except (BrokenPipeError, ConnectionResetError):
                    return
                finally:
                    job.unsubscribe(q)
                return

            if path.startswith("/api/file/"):
                file_id = path.removeprefix("/api/file/").strip("/")
                file_path = state.get_file(file_id)
                if not file_path or not file_path.is_file():
                    self._send_json({"error": "File not found."}, HTTPStatus.NOT_FOUND)
                    return

                qs = parse_qs(parsed.query)
                force_download = qs.get("download", ["0"])[0] == "1"
                mime, _ = mimetypes.guess_type(str(file_path))
                data_len = file_path.stat().st_size
                range_header = self.headers.get("Range")

                if range_header and range_header.startswith("bytes=") and not force_download:
                    spec = range_header.removeprefix("bytes=").split(",")[0].strip()
                    start_s, _, end_s = spec.partition("-")
                    start = int(start_s) if start_s else 0
                    end = int(end_s) if end_s else data_len - 1
                    end = min(end, data_len - 1)
                    if start > end or start >= data_len:
                        self.send_response(HTTPStatus.REQUESTED_RANGE_NOT_SATISFIABLE)
                        self.send_header("Content-Range", f"bytes */{data_len}")
                        self.end_headers()
                        return
                    chunk_len = end - start + 1
                    self.send_response(HTTPStatus.PARTIAL_CONTENT)
                    self.send_header("Content-Type", mime or "application/octet-stream")
                    self.send_header("Accept-Ranges", "bytes")
                    self.send_header("Content-Range", f"bytes {start}-{end}/{data_len}")
                    self.send_header("Content-Length", str(chunk_len))
                    self.end_headers()
                    with file_path.open("rb") as fh:
                        fh.seek(start)
                        remaining = chunk_len
                        while remaining > 0:
                            chunk = fh.read(min(65536, remaining))
                            if not chunk:
                                break
                            self.wfile.write(chunk)
                            remaining -= len(chunk)
                    return

                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", mime or "application/octet-stream")
                self.send_header("Accept-Ranges", "bytes")
                self.send_header("Content-Length", str(data_len))
                if force_download:
                    safe_name = file_path.name.replace('"', "")
                    self.send_header("Content-Disposition", f'attachment; filename="{safe_name}"')
                self.end_headers()
                with file_path.open("rb") as fh:
                    shutil.copyfileobj(fh, self.wfile)
                return

            self._send_json({"error": "Not found."}, HTTPStatus.NOT_FOUND)

        def _write_sse(self, event: dict) -> None:
            ev_type = event.get("type", "message")
            payload = f"event: {ev_type}\ndata: {json.dumps(event)}\n\n".encode("utf-8")
            self.wfile.write(payload)
            self.wfile.flush()

        def do_POST(self) -> None:  # noqa: N802
            try:
                raw_body = self._drain_body()
                if not self._check_token():
                    return
                parsed = urlparse(self.path)
                path = parsed.path

                if path == "/api/pick-folder":
                    chosen, canceled, err = _pick_folder_native()
                    if err:
                        self._send_json({"error": err}, HTTPStatus.BAD_REQUEST)
                    else:
                        self._send_json({"path": chosen, "canceled": canceled})
                    return

                if path == "/api/pick-file":
                    chosen, canceled, err = _pick_file_native()
                    if err:
                        self._send_json({"error": err}, HTTPStatus.BAD_REQUEST)
                    else:
                        self._send_json({"path": chosen, "canceled": canceled})
                    return

                if path == "/api/open-folder":
                    body = self._parse_json_bytes(raw_body)
                    if body is None:
                        return
                    raw_path = str(body.get("path", "")).strip()
                    target = Path(raw_path).expanduser()
                    if not raw_path or not target.is_dir() or not state.is_allowed_open_dir(target):
                        self._send_json({"error": "Directory not accessible."}, HTTPStatus.FORBIDDEN)
                        return
                    _open_folder_native(target)
                    self._send_json({"status": "ok"})
                    return

                if path == "/api/jobs":
                    body = self._parse_json_bytes(raw_body)
                    if body is None:
                        return
                    inputs = [str(x).strip() for x in body.get("inputs", []) if str(x).strip()]
                    if not inputs:
                        self._send_json({"error": "Please provide at least one URL or local audio file."}, HTTPStatus.BAD_REQUEST)
                        return

                    raw_out = str(body.get("output_dir", "")).strip() or "downloads"
                    output_dir = Path(raw_out).expanduser()
                    if not output_dir.is_absolute():
                        output_dir = state.base_dir / output_dir
                    try:
                        output_dir.mkdir(parents=True, exist_ok=True)
                    except OSError as exc:
                        self._send_json({"error": f"Cannot create save folder: {exc}"}, HTTPStatus.BAD_REQUEST)
                        return
                    state.allow_open_dir(output_dir)

                    use_local_script = bool(body.get("use_local_script"))
                    is_mp4 = bool(body.get("mp4"))
                    if use_local_script:
                        script_name = "download-mp4.py" if is_mp4 else "download.py"
                        script_path = _find_local_script(state.base_dir, script_name)
                        if not script_path:
                            self._send_json(
                                {"error": f"Local script '{script_name}' not found in workspace."},
                                HTTPStatus.BAD_REQUEST,
                            )
                            return
                        cli_args = _build_cli_args(body, output_dir, script_is_mp4=is_mp4)
                        cmd = [sys.executable, "-u", str(script_path), *cli_args]
                    else:
                        cli_args = _build_cli_args(body, output_dir, script_is_mp4=False)
                        cmd = [sys.executable, "-u", "-m", "stemrip", *cli_args]

                    job_id = secrets.token_urlsafe(10)
                    job = Job(job_id=job_id, cmd=cmd, output_dir=output_dir)
                    state.jobs[job_id] = job
                    thread = threading.Thread(target=_run_job_thread, args=(state, job), daemon=True)
                    thread.start()

                    self._send_json({"job_id": job_id, "output_dir": str(output_dir.resolve())})
                    return

                if path.startswith("/api/jobs/") and path.endswith("/cancel"):
                    parts = path.strip("/").split("/")
                    if len(parts) != 4:
                        self._send_json({"error": "Invalid cancel path."}, HTTPStatus.BAD_REQUEST)
                        return
                    job = state.jobs.get(parts[2])
                    if not job:
                        self._send_json({"error": "Job not found."}, HTTPStatus.NOT_FOUND)
                        return
                    job.canceled = True
                    if job.process and job.process.poll() is None:
                        job.process.terminate()
                    self._send_json({"status": "canceling"})
                    return

                self._send_json({"error": "Not found."}, HTTPStatus.NOT_FOUND)
            except Exception as exc:  # noqa: BLE001
                self._send_json({"error": f"Server error: {exc}"}, HTTPStatus.INTERNAL_SERVER_ERROR)

    return StemripHandler


def serve_web_ui(port: int = 8765, open_browser: bool = True) -> None:
    """Launch the local studio Web UI on 127.0.0.1."""
    cwd = Path.cwd()
    base_dir = cwd if os.access(cwd, os.W_OK) else Path.home()
    state = StemripWebState(base_dir=base_dir)
    handler_cls = _make_handler(state)

    # Pick requested port, or fall back to an available local port if busy
    try:
        server = ThreadingHTTPServer(("127.0.0.1", port), handler_cls)
    except OSError:
        server = ThreadingHTTPServer(("127.0.0.1", 0), handler_cls)

    actual_port = server.server_address[1]
    url = f"http://127.0.0.1:{actual_port}"

    print("=" * 60)
    print("              🎛️  stemrip Studio Web UI")
    print("=" * 60)
    print(f"🌐 Local URL: {url}")
    print("🔒 Bound to localhost only (127.0.0.1)")
    print("⏹️  Press Ctrl+C to stop the server.\n")

    if open_browser:
        threading.Timer(0.4, lambda: webbrowser.open(url)).start()

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n👋 Stopping stemrip Web UI.")
    finally:
        for job in list(state.jobs.values()):
            job.canceled = True
            if job.process and job.process.poll() is None:
                job.process.terminate()
        server.server_close()
