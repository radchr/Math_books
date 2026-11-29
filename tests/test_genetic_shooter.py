"""Unit tests for the 2D basketball ballistics & two-phase genetic algorithm model."""

from __future__ import annotations

import math
import unittest

from math_books.genetic_shooter import (
    ShotConfig,
    evaluate_shot,
    exact_speed_for_angle,
    noisy_swish_rate,
    run_two_phase_evolution,
    sample_trajectory_points,
)


class TestGeneticShooter(unittest.TestCase):
    def test_exact_speed_passes_through_rim_center(self) -> None:
        cfg = ShotConfig()
        for angle in (42.0, 48.0, 52.0, 58.0):
            v = exact_speed_for_angle(angle, cfg)
            self.assertIsNotNone(v)
            assert v is not None
            out = evaluate_shot(v, angle, cfg)
            self.assertTrue(out.reaches_rim)
            self.assertAlmostEqual(out.x_error_m, 0.0, places=5)
            self.assertTrue(out.swish)
            self.assertGreater(out.swish_margin_m, 0.0)

    def test_shallow_entry_cannot_swish_geometrically(self) -> None:
        cfg = ShotConfig()
        # Below arcsin(r_ball / R_rim) ~ 31.7 deg entry angle, clean swish margin is <= 0
        v = exact_speed_for_angle(35.0, cfg)
        self.assertIsNotNone(v)
        assert v is not None
        out = evaluate_shot(v, 35.0, cfg)
        self.assertTrue(out.reaches_rim)
        self.assertLess(out.entry_angle_deg, math.degrees(math.asin(cfg.ball_radius_m / cfg.rim_radius_m)))
        self.assertFalse(out.swish)
        self.assertLessEqual(out.swish_margin_m, 0.0)

    def test_rainbow_arc_beats_flat_shot_under_hand_tremor(self) -> None:
        cfg = ShotConfig()
        v_flat = exact_speed_for_angle(42.0, cfg)
        v_rainbow = exact_speed_for_angle(52.0, cfg)
        assert v_flat is not None and v_rainbow is not None
        flat_rate = noisy_swish_rate(v_flat, 42.0, angle_noise_deg=0.8, speed_noise_rel=0.005, n_trials=2000, cfg=cfg)
        rainbow_rate = noisy_swish_rate(
            v_rainbow, 52.0, angle_noise_deg=0.8, speed_noise_rel=0.005, n_trials=2000, cfg=cfg
        )
        self.assertGreater(rainbow_rate, flat_rate * 2.5)

    def test_two_phase_evolution_lifts_arc_and_boosts_robustness(self) -> None:
        rep = run_two_phase_evolution(seed=2026)
        self.assertEqual(rep.phase1_shots, 500)
        self.assertEqual(rep.phase2_shots, 50000)
        self.assertEqual(rep.total_shots, 50500)
        # Phase 1 robot hits with zero noise using a flat arc, then breaks under tremor
        self.assertTrue(rep.robot_zero_noise_swish)
        self.assertLess(rep.robot_angle_deg, 45.0)
        self.assertLess(rep.robot_noisy_swish_rate, 0.25)
        # Phase 2 organically evolves upward to the ~50-56 deg rainbow optimum
        self.assertGreaterEqual(rep.evolved_angle_deg, 50.0)
        self.assertLessEqual(rep.evolved_angle_deg, 56.0)
        self.assertGreater(rep.evolved_noisy_swish_rate, rep.robot_noisy_swish_rate * 3.0)
        self.assertGreaterEqual(len(rep.snapshots), 7)

    def test_sample_trajectory_starts_at_release_and_reaches_rim(self) -> None:
        cfg = ShotConfig()
        v = exact_speed_for_angle(52.0, cfg)
        assert v is not None
        pts = sample_trajectory_points(v, 52.0, n_points=40, cfg=cfg)
        self.assertEqual(len(pts), 40)
        self.assertAlmostEqual(pts[0][0], 0.0, places=5)
        self.assertAlmostEqual(pts[0][1], cfg.release_height_m, places=5)
        self.assertAlmostEqual(pts[-1][0], cfg.distance_m, places=2)
        self.assertAlmostEqual(pts[-1][1], cfg.rim_height_m, places=2)


if __name__ == "__main__":
    unittest.main()
