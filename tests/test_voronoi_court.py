"""Unit and property-based tests for Voronoi court geometry and quiet background music mixing."""

from __future__ import annotations

import math
import tempfile
import unittest
import wave
from pathlib import Path

import numpy as np
from hypothesis import given, settings
from hypothesis import strategies as st

from math_books.music_tracks import mix_voiceover_with_music, resolve_music_track
from math_books.topics import project_root
from math_books.voronoi_court_scene import (
    COURT_AREA_M2,
    COURT_BOUNDS,
    DEFENSE_BASE,
    OFFENSE_BASE,
    VERTEX_TRIANGLE_DEFENDERS,
    circumcenter_and_radius,
    compute_voronoi_cells,
    polygon_area,
    press_area_summary,
)


class VoronoiGeometryTest(unittest.TestCase):
    def test_base_voronoi_cells_partition_court_area(self) -> None:
        cells = compute_voronoi_cells([*OFFENSE_BASE, *DEFENSE_BASE], COURT_BOUNDS)
        self.assertEqual(len(cells), 10)
        total = sum(polygon_area(c) for c in cells)
        self.assertAlmostEqual(total, COURT_AREA_M2, places=6)
        for cell in cells:
            self.assertGreater(polygon_area(cell), 0.0)

    def test_press_area_summary_reduces_offense_space(self) -> None:
        summary = press_area_summary()
        self.assertGreater(summary["area_before_m2"], summary["area_after_m2"])
        self.assertGreater(summary["pct_drop"], 25.0)
        self.assertLess(summary["pct_drop"], 40.0)

    def test_circumcenter_equidistant_from_three_defenders(self) -> None:
        vx, vy, r = circumcenter_and_radius(*VERTEX_TRIANGLE_DEFENDERS)
        self.assertAlmostEqual(vx, 0.0, places=9)
        self.assertAlmostEqual(vy, 9.0 / 8.0, places=9)
        self.assertAlmostEqual(r, 25.0 / 8.0, places=9)
        for dx, dy in VERTEX_TRIANGLE_DEFENDERS:
            self.assertAlmostEqual(math.hypot(vx - dx, vy - dy), r, places=9)

    def test_collinear_points_raise_value_error(self) -> None:
        with self.assertRaises(ValueError):
            circumcenter_and_radius((0.0, 0.0), (1.0, 1.0), (2.0, 2.0))

    @given(
        st.lists(
            st.tuples(
                st.floats(min_value=-7.0, max_value=7.0, allow_nan=False, allow_infinity=False),
                st.floats(min_value=-6.5, max_value=6.5, allow_nan=False, allow_infinity=False),
            ),
            min_size=2,
            max_size=8,
            unique_by=lambda p: (round(p[0], 2), round(p[1], 2)),
        )
    )
    @settings(max_examples=30, deadline=None)
    def test_voronoi_partition_area_conservation(self, sites: list[tuple[float, float]]) -> None:
        cells = compute_voronoi_cells(sites, COURT_BOUNDS)
        self.assertEqual(len(cells), len(sites))
        total = sum(polygon_area(c) for c in cells)
        self.assertAlmostEqual(total, COURT_AREA_M2, places=3)


class BackgroundMusicMixTest(unittest.TestCase):
    def test_mix_voiceover_with_music_preserves_duration(self) -> None:
        track_path, _ = resolve_music_track(project_root(), "calm_science")
        with tempfile.TemporaryDirectory() as tmp:
            voice_wav = Path(tmp) / "voice.wav"
            out_wav = Path(tmp) / "mixed.wav"
            sr = 24000
            n_frames = sr * 2
            tone = (np.sin(2 * np.pi * 440.0 * np.arange(n_frames) / sr) * 12000).astype(np.int16)
            with wave.open(str(voice_wav), "wb") as wf:
                wf.setnchannels(1)
                wf.setsampwidth(2)
                wf.setframerate(sr)
                wf.writeframes(tone.tobytes())

            dur = mix_voiceover_with_music(voice_wav, track_path, out_wav, gain_db=-18.0)
            self.assertAlmostEqual(dur, 2.0, places=2)
            self.assertTrue(out_wav.is_file())

            with self.assertRaises(ValueError):
                mix_voiceover_with_music(voice_wav, track_path, out_wav, gain_db=-2.0)


if __name__ == "__main__":
    unittest.main()
