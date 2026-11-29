---
name: blender-3d-assets
description: >-
  Hybrid 3D asset, B-roll clip, and YouTube thumbnail pipeline using Blender (headless `bpy`
  scripts with EEVEE/Cycles AND optional live `blender` MCP server) integrated with Math_books
  Manim 9:16 and Remotion 16:9 (`AksiomaCinema`) video pipelines. Use whenever the user asks for
  3D basketball/math visualizations, camera fly-throughs, 3D rigid-body simulations, Blender MCP
  workflows, or studio 3D YouTube thumbnails.
---

# Blender 3D Assets & B-Roll Skill (`Math_books`)

Use Blender as a **hybrid 3D asset & B-roll generator** — NOT as a replacement for Manim (`9:16`) or Remotion (`16:9`) text/LaTeX/subtitle pipelines:
- **Blender renders pure 3D visuals** (no dense text or LaTeX): camera fly-throughs (e.g., ball's-eye view of the rim ellipse), 3D rigid-body bounces, 3D surfaces/volumes (Gabriel's Horn, Wembanyama's hemisphere), and studio 3D YouTube thumbnails.
- **Remotion (`AksiomaCinema.tsx`) or Manim (`image_stage`)** composites crisp KaTeX formulas, Whisper word-synced subtitles, badges, and verified audio on top.

---

## Hardware & Render Engine Rules (Critical!)

This workstation uses an integrated **AMD Radeon 610M** GPU (no discrete NVIDIA/CUDA):
1. **Animations / B-Roll Clips (3–8 s, `30 fps`):** ALWAYS use **EEVEE** (`BLENDER_EEVEE_NEXT` in Blender 4.2+ / `BLENDER_EEVEE` in earlier versions).
   - Keep `taa_render_samples` at `16–32`.
   - Use stylized dark-editorial shaders (metallic/matte/emission/glass) with crisp studio key + rim lighting — **never** heavy volumetric fog or high-bounce photorealistic raytracing.
   - Render draft check frames first (`50%` resolution) and visually inspect with `read_file` before rendering a full frame sequence.
2. **Single-Frame YouTube Thumbnails (`1920×1080` or `1280×720`) & 3D Sprites (`PNG` with alpha):**
   - May use **Cycles (CPU + OpenImageDenoise)** at `64–128` samples (renders 1 crisp frame in ~15–30 s) or EEVEE.
   - Import finished 3D sprites/thumbnails into `assets/images/` via `uv run math-books image import ...` to preserve SHA-256 provenance.

---

## Visual Style Invariants (`AksiomaCinema` / `Math_books` Palette)

Match the rest of the channel so 3D inserts blend seamlessly with Manim and Remotion:
- **Obsidian / Deep Navy Backdrop:** `#030508` (16:9 `AksiomaCinema`) or `#0D1B2A` (9:16 Manim)
- **Primary Accents (Emission / Rim Light):**
  - Gold: `#F5C451`
  - Cyan: `#38BDF8`
  - Mint: `#34D399`
  - Basketball Orange: `#FF6B35`
  - Coral / Error: `#FB7185`
- **Framing Safety:** Leave clean negative space on the right (`x > 55%` in 16:9) or top/bottom (`y < 18%` / `y > 82%` in 9:16) so Remotion/Manim formulas and subtitles never collide with the 3D subject.

---

## Mode A: Headless Reproducible Pipeline (Preferred for Production)

1. Author a self-contained `bpy` Python script (start from [scripts/render_math_scene_template.py](./scripts/render_math_scene_template.py)) and store project scripts under `assets/blender/<scene_name>.py`.
2. Render a **single QA frame** first:
   ```bash
   blender --background --python assets/blender/<scene_name>.py -- --mode preview --out /tmp/<scene_name>_preview.png
   ```
3. Inspect the PNG with `read_file` (verify framing, lighting, contrast, negative space for text/KaTeX).
4. Render the final asset:
   - **Thumbnail / 3D Sprite (transparent PNG):**
     ```bash
     blender --background --python assets/blender/<scene_name>.py -- --mode thumbnail --out /tmp/<scene_name>_thumb.png
     ```
   - **3D B-Roll Video Clip (`1920×1080` or `1080×1920`, `30 fps`, EEVEE):**
     ```bash
     blender --background --python assets/blender/<scene_name>.py -- --mode clip --out videos/video_<topic>/broll_<scene_name>.mp4
     ```
5. Composite in Remotion (`<OffthreadVideo src={...} />`) or import PNG sprites into `assets/images/` via `uv run math-books image import`.

---

## Mode B: Live Interactive MCP Workflow (`blender` MCP Server)

For interactive 3D layout, camera framing, or material tweaking inside a running Blender GUI:
1. **Prerequisites (one-time):**
   - Install Blender: `sudo pacman -S blender`
   - Install the `addon.py` from [`ahujasid/mcp-for-blender`](https://github.com/ahujasid/mcp-for-blender) in Blender (`Edit → Preferences → Add-ons → Install from Disk` → enable **Blender MCP** → open Sidebar `N` → **BlenderMCP** tab → click **Connect to MCP server**).
   - Global Antigravity MCP config (`~/.gemini/config/mcp_config.json`) runs the `blender` server via `uvx`.
2. **Workflow:**
   - Use MCP tools (`get_scene_info`, `execute_blender_code`, `get_viewport_screenshot`) to iterate live on camera angle, lighting, and geometry.
   - Once approved, **export the final procedural generator to `assets/blender/<scene_name>.py`** so the scene remains Git-versioned and reproducible headlessly.

---

## Scientific & Quality Gate Reminder

- Blender 3D scenes depicting mathematical/physical claims (e.g., 3D trajectories, rim aperture, volume scaling) MUST still use exact parameters from Python models (`genetic_shooter.py`, `lesson_math.py`) and pass `uv run math-books review <topic>` before final video publication.
