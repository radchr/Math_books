# Alternative 16:9 Long-Form Video Pipeline (Python Brain + Remotion JS Engine)

This pipeline is an **alternative to the main 9:16 Manim vertical shorts pipeline**, designed for **long-form 16:9 (`1920×1080`, `30 fps`) anthology and explainer videos** (e.g., *"12 Theorems That Sound Like a Lie"*, *"5 NBA Math Paradoxes"*, 5–15+ minutes).

It combines the rendering speed, React/SVG/KaTeX ergonomics, and live browser preview of **Remotion (JS/TS)** with all scientific, audio, and provenance guarantees of **`Math_books` (Python)**.

---

## When to Use Which Pipeline

| Criterion | Main Pipeline (Manim 9:16) | Alternative Pipeline (Remotion JS 16:9) |
|---|---|---|
| **Format & Aspect Ratio** | `9:16` vertical (`1080×1920`) — Shorts / Reels / TikTok | `16:9` widescreen (`1920×1080`) — YouTube Long-Form |
| **Typical Length** | 20–70 seconds (single concept / hook) | 1–20 minutes (multi-chapter anthologies / deep dives) |
| **Rendering Engine** | Manim (`pdflatex` + Cairo/OpenGL) | Remotion (`renderer-js/`, React + TypeScript + SVG + KaTeX) |
| **Live Preview** | Draft render `--draft` (`540×960`) | Live browser scrubbable studio (`cd renderer-js && npm run studio`) + `--draft` (`960×540`) |
| **Scientific & Audio QA** | Mandatory `content_review.py` (SymPy) + Gemini TTS + `faster-whisper` ASR | **Identical mandatory gates** (SymPy review + Gemini TTS + `faster-whisper` ASR + word timestamps) |
| **Spec Location** | `content/lessons/<topic>.json` (or legacy Python scene) | `content/longform/<id>.json` |
| **CLI Namespace** | `uv run math-books <review\|tts\|verify-audio\|build\|verify>` | `uv run math-books longform <list\|review\|tts\|verify-audio\|bundle\|build>` |

---

## Architecture Overview

```
content/longform/<id>.json          (Declarative anthology: chapters, formulas, visuals, bg music)
        │
        ▼  [1] SymPy & Pedagogical Gate (mandatory)
content_reviews/<id>.json           (math-books longform review <id> -> ok: true)
        │
        ▼  [2] TTS Synthesis + Local ASR QA (per chapter, cached)
videos/video_<id>/<lang>/audio/     (Gemini TTS -> faster-whisper QA -> word timestamps + manifest.json)
        │
        ▼  [3] Timeline Export + YouTube Chapters
videos/video_<id>/<lang>/bundle.json + youtube_chapters.txt
        │
        ▼  [4] Remotion JS 16:9 Silent Render + Audio/Music Mux + Verification
renderer-js/ (React + SVG + KaTeX)  ->  <id>_16x9.mp4 + <id>_16x9.build.json + preview_frames/*.png
```

### Core Files
- **Python Orchestration:** [`src/math_books/longform.py`](../src/math_books/longform.py)
- **CLI Entrypoint:** [`src/math_books/cli.py`](../src/math_books/cli.py) (`math-books longform ...`)
- **JS/TS Renderer:** [`renderer-js/`](../renderer-js/)
  - `src/AksiomaCinema.tsx` — **default** 16:9 dark-editorial cinema composition (obsidian canvas `#030508`, drifting hairline grid & dust, full-bleed glowing generative SVG math canvases `golden_phyllotaxis` with exact golden-spiral growth factor $b = \frac{2\ln\varphi}{\pi}$, `fourier_epicycles`, `koch_crystal`, unlimited Roman chapter numerals via `toRoman()`, plus seamless support for all `MathVisuals` templates, serif museum titles, borderless glowing KaTeX equations, and minimal Whisper word-synced cinema subtitles).
  - `src/HybridExplainer16x9.tsx` — **Hybrid 2.0 16:9 visual explainer** (`"composition": "HybridExplainer16x9"`, `"visual": {"template": "hybrid_media"}`): combines Spider-Verse/Vox cel-shaded comic illustrations (`renderer-js/public/hybrid_demo/*.jpg`) and Blender EEVEE 3D B-roll clips (`assets/blender/broll_arc_9x16.py`) on the left visual stage with a modern dark-editorial frosted-glass HUD (giant glowing stats, stat-comparison cards, floating KaTeX, broadcast top bar, kinetic yellow highlight-pill Whisper word-synced subtitles). Reference spec: [`content/longform/every_basketball_shot_physics.json`](../content/longform/every_basketball_shot_physics.json).
  - `src/HybridShortDemo.tsx` — 9:16 vertical Hybrid 2.0 prototype combining comic illustrations, Blender 3D B-roll, and kinetic editorial typography.
  - `src/tifo/` — **Tifo Football-style 2.5D Isometric Tactical Engine** (`TifoPitch.tsx`, `PlayerSprite.tsx`, `iso.ts`, `types.ts`, `invertedFullbackScenario.ts`, registered as `TifoTacticsDemo`): procedural isometric stadium (`105×68 m`), live `d3-delaunay` Voronoi pitch-control diagrams, `roughjs` hand-drawn dashed passing lanes & tactical zones (6-fps line boil), spotlight dimming masks, and 25-fps editorial cutout player sprites.
  - `src/AnthologyVideo.tsx` — optional card-based 16:9 composition (selectable via `"composition": "AnthologyVideo"` in the JSON spec; validated against `SUPPORTED_JS_COMPOSITIONS` in `load_longform()`).
  - `src/components/MathVisuals.tsx` — localized (`uk`/`ru`/`en` via `language` prop and `VISUAL_STRINGS`) animated SVG visual templates (`number_line_limit`, `gabriel_horn`, `hilbert_curve`, `proof_steps`, `compare_bars`, `parabola_hangtime`, `timeline_cards`).
  - `src/components/FormulaBox.tsx` — KaTeX LaTeX formula renderer.
  - `src/Root.tsx` — Remotion composition registration (`AksiomaCinema`, `HybridExplainer16x9`, `AnthologyVideo`, `HybridShortDemo`, `TifoTacticsDemo`) with dynamic `calculateMetadata` driven by `bundle.json`.
- **3D Physics Arena Prototype (Godot 4):** [`godot_soccer_demo/`](../godot_soccer_demo/) — standalone Godot 4 (`4.7+`) Vulkan Movie Maker (`--write-movie ... --fixed-fps 60`) 3D soccer simulation in AI Warehouse style (`RigidBody3D` cube players + ball, bleachers, diegetic wall scoreboards), ready for future `godot-rl` integration.
- **Pilot Examples:** [`content/longform/math_paradoxes_pilot.json`](../content/longform/math_paradoxes_pilot.json), [`content/longform/every_basketball_shot_physics.json`](../content/longform/every_basketball_shot_physics.json) & corresponding dossiers in `content_reviews/`.
- **Tests:** [`tests/test_longform.py`](../tests/test_longform.py)

---

## Prerequisites & Setup

1. **Python environment** (same as main pipeline): `uv sync`, `ffmpeg`/`ffprobe`, `GEMINI_API_KEY` in `.env`.
2. **Node.js & JS renderer dependencies** (one-time):
   ```bash
   cd renderer-js
   npm install
   npx tsc --noEmit
   ```
3. **Headless Browser Detection:**
   - `build_longform_video()` automatically detects a system Chromium/Chrome executable (`REMOTION_BROWSER_EXECUTABLE` env var, or `google-chrome-stable`, `google-chrome`, `chromium`, `chromium-browser` in `PATH`) and passes `--browser-executable=...` to Remotion.
   - If no system browser is found, Remotion falls back to downloading Chrome Headless Shell.

---

## Declarative Anthology Schema (`content/longform/<id>.json`)

```json
{
  "id": "math_paradoxes_pilot",
  "language": "ru",
  "title": "3 теоремы, которые звучат как ложь",
  "subtitle": "Математически проверено в SymPy",
  "fps": 30,
  "width": 1920,
  "height": 1080,
  "intro_s": 2.5,
  "chapter_card_s": 1.8,
  "gap_s": 0.4,
  "outro_s": 1.5,
  "bg_music_track": "calm_science",
  "bg_music_gain_db": -18.0,
  "chapters": [
    {
      "id": "01_zero_nine",
      "badge": "АНАЛИЗ",
      "title": "0.(9) строго равно 1",
      "subtitle": "Между ними нет ни одного числа",
      "formula": "0.999\\ldots = \\sum_{k=1}^{\\infty} \\frac{9}{10^k} = \\frac{0.9}{1 - 0.1} = 1",
      "takeaway": "Бесконечная дробь 0.(9) не просто близка к единице — это точно то же самое вещественное число!",
      "visual": {
        "template": "number_line_limit"
      },
      "text": "Кажется, что бесконечная дробь всегда чуть меньше единицы..."
    }
  ]
}
```

### Supported `visual.template` Values
Defined in `SUPPORTED_JS_VISUALS` (`src/math_books/longform.py`):
- **Hybrid 2.0 visual explainer (`HybridExplainer16x9.tsx`):**
  - `hybrid_media` — comic illustration (`image`) or Blender 3D video (`video`) on the left stage with `accent`, `heroStat`, `heroLabel`, `cards: [{ label, value, color }]` on the right modern editorial HUD (`content/longform/every_basketball_shot_physics.json`).
- **Full-bleed cinema canvases (`AksiomaCinema.tsx`):**
  - `golden_phyllotaxis` — blooming Vogel phyllotaxis spiral + exact logarithmic golden spiral ($r(\theta+\pi/2)=\varphi\,r(\theta)$).
  - `fourier_epicycles` — rotating harmonic epicycle chain tracing a glowing curve.
  - `koch_crystal` — progressive Koch snowflake fractal iterations with glowing vertices.
- **Localized 16:9 diagram templates (`MathVisuals.tsx`, `uk`/`ru`/`en`):**
  - `number_line_limit` — animated point approaching 1 on the number line with live decimal & gap pills.
  - `gabriel_horn` — 3D-style SVG funnel of revolution (`y = 1/x`, `x >= 1`) with finite volume vs infinite area badges.
  - `hilbert_curve` — animated space-filling Hilbert curve stepping through orders `n = 1..4`.
  - `proof_steps` — progressive step-by-step cards (`visual.params.steps: string[]`).
  - `compare_bars` — animated horizontal comparison bars (`visual.params: { title, bars: [{ label, value, unit?, color? }] }`).
  - `parabola_hangtime` — animated parabolic trajectory highlighting the upper 25% height = 50% hangtime zone (`visual.params.title`).
  - `timeline_cards` — progressive horizontal milestone timeline (`visual.params.items: [{ label, detail }]`).

---

## Scaling to 20-Minute Horizontal Videos (`max_duration_s: 1200`)

The pipeline is engineered to scale reliably up to **20 minutes (`1200 s` / `36,000` frames @ 30 fps)** without hitting TTS drift, ASR timeouts, or monolithic render crashes:

1. **Multi-Beat Chapters (`beats`):**
   - For 1–2 minute chapters, split each chapter into 3–5 **15–30 second beats** using `"beats": [...]` instead of a single `"text"` field:
     ```json
     {
       "id": "01_parabola",
       "badge": "PHYSICS",
       "title": "Why Jordan Looks Like He Floats",
       "beats": [
         {
           "id": "hook",
           "subtitle": "The hangtime illusion",
           "formula": "h(t) = v_0 t - \\frac{1}{2} g t^2",
           "takeaway": "Gravity never pauses — the parabola simply slows near its peak.",
           "visual": { "template": "parabola_hangtime" },
           "text": "Watch Jordan rise toward the rim..."
         },
         {
           "id": "numbers",
           "subtitle": "Top 25% of height = 50% of time",
           "formula": "\\Delta t_{\\text{top}} = \\frac{1}{2} T_{\\text{total}}",
           "takeaway": "Half the entire jump is spent in the top quarter of height!",
           "visual": { "template": "compare_bars", "params": { "title": "Time in Air", "bars": [{ "label": "Top 25% height", "value": 50, "unit": "%" }, { "label": "Bottom 75% height", "value": 50, "unit": "%" }] } },
           "text": "Here is the math surprise..."
         }
       ]
     }
     ```
   - Each beat is synthesized and ASR-verified as an independent clip (`01_parabola__hook`, `01_parabola__numbers`) with exact Whisper word timestamps, and smoothly swaps visuals/formulas/takeaways inside the chapter.
   - Simple single-`"text"` chapters remain 100% backward-compatible.
2. **Zero-Drift Cumulative Frame Sync & Resumable Per-Chapter Cache (`segments/`):**
   - `export_longform_bundle()` derives every chapter and beat boundary from cumulative audio seconds (`round(cumulative_s * fps)`), bounding A/V sync error to **≤ 0.5 frame (~16.7 ms)** across 20-minute multi-beat builds and keeping `youtube_chapters.txt` aligned with rendered frames.
   - `build_longform_video()` holds a build lock (`audio_lock(vdir)`), partitions `[0 .. totalFrames-1]` into contiguous chunks (`00_intro`, each chapter `<chapter_id>`, `99_outro`), and caches each rendered H.264 chunk in `videos/video_<id>/<lang>/segments/` keyed by `(chapter_payload, composition, width, height, fps, renderer_src_sha256)`.
   - If a 20-minute build is interrupted or you edit 1 chapter out of 12, re-running `math-books longform build <id>` **reuses all unchanged cached chunks**, prunes obsolete `*.mp4` chunks automatically, and stitches everything losslessly in `<1s` via `ffmpeg -f concat -c copy`.
3. **Single-Chapter Fast Iteration (`--chapter`):**
   - Render/preview a single chapter in seconds:
     ```bash
     uv run math-books longform build <id> --chapter 01_parabola --draft
     ```

---

## End-to-End CLI Workflow

```bash
# 1. List all long-form anthologies and review statuses
uv run math-books longform list

# 2. Initialize & validate SymPy + pedagogical review dossier (MANDATORY)
uv run math-books longform review <id> --init
# Fill claims, sources, SymPy math_checks, limitations, and reviews in content_reviews/<id>.json
uv run math-books longform review <id>

# 3. Synthesize chapter narration (Gemini TTS + automatic faster-whisper ASR QA)
uv run math-books longform tts <id>
uv run math-books longform verify-audio <id>

# 4. (Optional) Export bundle.json & youtube_chapters.txt without rendering
uv run math-books longform bundle <id>

# 5. Fast 540p draft render (resumable per-chapter chunks; does not overwrite production MP4)
uv run math-books longform build <id> --draft

# 5b. Fast single-chapter preview while iterating on a 10-20 min video
uv run math-books longform build <id> --chapter 01_zero_nine --draft

# 6. Full 1920x1080 production render (up to 20 min, resumable cache) + audio/music mux + verification
uv run math-books longform build <id> --concurrency 4
```

### Live Interactive Browser Preview (Remotion Studio)
```bash
cd renderer-js
npm run studio
```

---

## Generated Outputs (`videos/video_<id>/<lang>/`)

- `<id>_16x9.mp4` — final muxed `1920×1080` `30 fps` H.264/AAC video with `+faststart` (or `<id>_draft.mp4` for `--draft`).
- `<id>_16x9.build.json` — provenance receipt (`engine: "remotion-js-chunked"`, `bundle_sha256`, `editorial_dossier_sha256`, `video_sha256`, segment cache stats, background music SHA-256 & gain).
- `bundle.json` — verified timeline, chapter metadata, and exact Whisper word timestamps consumed by Remotion.
- `youtube_chapters.txt` — ready-to-paste YouTube description timestamps (`00:00 ...`, `00:22 ...`).
- `preview_frames/<chapter_id>_mid.png` — extracted 16:9 keyframes for visual QA.
- `audio/` — immutable chapter WAV clips (`clips/`), `manifest.json`, and local ASR QA receipts (`qa/`).
