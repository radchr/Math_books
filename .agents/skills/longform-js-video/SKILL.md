---
name: longform-js-video
description: >-
  Alternative 16:9 widescreen long-form anthology video pipeline using the Remotion JS/TS engine
  (renderer-js/) paired with Math_books Python scientific & audio gates (SymPy content_review,
  Gemini TTS, faster-whisper ASR QA + word timestamps, quiet background music, and YouTube
  chapters). Use whenever the user asks for a long-form 16:9 YouTube video, a multi-chapter
  anthology ("12 теорем...", "5 парадоксів..."), or explicitly requests the JS/Remotion engine.
---

# Long-Form 16:9 Anthology Video Skill (Python Brain + Remotion JS)

Use this skill as the **alternative to the main 9:16 Manim vertical shorts pipeline** (`stem-basketball-video`) whenever building **16:9 widescreen (`1920×1080`, `30 fps`) multi-chapter YouTube videos** or when the user asks for the **Remotion JS/TS renderer**.

Full architecture & schema reference: [docs/longform-js-pipeline.md](../../../docs/longform-js-pipeline.md).

---

## Pipeline Invariants (Never Skip)

1. **All Math_books quality gates remain mandatory:**
   - Every anthology must pass `uv run math-books longform review <id>` (`ok: true`) with exact SymPy `math_checks` (`sympy_identity`, `sympy_solve`, `sympy_formula_eval`) and an `anti-slop-review` audit before TTS or rendering.
   - Never fabricate approvals, never copy old verdicts onto changed scripts/chapters, and record AI reviewers with `"reviewer_type": "ai"`.
2. **TTS & Local ASR QA:**
   - Every chapter is synthesized via Gemini TTS (`uv run math-books longform tts <id>`) and verified by local `faster-whisper` (`voiceover_qa.py`).
   - Follow stress/pronunciation rules: write numbers in natural spoken words, use `ё` in Russian scripts, avoid raw LaTeX/abbreviations in `text`, and keep `formula` strictly in KaTeX-compatible LaTeX.
   - Never modify immutable clips under `videos/video_<id>/<lang>/audio/clips/` in place.
3. **Remotion JS/TS Type Safety, Localization & Math Fidelity:**
   - **Never hardcode single-language (e.g., Russian) UI labels inside SVG components.** All static labels in `MathVisuals.tsx` and `AksiomaCinema.tsx` must come from localized dictionaries (`VISUAL_STRINGS[language]`, `CINEMA_UI[language]`) driven by the `language` prop (`uk` / `ru` / `en`).
   - **Use exact mathematical constants in procedural visuals** (e.g., golden spiral growth factor $b = \frac{2\ln\varphi}{\pi}$ rather than approximate magic numbers).
   - Register any new visual template in `SUPPORTED_JS_VISUALS` and any new composition in `SUPPORTED_JS_COMPOSITIONS` ([longform.py](../../../src/math_books/longform.py)).
   - After any edit to `renderer-js/src/`, run `just check-js` (`cd renderer-js && npx tsc --noEmit`) — this check is also enforced in CI (`.github/workflows/ci.yml`).
   - Always inspect every extracted preview frame (`videos/video_<id>/<lang>/preview_frames/<chapter_id>_mid.png` or `preview_frames_draft/`) with `read_file` to verify: (1) zero text/badge overflow, (2) crisp KaTeX rendering, (3) live Whisper word-synced subtitles, (4) clean 16:9 visual hierarchy and matching language labels.

---

## Step-by-Step Production Runbook

### Step 1: Author the Declarative Anthology Spec
Create `content/longform/<id>.json` (see [math_paradoxes_pilot.json](../../../content/longform/math_paradoxes_pilot.json) as reference):
- Set `"id"`, `"language"` (`"uk" | "ru" | "en"`), `"title"`, `"subtitle"`, timing (`intro_s`, `chapter_card_s`, `beat_gap_s`, `gap_s`, `outro_s`, `max_duration_s` up to `1200`s = 20 min), and optional quiet background music (`"bg_music_track": "calm_science"`, `"bg_music_gain_db": -18.0`).
- Each chapter in `"chapters"` supports **either** single-beat (`"text": "..."`) **or** multi-beat mode for 5–20 minute videos (`"beats": [{"id": "b1", "text": "...", "subtitle": "...", "formula": "...", "takeaway": "...", "visual": {...}}, ...]`). Keep each beat to ~15–30 seconds (~35–75 words) for crisp TTS prosody, reliable Whisper ASR QA, and frequent visual changes.
- Default visual style is **`AksiomaCinema`** ([AksiomaCinema.tsx](../../../renderer-js/src/AksiomaCinema.tsx)): full-bleed dark-editorial obsidian cinema (`#030508`), serif museum typography, borderless glowing KaTeX formulas, and minimal cinema subtitles (supports `golden_phyllotaxis`, `fourier_epicycles`, `koch_crystal`, plus all `MathVisuals` templates).
- **Hybrid 2.0 style (`HybridExplainer16x9`):** set `"composition": "HybridExplainer16x9"` and `"visual": {"template": "hybrid_media", "params": { ... }}` ([HybridExplainer16x9.tsx](../../../renderer-js/src/HybridExplainer16x9.tsx)) for *HiddenUntilViral*-style explainers combining Spider-Verse/Vox comic illustrations (`renderer-js/public/...`), Blender EEVEE 3D B-roll clips, frosted-glass HUD stat cards, floating KaTeX, and kinetic yellow highlight-pill Whisper subtitles (reference: [every_basketball_shot_physics.json](../../../content/longform/every_basketball_shot_physics.json)).
- **Tifo Football isometric tactical style (`renderer-js/src/tifo/`):** standalone 2.5D isometric sports pitch engine (`TifoBoard` / `TifoTacticsDemo`) with live `d3-delaunay` Voronoi space-control cells, `roughjs` sketchy tactical zones/arrows (6-fps boil), spotlight dimming masks, and 25-fps cutout player sprites. Render directly via `cd renderer-js && npx remotion render src/index.ts TifoTacticsDemo <out.mp4> --browser-executable=$(which google-chrome-stable) --codec=h264 --crf=18`.
- Set `"composition": "AnthologyVideo"` only if a card-based UI layout is explicitly requested.
- Available animated 16:9 SVG templates: `hybrid_media` (`HybridExplainer16x9.tsx`), `golden_phyllotaxis`, `fourier_epicycles`, `koch_crystal` (`AksiomaCinema.tsx`), plus `number_line_limit`, `gabriel_horn`, `hilbert_curve`, `proof_steps`, `compare_bars`, `parabola_hangtime`, `timeline_cards` ([MathVisuals.tsx](../../../renderer-js/src/components/MathVisuals.tsx)). To add a new template, implement it in the composition or `MathVisuals.tsx`, register it in `SUPPORTED_JS_VISUALS` ([longform.py](../../../src/math_books/longform.py)), and run `cd renderer-js && npx tsc --noEmit`.

### Step 2: Mandatory Scientific & Pedagogical Review Gate
```bash
uv run math-books longform review <id> --init
```
1. Perform an `anti-slop-review` audit on all chapters (verify claims, assumptions, limitations, and exact math).
2. Populate `content_reviews/<id>.json` (or `content_reviews/<lang>/<id>.json` for non-`ru` languages) with SymPy `math_checks`, verified `sources`, `pedagogy.limitations`, and `reviews` bound to the current `dossier_sha256`.
3. Validate:
   ```bash
   uv run math-books longform review <id>
   ```
   Require `"ok": true` before proceeding.

### Step 3: Synthesize & Verify Chapter Audio
```bash
uv run math-books longform tts <id>
uv run math-books longform verify-audio <id>
```
- Require `"ok": true` for all clips. If Whisper flags a homophone or number mismatch on a chapter, clarify the spoken phrasing in `content/longform/<id>.json`, update the review dossier hashes (`script_sha256`, `scene_sha256`, `dossier_sha256`) after re-verifying the edit, and re-run `tts` (cached passing chapters are reused automatically).

### Step 4: Draft Preview, Single-Chapter Iteration & Production 16:9 Build (Up to 20 Min)
```bash
# Fast single-chapter preview while iterating on a long video
uv run math-books longform build <id> --chapter <chapter_id> --draft

# Fast 960x540 draft for full layout/typography inspection (resumable per-chapter cache)
uv run math-books longform build <id> --draft

# Full 1920x1080 production build (resumable per-chapter chunks + lossless concat + audio/music mux)
uv run math-books longform build <id> --concurrency 4
```
- `build_longform_video()` enforces `max_duration_s <= 1200` (20 min), derives frame boundaries from cumulative audio seconds (zero cumulative A/V drift, ≤ 0.5 frame), holds a build lock (`audio_lock(vdir)`), auto-detects system Chrome/Chromium, caches each chapter chunk under `segments/` keyed by chapter payload + composition + renderer source hash, automatically prunes stale cached chunks on full builds, and writes:
  - `videos/video_<id>/<lang>/<id>_16x9.mp4`
  - `videos/video_<id>/<lang>/<id>_16x9.build.json`
  - `videos/video_<id>/<lang>/bundle.json`
  - `videos/video_<id>/<lang>/youtube_chapters.txt`
  - `videos/video_<id>/<lang>/preview_frames/<chapter_id>_mid.png`
- For interactive tweaking in the browser, run `cd renderer-js && npm run studio`.

### Step 5: Visual Inspection & Quality Gate
1. Read all extracted PNGs in `preview_frames/` with `read_file` and verify `youtube_chapters.txt`.
2. Run repository checks if Python or TS code was modified:
   ```bash
   just check && uv run python -m unittest discover -s tests -p "test_longform.py" -v
   ```
