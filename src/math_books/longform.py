"""Long-form 16:9 anthology video pipeline (up to 20 min): Python Brain (SymPy + TTS + ASR) -> Remotion JS."""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import tempfile
import wave
from pathlib import Path
from typing import Any

from math_books.content_review import check_content_review, make_review_template, require_content_review, review_path
from math_books.languages import validate_language
from math_books.media_io import atomic_json, audio_lock, wav_duration
from math_books.music_tracks import mix_voiceover_with_music, resolve_music_track
from math_books.tts_engine import generate_topic_tts
from math_books.video_builder import mux_audio_video, verify_video
from math_books.voiceover_qa import require_manifest_quality, timing_snapshot, verify_manifest

MAX_LONGFORM_DURATION_S = 1200.0  # 20 minutes hard ceiling

SUPPORTED_JS_COMPOSITIONS = frozenset({"AksiomaCinema", "AnthologyVideo", "HybridExplainer16x9"})

SUPPORTED_JS_VISUALS = frozenset(
    {
        "number_line_limit",
        "gabriel_horn",
        "hilbert_curve",
        "parabola_hangtime",
        "proof_steps",
        "compare_bars",
        "timeline_cards",
        "golden_phyllotaxis",
        "fourier_epicycles",
        "koch_crystal",
        "hybrid_media",
    }
)


def longform_dir(root: Path) -> Path:
    return root / "content" / "longform"


def longform_path(root: Path, key: str) -> Path:
    return longform_dir(root) / f"{key}.json"


def discover_longforms(root: Path) -> list[str]:
    folder = longform_dir(root)
    if not folder.is_dir():
        return []
    return sorted(p.stem for p in folder.glob("*.json") if p.is_file())


def _validate_visual(vis: Any, label: str) -> dict[str, Any]:
    if not isinstance(vis, dict) or vis.get("template") not in SUPPORTED_JS_VISUALS:
        raise ValueError(f"{label} visual.template must be one of {sorted(SUPPORTED_JS_VISUALS)}, got {vis!r}")
    return vis


def _chapter_beats(ch: dict[str, Any], key: str) -> list[dict[str, Any]]:
    """Normalize a chapter into 1..N beat dicts (supports both single-text and multi-beat chapters)."""
    cid = str(ch["id"]).strip()
    raw_beats = ch.get("beats")
    if raw_beats is None:
        text = str(ch.get("text", "")).strip()
        if not text:
            raise ValueError(f"Chapter {cid!r} in {key!r} requires non-empty 'text' or 'beats'")
        vis = _validate_visual(ch.get("visual"), f"Chapter {cid!r}")
        return [
            {
                "beat_id": cid,
                "scene_id": cid,
                "text": text,
                "subtitle": str(ch.get("subtitle", "")),
                "formula": str(ch.get("formula", "")),
                "takeaway": str(ch.get("takeaway", "")),
                "visual": vis,
            }
        ]

    if not isinstance(raw_beats, list) or not raw_beats:
        raise ValueError(f"Chapter {cid!r} in {key!r} 'beats' must be a non-empty list")

    default_vis = ch.get("visual")
    seen_bids: set[str] = set()
    normalized: list[dict[str, Any]] = []
    for b_idx, b in enumerate(raw_beats, start=1):
        if not isinstance(b, dict):
            raise ValueError(f"Beat {b_idx} in chapter {cid!r} ({key!r}) must be an object")
        bid = str(b.get("id", f"b{b_idx}")).strip()
        if not bid or bid in seen_bids:
            raise ValueError(f"Invalid or duplicate beat id {bid!r} in chapter {cid!r} ({key!r})")
        seen_bids.add(bid)
        text = str(b.get("text", "")).strip()
        if not text:
            raise ValueError(f"Beat {bid!r} in chapter {cid!r} ({key!r}) requires non-empty text")
        vis = _validate_visual(b.get("visual", default_vis), f"Chapter {cid!r} beat {bid!r}")
        normalized.append(
            {
                "beat_id": bid,
                "scene_id": f"{cid}__{bid}",
                "text": text,
                "subtitle": str(b.get("subtitle", ch.get("subtitle", ""))),
                "formula": str(b.get("formula", ch.get("formula", ""))),
                "takeaway": str(b.get("takeaway", ch.get("takeaway", ""))),
                "visual": vis,
            }
        )
    return normalized


def load_longform(root: Path, key: str) -> tuple[dict[str, Any], list[dict[str, str]]]:
    """Load and validate a long-form anthology spec (single-text or multi-beat chapters, up to 20 min)."""
    path = longform_path(root, key)
    if not path.is_file():
        raise FileNotFoundError(f"Unknown long-form anthology {key!r}: missing {path}")
    spec = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(spec, dict) or spec.get("id") != key:
        raise ValueError(f"Long-form anthology {path} must be a JSON object with id={key!r}")
    lang = validate_language(str(spec.get("language", "ru")))
    spec["language"] = lang
    max_dur = float(spec.get("max_duration_s", MAX_LONGFORM_DURATION_S))
    if max_dur <= 0 or max_dur > MAX_LONGFORM_DURATION_S:
        raise ValueError(f"max_duration_s must be in (0, {MAX_LONGFORM_DURATION_S}], got {max_dur}")
    composition = str(spec.get("composition", "AksiomaCinema"))
    if composition not in SUPPORTED_JS_COMPOSITIONS:
        raise ValueError(
            f"Unsupported composition {composition!r} in {key!r}; expected one of {sorted(SUPPORTED_JS_COMPOSITIONS)}"
        )

    chapters = spec.get("chapters")
    if not isinstance(chapters, list) or not chapters:
        raise ValueError(f"Long-form anthology {key!r} must contain at least one chapter")
    seen_ids: set[str] = set()
    scenes: list[dict[str, str]] = []
    for idx, ch in enumerate(chapters, start=1):
        if not isinstance(ch, dict):
            raise ValueError(f"Chapter {idx} in {key!r} must be an object")
        cid = str(ch.get("id", "")).strip()
        title = str(ch.get("title", "")).strip()
        if not cid or cid in seen_ids:
            raise ValueError(f"Invalid or duplicate chapter id {cid!r} in {key!r}")
        if not title:
            raise ValueError(f"Chapter {cid!r} in {key!r} requires non-empty title")
        seen_ids.add(cid)
        for beat in _chapter_beats(ch, key):
            scenes.append({"id": beat["scene_id"], "text": beat["text"]})
    return spec, scenes


def longform_video_dir(key: str, language: str) -> str:
    return f"videos/video_{key}/{language}"


def init_longform_review(root: Path, key: str) -> dict[str, Any]:
    spec, scenes = load_longform(root, key)
    lang = spec["language"]
    rel_spec = str(longform_path(root, key).relative_to(root))
    dossier = make_review_template(key, scenes, rel_spec, root, language=lang)
    path = review_path(root, key, lang)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8") as out:
        json.dump(dossier, out, ensure_ascii=False, indent=2)
        out.write("\n")
    return {"topic": key, "language": lang, "created": str(path), "status": "pending", "ok": False}


def review_longform(root: Path, key: str) -> dict[str, Any]:
    spec, scenes = load_longform(root, key)
    lang = spec["language"]
    rel_spec = str(longform_path(root, key).relative_to(root))
    return check_content_review(
        scenes,
        longform_video_dir(key, lang),
        root,
        expected_scene_file=rel_spec,
        language=lang,
    )


def require_longform_review(root: Path, key: str) -> dict[str, Any]:
    spec, scenes = load_longform(root, key)
    lang = spec["language"]
    rel_spec = str(longform_path(root, key).relative_to(root))
    return require_content_review(
        scenes,
        longform_video_dir(key, lang),
        root,
        expected_scene_file=rel_spec,
        language=lang,
    )


def tts_longform(
    root: Path,
    key: str,
    *,
    force: bool = False,
    trim_edges: bool = True,
    provider: str = "gemini",
    voice: str | None = None,
) -> list[dict[str, Any]]:
    spec, scenes = load_longform(root, key)
    lang = spec["language"]
    require_longform_review(root, key)
    if voice is not None:
        return generate_topic_tts(
            scenes,
            longform_video_dir(key, lang),
            force=force,
            trim_edges=trim_edges,
            provider=provider,
            language=lang,
            voice=voice,
            fallback_to_uk=provider == "gemini" and lang == "uk",
        )
    return generate_topic_tts(
        scenes,
        longform_video_dir(key, lang),
        force=force,
        trim_edges=trim_edges,
        provider=provider,
        language=lang,
        fallback_to_uk=provider == "gemini" and lang == "uk",
    )


def verify_longform_audio(root: Path, key: str, *, refresh: bool = False) -> dict[str, Any]:
    spec, scenes = load_longform(root, key)
    lang = spec["language"]
    editorial = review_longform(root, key)
    vdir = root / longform_video_dir(key, lang)
    mpath = vdir / "audio" / "manifest.json"
    if not editorial["ok"]:
        return {
            "topic": key,
            "path": str(mpath),
            "ok": False,
            "editorial": editorial,
            "issues": ["Content review blocked audio verification: " + "; ".join(editorial["issues"])],
        }
    with audio_lock(vdir / "audio"):
        try:
            manifest = json.loads(mpath.read_text(encoding="utf-8"))
            if [(m["id"], m["text"]) for m in manifest] != [(s["id"], s["text"]) for s in scenes]:
                raise ValueError(f"Stale audio manifest for {key}; run math-books longform tts {key}")
            qa = verify_manifest(mpath, manifest, root, refresh=refresh)
            return {"topic": key, "path": str(mpath), "editorial": editorial, **qa}
        except (OSError, ValueError, KeyError, TypeError) as err:
            return {"topic": key, "path": str(mpath), "ok": False, "editorial": editorial, "issues": [str(err)]}


def _format_yt_timestamp(seconds: float) -> str:
    total = max(0, int(round(seconds)))
    hrs, rem = divmod(total, 3600)
    mins, secs = divmod(rem, 60)
    if hrs > 0:
        return f"{hrs:d}:{mins:02d}:{secs:02d}"
    return f"{mins:02d}:{secs:02d}"


def build_longform_audio_track(
    manifest_path: Path,
    out_wav: Path,
    *,
    intro_s: float,
    chapter_card_s: float,
    gap_s: float,
    outro_s: float,
    beat_gap_s: float = 0.25,
    chapter_groups: list[list[str]] | None = None,
    bg_track_path: Path | None = None,
    bg_gain_db: float = -18.0,
) -> float:
    """Assemble chapter/beat WAVs with exact intro/card/beat_gap/gap/outro silence and optional quiet music."""
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if not manifest:
        raise ValueError(f"Empty audio manifest: {manifest_path}")
    by_id = {m["id"]: m for m in manifest}
    groups = chapter_groups if chapter_groups is not None else [[m["id"]] for m in manifest]
    audio_root = manifest_path.parent.resolve()
    params = None
    chunks: list[bytes] = []

    def silence(sec: float, nch: int, sw: int, fr: int) -> bytes:
        n_frames = max(0, int(round(fr * sec)))
        return b"\x00" * (n_frames * nch * sw)

    for ch_idx, scene_ids in enumerate(groups):
        for b_idx, sid in enumerate(scene_ids):
            item = by_id[sid]
            wav_p = (manifest_path.parent / item["wav"]).resolve()
            if not wav_p.is_relative_to(audio_root) or not wav_p.is_file():
                raise FileNotFoundError(f"Missing chapter/beat WAV: {item['wav']}")
            with wave.open(str(wav_p), "rb") as wf:
                cur = (wf.getnchannels(), wf.getsampwidth(), wf.getframerate())
                if params is None:
                    params = cur
                    nch, sw, fr = params
                    if intro_s > 0:
                        chunks.append(silence(intro_s, nch, sw, fr))
                elif cur != params:
                    raise ValueError(f"WAV format mismatch in {wav_p.name}: {cur} != {params}")
                nch, sw, fr = params
                if b_idx == 0 and chapter_card_s > 0:
                    chunks.append(silence(chapter_card_s, nch, sw, fr))
                chunks.append(wf.readframes(wf.getnframes()))
                if b_idx < len(scene_ids) - 1 and beat_gap_s > 0:
                    chunks.append(silence(beat_gap_s, nch, sw, fr))
        if ch_idx < len(groups) - 1 and gap_s > 0:
            assert params is not None
            chunks.append(silence(gap_s, *params))

    assert params is not None
    nch, sw, fr = params
    if outro_s > 0:
        chunks.append(silence(outro_s, nch, sw, fr))

    out_wav.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out_wav.parent) as tmp:
        raw_wav = Path(tmp) / "voice_only.wav" if bg_track_path is not None else out_wav
        with wave.open(str(raw_wav), "wb") as out:
            out.setnchannels(nch)
            out.setsampwidth(sw)
            out.setframerate(fr)
            for c in chunks:
                out.writeframes(c)
        if bg_track_path is not None:
            return mix_voiceover_with_music(raw_wav, bg_track_path, out_wav, gain_db=bg_gain_db)
    return wav_duration(out_wav)


def export_longform_bundle(root: Path, key: str) -> tuple[dict[str, Any], Path, Path]:
    """Export verified multi-beat timeline bundle.json (for Remotion JS) and youtube_chapters.txt."""
    spec, scenes = load_longform(root, key)
    lang = spec["language"]
    editorial = require_longform_review(root, key)
    vdir = root / longform_video_dir(key, lang)
    mpath = vdir / "audio" / "manifest.json"
    with audio_lock(vdir / "audio"):
        manifest = json.loads(mpath.read_text(encoding="utf-8"))
        if [(m["id"], m["text"]) for m in manifest] != [(s["id"], s["text"]) for s in scenes]:
            raise ValueError(f"Stale audio manifest for {key}; run math-books longform tts {key}")
        require_manifest_quality(mpath, manifest, root)
        snap = timing_snapshot(mpath, manifest, root)

    fps = int(spec.get("fps", 30))
    width = int(spec.get("width", 1920))
    height = int(spec.get("height", 1080))
    intro_s = float(spec.get("intro_s", 2.5))
    card_s = float(spec.get("chapter_card_s", 1.8))
    beat_gap_s = float(spec.get("beat_gap_s", 0.25))
    gap_s = float(spec.get("gap_s", 0.4))
    outro_s = float(spec.get("outro_s", 1.5))
    max_duration_s = float(spec.get("max_duration_s", MAX_LONGFORM_DURATION_S))

    # Derive frame boundaries from cumulative seconds so rounding errors never accumulate into A/V drift.
    intro_frames = int(round(intro_s * fps))
    cursor_s = intro_s
    cursor_f = intro_frames
    chapter_bundles: list[dict[str, Any]] = []
    yt_lines: list[str] = [f"00:00 {spec['title']}"]

    by_id = {m["id"]: m for m in manifest}

    for idx, ch in enumerate(spec["chapters"], start=1):
        cid = ch["id"]
        beats_norm = _chapter_beats(ch, key)
        ch_start_s = cursor_s
        ch_start_f = cursor_f
        yt_lines.append(f"{_format_yt_timestamp(ch_start_s)} {idx:02d}. {ch['title']}")

        card_end_s = ch_start_s + card_s
        card_end_f = max(ch_start_f, int(round(card_end_s * fps)))
        ch_card_frames = card_end_f - ch_start_f

        narr_start_s = card_end_s
        narr_start_f = card_end_f
        b_cursor_s = narr_start_s
        b_cursor_f = narr_start_f

        beat_bundles: list[dict[str, Any]] = []
        ch_words: list[dict[str, Any]] = []

        for b_idx, beat in enumerate(beats_norm):
            sid = beat["scene_id"]
            clip = by_id[sid]
            b_dur_s = float(clip["duration"])
            beat_offset_s = b_cursor_s - narr_start_s
            beat_offset_f = b_cursor_f - narr_start_f

            b_narr_end_s = b_cursor_s + b_dur_s
            b_narr_end_f = max(b_cursor_f + 1, int(round(b_narr_end_s * fps)))
            b_narr_frames = b_narr_end_f - b_cursor_f

            gap_after_s = beat_gap_s if b_idx < len(beats_norm) - 1 else 0.0
            b_end_s = b_narr_end_s + gap_after_s
            b_end_f = max(b_narr_end_f, int(round(b_end_s * fps)))
            b_total_frames = b_end_f - b_cursor_f

            raw_words = snap.get(sid, []) if isinstance(snap, dict) else []
            b_words = [
                {"start": float(w["start"]), "end": float(w["end"]), "word": str(w["word"]).strip()}
                for w in raw_words
                if isinstance(w, dict) and str(w.get("word", "")).strip()
            ]
            for w in b_words:
                ch_words.append(
                    {
                        "start": round(float(w["start"]) + beat_offset_s, 3),
                        "end": round(float(w["end"]) + beat_offset_s, 3),
                        "word": w["word"],
                    }
                )
            beat_bundles.append(
                {
                    "id": beat["beat_id"],
                    "sceneId": sid,
                    "subtitle": beat["subtitle"],
                    "formula": beat["formula"],
                    "takeaway": beat["takeaway"],
                    "visual": beat["visual"],
                    "startOffsetFrames": beat_offset_f,
                    "durationFrames": b_total_frames,
                    "narrationFrames": b_narr_frames,
                    "durationSeconds": round(b_dur_s, 3),
                    "words": b_words,
                }
            )
            b_cursor_s = b_end_s
            b_cursor_f = b_end_f

        narration_frames = b_cursor_f - narr_start_f
        ch_dur_s = b_cursor_s - narr_start_s
        ch_gap_s = gap_s if idx < len(spec["chapters"]) else 0.0
        ch_end_s = b_cursor_s + ch_gap_s
        ch_end_f = max(b_cursor_f, int(round(ch_end_s * fps)))
        total_ch_frames = ch_end_f - ch_start_f
        first_beat = beat_bundles[0]

        chapter_bundles.append(
            {
                "index": idx,
                "totalChapters": len(spec["chapters"]),
                "id": cid,
                "badge": ch.get("badge", "MATH"),
                "title": ch["title"],
                "subtitle": first_beat["subtitle"],
                "formula": first_beat["formula"],
                "takeaway": first_beat["takeaway"],
                "visual": first_beat["visual"],
                "startFrame": ch_start_f,
                "cardFrames": ch_card_frames,
                "narrationFrames": narration_frames,
                "durationFrames": total_ch_frames,
                "durationSeconds": round(ch_dur_s, 3),
                "words": ch_words,
                "beats": beat_bundles,
            }
        )
        cursor_s = ch_end_s
        cursor_f = ch_end_f

    total_end_s = cursor_s + outro_s
    total_frames = max(cursor_f, int(round(total_end_s * fps)))
    outro_frames = total_frames - cursor_f
    total_s = round(total_frames / float(fps), 2)
    if total_s > max_duration_s:
        raise ValueError(
            f"Long-form video {key!r} duration {total_s:.1f}s exceeds limit {max_duration_s:.1f}s "
            f"(max {MAX_LONGFORM_DURATION_S / 60:.0f} min)"
        )

    bundle = {
        "schemaVersion": 2,
        "id": key,
        "language": lang,
        "title": spec["title"],
        "subtitle": spec.get("subtitle", ""),
        "theme": spec.get("theme", "dark_axiom"),
        "fps": fps,
        "width": width,
        "height": height,
        "introFrames": intro_frames,
        "outroFrames": outro_frames,
        "totalFrames": total_frames,
        "totalDurationSeconds": total_s,
        "editorialDossierSha256": editorial["dossier_sha256"],
        "chapters": chapter_bundles,
    }

    bundle_path = vdir / "bundle.json"
    chapters_txt = vdir / "youtube_chapters.txt"
    atomic_json(bundle_path, bundle)
    chapters_txt.write_text("\n".join(yt_lines) + "\n", encoding="utf-8")
    return bundle, bundle_path, chapters_txt


def _detect_browser_executable() -> str | None:
    env_browser = os.environ.get("REMOTION_BROWSER_EXECUTABLE", "").strip()
    if env_browser and Path(env_browser).is_file():
        return env_browser
    for candidate in ("google-chrome-stable", "google-chrome", "chromium", "chromium-browser"):
        found = shutil.which(candidate)
        if found:
            return found
    return None


def _renderer_source_digest(renderer_dir: Path) -> str:
    h = hashlib.sha256()
    src_dir = renderer_dir / "src"
    files = sorted(p for p in src_dir.rglob("*") if p.is_file())
    pkg = renderer_dir / "package.json"
    if pkg.is_file():
        files.append(pkg)
    for p in files:
        h.update(str(p.relative_to(renderer_dir)).encode("utf-8"))
        h.update(p.read_bytes())
    return h.hexdigest()


def _plan_render_segments(bundle: dict[str, Any]) -> list[dict[str, Any]]:
    """Partition the full timeline [0..totalFrames-1] into exact contiguous segments (intro, chapters, outro)."""
    segments: list[dict[str, Any]] = []
    intro_f = int(bundle["introFrames"])
    if intro_f > 0:
        segments.append(
            {
                "id": "00_intro",
                "startFrame": 0,
                "endFrame": intro_f - 1,
                "payload": {
                    "title": bundle["title"],
                    "subtitle": bundle["subtitle"],
                    "theme": bundle["theme"],
                    "introFrames": intro_f,
                    "chaptersCount": len(bundle["chapters"]),
                },
            }
        )
    for ch in bundle["chapters"]:
        sf = int(ch["startFrame"])
        df = int(ch["durationFrames"])
        if df > 0:
            segments.append(
                {
                    "id": str(ch["id"]),
                    "startFrame": sf,
                    "endFrame": sf + df - 1,
                    "payload": {
                        "chapter": ch,
                        "totalFrames": bundle["totalFrames"],
                        "theme": bundle["theme"],
                    },
                }
            )
    outro_f = int(bundle["outroFrames"])
    total_f = int(bundle["totalFrames"])
    if outro_f > 0:
        segments.append(
            {
                "id": "99_outro",
                "startFrame": total_f - outro_f,
                "endFrame": total_f - 1,
                "payload": {
                    "title": bundle["title"],
                    "theme": bundle["theme"],
                    "outroFrames": outro_f,
                    "totalFrames": total_f,
                },
            }
        )
    return segments


def _concat_mp4_segments(segment_paths: list[Path], out_mp4: Path) -> None:
    """Losslessly concatenate H.264 MP4 segments via ffmpeg concat demuxer."""
    list_file = out_mp4.parent / "concat_segments.txt"
    lines = [
        f"file '{p.resolve().as_posix().replace(chr(39), chr(39) + chr(92) + chr(39) + chr(39))}'"
        for p in segment_paths
    ]
    list_file.write_text("\n".join(lines) + "\n", encoding="utf-8")
    proc = subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(list_file),
            "-c",
            "copy",
            str(out_mp4),
        ],
        capture_output=True,
        text=True,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg concat failed ({proc.returncode}): {proc.stderr.strip()[-600:]}")


def _render_remotion_range(
    renderer_dir: Path,
    bundle_path: Path,
    out_mp4: Path,
    *,
    width: int,
    height: int,
    start_frame: int,
    end_frame: int,
    browser_exe: str | None,
    concurrency: int | None,
    composition: str = "AksiomaCinema",
) -> None:
    cmd = [
        "npx",
        "remotion",
        "render",
        "src/index.ts",
        composition,
        str(out_mp4),
        f"--props={bundle_path.resolve()}",
        f"--width={width}",
        f"--height={height}",
        f"--frames={start_frame}-{end_frame}",
        "--muted",
        "--overwrite",
    ]
    if browser_exe:
        cmd.append(f"--browser-executable={browser_exe}")
    if concurrency is not None and concurrency > 0:
        cmd.append(f"--concurrency={concurrency}")
    subprocess.run(cmd, check=True, cwd=renderer_dir)
    if not out_mp4.is_file():
        raise RuntimeError(f"Remotion render did not produce {out_mp4}")


def _prune_stale_segments(seg_cache_dir: Path, active_paths: set[Path]) -> int:
    """Remove obsolete cached segment MP4s no longer referenced by the current build."""
    removed = 0
    if not seg_cache_dir.is_dir():
        return 0
    resolved_active = {p.resolve() for p in active_paths}
    for candidate in seg_cache_dir.glob("*.mp4"):
        if candidate.is_file() and candidate.resolve() not in resolved_active:
            candidate.unlink(missing_ok=True)
            removed += 1
    return removed


def build_longform_video(
    root: Path,
    key: str,
    *,
    draft: bool = False,
    chapter: str | None = None,
    concurrency: int | None = None,
    use_segment_cache: bool = True,
) -> dict[str, Any]:
    """Render 16:9 long-form video (up to 20 min) via resumable per-chapter Remotion chunks + audio/music mux."""
    spec, _ = load_longform(root, key)
    lang = spec["language"]
    vdir = root / longform_video_dir(key, lang)
    with audio_lock(vdir):
        return _build_longform_video_locked(
            root,
            key,
            spec,
            lang,
            vdir,
            draft=draft,
            chapter=chapter,
            concurrency=concurrency,
            use_segment_cache=use_segment_cache,
        )


def _build_longform_video_locked(
    root: Path,
    key: str,
    spec: dict[str, Any],
    lang: str,
    vdir: Path,
    *,
    draft: bool = False,
    chapter: str | None = None,
    concurrency: int | None = None,
    use_segment_cache: bool = True,
) -> dict[str, Any]:
    bundle, bundle_path, chapters_txt = export_longform_bundle(root, key)
    mpath = vdir / "audio" / "manifest.json"
    renderer_dir = root / "renderer-js"
    if not (renderer_dir / "package.json").is_file():
        raise FileNotFoundError(f"Missing Remotion JS renderer in {renderer_dir}")

    width = int(bundle["width"] // 2 if draft else bundle["width"])
    height = int(bundle["height"] // 2 if draft else bundle["height"])
    fps = int(bundle["fps"])
    composition = str(spec.get("composition", "AksiomaCinema"))
    browser_exe = _detect_browser_executable()
    src_hash = _renderer_source_digest(renderer_dir)
    segments = _plan_render_segments(bundle)

    seg_cache_dir = vdir / ("segments_draft" if draft else "segments")
    seg_cache_dir.mkdir(parents=True, exist_ok=True)

    # Single-chapter fast preview mode (--chapter <chapter_id>)
    if chapter is not None:
        target = next((s for s in segments if s["id"] == chapter), None)
        if target is None:
            valid = [c["id"] for c in bundle["chapters"]]
            raise ValueError(f"Unknown chapter {chapter!r} in {key!r}; valid chapters: {valid}")
        out_ch_mp4 = vdir / f"{key}_{chapter}{'_draft' if draft else ''}.mp4"
        print(f"Rendering single chapter {chapter} (frames {target['startFrame']}-{target['endFrame']})...")
        _render_remotion_range(
            renderer_dir,
            bundle_path,
            out_ch_mp4,
            width=width,
            height=height,
            start_frame=int(target["startFrame"]),
            end_frame=int(target["endFrame"]),
            browser_exe=browser_exe,
            concurrency=concurrency,
            composition=composition,
        )
        return {
            "ok": True,
            "mode": "single_chapter",
            "chapter": chapter,
            "path": str(out_ch_mp4),
            "width": width,
            "height": height,
            "frames": int(target["endFrame"]) - int(target["startFrame"]) + 1,
        }

    out_name = f"{key}_draft.mp4" if draft else f"{key}_16x9.mp4"
    out_mp4 = vdir / out_name
    bg_track_id = spec.get("bg_music_track")
    bg_gain_db = float(spec.get("bg_music_gain_db", -18.0))
    bg_path, bg_meta = resolve_music_track(root, str(bg_track_id)) if bg_track_id else (None, None)

    chapter_groups = [[b["scene_id"] for b in _chapter_beats(ch, key)] for ch in spec["chapters"]]

    # 1. Render or reuse each segment (resumable chunked rendering for up to 20-min builds)
    rendered_segments: list[Path] = []
    cached_count = 0
    for idx, seg in enumerate(segments, start=1):
        seg_key_blob = json.dumps(
            {
                "id": seg["id"],
                "composition": composition,
                "startFrame": seg["startFrame"],
                "endFrame": seg["endFrame"],
                "width": width,
                "height": height,
                "fps": fps,
                "renderer_sha256": src_hash,
                "payload": seg["payload"],
            },
            sort_keys=True,
            ensure_ascii=False,
        ).encode("utf-8")
        seg_hash = hashlib.sha256(seg_key_blob).hexdigest()[:12]
        seg_path = seg_cache_dir / f"{seg['id']}-{seg_hash}.mp4"
        if use_segment_cache and seg_path.is_file() and seg_path.stat().st_size > 0:
            print(f"[{idx}/{len(segments)}] {seg['id']} (cached) -> {seg_path.name}")
            cached_count += 1
        else:
            print(f"[{idx}/{len(segments)}] {seg['id']} (rendering frames {seg['startFrame']}-{seg['endFrame']})...")
            tmp_seg = seg_cache_dir / f".tmp-{seg['id']}-{seg_hash}.mp4"
            _render_remotion_range(
                renderer_dir,
                bundle_path,
                tmp_seg,
                width=width,
                height=height,
                start_frame=int(seg["startFrame"]),
                end_frame=int(seg["endFrame"]),
                browser_exe=browser_exe,
                concurrency=concurrency,
                composition=composition,
            )
            tmp_seg.replace(seg_path)
        rendered_segments.append(seg_path)

    _prune_stale_segments(seg_cache_dir, set(rendered_segments))

    with tempfile.TemporaryDirectory(dir=vdir) as tmpdir:
        tmp = Path(tmpdir)
        silent_mp4 = tmp / f"{key}_silent.mp4"
        full_wav = tmp / f"{key}_full_audio.wav"
        candidate_mp4 = tmp / out_name

        # 2. Losslessly stitch cached segments
        _concat_mp4_segments(rendered_segments, silent_mp4)

        # 3. Assemble verified chapter/beat WAVs + optional quiet background music
        audio_dur = build_longform_audio_track(
            mpath,
            full_wav,
            intro_s=float(spec.get("intro_s", 2.5)),
            chapter_card_s=float(spec.get("chapter_card_s", 1.8)),
            gap_s=float(spec.get("gap_s", 0.4)),
            outro_s=float(spec.get("outro_s", 1.5)),
            beat_gap_s=float(spec.get("beat_gap_s", 0.25)),
            chapter_groups=chapter_groups,
            bg_track_path=bg_path,
            bg_gain_db=bg_gain_db,
        )
        print(
            f"Assembled long-form audio ({audio_dur:.2f}s / {audio_dur / 60:.1f} min, "
            f"bg_music={bg_track_id or 'none'}, cached_segments={cached_count}/{len(segments)})"
        )

        # 4. Mux & verify
        mux_audio_video(silent_mp4, full_wav, candidate_mp4)
        report = verify_video(candidate_mp4, check_silence=False, expected_resolution=(width, height))
        if not report["ok"]:
            raise RuntimeError(f"Long-form video verification failed: {report['issues']}")

        candidate_mp4.replace(out_mp4)

        # 5. Extract one preview frame per chapter (midpoint of each chapter narration)
        preview_dir = vdir / ("preview_frames_draft" if draft else "preview_frames")
        preview_dir.mkdir(parents=True, exist_ok=True)
        frames: list[str] = []
        for ch in bundle["chapters"]:
            mid_s = (ch["startFrame"] + ch["cardFrames"] + ch["narrationFrames"] * 0.55) / float(fps)
            out_png = preview_dir / f"{ch['id']}_mid.png"
            subprocess.run(
                [
                    "ffmpeg",
                    "-y",
                    "-ss",
                    f"{mid_s:.2f}",
                    "-i",
                    str(out_mp4),
                    "-vframes",
                    "1",
                    str(out_png),
                ],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            frames.append(str(out_png))

        if not draft:
            provenance = {
                "engine": "remotion-js-chunked",
                "id": key,
                "language": lang,
                "segments_total": len(segments),
                "segments_cached": cached_count,
                "bundle_sha256": hashlib.sha256(bundle_path.read_bytes()).hexdigest(),
                "editorial_dossier_sha256": bundle["editorialDossierSha256"],
                "video_sha256": hashlib.sha256(out_mp4.read_bytes()).hexdigest(),
                "youtube_chapters": str(chapters_txt),
                **(
                    {
                        "bg_music_track": str(bg_track_id),
                        "bg_music_sha256": bg_meta["sha256"],
                        "bg_music_gain_db": bg_gain_db,
                    }
                    if bg_track_id and bg_meta
                    else {}
                ),
            }
            atomic_json(out_mp4.with_suffix(".build.json"), provenance)

        report["path"] = str(out_mp4)
        report["bundle"] = str(bundle_path)
        report["youtube_chapters"] = str(chapters_txt)
        report["preview_frames"] = frames
        report["segments_total"] = len(segments)
        report["segments_cached"] = cached_count
        return report
