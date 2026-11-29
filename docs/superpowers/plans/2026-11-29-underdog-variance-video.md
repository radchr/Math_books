# Underdog variance video implementation plan

> **For agentic workers:** Use superpowers:executing-plans to implement task by task.

**Goal:** Produce the approved Russian basketball video with an NBA hook and quiet music.
**Architecture:** Scenario bank and translated declarative lesson, exact rational scoring model, a reusable basketball risk visual block, existing TTS/ASR/render/provenance pipeline. Add validated background music fields for declarative voiceover lessons.
**Tech Stack:** Python 3.13, Manim 0.22.1, Fraction, Gemini TTS, Whisper, ffmpeg.
**Spec:** docs/superpowers/specs/2026-11-29-underdog-variance-video-design.md

## Global Constraints

User approved production and requested an NBA hook. Use Houston's 27 consecutive three-point misses on 2018-05-28, verified in NBA's official recap, as a question rather than evidence against or for a strategy. Russian speech, 1080×1920/30fps, quiet music. Independent shots, fixed opponent score, strict wins, no rebounds/fouls. Complete uk/ru/en lesson text; produce only ru. Preserve existing user edits and exports. Work in the current checkout because its uncommitted pipeline improvements are needed; do not create a worktree or commit unrelated files.

## Review Focus

Exact probabilities including ties; music configuration survives discovery and provenance; all three translations validate; 9:16 readable graphics never overlap; empirical hook stays separate from stipulated model.

### Task 1: Exact model and voiceover music configuration

Files: create src/math_books/underdog_model.py and tests/test_underdog_video.py; modify lessons.py and topics.py narrowly.
Interface: score_distribution(attempts: int, points: int, probability: Fraction) -> dict[int, Fraction], win_probability(..., opponent_score: int) -> Fraction. Reject invalid counts/probabilities. Lesson fields bg_music_track and bg_music_gain_db pass through localized rows into VideoTopic; finite gain [-60,0], voiceover only.

- [x] Write and run failing exact distribution and lesson music tests.
- [x] Implement and run focused tests; verify total mass, expectation, strict ties, invalid inputs.

### Task 2: NBA-hook lesson and visuals

Files: create visual_blocks/basketball_risk.py, register it, content/bank/underdog_variance.json, promote lesson. Five modes: nba_streak, setup, outcomes, distribution, challenge. Named cue targets panel_a, panel_b, footer. All labels translated; mathematical data derived from model, not independent hardcoded bars.

- [x] Write failing layout/validation checks for all modes, implement visual block, pass checks.
- [x] Save translated bank and promote; initialize Russian review dossier.
- [x] Audit current speech and all display labels, attach primary evidence and exact checks; record substantive AI judgments against actual dossier hash. Require review ok=true.

### Task 3: Produce, inspect, verify

- [x] Generate Russian TTS with edge trimming and verify audio. Diagnose failures without bypassing gates.
- [x] Draft build and inspect start/cue/final frames; fix visual issues before production.
- [x] Production build with instrumental bed, verify --frames, inspect frames and audio diagnostics.
- [x] Run full unittest suite, ruff, ty, lock check; report unrelated baseline failures accurately.
- [x] Independent final review and deliver the actual MP4 with duration and limitations.

No commit is required for this media task; changes remain reviewable in the shared dirty workspace.
