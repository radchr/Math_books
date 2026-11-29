"""Tests for reusable image asset bank (Pillow preprocessing, manifest provenance, CLI, portrait_card)."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from PIL import Image

from math_books.image_assets import (
    IMAGE_PRESETS,
    IMAGE_TONES,
    import_image_asset,
    load_image_catalog,
    process_image,
    query_image_catalog,
    resolve_image_asset,
)
from math_books.visual_blocks import get_visual_block


class TestImageAssets(unittest.TestCase):
    def _make_sample_rgb(self, path: Path, size: tuple[int, int] = (400, 500)) -> Path:
        img = Image.new("RGB", size, color=(210, 180, 140))
        img.save(path, format="PNG")
        return path

    def test_all_presets_and_tones_produce_rgba_within_bounds(self) -> None:
        src = Image.new("RGB", (600, 800), color=(180, 160, 130))
        for preset in IMAGE_PRESETS:
            for tone in IMAGE_TONES:
                out = process_image(src, preset=preset, tone=tone, crop="top", max_size=256)
                self.assertEqual(out.mode, "RGBA")
                self.assertLessEqual(out.width, 256)
                self.assertLessEqual(out.height, 256)
                if preset == "portrait_circle":
                    self.assertEqual(out.width, out.height)
                    alpha = out.getchannel("A")
                    # Corners must be transparent after circle mask
                    self.assertEqual(alpha.getpixel((0, 0)), 0)
                    # Center must be opaque for non-chalk tones
                    if tone != "invert_chalk":
                        center_alpha = alpha.getpixel((out.width // 2, out.height // 2))
                        assert isinstance(center_alpha, int)
                        self.assertGreater(center_alpha, 240)

    def test_import_query_and_resolve_with_checksum_verification(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            src = self._make_sample_rgb(root / "raw_portrait.png")
            entry = import_image_asset(
                root,
                image_id="test_euler",
                title="Test Euler",
                license_str="Public Domain",
                author="Wikimedia",
                source_path=src,
                preset="portrait_circle",
                tone="warm_mono",
                crop="top",
                max_size=256,
                tags=["scientist", "portrait"],
            )
            self.assertEqual(entry["asset_path"], "assets/images/test_euler.png")
            self.assertEqual(entry["width"], 256)
            self.assertEqual(entry["height"], 256)

            catalog = load_image_catalog(root)
            self.assertIn("test_euler", catalog)
            self.assertEqual(len(query_image_catalog(root, preset="portrait_circle", tag="scientist")), 1)
            self.assertEqual(len(query_image_catalog(root, preset="raw")), 0)

            resolved, meta = resolve_image_asset(root, "test_euler")
            self.assertTrue(resolved.is_file())
            self.assertEqual(meta["sha256"], entry["sha256"])

            # Duplicate import without overwrite fails
            with self.assertRaises(FileExistsError):
                import_image_asset(
                    root,
                    image_id="test_euler",
                    title="Test Euler",
                    license_str="Public Domain",
                    author="Wikimedia",
                    source_path=src,
                )

            # Corrupting the file breaks checksum verification
            resolved.write_bytes(b"corrupted")
            with self.assertRaises(ValueError):
                resolve_image_asset(root, "test_euler")

    def test_portrait_card_registered_and_validates(self) -> None:
        spec = get_visual_block("portrait_card")
        self.assertEqual(spec.pack, "core")
        self.assertIn("portrait", spec.cue_targets)
        self.assertIn("quote", spec.cue_targets)

        translations = {
            lang: {"labels": {"name": "Euler", "meta": "1707-1783", "quote": "Identity"}} for lang in ("uk", "ru", "en")
        }
        # Existing SVG asset in repo passes validation
        spec.validate_params(
            {
                "image": "assets/diagrams/echo_wave.svg",
                "name_label": "name",
                "meta_label": "meta",
                "quote_label": "quote",
                "frame": "circle",
                "border_role": "secondary",
            },
            translations,
            "test",
        )
        with self.assertRaises(ValueError):
            spec.validate_params(
                {"image": "assets/diagrams/echo_wave.svg", "name_label": "name", "frame": "hexagon"},
                translations,
                "test",
            )

    def test_image_stage_frame_validation(self) -> None:
        spec = get_visual_block("image_stage")
        translations = {lang: {"labels": {"cap": "Caption"}} for lang in ("uk", "ru", "en")}
        spec.validate_params(
            {
                "image": "assets/diagrams/echo_wave.svg",
                "caption_label": "cap",
                "frame": "rounded",
                "border_role": "primary",
            },
            translations,
            "test",
        )
        with self.assertRaises(ValueError):
            spec.validate_params(
                {"image": "assets/diagrams/echo_wave.svg", "frame": "invalid"},
                translations,
                "test",
            )

    def test_repo_image_bank_and_default_basketball_sprite(self) -> None:
        from math_books.topics import project_root
        from math_books.video_ui import DEFAULT_BASKETBALL_IMAGE_ID, make_basketball_sprite

        root = project_root()
        ball_path, ball_meta = resolve_image_asset(root, DEFAULT_BASKETBALL_IMAGE_ID)
        self.assertTrue(ball_path.is_file())
        self.assertEqual(ball_meta.get("default_for"), "basketball")
        euler_path, _ = resolve_image_asset(root, "euler_portrait")
        self.assertTrue(euler_path.is_file())

        small_ball = make_basketball_sprite(diameter=0.8)
        big_ball = make_basketball_sprite(diameter=2.0, z_index=12.0)
        self.assertAlmostEqual(small_ball.width, 0.8, places=2)
        self.assertAlmostEqual(big_ball.width, 2.0, places=2)
        self.assertEqual(small_ball.z_index, 10.0)
        self.assertEqual(big_ball.z_index, 12.0)


if __name__ == "__main__":
    unittest.main()
