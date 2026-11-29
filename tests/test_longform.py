"""Unit tests for the long-form 16:9 anthology pipeline (up to 20 min, multi-beat, chunked rendering)."""

from __future__ import annotations

import json
import tempfile
import unittest
import wave
from pathlib import Path
from unittest import mock

from math_books.cli import build_parser
from math_books.longform import (
    MAX_LONGFORM_DURATION_S,
    _format_yt_timestamp,
    _plan_render_segments,
    _prune_stale_segments,
    build_longform_audio_track,
    discover_longforms,
    export_longform_bundle,
    load_longform,
    longform_video_dir,
)
from math_books.media_io import wav_duration

ROOT = Path(__file__).resolve().parents[1]


def _write_silence_wav(path: Path, seconds: float, *, rate: int = 24000) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    n_frames = int(round(rate * seconds))
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(rate)
        wf.writeframes(b"\x00\x00" * n_frames)


class TestLongform(unittest.TestCase):
    def test_discover_and_load_pilot(self) -> None:
        items = discover_longforms(ROOT)
        self.assertIn("math_paradoxes_pilot", items)
        spec, scenes = load_longform(ROOT, "math_paradoxes_pilot")
        self.assertEqual(spec["id"], "math_paradoxes_pilot")
        self.assertEqual(spec["language"], "ru")
        self.assertEqual(len(scenes), 3)
        self.assertEqual(scenes[0]["id"], "01_zero_nine")

    def test_load_multibeat_chapter_and_duration_limit(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            lf = root / "content" / "longform" / "long20.json"
            lf.parent.mkdir(parents=True)
            lf.write_text(
                json.dumps(
                    {
                        "id": "long20",
                        "language": "uk",
                        "title": "20-Min Deep Dive",
                        "max_duration_s": 1200,
                        "chapters": [
                            {
                                "id": "01_parabola",
                                "title": "Parabola",
                                "visual": {"template": "parabola_hangtime"},
                                "beats": [
                                    {"id": "hook", "text": "Beat one text."},
                                    {
                                        "id": "proof",
                                        "text": "Beat two text.",
                                        "visual": {"template": "compare_bars"},
                                    },
                                ],
                            }
                        ],
                    }
                ),
                encoding="utf-8",
            )
            spec, scenes = load_longform(root, "long20")
            self.assertEqual(spec["language"], "uk")
            self.assertEqual([s["id"] for s in scenes], ["01_parabola__hook", "01_parabola__proof"])

            # Exceeding 20-minute ceiling must fail validation
            lf_over = root / "content" / "longform" / "over20.json"
            lf_over.write_text(
                json.dumps(
                    {
                        "id": "over20",
                        "language": "en",
                        "title": "Too Long",
                        "max_duration_s": MAX_LONGFORM_DURATION_S + 60,
                        "chapters": [
                            {
                                "id": "01_x",
                                "title": "X",
                                "text": "Hello",
                                "visual": {"template": "timeline_cards"},
                            }
                        ],
                    }
                ),
                encoding="utf-8",
            )
            with self.assertRaises(ValueError):
                load_longform(root, "over20")

    def test_load_longform_rejects_unknown_visual_template(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            lf = root / "content" / "longform" / "bad.json"
            lf.parent.mkdir(parents=True)
            lf.write_text(
                json.dumps(
                    {
                        "id": "bad",
                        "language": "ru",
                        "chapters": [
                            {
                                "id": "01_x",
                                "title": "Test",
                                "text": "Text",
                                "visual": {"template": "nonexistent_visual"},
                            }
                        ],
                    }
                ),
                encoding="utf-8",
            )
            with self.assertRaises(ValueError):
                load_longform(root, "bad")

    def test_format_yt_timestamp(self) -> None:
        self.assertEqual(_format_yt_timestamp(0.0), "00:00")
        self.assertEqual(_format_yt_timestamp(65.4), "01:05")
        self.assertEqual(_format_yt_timestamp(1199.0), "19:59")
        self.assertEqual(_format_yt_timestamp(3661.0), "1:01:01")

    def test_longform_video_dir_uses_video_prefix(self) -> None:
        self.assertEqual(longform_video_dir("demo", "uk"), "videos/video_demo/uk")

    def test_plan_render_segments_contiguous_20min(self) -> None:
        # Simulate a 20-minute (36,000 frames @ 30fps) 12-chapter video
        intro_f = 75
        outro_f = 45
        ch_dur = 2990
        chapters = []
        cursor = intro_f
        for i in range(1, 13):
            chapters.append({"id": f"{i:02d}_ch", "startFrame": cursor, "durationFrames": ch_dur})
            cursor += ch_dur
        total_f = cursor + outro_f
        self.assertEqual(total_f, 36000)

        bundle = {
            "title": "20-Min Anthology",
            "subtitle": "Sub",
            "theme": "dark_axiom",
            "introFrames": intro_f,
            "outroFrames": outro_f,
            "totalFrames": total_f,
            "chapters": chapters,
        }
        segs = _plan_render_segments(bundle)
        self.assertEqual(len(segs), 14)  # intro + 12 chapters + outro
        self.assertEqual(segs[0]["startFrame"], 0)
        self.assertEqual(segs[-1]["endFrame"], total_f - 1)
        for prev, nxt in zip(segs, segs[1:], strict=False):
            self.assertEqual(prev["endFrame"] + 1, nxt["startFrame"])

    def test_build_longform_audio_track_multibeat_durations(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tdir = Path(tmp)
            c1a = tdir / "clips" / "c1a.wav"
            c1b = tdir / "clips" / "c1b.wav"
            c2 = tdir / "clips" / "c2.wav"
            _write_silence_wav(c1a, 2.0)
            _write_silence_wav(c1b, 1.5)
            _write_silence_wav(c2, 3.0)
            mpath = tdir / "manifest.json"
            mpath.write_text(
                json.dumps(
                    [
                        {"id": "c1__a", "text": "one a", "wav": "clips/c1a.wav", "duration_s": 2.0},
                        {"id": "c1__b", "text": "one b", "wav": "clips/c1b.wav", "duration_s": 1.5},
                        {"id": "c2", "text": "two", "wav": "clips/c2.wav", "duration_s": 3.0},
                    ]
                ),
                encoding="utf-8",
            )
            out = tdir / "track.wav"
            dur = build_longform_audio_track(
                mpath,
                out,
                intro_s=1.0,
                chapter_card_s=0.5,
                beat_gap_s=0.25,
                gap_s=0.5,
                outro_s=1.0,
                chapter_groups=[["c1__a", "c1__b"], ["c2"]],
            )
            # 1.0 (intro) + 0.5 (card1) + 2.0 + 0.25 (beat_gap) + 1.5
            # + 0.5 (gap) + 0.5 (card2) + 3.0 + 1.0 (outro) = 10.25s
            self.assertAlmostEqual(dur, 10.25, places=2)
            self.assertAlmostEqual(wav_duration(out), 10.25, places=2)

            bg = tdir / "bg.wav"
            _write_silence_wav(bg, 4.0)
            out_mixed = tdir / "track_mixed.wav"
            dur_mixed = build_longform_audio_track(
                mpath,
                out_mixed,
                intro_s=1.0,
                chapter_card_s=0.5,
                beat_gap_s=0.25,
                gap_s=0.5,
                outro_s=1.0,
                chapter_groups=[["c1__a", "c1__b"], ["c2"]],
                bg_track_path=bg,
                bg_gain_db=-18.0,
            )
            self.assertAlmostEqual(dur_mixed, 10.25, places=2)

    def test_cli_longform_subcommands(self) -> None:
        parser = build_parser()
        args = parser.parse_args(
            [
                "longform",
                "build",
                "math_paradoxes_pilot",
                "--draft",
                "--chapter",
                "01_zero_nine",
                "--concurrency",
                "4",
                "--no-segment-cache",
            ]
        )
        self.assertEqual(args.command, "longform")
        self.assertEqual(args.longform_command, "build")
        self.assertEqual(args.id, "math_paradoxes_pilot")
        self.assertTrue(args.draft)
        self.assertEqual(args.chapter, "01_zero_nine")
        self.assertEqual(args.concurrency, 4)
        self.assertTrue(args.no_segment_cache)

        args_list = parser.parse_args(["longform", "list"])
        self.assertEqual(args_list.longform_command, "list")

    def test_load_longform_rejects_unknown_composition(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            lf = root / "content" / "longform" / "bad_comp.json"
            lf.parent.mkdir(parents=True)
            lf.write_text(
                json.dumps(
                    {
                        "id": "bad_comp",
                        "language": "uk",
                        "title": "Bad Comp",
                        "composition": "NonExistentComp",
                        "chapters": [
                            {
                                "id": "01_x",
                                "title": "X",
                                "text": "Text",
                                "visual": {"template": "koch_crystal"},
                            }
                        ],
                    }
                ),
                encoding="utf-8",
            )
            with self.assertRaises(ValueError):
                load_longform(root, "bad_comp")

    def test_export_longform_bundle_has_zero_cumulative_av_drift(self) -> None:
        """Over 30 fractional-duration beats, video frames must match audio within 0.5 frame."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            chapters = []
            manifest = []
            for ch_idx in range(1, 11):
                beats = []
                for b_idx in range(1, 4):
                    bid = f"b{b_idx}"
                    sid = f"ch{ch_idx:02d}__{bid}"
                    beats.append({"id": bid, "text": f"Chapter {ch_idx} beat {b_idx}."})
                    manifest.append(
                        {
                            "id": sid,
                            "text": f"Chapter {ch_idx} beat {b_idx}.",
                            "wav": f"clips/{sid}.wav",
                            "duration": 2.35,  # 2.35 * 30 = 70.5 frames (worst-case half-frame rounding!)
                        }
                    )
                chapters.append(
                    {
                        "id": f"ch{ch_idx:02d}",
                        "title": f"Chapter {ch_idx}",
                        "visual": {"template": "golden_phyllotaxis"},
                        "beats": beats,
                    }
                )
            spec = {
                "id": "drift_test",
                "language": "uk",
                "title": "Drift Test",
                "fps": 30,
                "intro_s": 2.5,
                "chapter_card_s": 1.8,
                "beat_gap_s": 0.25,  # 0.25 * 30 = 7.5 frames (worst-case half-frame rounding!)
                "gap_s": 0.4,
                "outro_s": 1.5,
                "chapters": chapters,
            }
            lf = root / "content" / "longform" / "drift_test.json"
            lf.parent.mkdir(parents=True)
            lf.write_text(json.dumps(spec), encoding="utf-8")

            audio_dir = root / "videos" / "video_drift_test" / "uk" / "audio"
            audio_dir.mkdir(parents=True)
            (audio_dir / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")

            with (
                mock.patch("math_books.longform.require_longform_review", return_value={"dossier_sha256": "abc"}),
                mock.patch("math_books.longform.require_manifest_quality"),
                mock.patch("math_books.longform.timing_snapshot", return_value={}),
            ):
                bundle, _, _ = export_longform_bundle(root, "drift_test")

            # Exact total audio duration:
            # intro(2.5) + 10*(card(1.8) + 3*2.35 + 2*0.25) + 9*gap(0.4) + outro(1.5) = 101.1s
            expected_audio_s = 2.5 + 10 * (1.8 + 3 * 2.35 + 2 * 0.25) + 9 * 0.4 + 1.5
            video_s = bundle["totalFrames"] / 30.0
            # Without cumulative rounding, 30 beats + 20 beat_gaps would drift by ~0.83s!
            # With cumulative rounding, drift must be <= 0.5 frame (~0.017s).
            self.assertLessEqual(abs(video_s - expected_audio_s), 0.5 / 30.0 + 1e-6)

            # Segments must remain strictly contiguous
            segs = _plan_render_segments(bundle)
            self.assertEqual(segs[0]["startFrame"], 0)
            self.assertEqual(segs[-1]["endFrame"], bundle["totalFrames"] - 1)
            for prev, nxt in zip(segs, segs[1:], strict=False):
                self.assertEqual(prev["endFrame"] + 1, nxt["startFrame"])

    def test_prune_stale_segments(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            keep = d / "01_ch-aaaa1111.mp4"
            stale = d / "01_ch-old00000.mp4"
            keep.write_bytes(b"ok")
            stale.write_bytes(b"old")
            removed = _prune_stale_segments(d, {keep})
            self.assertEqual(removed, 1)
            self.assertTrue(keep.is_file())
            self.assertFalse(stale.is_file())


if __name__ == "__main__":
    unittest.main()
