"""Exact outcome and configuration checks for the underdog short."""

import copy
import json
import tempfile
import unittest
from fractions import Fraction
from pathlib import Path
from unittest.mock import patch

from math_books.lessons import validate_lesson_data
from math_books.topics import get_topic

ROOT = Path(__file__).resolve().parents[1]


class UnderdogModelTests(unittest.TestCase):
    def test_equal_means_different_strict_win_chances(self):
        from math_books.underdog_model import score_distribution, win_probability

        for points, probability in [(2, Fraction(3, 4)), (3, Fraction(1, 2))]:
            distribution = score_distribution(6, points, probability)
            self.assertEqual(sum(distribution.values()), 1)
            self.assertEqual(sum(score * mass for score, mass in distribution.items()), 9)
        self.assertEqual(win_probability(6, 2, Fraction(3, 4), 10), Fraction(729, 4096))
        self.assertEqual(win_probability(6, 3, Fraction(1, 2), 10), Fraction(11, 32))
        self.assertEqual(win_probability(6, 2, Fraction(3, 4), 12), 0)
        self.assertEqual(win_probability(6, 3, Fraction(1, 2), 12), Fraction(7, 64))

    def test_boundaries_and_invalid_inputs(self):
        from math_books.underdog_model import score_distribution

        self.assertEqual(score_distribution(0, 2, Fraction(1, 2)), {0: Fraction(1)})
        self.assertEqual(score_distribution(6, 3, Fraction(0))[0], 1)
        self.assertEqual(score_distribution(6, 3, Fraction(1))[18], 1)
        for args in [(-1, 2, Fraction(1, 2)), (6, 0, Fraction(1, 2)), (6, 2, Fraction(3, 2))]:
            with self.assertRaises(ValueError):
                score_distribution(*args)


class VoiceoverMusicConfigTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((ROOT / "content/lessons/language_demo.json").read_text())
        self.data.update(bg_music_track="energetic_stem", bg_music_gain_db=-26.0)

    def test_music_survives_discovery(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            directory = root / "content/lessons"
            directory.mkdir(parents=True)
            (directory / "language_demo.json").write_text(json.dumps(self.data))
            topic = get_topic("language_demo", "ru", root)
            self.assertEqual(topic.bg_music_track, "energetic_stem")
            self.assertEqual(topic.bg_music_gain_db, -26.0)

    def test_reject_invalid_gain_and_track(self):
        for gain in [True, float("nan"), float("inf"), -61, -5, 1, "quiet"]:
            data = copy.deepcopy(self.data)
            data["bg_music_gain_db"] = gain
            with self.subTest(gain=gain), self.assertRaises(ValueError):
                validate_lesson_data(data, "language_demo")
        self.data["bg_music_track"] = "../secret"
        with self.assertRaises(ValueError):
            validate_lesson_data(self.data, "language_demo")


class RiskVisualTests(unittest.TestCase):
    def test_active_wait_reaches_exact_allocated_frames(self):
        from manim import Dot, tempconfig

        from math_books.localized_lesson_scene import LocalizedLessonScene

        class TimingScene(LocalizedLessonScene):
            def construct(self):
                self._segment_start = self.renderer.time
                dot = Dot()
                dot.add_updater(lambda mob, dt: mob.rotate(dt))
                self.add(dot)
                self._pad(172 / 30)

        with (
            tempfile.TemporaryDirectory() as tmp,
            tempconfig(
                {
                    "media_dir": tmp,
                    "dry_run": True,
                    "disable_caching": True,
                    "pixel_width": 90,
                    "pixel_height": 160,
                    "frame_rate": 30,
                    "progress_bar": "none",
                    "verbosity": "ERROR",
                }
            ),
        ):
            scene = TimingScene()
            scene.render()
            self.assertEqual(round(scene.renderer.time * 30), 172)

    def test_fadein_copies_do_not_advance_the_live_throw(self):
        import numpy as np
        from manim import UP, FadeIn

        from math_books.lessons import load_lesson
        from math_books.themes import get_theme
        from math_books.visual_blocks import get_visual_block

        row = load_lesson(ROOT, "underdog_variance", "ru")[1]
        panel = get_visual_block("basketball_risk").build(get_theme("basketball_dark"), "ru", row)["panel_a"]
        ball = next(mob for mob in panel.get_family() if mob.updaters)
        start = ball.get_center().copy()
        entrance = FadeIn(panel, shift=UP * 0.25, run_time=0.4)
        entrance.begin()
        for frame in range(12):
            entrance.interpolate((frame + 1) / 12)
            entrance.update_mobjects(1 / 30)
        entrance.finish()
        ball.update(0)
        self.assertTrue(np.allclose(ball.get_center(), start), "Entrance copies must not consume the live shot clock")

    def test_changed_ball_asset_changes_render_fingerprint(self):
        from math_books.video_builder import render_fingerprint

        topic = get_topic("underdog_variance", "ru", ROOT)
        with tempfile.TemporaryDirectory() as tmp:
            asset = Path(tmp) / "ball.png"
            asset.write_bytes(b"original image")
            with patch("math_books.image_assets.resolve_image_asset", return_value=(asset, {})):
                before = render_fingerprint(topic, ROOT, [], snapshot={}, events={})
                asset.write_bytes(b"changed image")
                after = render_fingerprint(topic, ROOT, [], snapshot={}, events={})
            self.assertNotEqual(before, after)

    def test_render_sources_include_imported_exact_model(self):
        from math_books.visual_blocks import visual_source_files

        self.assertIn(ROOT / "src/math_books/underdog_model.py", visual_source_files())

    def test_modes_fit_safe_frame_without_cross_panel_overlap(self):
        from math_books.themes import get_theme
        from math_books.video_ui import check_mobjects_frame_bounds, require_no_mobject_overlaps
        from math_books.visual_blocks import get_visual_block

        spec = get_visual_block("basketball_risk")
        labels = {
            "a": "Двухочковые",
            "b": "Трёхочковые",
            "footer": "Ничья не считается победой",
            "axis": "Очки за серию",
            "probability": "Вероятность",
            "threshold": "Соперник: 10",
            "question": "Значит, трёхочковые — плохая идея?",
            "misses": "ПРОМАХОВ ПОДРЯД",
            "tie": "МАКСИМУМ — НИЧЬЯ",
            "win": "ДЛЯ ПОБЕДЫ",
            "mean": "Среднее",
            "hits": "попаданий",
            "chance": "Шанс победы",
        }
        translations = {lang: {"labels": labels} for lang in ("ru", "uk", "en")}
        for mode in ("nba_streak", "setup", "outcomes", "distribution", "challenge"):
            with self.subTest(mode=mode):
                params = {"mode": mode}
                spec.validate_params(params, translations, "test")
                row = {
                    "title": "Мажешь чаще — побеждаешь чаще?",
                    "body": "Учебная модель: шесть независимых бросков.",
                    "labels": labels,
                    "visual": {"template": spec.name, "params": params},
                }
                objects = spec.build(get_theme("basketball_dark"), "ru", row)
                require_no_mobject_overlaps(objects)
                self.assertIsNone(check_mobjects_frame_bounds(list(objects.values())))


if __name__ == "__main__":
    unittest.main()
