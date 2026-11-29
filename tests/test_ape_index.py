"""Unit and property-based tests for Ape Index & Cube Law defensive reach geometry."""

from __future__ import annotations

import unittest
from fractions import Fraction

from hypothesis import given, settings
from hypothesis import strategies as st

from math_books.ape_index_scene import (
    WEMBY_APE_INDEX_CM,
    hemisphere_volume_m3,
    reach_scaling_metrics,
)


class ApeIndexCubeLawTest(unittest.TestCase):
    def test_ten_percent_reach_scaling_exact(self) -> None:
        m = reach_scaling_metrics(Fraction(11, 10))
        self.assertEqual(m["area_factor"], Fraction(121, 100))
        self.assertEqual(m["volume_factor"], Fraction(1331, 1000))
        self.assertEqual(m["area_gain_pct"], Fraction(21, 1))
        self.assertEqual(m["volume_gain_pct"], Fraction(331, 10))
        self.assertEqual(WEMBY_APE_INDEX_CM, 20)

    def test_twenty_percent_challenge_scaling_exact(self) -> None:
        m = reach_scaling_metrics(Fraction(6, 5))
        self.assertEqual(m["volume_factor"], Fraction(216, 125))
        self.assertEqual(m["volume_gain_pct"], Fraction(364, 5))  # 72.8%

    @given(
        st.floats(min_value=0.5, max_value=3.0, allow_nan=False, allow_infinity=False),
        st.floats(min_value=1.01, max_value=1.5, allow_nan=False, allow_infinity=False),
    )
    @settings(max_examples=30, deadline=None)
    def test_hemisphere_volume_scales_strictly_as_cube(self, r_m: float, k: float) -> None:
        v0 = hemisphere_volume_m3(r_m)
        v1 = hemisphere_volume_m3(r_m * k)
        self.assertAlmostEqual(v1 / v0, k**3, places=9)


if __name__ == "__main__":
    unittest.main()
