"""Unit and property-based tests for NBA/FIBA corner three-pointer geometry."""

from __future__ import annotations

import math
import unittest

from hypothesis import given, settings
from hypothesis import strategies as st

from math_books.corner_three_scene import (
    NBA_CORNER_DIST_M,
    corner_line_distance_m,
    fiba_three_point_metrics,
    nba_three_point_metrics,
)


class CornerThreeGeometryTest(unittest.TestCase):
    def test_nba_metrics_exact(self) -> None:
        m = nba_three_point_metrics()
        self.assertAlmostEqual(m["gap_uncut_cm"], 38.1, places=4)
        self.assertAlmostEqual(m["gap_cut_cm"], 91.44, places=4)
        self.assertAlmostEqual(m["saved_cm"], 53.34, places=4)
        self.assertAlmostEqual(math.hypot(m["corner_dist_m"], m["break_y_m"]), m["arc_radius_m"], places=9)

    def test_fiba_metrics_exact(self) -> None:
        m = fiba_three_point_metrics()
        self.assertAlmostEqual(m["gap_uncut_cm"], 75.0, places=4)
        self.assertAlmostEqual(m["gap_cut_cm"], 90.0, places=4)
        self.assertAlmostEqual(m["saved_cm"], 15.0, places=4)

    @given(st.floats(min_value=0.05, max_value=2.7, allow_nan=False, allow_infinity=False))
    @settings(max_examples=30, deadline=None)
    def test_stepping_along_straight_corner_line_strictly_increases_distance(self, dy_m: float) -> None:
        d0 = corner_line_distance_m(NBA_CORNER_DIST_M, 0.0)
        d1 = corner_line_distance_m(NBA_CORNER_DIST_M, dy_m)
        self.assertGreater(d1, d0)


if __name__ == "__main__":
    unittest.main()
