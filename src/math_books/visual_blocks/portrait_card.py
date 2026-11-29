"""Portrait showcase block for scientists, historical figures, and featured STEM subjects."""

from __future__ import annotations

import textwrap
from collections.abc import Mapping
from pathlib import Path
from typing import Any

from math_books.themes import CONTENT_MAX_WIDTH, VisualTheme, validate_color_role
from math_books.visual_blocks import (
    VisualBlockSpec,
    localized_label,
    register_visual_block,
    require_localized_label,
)
from math_books.visual_blocks.image_stage import _resolve_asset

_ALLOWED_FRAMES = frozenset({"circle", "rounded", "none"})


def validate_params(params: Mapping[str, Any], translations: Mapping[str, Mapping[str, Any]], context: str) -> None:
    image = params.get("image")
    if not isinstance(image, str) or not image.strip():
        raise ValueError(f"{context}: portrait_card requires a relative 'image' path (.svg/.png/.jpg)")
    resolved = _resolve_asset(image)
    if not resolved.is_file():
        raise ValueError(f"{context}: portrait_card asset not found: {image}")
    frame = params.get("frame", "circle")
    if not isinstance(frame, str) or frame not in _ALLOWED_FRAMES:
        raise ValueError(f"{context}: portrait_card frame must be one of {sorted(_ALLOWED_FRAMES)}")
    if "border_role" in params:
        validate_color_role(params["border_role"], f"{context}.border_role")
    name_key = params.get("name_label")
    if not isinstance(name_key, str) or not name_key.strip():
        raise ValueError(f"{context}: portrait_card requires 'name_label'")
    require_localized_label(translations, name_key, context)
    for opt_key in ("meta_label", "quote_label"):
        val = params.get(opt_key)
        if val is not None:
            if not isinstance(val, str) or not val.strip():
                raise ValueError(f"{context}: {opt_key} must be a non-empty string when provided")
            require_localized_label(translations, val, context)


def build(theme: VisualTheme, _language: str, row: Mapping[str, Any]) -> dict[str, Any]:
    from manim import (
        DOWN,
        UP,
        Circle,
        Group,
        ImageMobject,
        MathTex,
        RoundedRectangle,
        SVGMobject,
        Text,
        VGroup,
    )

    params = row["visual"]["params"]
    frame_style = params.get("frame", "circle")
    border_color = theme.color_for(params.get("border_role", "primary"))

    title = Text(row["title"], font=theme.font, font_size=36, weight="BOLD", color=theme.secondary)
    if title.width > CONTENT_MAX_WIDTH:
        title.scale_to_fit_width(CONTENT_MAX_WIDTH)
    if title.height > 0.9:
        title.scale_to_fit_height(0.9)
    title.move_to(UP * 6.2)

    asset_path = _resolve_asset(params["image"])
    if asset_path.suffix.lower() == ".svg":
        img: Any = SVGMobject(str(asset_path))
    else:
        img = ImageMobject(str(asset_path))

    max_dim = 3.7 if frame_style == "circle" else 3.8
    if img.width > max_dim:
        img.scale_to_fit_width(max_dim)
    if img.height > max_dim:
        img.scale_to_fit_height(max_dim)
    img.move_to(UP * 2.5)

    if frame_style == "circle":
        radius = max(img.width, img.height) / 2
        halo = Circle(
            radius=radius + 0.14,
            fill_color=theme.card_bg,
            fill_opacity=0.9,
            stroke_color=border_color,
            stroke_width=4.5,
        ).move_to(img.get_center())
        portrait: Any = Group(halo, img)
    elif frame_style == "rounded":
        pad = 0.2
        card = RoundedRectangle(
            corner_radius=0.28,
            width=img.width + pad,
            height=img.height + pad,
            fill_color=theme.card_bg,
            fill_opacity=0.92,
            stroke_color=border_color,
            stroke_width=4.0,
        ).move_to(img.get_center())
        portrait = Group(card, img)
    else:
        portrait = img

    name_raw = localized_label(row, params["name_label"])
    name = Text(name_raw, font=theme.font, font_size=36, weight="BOLD", color=theme.text_primary)
    if name.width > 7.4:
        name.scale_to_fit_width(7.4)
    if name.height > 0.65:
        name.scale_to_fit_height(0.65)
    name.move_to(DOWN * 0.25)

    objects: dict[str, Any] = {"title": title, "portrait": portrait, "name": name}

    if params.get("meta_label"):
        meta_raw = localized_label(row, params["meta_label"])
        meta = Text(meta_raw, font=theme.font, font_size=24, color=theme.text_muted)
        if meta.width > 7.4:
            meta.scale_to_fit_width(7.4)
        if meta.height > 0.45:
            meta.scale_to_fit_height(0.45)
        meta.move_to(DOWN * 1.0)
        objects["meta"] = meta

    if row.get("formula"):
        formula = MathTex(row["formula"], font_size=46, color=theme.primary)
        if formula.width > 7.4:
            formula.scale_to_fit_width(7.4)
        if formula.height > 1.2:
            formula.scale_to_fit_height(1.2)
        formula.move_to(DOWN * 2.35)
        objects["formula"] = formula

    if params.get("quote_label"):
        q_raw = localized_label(row, params["quote_label"])
        q_wrapped = "\n".join(textwrap.wrap(q_raw, width=34) or [q_raw])
        q_txt = Text(q_wrapped, font=theme.font, font_size=25, color=theme.text_primary, line_spacing=1.22)
        if q_txt.width > 6.8:
            q_txt.scale_to_fit_width(6.8)
        if q_txt.height > 1.35:
            q_txt.scale_to_fit_height(1.35)
        q_box = RoundedRectangle(
            corner_radius=0.24,
            width=max(q_txt.width + 0.75, 5.2),
            height=q_txt.height + 0.48,
            fill_color=theme.card_bg,
            fill_opacity=0.95,
            stroke_color=theme.secondary,
            stroke_width=2.5,
        )
        q_txt.move_to(q_box.get_center())
        objects["quote"] = VGroup(q_box, q_txt).move_to(DOWN * 4.45)

    return objects


def _available_targets(params: Mapping[str, Any], formula: str) -> frozenset[str]:
    targets = {"title", "portrait", "name"}
    if params.get("meta_label"):
        targets.add("meta")
    if formula:
        targets.add("formula")
    if params.get("quote_label"):
        targets.add("quote")
    return frozenset(targets)


def register() -> None:
    register_visual_block(
        VisualBlockSpec(
            name="portrait_card",
            pack="core",
            description=(
                "Showcases a scientist portrait or featured image with theme-colored medallion/card frame, "
                "name, metadata, optional formula, and quote/fact box."
            ),
            cue_targets=frozenset({"title", "portrait", "name", "meta", "formula", "quote"}),
            params_schema={
                "image": "Project-relative path to a local .png, .jpg, or .svg portrait/image asset",
                "name_label": "Label key in translations.<lang>.labels for the subject name",
                "meta_label": "Optional label key for years/role subtitle",
                "quote_label": "Optional label key for bottom quote or key fact card",
                "frame": "Optional frame style: 'circle' (default), 'rounded', or 'none'",
                "border_role": "Optional theme color role for the frame border (default: 'primary')",
            },
            validate_params=validate_params,
            build=build,
            source_file=Path(__file__),
            available_targets=_available_targets,
        )
    )
