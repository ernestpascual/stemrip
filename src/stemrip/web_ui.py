"""Minimal pure-black studio HTML/CSS/JS frontend for `stemrip --ui`."""

UI_HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>stemrip</title>
  <style>
    :root {
      --bg: #000000;
      --surface: #0a0a0b;
      --surface-2: #121214;
      --surface-3: #1a1a1e;
      --border: #222226;
      --border-strong: #2e2e34;
      --text: #f4f4f5;
      --text-muted: #a1a1aa;
      --text-dim: #71717a;
      --teal: #14b8a6;
      --teal-hover: #0d9488;
      --teal-soft: rgba(20, 184, 166, 0.14);
      --teal-border: rgba(20, 184, 166, 0.55);
      --teal-text: #5eead4;
      --red: #ef4444;
      --red-soft: rgba(239, 68, 68, 0.12);
      --radius: 8px;
      --mono: 'SF Mono', ui-monospace, 'Cascadia Code', Menlo, Monaco, Consolas, monospace;
      --sans: -apple-system, BlinkMacSystemFont, 'SF Pro Text', 'Segoe UI', Inter, Helvetica, Arial, sans-serif;
    }

    * { box-sizing: border-box; margin: 0; padding: 0; }

    html, body {
      background: var(--bg);
      color: var(--text);
      font-family: var(--sans);
      min-height: 100vh;
      font-size: 14px;
      line-height: 1.5;
      -webkit-font-smoothing: antialiased;
    }

    .container {
      max-width: 880px;
      margin: 0 auto;
      padding: 36px 20px 72px;
    }

    /* Header */
    header {
      display: flex;
      align-items: center;
      justify-content: space-between;
      margin-bottom: 28px;
      padding-bottom: 16px;
      border-bottom: 1px solid var(--border);
    }

    .wordmark {
      display: flex;
      align-items: center;
      gap: 10px;
    }

    .wordmark-mark {
      width: 10px;
      height: 10px;
      border-radius: 2px;
      background: var(--teal);
      flex-shrink: 0;
    }

    .wordmark h1 {
      font-family: var(--mono);
      font-size: 20px;
      font-weight: 700;
      letter-spacing: -0.4px;
      color: var(--text);
    }

    /* Sections */
    .panel {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 20px;
      margin-bottom: 16px;
    }

    .panel-head {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      margin-bottom: 12px;
    }

    .panel-label {
      font-family: var(--mono);
      font-size: 11px;
      font-weight: 600;
      text-transform: uppercase;
      letter-spacing: 0.08em;
      color: var(--text-dim);
    }

    /* Inputs */
    textarea, input[type="text"], select {
      width: 100%;
      background: #000000;
      color: var(--text);
      border: 1px solid var(--border-strong);
      border-radius: 6px;
      padding: 10px 12px;
      font-family: var(--mono);
      font-size: 12.5px;
      outline: none;
      transition: border-color 0.12s ease;
    }

    textarea {
      min-height: 92px;
      resize: vertical;
      line-height: 1.55;
    }

    textarea:focus, input[type="text"]:focus, select:focus {
      border-color: var(--teal);
    }

    textarea::placeholder, input::placeholder {
      color: #52525b;
    }

    select {
      font-family: var(--sans);
      font-size: 13px;
      cursor: pointer;
    }

    /* Buttons */
    .btn {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 6px;
      border-radius: 6px;
      border: 1px solid var(--border-strong);
      background: var(--surface-2);
      color: var(--text);
      font-family: var(--sans);
      font-size: 13px;
      font-weight: 500;
      padding: 8px 13px;
      cursor: pointer;
      transition: background 0.12s ease, border-color 0.12s ease, color 0.12s ease;
      text-decoration: none;
      white-space: nowrap;
    }

    .btn:hover:not(:disabled) {
      background: var(--surface-3);
      border-color: #3f3f46;
    }

    .btn:disabled {
      opacity: 0.4;
      cursor: not-allowed;
    }

    .btn-sm {
      font-size: 12px;
      padding: 5px 10px;
    }

    .btn-primary {
      background: var(--teal);
      border-color: var(--teal);
      color: #000000;
      font-weight: 600;
      padding: 10px 20px;
      font-size: 13.5px;
    }

    .btn-primary:hover:not(:disabled) {
      background: var(--teal-hover);
      border-color: var(--teal-hover);
      color: #000000;
    }

    .btn-danger {
      background: var(--red-soft);
      border-color: rgba(239, 68, 68, 0.45);
      color: #fca5a5;
    }

    .btn-danger:hover:not(:disabled) {
      background: rgba(239, 68, 68, 0.22);
      border-color: var(--red);
    }

    /* Segmented controls */
    .seg-group {
      display: grid;
      grid-template-columns: repeat(2, 1fr);
      gap: 4px;
      background: #000000;
      padding: 4px;
      border-radius: 6px;
      border: 1px solid var(--border);
    }

    .seg-btn {
      background: transparent;
      border: 1px solid transparent;
      color: var(--text-muted);
      font-family: var(--sans);
      font-size: 13px;
      font-weight: 500;
      padding: 8px 12px;
      border-radius: 4px;
      cursor: pointer;
      transition: all 0.12s ease;
    }

    .seg-btn:hover {
      color: var(--text);
    }

    .seg-btn.active {
      background: var(--teal-soft);
      border-color: var(--teal-border);
      color: var(--teal-text);
      font-weight: 600;
    }

    /* Grids */
    .grid-2 {
      display: grid;
      grid-template-columns: repeat(2, 1fr);
      gap: 14px;
    }

    .grid-3 {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 12px;
    }

    @media (max-width: 700px) {
      .grid-2, .grid-3 { grid-template-columns: 1fr; }
    }

    .field label {
      display: block;
      font-size: 12px;
      font-weight: 500;
      color: var(--text-muted);
      margin-bottom: 6px;
    }

    /* Mode options */
    .chip-row {
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
    }

    .chip {
      background: #000000;
      border: 1px solid var(--border-strong);
      color: var(--text-muted);
      font-family: var(--sans);
      font-size: 12.5px;
      font-weight: 500;
      padding: 6px 11px;
      border-radius: 6px;
      cursor: pointer;
      transition: all 0.12s ease;
    }

    .chip:hover {
      border-color: #52525b;
      color: var(--text);
    }

    .chip.active {
      background: var(--teal-soft);
      border-color: var(--teal);
      color: var(--teal-text);
      font-weight: 600;
    }

    /* Switch */
    .toggle-row {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      padding: 12px 14px;
      background: #000000;
      border: 1px solid var(--border);
      border-radius: 6px;
      cursor: pointer;
      user-select: none;
      transition: border-color 0.12s ease;
    }

    .toggle-row.enabled {
      border-color: var(--teal-border);
    }

    .switch {
      position: relative;
      width: 38px;
      height: 20px;
      background: #27272a;
      border-radius: 999px;
      transition: background 0.15s ease;
      flex-shrink: 0;
    }

    .switch::after {
      content: "";
      position: absolute;
      top: 2px;
      left: 2px;
      width: 16px;
      height: 16px;
      border-radius: 50%;
      background: #e4e4e7;
      transition: transform 0.15s ease, background 0.15s ease;
    }

    .toggle-row.enabled .switch {
      background: var(--teal);
    }

    .toggle-row.enabled .switch::after {
      transform: translateX(18px);
      background: #000000;
    }

    .stems-panel {
      margin-top: 14px;
      padding-top: 14px;
      border-top: 1px solid var(--border);
      display: flex;
      flex-direction: column;
      gap: 14px;
    }

    .note-box {
      padding: 10px 12px;
      background: #000000;
      border: 1px solid var(--border);
      border-radius: 6px;
      font-size: 12px;
      color: var(--text-muted);
      line-height: 1.45;
    }

    .note-box code {
      font-family: var(--mono);
      color: var(--teal-text);
    }

    .hidden { display: none !important; }

    /* Run Bar + Local Script Option */
    .run-top {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      flex-wrap: wrap;
      margin-bottom: 12px;
    }

    .check-option {
      display: inline-flex;
      align-items: center;
      gap: 8px;
      font-size: 12.5px;
      color: var(--text-muted);
      cursor: pointer;
      user-select: none;
    }

    .check-option input[type="checkbox"] {
      width: 15px;
      height: 15px;
      accent-color: var(--teal);
      cursor: pointer;
    }

    .check-option code {
      font-family: var(--mono);
      font-size: 11.5px;
      color: var(--teal-text);
      background: var(--surface-2);
      border: 1px solid var(--border);
      padding: 1px 5px;
      border-radius: 4px;
    }

    .action-bar {
      display: flex;
      align-items: center;
      gap: 10px;
      flex-wrap: wrap;
    }

    .cmd-wrap {
      flex: 1;
      min-width: 240px;
      display: flex;
      align-items: center;
      gap: 6px;
      background: #000000;
      border: 1px solid var(--border);
      border-radius: 6px;
      padding: 4px 6px 4px 12px;
    }

    .cmd-preview {
      flex: 1;
      font-family: var(--mono);
      font-size: 12px;
      color: var(--teal-text);
      overflow-x: auto;
      white-space: nowrap;
      padding: 5px 0;
    }

    /* Live Console */
    .console-box {
      background: #000000;
      border: 1px solid var(--border);
      border-radius: 6px;
      padding: 12px 14px;
      font-family: var(--mono);
      font-size: 12px;
      line-height: 1.55;
      color: #d4d4d8;
      max-height: 280px;
      overflow-y: auto;
      white-space: pre-wrap;
      word-break: break-word;
    }

    .status-tag {
      font-family: var(--mono);
      font-size: 11px;
      font-weight: 600;
      padding: 2px 8px;
      border-radius: 4px;
      text-transform: uppercase;
      letter-spacing: 0.05em;
    }
    .status-running { background: var(--teal-soft); color: var(--teal-text); border: 1px solid var(--teal-border); }
    .status-done    { background: var(--teal-soft); color: var(--teal-text); border: 1px solid var(--teal); }
    .status-error   { background: var(--red-soft); color: #fca5a5; border: 1px solid rgba(239, 68, 68, 0.45); }

    /* Output Files & Audio Preview */
    .file-list {
      display: flex;
      flex-direction: column;
      gap: 8px;
      margin-top: 14px;
    }

    .file-item {
      background: #000000;
      border: 1px solid var(--border);
      border-radius: 6px;
      padding: 12px 14px;
      display: flex;
      flex-direction: column;
      gap: 8px;
    }

    .file-item-top {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
      flex-wrap: wrap;
    }

    .file-name {
      font-family: var(--mono);
      font-size: 12.5px;
      font-weight: 600;
      color: var(--text);
      word-break: break-all;
    }

    .file-meta {
      font-family: var(--mono);
      font-size: 11px;
      color: var(--text-dim);
      margin-top: 2px;
    }

    audio {
      width: 100%;
      height: 34px;
      filter: invert(0.92) hue-rotate(180deg);
    }

    /* Save Destination Modal */
    .modal-backdrop {
      position: fixed;
      inset: 0;
      background: rgba(0, 0, 0, 0.84);
      display: flex;
      align-items: center;
      justify-content: center;
      padding: 20px;
      z-index: 100;
    }

    .modal {
      width: 100%;
      max-width: 520px;
      background: var(--surface);
      border: 1px solid var(--border-strong);
      border-radius: var(--radius);
      padding: 22px;
    }

    .modal h2 {
      font-size: 16px;
      font-weight: 600;
      margin-bottom: 4px;
    }

    .modal p.sub {
      font-size: 13px;
      color: var(--text-muted);
      margin-bottom: 16px;
    }

    .path-row {
      display: flex;
      gap: 8px;
      margin-bottom: 12px;
    }

    .path-row input { flex: 1; }

    .modal-actions {
      display: flex;
      justify-content: flex-end;
      gap: 8px;
      margin-top: 20px;
      padding-top: 14px;
      border-top: 1px solid var(--border);
    }

    .hint {
      font-size: 12px;
      color: var(--text-dim);
      margin-top: 8px;
    }

    .error-banner {
      background: var(--red-soft);
      border: 1px solid rgba(239, 68, 68, 0.4);
      color: #fecaca;
      padding: 10px 12px;
      border-radius: 6px;
      font-size: 13px;
      margin-bottom: 14px;
    }
  </style>
</head>
<body>
  <div class="container">
    <header>
      <div class="wordmark">
        <span class="wordmark-mark" aria-hidden="true"></span>
        <h1>stemrip</h1>
      </div>
    </header>

    <div id="errorBanner" class="error-banner hidden"></div>

    <!-- Step 1: Links / Local Audio -->
    <section class="panel">
      <div class="panel-head">
        <span class="panel-label">Input</span>
        <div style="display:flex; gap:6px;">
          <button type="button" class="btn btn-sm" id="btnPickLocalFile">Browse local audio</button>
          <button type="button" class="btn btn-sm" id="btnClearUrls">Clear</button>
        </div>
      </div>
      <textarea
        id="urlsInput"
        placeholder="Paste YouTube URLs (one per line or comma-separated)&#10;https://www.youtube.com/watch?v=...&#10;&#10;Or pick a local .mp3 / .wav / .flac file to split into stems"
      ></textarea>
      <div style="display:flex; align-items:center; justify-content:space-between; gap:12px; flex-wrap:wrap; margin-top:10px;">
        <p class="hint" id="sanitizeHint" style="margin-top:0;">Supports single links, batches, playlists, or local audio file paths.</p>
        <label class="check-option" title="Automatically strip &amp;list=, &amp;index=, and &amp;start_radio= from video URLs">
          <input type="checkbox" id="sanitizeUrl" checked />
          <span>Sanitize links (strip <code>&amp;list=</code>)</span>
        </label>
      </div>
    </section>

    <!-- Step 2: Output & Flags -->
    <section class="panel">
      <div class="panel-head">
        <span class="panel-label">Options</span>
      </div>

      <div class="grid-2" style="margin-bottom: 14px;">
        <div class="field">
          <label>Format</label>
          <div class="seg-group">
            <button type="button" class="seg-btn active" data-mode="audio" id="modeAudio">MP3 (320 kbps)</button>
            <button type="button" class="seg-btn" data-mode="video" id="modeVideo">MP4 Video</button>
          </div>
        </div>

        <div class="field">
          <label for="playlistMode">Playlist</label>
          <select id="playlistMode">
            <option value="no" selected>Single song only (default — ignores &amp;list=)</option>
            <option value="yes">Entire playlist (--yes-playlist)</option>
          </select>
        </div>
      </div>

      <!-- Video Options -->
      <div id="videoOptions" class="hidden">
        <div class="grid-2">
          <div class="field">
            <label for="videoPreset">Resolution &amp; Codec</label>
            <select id="videoPreset">
              <option value="compatible">Best compatible — H.264 + AAC up to 1080p</option>
              <option value="best-res">Highest resolution — up to 4K (--best-res)</option>
              <option value="2160">Cap at 2160p (4K)</option>
              <option value="1440">Cap at 1440p</option>
              <option value="1080">Cap at 1080p</option>
              <option value="720">Cap at 720p</option>
              <option value="480">Cap at 480p</option>
            </select>
          </div>
          <div class="field">
            <label>Codec Info</label>
            <div class="note-box">
              Default H.264 + AAC plays natively in QuickTime, Finder, iOS, and Serato Video. Use <code>--best-res</code> for 1440p/4K (VP9/AV1).
            </div>
          </div>
        </div>
      </div>

      <!-- Stem Separation Options -->
      <div id="audioStemSection">
        <div class="toggle-row" id="stemsToggle" role="switch" aria-checked="false" tabindex="0">
          <div>
            <div style="font-size:13.5px; font-weight:600;">Stem separation <span style="color:var(--teal-text); font-family:var(--mono); font-size:12px;">--stems</span></div>
            <div style="font-size:12px; color:var(--text-muted); margin-top:2px;">Split vocals, drums, bass, melody, or acapella + instrumental via Demucs</div>
          </div>
          <div class="switch"></div>
        </div>

        <div id="stemsPanel" class="stems-panel hidden">
          <div class="field">
            <label>Split Mode</label>
            <div class="chip-row" id="stemModePills">
              <button type="button" class="chip active" data-stem-mode="4-stems">4 stems</button>
              <button type="button" class="chip" data-stem-mode="2-stems">2 stems (vocals + instrumental)</button>
              <button type="button" class="chip" data-stem-mode="only:vocals">Only vocals</button>
              <button type="button" class="chip" data-stem-mode="only:instrumental">Only instrumental</button>
              <button type="button" class="chip" data-stem-mode="only:drums">Only drums</button>
              <button type="button" class="chip" data-stem-mode="only:bass">Only bass</button>
              <button type="button" class="chip" data-stem-mode="only:melody">Only melody</button>
            </div>
          </div>

          <div class="grid-3">
            <div class="field">
              <label for="stemsModel">Model</label>
              <select id="stemsModel">
                <option value="htdemucs">htdemucs (4 stems, fast)</option>
                <option value="htdemucs_ft">htdemucs_ft (4 stems, fine-tuned)</option>
                <option value="htdemucs_6s">htdemucs_6s (6 stems: +guitar, +piano)</option>
              </select>
            </div>

            <div class="field">
              <label for="stemsFormat">Stem Format</label>
              <select id="stemsFormat">
                <option value="wav">WAV (lossless)</option>
                <option value="mp3">MP3 (320 kbps)</option>
                <option value="flac">FLAC (lossless)</option>
              </select>
            </div>

            <div class="field">
              <label for="stemsDevice">Device</label>
              <select id="stemsDevice">
                <option value="auto">Auto (Apple Silicon MPS / GPU)</option>
                <option value="mps">MPS (Apple Silicon)</option>
                <option value="cpu">CPU</option>
                <option value="cuda">CUDA (NVIDIA)</option>
              </select>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- Run Bar -->
    <section class="panel">
      <div class="run-top">
        <span class="panel-label">Command</span>
        <label class="check-option" id="localScriptWrap" title="Run via local repo script instead of global stemrip install">
          <input type="checkbox" id="useLocalScript" />
          <span>Run without global install (<code id="localScriptName">./download.py</code>)</span>
        </label>
      </div>
      <div class="action-bar">
        <div class="cmd-wrap">
          <div class="cmd-preview" id="cmdPreview">stemrip "URL"</div>
          <button type="button" class="btn btn-sm" id="btnCopyCmd">Copy</button>
        </div>
        <button type="button" class="btn btn-primary" id="btnReady">Ready — Choose Save Folder</button>
      </div>
    </section>

    <!-- Live Job Output -->
    <section class="panel hidden" id="jobCard">
      <div class="panel-head">
        <div style="display:flex; align-items:center; gap:10px;">
          <span class="panel-label">Output</span>
          <span id="jobStatus" class="status-tag status-running">Running</span>
        </div>
        <div style="display:flex; gap:6px;">
          <button type="button" class="btn btn-sm hidden" id="btnOpenFolder">Open folder</button>
          <button type="button" class="btn btn-sm btn-danger hidden" id="btnCancelJob">Cancel</button>
        </div>
      </div>
      <div class="console-box" id="consoleOutput"></div>
      <div id="outputFiles" class="file-list"></div>
    </section>
  </div>

  <!-- Save Location Modal -->
  <div id="saveModal" class="modal-backdrop hidden" role="dialog" aria-modal="true" aria-labelledby="saveModalTitle">
    <div class="modal">
      <h2 id="saveModalTitle">Where should this be saved?</h2>
      <p class="sub">Choose a destination folder before running.</p>

      <div class="field" style="margin-bottom: 12px;">
        <label for="saveDirInput">Destination folder</label>
        <div class="path-row">
          <input type="text" id="saveDirInput" placeholder="./downloads" />
          <button type="button" class="btn" id="btnBrowseFolder">Browse…</button>
        </div>
      </div>

      <div class="field">
        <label>Quick folders</label>
        <div class="chip-row" id="quickDirs"></div>
      </div>

      <div class="modal-actions">
        <button type="button" class="btn" id="btnModalCancel">Cancel</button>
        <button type="button" class="btn btn-primary" id="btnStartRip">Start</button>
      </div>
    </div>
  </div>

  <script>
    const TOKEN = "__TOKEN__";
    const state = {
      mode: "audio",
      stemsEnabled: false,
      stemMode: "4-stems",
      defaultSaveDir: "",
      hasLocalScripts: true,
      activeJobId: null,
      activeEventSource: null,
      activeSaveDir: null,
    };

    const $ = (id) => document.getElementById(id);

    function showError(msg) {
      const el = $("errorBanner");
      if (!msg) {
        el.classList.add("hidden");
        el.textContent = "";
        return;
      }
      el.textContent = msg;
      el.classList.remove("hidden");
    }

    function sanitizeYouTubeUrl(rawUrl) {
      try {
        const u = new URL(rawUrl);
        const host = u.hostname.toLowerCase();
        const ytHosts = new Set([
          "youtube.com",
          "www.youtube.com",
          "m.youtube.com",
          "music.youtube.com",
          "youtu.be",
          "www.youtu.be",
        ]);
        if (!ytHosts.has(host)) return rawUrl;
        const isVideo =
          u.searchParams.has("v") ||
          host.endsWith("youtu.be") ||
          /^\/(shorts|live|embed)\//.test(u.pathname);
        if (!isVideo) return rawUrl;
        let changed = false;
        for (const key of ["list", "index", "start_radio"]) {
          if (u.searchParams.has(key)) {
            u.searchParams.delete(key);
            changed = true;
          }
        }
        return changed ? u.toString() : rawUrl;
      } catch (_) {
        return rawUrl;
      }
    }

    function parseInputs() {
      const raw = $("urlsInput").value.trim();
      if (!raw) return [];
      return raw
        .split(/[\n,]+/)
        .map((s) => s.trim())
        .filter(Boolean);
    }

    function buildPayload(outputDir) {
      const videoPreset = $("videoPreset").value;
      const isVideo = state.mode === "video";
      let quality = null;
      let bestRes = false;
      if (isVideo) {
        if (videoPreset === "best-res") bestRes = true;
        else if (/^\d+$/.test(videoPreset)) quality = parseInt(videoPreset, 10);
      }

      let twoStems = false;
      let onlyStem = null;
      if (!isVideo && state.stemsEnabled) {
        if (state.stemMode === "2-stems") twoStems = true;
        else if (state.stemMode.startsWith("only:")) onlyStem = state.stemMode.slice(5);
      }

      const playlistMode = $("playlistMode").value;
      const sanitizeEnabled = $("sanitizeUrl").checked && playlistMode !== "yes";
      const rawInputs = parseInputs();
      const processedInputs = sanitizeEnabled
        ? rawInputs.map((u) => sanitizeYouTubeUrl(u))
        : rawInputs;

      return {
        inputs: processedInputs,
        raw_inputs: rawInputs,
        sanitize_url: sanitizeEnabled,
        output_dir: outputDir || $("saveDirInput").value.trim() || state.defaultSaveDir,
        use_local_script: $("useLocalScript").checked,
        mp4: isVideo,
        quality,
        best_res: bestRes,
        playlist_mode: playlistMode,
        stems: !isVideo && state.stemsEnabled,
        two_stems_vocal_inst: twoStems,
        only_stem: onlyStem,
        stems_model: $("stemsModel").value,
        stems_format: $("stemsFormat").value,
        stems_device: $("stemsDevice").value,
      };
    }

    function updatePreview() {
      const p = buildPayload();
      const scriptLabel = p.mp4 ? "./download-mp4.py" : "./download.py";
      $("localScriptName").textContent = scriptLabel;

      let strippedCount = 0;
      for (let i = 0; i < p.raw_inputs.length; i++) {
        if (p.inputs[i] !== p.raw_inputs[i]) strippedCount++;
      }
      const hintEl = $("sanitizeHint");
      if (strippedCount > 0) {
        hintEl.textContent = `Sanitized ${strippedCount} link${strippedCount > 1 ? "s" : ""} (removed &list=).`;
        hintEl.style.color = "var(--teal-text)";
      } else {
        hintEl.textContent = "Supports single links, batches, playlists, or local audio file paths.";
        hintEl.style.color = "";
      }

      const parts = [p.use_local_script ? scriptLabel : "stemrip"];
      if (p.mp4) {
        if (!p.use_local_script) parts.push("--mp4");
        if (p.best_res) parts.push("--best-res");
        if (p.quality) parts.push("-q", String(p.quality));
      } else if (p.stems) {
        if (p.two_stems_vocal_inst) parts.push("--2-stems");
        else if (p.only_stem) parts.push("--only", p.only_stem);
        else parts.push("--stems");
        if (p.stems_model !== "htdemucs") parts.push("--stems-model", p.stems_model);
        if (p.stems_format !== "wav") parts.push("--stems-format", p.stems_format);
        if (p.stems_device !== "auto") parts.push("--stems-device", p.stems_device);
      }
      if (p.playlist_mode === "yes") parts.push("--yes-playlist");
      else if (!$("sanitizeUrl").checked) parts.push("--no-sanitize-url");

      const sample = p.inputs.length ? p.inputs.map((u) => `"${u}"`).join(" ") : '"https://www.youtube.com/watch?v=..."';
      parts.push(sample);
      $("cmdPreview").textContent = parts.join(" ");
    }

    function setMode(mode) {
      state.mode = mode;
      $("modeAudio").classList.toggle("active", mode === "audio");
      $("modeVideo").classList.toggle("active", mode === "video");
      $("videoOptions").classList.toggle("hidden", mode !== "video");
      $("audioStemSection").classList.toggle("hidden", mode !== "audio");
      updatePreview();
    }

    function setStemsEnabled(enabled) {
      state.stemsEnabled = enabled;
      $("stemsToggle").classList.toggle("enabled", enabled);
      $("stemsToggle").setAttribute("aria-checked", String(enabled));
      $("stemsPanel").classList.toggle("hidden", !enabled);
      updatePreview();
    }

    $("modeAudio").addEventListener("click", () => setMode("audio"));
    $("modeVideo").addEventListener("click", () => setMode("video"));

    $("stemsToggle").addEventListener("click", () => setStemsEnabled(!state.stemsEnabled));
    $("stemsToggle").addEventListener("keydown", (e) => {
      if (e.key === "Enter" || e.key === " ") {
        e.preventDefault();
        setStemsEnabled(!state.stemsEnabled);
      }
    });

    $("stemModePills").addEventListener("click", (e) => {
      const btn = e.target.closest("[data-stem-mode]");
      if (!btn) return;
      state.stemMode = btn.dataset.stemMode;
      $("stemModePills").querySelectorAll(".chip").forEach((p) => p.classList.remove("active"));
      btn.classList.add("active");
      updatePreview();
    });

    $("playlistMode").addEventListener("change", () => {
      // Automatically turn off link sanitization when user explicitly chooses Entire playlist
      if ($("playlistMode").value === "yes") {
        $("sanitizeUrl").checked = false;
      } else {
        $("sanitizeUrl").checked = true;
      }
      updatePreview();
    });

    ["urlsInput", "videoPreset", "stemsModel", "stemsFormat", "stemsDevice", "useLocalScript", "sanitizeUrl"].forEach((id) => {
      $(id).addEventListener("input", updatePreview);
      $(id).addEventListener("change", updatePreview);
    });

    $("btnClearUrls").addEventListener("click", () => {
      $("urlsInput").value = "";
      updatePreview();
      $("urlsInput").focus();
    });

    $("btnCopyCmd").addEventListener("click", async () => {
      try {
        await navigator.clipboard.writeText($("cmdPreview").textContent);
        const btn = $("btnCopyCmd");
        btn.textContent = "Copied";
        setTimeout(() => { btn.textContent = "Copy"; }, 1400);
      } catch (_) {}
    });

    async function apiPost(url, body = {}) {
      const res = await fetch(url, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-Stemrip-Token": TOKEN,
        },
        body: JSON.stringify(body),
      });
      const text = await res.text();
      let data = {};
      if (text) {
        try {
          data = JSON.parse(text);
        } catch (_) {
          throw new Error(`Unexpected response from server (HTTP ${res.status}). Try refreshing the page.`);
        }
      }
      if (!res.ok) throw new Error(data.error || `Request failed (${res.status})`);
      return data;
    }

    $("btnPickLocalFile").addEventListener("click", async () => {
      showError("");
      try {
        const res = await apiPost("/api/pick-file");
        if (res.path) {
          const cur = $("urlsInput").value.trim();
          $("urlsInput").value = cur ? `${cur}\n${res.path}` : res.path;
          setMode("audio");
          setStemsEnabled(true);
          updatePreview();
        }
      } catch (err) {
        showError(err.message);
      }
    });

    function openSaveModal() {
      showError("");
      const inputs = parseInputs();
      if (!inputs.length) {
        showError("Paste at least one YouTube link or pick a local audio file first.");
        $("urlsInput").focus();
        return;
      }
      if (!$("saveDirInput").value.trim()) {
        $("saveDirInput").value = state.defaultSaveDir;
      }
      $("saveModal").classList.remove("hidden");
      $("saveDirInput").focus();
    }

    function closeSaveModal() {
      $("saveModal").classList.add("hidden");
    }

    $("btnReady").addEventListener("click", openSaveModal);
    $("btnModalCancel").addEventListener("click", closeSaveModal);
    $("saveModal").addEventListener("click", (e) => {
      if (e.target === $("saveModal")) closeSaveModal();
    });
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape" && !$("saveModal").classList.contains("hidden")) {
        closeSaveModal();
      }
    });

    $("btnBrowseFolder").addEventListener("click", async () => {
      try {
        const res = await apiPost("/api/pick-folder");
        if (res.path) {
          $("saveDirInput").value = res.path;
        }
      } catch (err) {
        showError(err.message);
      }
    });

    $("btnStartRip").addEventListener("click", async () => {
      const saveDir = $("saveDirInput").value.trim();
      if (!saveDir) {
        showError("Please enter or choose a save folder.");
        return;
      }
      closeSaveModal();
      await startJob(saveDir);
    });

    async function startJob(saveDir) {
      showError("");
      if (state.activeEventSource) {
        state.activeEventSource.close();
        state.activeEventSource = null;
      }

      const payload = buildPayload(saveDir);
      state.activeSaveDir = saveDir;

      $("jobCard").classList.remove("hidden");
      $("consoleOutput").textContent = "Starting...\n";
      $("outputFiles").innerHTML = "";
      $("jobStatus").className = "status-tag status-running";
      $("jobStatus").textContent = "Running";
      $("btnCancelJob").classList.remove("hidden");
      $("btnOpenFolder").classList.add("hidden");
      $("btnReady").disabled = true;

      try {
        const job = await apiPost("/api/jobs", payload);
        state.activeJobId = job.job_id;
        streamJob(job.job_id);
      } catch (err) {
        $("jobStatus").className = "status-tag status-error";
        $("jobStatus").textContent = "Error";
        $("consoleOutput").textContent = `Error: ${err.message}\n`;
        $("btnCancelJob").classList.add("hidden");
        $("btnReady").disabled = false;
      }
    }

    function streamJob(jobId) {
      const consoleEl = $("consoleOutput");
      const lines = [];
      const es = new EventSource(`/api/jobs/${jobId}/stream`);
      state.activeEventSource = es;

      es.addEventListener("log", (ev) => {
        const msg = JSON.parse(ev.data);
        if (msg.replace && lines.length > 0) {
          lines[lines.length - 1] = msg.text;
        } else {
          lines.push(msg.text);
        }
        consoleEl.textContent = lines.join("\n");
        consoleEl.scrollTop = consoleEl.scrollHeight;
      });

      es.addEventListener("done", (ev) => {
        es.close();
        state.activeEventSource = null;
        state.activeJobId = null;
        const result = JSON.parse(ev.data);
        $("btnCancelJob").classList.add("hidden");
        $("btnReady").disabled = false;

        if (result.status === "ok") {
          $("jobStatus").className = "status-tag status-done";
          $("jobStatus").textContent = "Done";
          if (result.open_dir) {
            state.activeSaveDir = result.open_dir;
            $("btnOpenFolder").classList.remove("hidden");
          }
          renderFiles(result.files || []);
        } else {
          $("jobStatus").className = "status-tag status-error";
          $("jobStatus").textContent = result.status === "canceled" ? "Canceled" : "Failed";
        }
      });

      es.onerror = () => {
        if (es.readyState === EventSource.CLOSED) return;
      };
    }

    function renderFiles(files) {
      const container = $("outputFiles");
      container.innerHTML = "";
      if (!files.length) return;

      for (const f of files) {
        const item = document.createElement("div");
        item.className = "file-item";

        const top = document.createElement("div");
        top.className = "file-item-top";

        const info = document.createElement("div");
        const nameEl = document.createElement("div");
        nameEl.className = "file-name";
        nameEl.textContent = f.rel_path || f.name;
        const metaEl = document.createElement("div");
        metaEl.className = "file-meta";
        metaEl.textContent = `${f.size_mb} MB · ${f.ext.toUpperCase()}`;
        info.appendChild(nameEl);
        info.appendChild(metaEl);

        const actions = document.createElement("div");
        actions.style.display = "flex";
        actions.style.gap = "6px";
        const dl = document.createElement("a");
        dl.className = "btn btn-sm";
        dl.href = `/api/file/${f.id}?download=1`;
        dl.download = f.name;
        dl.textContent = "Save copy";
        actions.appendChild(dl);

        top.appendChild(info);
        top.appendChild(actions);
        item.appendChild(top);

        if (f.is_audio) {
          const audio = document.createElement("audio");
          audio.controls = true;
          audio.preload = "none";
          audio.src = `/api/file/${f.id}`;
          item.appendChild(audio);
        }

        container.appendChild(item);
      }
    }

    $("btnCancelJob").addEventListener("click", async () => {
      if (!state.activeJobId) return;
      try {
        await apiPost(`/api/jobs/${state.activeJobId}/cancel`);
      } catch (err) {
        showError(err.message);
      }
    });

    $("btnOpenFolder").addEventListener("click", async () => {
      if (!state.activeSaveDir) return;
      try {
        await apiPost("/api/open-folder", { path: state.activeSaveDir });
      } catch (err) {
        showError(err.message);
      }
    });

    async function init() {
      try {
        const res = await fetch("/api/info");
        const info = await res.json();
        state.defaultSaveDir = info.default_output_dir;
        state.hasLocalScripts = Boolean(info.has_local_scripts);
        $("saveDirInput").value = info.default_output_dir;

        // Default to local script mode when launched from a repo without global stemrip on PATH
        if (info.has_local_scripts && !info.has_global_stemrip) {
          $("useLocalScript").checked = true;
        }
        if (!info.has_local_scripts) {
          $("useLocalScript").checked = false;
          $("useLocalScript").disabled = true;
          $("localScriptWrap").style.opacity = "0.45";
          $("localScriptWrap").title = "download.py not found in current workspace";
        }

        const quick = $("quickDirs");
        quick.innerHTML = "";
        for (const preset of info.quick_dirs || []) {
          const btn = document.createElement("button");
          btn.type = "button";
          btn.className = "chip";
          btn.textContent = preset.label;
          btn.title = preset.path;
          btn.addEventListener("click", () => {
            $("saveDirInput").value = preset.path;
          });
          quick.appendChild(btn);
        }
      } catch (err) {
        showError("Could not load stemrip server info.");
      }
      updatePreview();
    }

    init();
  </script>
</body>
</html>
"""
