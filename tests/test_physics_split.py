"""Tests for physics_split visual block (all 3 modes) and the 3 new physics/engineering bank scenarios."""

from __future__ import annotations

import unittest

from math_books.content_bank import load_bank_entry, query_bank
from math_books.themes import get_theme
from math_books.topics import project_root
from math_books.video_ui import (
    DEFAULT_ALLOWED_OVERLAP_PAIRS,
    check_mobjects_frame_bounds,
    require_no_mobject_overlaps,
)
from math_books.visual_blocks import get_visual_block


class TestPhysicsSplitAndBankEntries(unittest.TestCase):
    def test_all_three_physics_split_modes_build_within_bounds_and_no_overlaps(self) -> None:
        spec = get_visual_block("physics_split")
        root = project_root()
        for entry_id, expected_mode in (
            ("basketball_planet_gravity", "gravity_compare"),
            ("robot_arm_trigonometry", "robot_arm"),
            ("water_tank_derivative", "tank_fill"),
        ):
            entry = load_bank_entry(root, entry_id)
            draft = entry["lesson_draft"]
            theme = get_theme(draft["theme"])
            split_scenes = [s for s in draft["scenes"] if s.get("visual", {}).get("template") == "physics_split"]
            self.assertEqual(len(split_scenes), 1, f"{entry_id} should have one physics_split scene")
            scene = split_scenes[0]
            self.assertEqual(scene["visual"]["params"]["mode"], expected_mode)
            tr = scene["translations"]["uk"]
            row = {
                "title": tr["title"],
                "body": tr["body"],
                "formula": scene.get("formula", ""),
                "labels": tr.get("labels", {}),
                "visual": scene["visual"],
            }
            objects = spec.build(theme, "uk", row)
            require_no_mobject_overlaps(
                objects, allowed_pairs=DEFAULT_ALLOWED_OVERLAP_PAIRS | spec.allowed_overlap_pairs
            )
            check_mobjects_frame_bounds(objects.values())

    def test_bank_index_queries_physics_split_scenarios(self) -> None:
        root = project_root()
        matches = query_bank(root, template="physics_split")
        ids = {item["id"] for item in matches}
        self.assertTrue({"basketball_planet_gravity", "robot_arm_trigonometry", "water_tank_derivative"} <= ids)


if __name__ == "__main__":
    unittest.main()
