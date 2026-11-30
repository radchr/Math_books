---
name: godot-3d-simulations
description: >-
  Godot 4 3D physics arena and Movie Maker video capture pipeline (AI Warehouse style) for
  Math_books sports/STEM simulations, with optional future Godot RL Agents (SB3/RLlib)
  reinforcement learning integration. Use when asked to build or render a 3D physics game/arena
  simulation in Godot 4, record deterministic 60fps clips via --write-movie, or experiment with
  Godot RL Agents.
---

# Godot 4 3D Physics Simulations & Movie Maker Skill

Use this skill to create deterministic `1920×1080 @ 60 fps` 3D physics simulation clips (e.g., *AI Warehouse*-style tiled lab arenas, cube characters with eyes, real `RigidBody3D` soccer/basketball physics, diegetic wall scoreboards) using the local **Godot 4** Vulkan engine (`~/.local/bin/godot`).

Reference prototype: [godot_soccer_demo/](../../../godot_soccer_demo/) (`project.godot`, `main.tscn`, `main.gd`).

---

## Key Conventions & Gotchas

1. **Pure-Text Procedural Scenes (Git & Agent Friendly):**
   - Keep `.tscn` minimal and build arenas, procedural textures (`Image.create`), `RigidBody3D` agents, lights, and cameras in readable GDScript (`main.gd`) so changes are 100% diffable in Git.
2. **GDScript Strict Type Inference (Godot 4.7+):**
   - Avoid `:=` with Variant-returning math functions like `abs()`, `min()`, `max()`. Always use typed float variants (`absf()`, `minf()`, `maxf()`, `clampf()`) or explicit type annotations (`var hop: float = ...`).
   - Add `Camera3D` to the scene tree (`add_child(camera)`) **before** calling `look_at()`, or use `camera.look_at_from_position(pos, target)`.
3. **Deterministic 60 fps Video Capture (`--write-movie`):**
   - Godot 4 Movie Maker records drop-free video at exact `--fixed-fps 60` using Vulkan hardware rendering (do **not** pass `--headless`, which disables rendering):
     ```bash
     "$HOME/.local/bin/godot" --path /home/roman/Projects/Math_books/godot_soccer_demo \
       --write-movie /home/roman/Projects/Math_books/videos/godot_soccer_demo/raw.avi \
       --fixed-fps 60 --resolution 1920x1080 --quit-after 900
     ```
   - Transcode the raw AVI to web-ready H.264 MP4 via `ffmpeg` and remove the raw AVI:
     ```bash
     ffmpeg -y -i raw.avi -c:v libx264 -pix_fmt yuv420p -crf 18 -movflags +faststart -an out_16x9.mp4
     rm -f raw.avi
     ```
   - Extract preview frames with `ffmpeg` and visually inspect them via `read_file`.
4. **Future Reinforcement Learning Upgrade (`godot-rl`):**
   - Official open-source base environments: `edbeeching/godot_rl_agents` (`pip install godot-rl`) and `edbeeching/godot_rl_agents_examples` (`Score The Goal`, `Robot Volleyball`, `MultiAgent Simple`).
   - Training runs fast in `--headless` mode with `Stable-Baselines3` (1-agent PPO) or `Ray RLlib` / `Sample Factory` (1v1 self-play); video recording replays saved checkpoints via `--write-movie`.
