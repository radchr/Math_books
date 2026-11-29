"""Synchronized 9:16 top-simulation / bottom-graph visual block (gravity, robot arm, water tank)."""

from __future__ import annotations

import math
import textwrap
from collections.abc import Mapping
from pathlib import Path
from typing import Any

import numpy as np

from math_books.themes import CONTENT_MAX_WIDTH, VisualTheme, validate_color_role
from math_books.visual_blocks import (
    VisualBlockSpec,
    localized_label,
    parse_exact_fraction,
    register_visual_block,
    require_localized_label,
)

PHYSICS_SPLIT_MODES = frozenset({"gravity_compare", "robot_arm", "tank_fill"})


def validate_params(params: Mapping[str, Any], translations: Mapping[str, Mapping[str, Any]], context: str) -> None:
    mode = params.get("mode")
    if not isinstance(mode, str) or mode not in PHYSICS_SPLIT_MODES:
        raise ValueError(f"{context}: physics_split mode must be one of {sorted(PHYSICS_SPLIT_MODES)}")

    if mode == "gravity_compare":
        v0 = parse_exact_fraction(params.get("v0", "10"), f"{context}.v0")
        if v0 <= 0:
            raise ValueError(f"{context}.v0: must be positive")
        series = params.get("series")
        if not isinstance(series, list) or not (2 <= len(series) <= 3):
            raise ValueError(f"{context}: gravity_compare requires 2..3 items in 'series'")
        for idx, item in enumerate(series):
            if not isinstance(item, dict):
                raise ValueError(f"{context}.series[{idx}]: must be an object")
            label_key = item.get("label")
            if not isinstance(label_key, str) or not label_key.strip():
                raise ValueError(f"{context}.series[{idx}]: requires non-empty 'label'")
            require_localized_label(translations, label_key, f"{context}.series[{idx}]")
            g_val = parse_exact_fraction(item.get("g"), f"{context}.series[{idx}].g")
            if g_val <= 0:
                raise ValueError(f"{context}.series[{idx}].g: must be positive")
            if "color" in item:
                validate_color_role(item["color"], f"{context}.series[{idx}].color")
        if "use_basketball" in params and not isinstance(params["use_basketball"], bool):
            raise ValueError(f"{context}.use_basketball: must be boolean")

    elif mode == "robot_arm":
        for field in ("l1", "l2"):
            val = parse_exact_fraction(params.get(field), f"{context}.{field}")
            if val <= 0:
                raise ValueError(f"{context}.{field}: must be positive")
        for field in ("theta1_deg", "theta2_deg"):
            val = parse_exact_fraction(params.get(field), f"{context}.{field}")
            if not (-180 <= float(val) <= 180):
                raise ValueError(f"{context}.{field}: must be in [-180, 180]")

    elif mode == "tank_fill":
        phases = params.get("phases")
        if not isinstance(phases, list) or not (2 <= len(phases) <= 3):
            raise ValueError(f"{context}: tank_fill requires 2..3 items in 'phases'")
        for idx, item in enumerate(phases):
            if not isinstance(item, dict):
                raise ValueError(f"{context}.phases[{idx}]: must be an object")
            label_key = item.get("label")
            if not isinstance(label_key, str) or not label_key.strip():
                raise ValueError(f"{context}.phases[{idx}]: requires non-empty 'label'")
            require_localized_label(translations, label_key, f"{context}.phases[{idx}]")
            rate = parse_exact_fraction(item.get("rate"), f"{context}.phases[{idx}].rate")
            dur = parse_exact_fraction(item.get("duration"), f"{context}.phases[{idx}].duration")
            if rate < 0:
                raise ValueError(f"{context}.phases[{idx}].rate: must be non-negative")
            if dur <= 0:
                raise ValueError(f"{context}.phases[{idx}].duration: must be positive")
            if "color" in item:
                validate_color_role(item["color"], f"{context}.phases[{idx}].color")

    for opt_key in ("stage_label", "graph_label", "caption_label"):
        val = params.get(opt_key)
        if val is not None:
            if not isinstance(val, str) or not val.strip():
                raise ValueError(f"{context}: {opt_key} must be a non-empty string when provided")
            require_localized_label(translations, val, context)


def _panel_card(theme: VisualTheme, width: float, height: float, center_y: float, stroke_color: str) -> Any:
    from manim import UP, RoundedRectangle

    return RoundedRectangle(
        corner_radius=0.26,
        width=width,
        height=height,
        fill_color=theme.card_bg,
        fill_opacity=0.92,
        stroke_color=stroke_color,
        stroke_width=2.2,
    ).move_to(UP * center_y)


def _build_gravity_compare(theme: VisualTheme, row: Mapping[str, Any], params: Mapping[str, Any]) -> tuple[Any, Any]:
    from manim import (
        DOWN,
        LEFT,
        RIGHT,
        Axes,
        Circle,
        DashedLine,
        Dot,
        Group,
        Line,
        Text,
        VGroup,
    )

    from math_books.video_ui import make_basketball_sprite

    v0 = float(parse_exact_fraction(params.get("v0", "10"), "v0"))
    series = params["series"]
    use_ball = bool(params.get("use_basketball", True))
    default_roles = ("primary", "secondary", "positive")

    stage_box = _panel_card(theme, 7.4, 4.0, 3.15, theme.primary)
    stage_items: list[Any] = [stage_box]
    if params.get("stage_label"):
        st_lbl = Text(
            localized_label(row, params["stage_label"]), font=theme.font, font_size=20, color=theme.text_muted
        )
        if st_lbl.width > 6.8:
            st_lbl.scale_to_fit_width(6.8)
        st_lbl.move_to(stage_box.get_top() + DOWN * 0.30)
        stage_items.append(st_lbl)

    parsed: list[tuple[str, float, str, float, float]] = []
    for idx, item in enumerate(series):
        g_val = float(parse_exact_fraction(item["g"], "g"))
        h_max = (v0 * v0) / (2.0 * g_val)
        t_flight = (2.0 * v0) / g_val
        color = theme.color_for(item.get("color", default_roles[idx % len(default_roles)]))
        parsed.append((localized_label(row, item["label"]), g_val, color, h_max, t_flight))

    max_h = max(p[3] for p in parsed)
    max_t = max(p[4] for p in parsed)

    ground_y = stage_box.get_bottom()[1] + 0.62
    top_y = stage_box.get_top()[1] - 1.22
    usable_h = top_y - ground_y
    ground = Line(
        np.array([-3.2, ground_y, 0.0]), np.array([3.2, ground_y, 0.0]), color=theme.text_muted, stroke_width=2.0
    ).set_z_index(1)
    stage_items.append(ground)

    n = len(parsed)
    xs = np.linspace(-2.1, 2.1, n)
    for (name, _g_val, color, h_max, _t_flight), x_pos in zip(parsed, xs, strict=True):
        frac = h_max / max_h
        ball_y = ground_y + 0.25 + frac * (usable_h - 0.35)
        guide = DashedLine(
            np.array([x_pos, ground_y, 0.0]),
            np.array([x_pos, ball_y, 0.0]),
            color=color,
            stroke_width=3.0,
        ).set_z_index(2)
        stage_items.append(guide)
        if use_ball:
            ball: Any = make_basketball_sprite(diameter=0.62, z_index=10.0).move_to(np.array([x_pos, ball_y, 0.0]))
            ring = Circle(radius=0.35, color=color, stroke_width=2.6).move_to(ball.get_center()).set_z_index(9)
            stage_items.extend([ring, ball])
        else:
            stage_items.append(Dot(np.array([x_pos, ball_y, 0.0]), radius=0.22, color=color).set_z_index(10))

        h_tag = Text(f"{h_max:.1f} m", font=theme.font, font_size=19, weight="BOLD", color=color)
        h_tag.move_to(np.array([x_pos, ball_y + 0.52, 0.0]))
        name_tag = Text(name, font=theme.font, font_size=20, color=theme.text_primary)
        if name_tag.width > 2.0:
            name_tag.scale_to_fit_width(2.0)
        name_tag.move_to(np.array([x_pos, ground_y - 0.32, 0.0]))
        stage_items.extend([h_tag, name_tag])

    stage_group = Group(*stage_items)

    # Bottom synchronized y(t) graph
    graph_box = _panel_card(theme, 7.4, 3.6, -1.45, theme.secondary)
    axes = Axes(
        x_range=[0, max_t * 1.06, max(1.0, round(max_t / 4, 1))],
        y_range=[0, max_h * 1.15, max(1.0, round(max_h / 3, 1))],
        x_length=5.8,
        y_length=2.25,
        tips=False,
        axis_config={"color": theme.text_muted, "stroke_width": 2.0, "include_numbers": False},
    ).move_to(graph_box.get_center() + DOWN * 0.15 + RIGHT * 0.12)

    graph_items: list[Any] = [graph_box, axes]
    if params.get("graph_label"):
        g_lbl = Text(localized_label(row, params["graph_label"]), font=theme.font, font_size=20, color=theme.text_muted)
        if g_lbl.width > 6.8:
            g_lbl.scale_to_fit_width(6.8)
        g_lbl.move_to(graph_box.get_top() + DOWN * 0.28)
        graph_items.append(g_lbl)

    x_lbl = Text("t (s)", font=theme.font, font_size=18, color=theme.text_muted).next_to(
        axes.x_axis.get_end(), DOWN, buff=0.1
    )
    y_lbl = Text("y (m)", font=theme.font, font_size=18, color=theme.text_muted).next_to(
        axes.y_axis.get_end(), LEFT, buff=0.1
    )
    graph_items.extend([x_lbl, y_lbl])

    for _name, g_val, color, h_max, t_flight in parsed:
        curve = axes.plot(lambda t, g=g_val: max(0.0, v0 * t - 0.5 * g * t * t), x_range=[0, t_flight], color=color)
        curve.set_stroke(width=3.5)
        peak_dot = Dot(axes.c2p(t_flight / 2.0, h_max), radius=0.08, color=color)
        graph_items.extend([curve, peak_dot])

    return stage_group, VGroup(*graph_items)


def _build_robot_arm(theme: VisualTheme, row: Mapping[str, Any], params: Mapping[str, Any]) -> tuple[Any, Any]:
    from manim import DOWN, LEFT, RIGHT, UP, Arc, Axes, DashedLine, Dot, Line, Text, VGroup

    l1 = float(parse_exact_fraction(params["l1"], "l1"))
    l2 = float(parse_exact_fraction(params["l2"], "l2"))
    t1_deg = float(parse_exact_fraction(params["theta1_deg"], "theta1_deg"))
    t2_deg = float(parse_exact_fraction(params["theta2_deg"], "theta2_deg"))
    t1 = math.radians(t1_deg)
    t2 = math.radians(t2_deg)

    stage_box = _panel_card(theme, 7.4, 4.0, 3.15, theme.primary)
    stage_items: list[Any] = [stage_box]
    if params.get("stage_label"):
        st_lbl = Text(
            localized_label(row, params["stage_label"]), font=theme.font, font_size=20, color=theme.text_muted
        )
        if st_lbl.width > 6.8:
            st_lbl.scale_to_fit_width(6.8)
        st_lbl.move_to(stage_box.get_top() + DOWN * 0.30)
        stage_items.append(st_lbl)

    scale = 2.6 / max(l1 + l2, 1e-6)
    origin = np.array([-1.7, stage_box.get_bottom()[1] + 0.75, 0.0])
    joint = origin + np.array([l1 * math.cos(t1), l1 * math.sin(t1), 0.0]) * scale
    tip = joint + np.array([l2 * math.cos(t1 + t2), l2 * math.sin(t1 + t2), 0.0]) * scale
    tip_x = l1 * math.cos(t1) + l2 * math.cos(t1 + t2)
    tip_y = l1 * math.sin(t1) + l2 * math.sin(t1 + t2)

    base_line = Line(origin + LEFT * 0.6, origin + RIGHT * 4.6, color=theme.text_muted, stroke_width=1.8)
    link1 = Line(origin, joint, color=theme.primary, stroke_width=7.0)
    link2 = Line(joint, tip, color=theme.secondary, stroke_width=6.0)
    proj_y = DashedLine(tip, np.array([tip[0], origin[1], 0.0]), color=theme.accent_positive, stroke_width=2.2)
    arc1 = Arc(radius=0.55, start_angle=0, angle=t1, arc_center=origin, color=theme.primary, stroke_width=2.5)
    base_dot = Dot(origin, radius=0.11, color=theme.text_primary)
    elbow_dot = Dot(joint, radius=0.10, color=theme.secondary)
    tip_dot = Dot(tip, radius=0.12, color=theme.accent_positive)

    coord_tag = Text(
        f"({tip_x:.2f}, {tip_y:.2f})", font=theme.font, font_size=20, weight="BOLD", color=theme.accent_positive
    )
    coord_tag.move_to(np.array([min(tip[0] + 0.95, 2.55), min(tip[1] + 0.15, stage_box.get_top()[1] - 0.65), 0.0]))
    ang_tag = Text(f"θ1={t1_deg:g}°  θ2={t2_deg:g}°", font=theme.font, font_size=19, color=theme.text_muted).move_to(
        stage_box.get_bottom() + UP * 0.30
    )

    stage_items.extend([base_line, proj_y, arc1, link1, link2, base_dot, elbow_dot, tip_dot, coord_tag, ang_tag])

    # Bottom graph: reach x(theta2) & y(theta2) for theta2 in [0, 180]
    graph_box = _panel_card(theme, 7.4, 3.6, -1.45, theme.secondary)
    max_r = l1 + l2
    axes = Axes(
        x_range=[0, 180, 45],
        y_range=[-max_r * 1.1, max_r * 1.1, max(1.0, round(max_r / 2, 1))],
        x_length=5.8,
        y_length=2.25,
        tips=False,
        axis_config={"color": theme.text_muted, "stroke_width": 2.0, "include_numbers": False},
    ).move_to(graph_box.get_center() + DOWN * 0.15 + RIGHT * 0.12)

    graph_items: list[Any] = [graph_box, axes]
    if params.get("graph_label"):
        g_lbl = Text(localized_label(row, params["graph_label"]), font=theme.font, font_size=20, color=theme.text_muted)
        if g_lbl.width > 6.8:
            g_lbl.scale_to_fit_width(6.8)
        g_lbl.move_to(graph_box.get_top() + DOWN * 0.28)
        graph_items.append(g_lbl)

    curve_x = axes.plot(
        lambda deg: l1 * math.cos(t1) + l2 * math.cos(t1 + math.radians(deg)),
        x_range=[0, 180],
        color=theme.primary,
    ).set_stroke(width=3.2)
    curve_y = axes.plot(
        lambda deg: l1 * math.sin(t1) + l2 * math.sin(t1 + math.radians(deg)),
        x_range=[0, 180],
        color=theme.accent_positive,
    ).set_stroke(width=3.2)

    clamped_t2 = max(0.0, min(180.0, t2_deg))
    dot_x = Dot(axes.c2p(clamped_t2, tip_x), radius=0.08, color=theme.primary)
    dot_y = Dot(axes.c2p(clamped_t2, tip_y), radius=0.08, color=theme.accent_positive)
    leg = Text("x(θ2) / y(θ2)", font=theme.font, font_size=17, color=theme.text_muted).next_to(
        axes.x_axis.get_end(), DOWN, buff=0.14, aligned_edge=RIGHT
    )
    graph_items.extend([curve_x, curve_y, dot_x, dot_y, leg])
    return VGroup(*stage_items), VGroup(*graph_items)


def _build_tank_fill(theme: VisualTheme, row: Mapping[str, Any], params: Mapping[str, Any]) -> tuple[Any, Any]:
    from manim import DOWN, LEFT, RIGHT, Axes, Dot, Line, Rectangle, Text, VGroup

    phases = params["phases"]
    default_roles = ("primary", "secondary", "positive")
    parsed: list[tuple[str, float, float, str]] = []
    for idx, item in enumerate(phases):
        lbl = localized_label(row, item["label"])
        rate = float(parse_exact_fraction(item["rate"], "rate"))
        dur = float(parse_exact_fraction(item["duration"], "duration"))
        color = theme.color_for(item.get("color", default_roles[idx % len(default_roles)]))
        parsed.append((lbl, rate, dur, color))

    total_t = sum(p[2] for p in parsed)
    total_v = max(sum(p[1] * p[2] for p in parsed), 1e-6)

    stage_box = _panel_card(theme, 7.4, 4.0, 3.15, theme.primary)
    stage_items: list[Any] = [stage_box]
    if params.get("stage_label"):
        st_lbl = Text(
            localized_label(row, params["stage_label"]), font=theme.font, font_size=20, color=theme.text_muted
        )
        if st_lbl.width > 6.8:
            st_lbl.scale_to_fit_width(6.8)
        st_lbl.move_to(stage_box.get_top() + DOWN * 0.30)
        stage_items.append(st_lbl)

    tank_w, tank_h = 2.4, 2.55
    tank_center = np.array([-1.4, stage_box.get_center()[1] - 0.18, 0.0])
    tank_outline = Rectangle(
        width=tank_w, height=tank_h, stroke_color=theme.text_primary, stroke_width=3.2, fill_opacity=0.08
    ).move_to(tank_center)
    stage_items.append(tank_outline)

    base_y = tank_outline.get_bottom()[1]
    cum_v = 0.0
    legend_rows: list[Any] = []
    for lbl, rate, dur, color in parsed:
        dv = rate * dur
        if dv > 0:
            layer_h = (dv / total_v) * (tank_h - 0.12)
            layer = Rectangle(
                width=tank_w - 0.10,
                height=max(layer_h, 0.04),
                fill_color=color,
                fill_opacity=0.72,
                stroke_width=0,
            )
            layer.move_to(np.array([tank_center[0], base_y + (cum_v / total_v) * (tank_h - 0.12) + layer_h / 2, 0.0]))
            stage_items.append(layer)
        cum_v += dv
        tag = Text(f"{lbl}: {rate:g} L/s", font=theme.font, font_size=20, weight="BOLD", color=color)
        if tag.width > 3.1:
            tag.scale_to_fit_width(3.1)
        legend_rows.append(tag)

    legend = VGroup(*legend_rows).arrange(DOWN, aligned_edge=LEFT, buff=0.28)
    legend.move_to(np.array([1.75, tank_center[1], 0.0]))
    stage_items.append(legend)

    # Bottom synchronized V(t) piecewise-linear curve
    graph_box = _panel_card(theme, 7.4, 3.6, -1.45, theme.secondary)
    axes = Axes(
        x_range=[0, total_t * 1.05, max(1.0, round(total_t / 4, 1))],
        y_range=[0, total_v * 1.15, max(1.0, round(total_v / 3, 1))],
        x_length=5.8,
        y_length=2.25,
        tips=False,
        axis_config={"color": theme.text_muted, "stroke_width": 2.0, "include_numbers": False},
    ).move_to(graph_box.get_center() + DOWN * 0.15 + RIGHT * 0.12)

    graph_items: list[Any] = [graph_box, axes]
    if params.get("graph_label"):
        g_lbl = Text(localized_label(row, params["graph_label"]), font=theme.font, font_size=20, color=theme.text_muted)
        if g_lbl.width > 6.8:
            g_lbl.scale_to_fit_width(6.8)
        g_lbl.move_to(graph_box.get_top() + DOWN * 0.28)
        graph_items.append(g_lbl)

    t_cur = 0.0
    v_cur = 0.0
    for _lbl, rate, dur, color in parsed:
        t_next = t_cur + dur
        v_next = v_cur + rate * dur
        seg = Line(axes.c2p(t_cur, v_cur), axes.c2p(t_next, v_next), color=color, stroke_width=4.2)
        dot = Dot(axes.c2p(t_next, v_next), radius=0.08, color=color)
        graph_items.extend([seg, dot])
        t_cur, v_cur = t_next, v_next

    x_lbl = Text("t (s)", font=theme.font, font_size=18, color=theme.text_muted).next_to(
        axes.x_axis.get_end(), DOWN, buff=0.1
    )
    y_lbl = Text("V (L)", font=theme.font, font_size=18, color=theme.text_muted).next_to(
        axes.y_axis.get_end(), LEFT, buff=0.1
    )
    graph_items.extend([x_lbl, y_lbl])
    return VGroup(*stage_items), VGroup(*graph_items)


def build(theme: VisualTheme, _language: str, row: Mapping[str, Any]) -> dict[str, Any]:
    from manim import DOWN, UP, MathTex, RoundedRectangle, Text, VGroup

    params = row["visual"]["params"]
    mode = params["mode"]

    title = Text(row["title"], font=theme.font, font_size=34, weight="BOLD", color=theme.secondary)
    if title.width > CONTENT_MAX_WIDTH:
        title.scale_to_fit_width(CONTENT_MAX_WIDTH)
    if title.height > 0.72:
        title.scale_to_fit_height(0.72)
    title.move_to(UP * 6.3)

    if mode == "gravity_compare":
        stage, graph = _build_gravity_compare(theme, row, params)
    elif mode == "robot_arm":
        stage, graph = _build_robot_arm(theme, row, params)
    else:
        stage, graph = _build_tank_fill(theme, row, params)

    objects: dict[str, Any] = {"title": title, "stage": stage, "graph": graph}

    if row.get("formula"):
        formula = MathTex(row["formula"], font_size=40, color=theme.text_primary)
        if formula.width > 7.4:
            formula.scale_to_fit_width(7.4)
        if formula.height > 0.95:
            formula.scale_to_fit_height(0.95)
        formula.move_to(DOWN * 4.25)
        objects["formula"] = formula

    if params.get("caption_label"):
        cap_raw = localized_label(row, params["caption_label"])
        cap_wrapped = "\n".join(textwrap.wrap(cap_raw, width=40) or [cap_raw])
        cap_txt = Text(cap_wrapped, font=theme.font, font_size=22, color=theme.text_primary, line_spacing=1.15)
        if cap_txt.width > 6.6:
            cap_txt.scale_to_fit_width(6.6)
        if cap_txt.height > 0.62:
            cap_txt.scale_to_fit_height(0.62)
        cap_box = RoundedRectangle(
            corner_radius=0.20,
            width=max(cap_txt.width + 0.65, 4.6),
            height=cap_txt.height + 0.28,
            fill_color=theme.card_bg,
            fill_opacity=0.95,
            stroke_color=theme.primary,
            stroke_width=2.2,
        )
        cap_txt.move_to(cap_box.get_center())
        objects["caption"] = VGroup(cap_box, cap_txt).move_to(DOWN * 5.45)

    return objects


def _available_targets(params: Mapping[str, Any], formula: str) -> frozenset[str]:
    targets = {"title", "stage", "graph"}
    if formula:
        targets.add("formula")
    if params.get("caption_label"):
        targets.add("caption")
    return frozenset(targets)


def register() -> None:
    register_visual_block(
        VisualBlockSpec(
            name="physics_split",
            pack="core",
            description=(
                "Synchronized 9:16 top physical simulation + bottom live graph block supporting "
                "'gravity_compare', 'robot_arm', and 'tank_fill' modes."
            ),
            cue_targets=frozenset({"title", "stage", "graph", "formula", "caption"}),
            params_schema={
                "mode": "Simulation mode: 'gravity_compare', 'robot_arm', or 'tank_fill'",
                "stage_label": "Optional localized label key for the top simulation panel",
                "graph_label": "Optional localized label key for the bottom graph panel",
                "caption_label": "Optional localized label key for the bottom takeaway pill",
            },
            validate_params=validate_params,
            build=build,
            source_file=Path(__file__),
            available_targets=_available_targets,
        )
    )
