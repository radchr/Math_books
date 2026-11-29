"""Basketball scoring risk: a factual hook, shot plans and exact discrete outcomes."""

from collections.abc import Mapping
from fractions import Fraction
from pathlib import Path
from typing import Any

from math_books.themes import VisualTheme
from math_books.underdog_model import score_distribution, win_probability
from math_books.visual_blocks import VisualBlockSpec, register_visual_block, require_localized_label

MODES = ("nba_streak", "setup", "outcomes", "distribution", "challenge")
LABELS = (
    "a",
    "b",
    "footer",
    "axis",
    "probability",
    "threshold",
    "question",
    "misses",
    "tie",
    "win",
    "mean",
    "hits",
    "chance",
)


def validate_params(params: Mapping[str, Any], translations: Mapping[str, Mapping[str, Any]], context: str) -> None:
    if params.get("mode") not in MODES:
        raise ValueError(f"{context}: basketball_risk mode must be one of {MODES}")
    for key in LABELS:
        require_localized_label(translations, key, context)


def build(theme: VisualTheme, language: str, row: Mapping[str, Any]) -> dict[str, Any]:
    import textwrap

    import numpy as np
    from manim import Circle, DashedLine, Dot, Group, Line, Rectangle, RoundedRectangle, Text, VMobject

    from math_books.video_ui import make_basketball_sprite

    mode = row["visual"]["params"]["mode"]
    labels = row["labels"]
    cyan, gold = "#50DBFF", "#FFD166"
    red, green = "#FF647C", "#64E4AE"

    def text(value, size=28, color=None, width=6.8):
        mob = Text(str(value), font=theme.font, font_size=size, color=color or theme.text_primary, weight="BOLD")
        if mob.width > width:
            mob.scale_to_fit_width(width)
        return mob

    title = text(row["title"], 40, gold, 7.6).move_to([0, 6.25, 0])
    body = text("\n".join(textwrap.wrap(row["body"], 39)), 25, theme.text_muted, 7.3).move_to([0, 4.85, 0])
    if body.height > 1.1:
        body.scale_to_fit_height(1.1)
    footer = text("\n".join(textwrap.wrap(labels["footer"], 40)), 26, theme.text_muted, 7.3).move_to([0, -5.05, 0])
    if footer.height > 1.0:
        footer.scale_to_fit_height(1.0)

    def card(color):
        return RoundedRectangle(
            width=7.45,
            height=3.3,
            corner_radius=0.2,
            stroke_color=color,
            stroke_width=2,
            fill_color=theme.card_bg,
            fill_opacity=1,
        ).set_z_index(-2)

    def panel(index):
        points, probability, color = (2, Fraction(3, 4), cyan) if index == 0 else (3, Fraction(1, 2), gold)
        group = Group(card(color))
        header = text(f"{labels['a' if index == 0 else 'b']}  ·  {int(probability * 100)}%", 28, color)
        header.move_to([0, 1.12, 0])
        group.add(header)
        if mode == "setup":
            path = VMobject(color=color, stroke_width=3).set_points_smoothly(
                [[-0.6 if index == 0 else -2.65, -0.7, 0], [0, 0.35, 0], [1.1, 0.5, 0], [2.45, -0.7, 0]]
            )
            path.set_z_index(1)
            floor = Line([-3.1, -0.92, 0], [3.1, -0.92, 0], color=theme.text_muted)
            rim = Circle(radius=0.27, color=red, stroke_width=5).stretch(0.4, 1).move_to([2.45, -0.7, 0])
            ball = make_basketball_sprite(0.52).move_to(path.point_from_proportion(0))
            age = [0.0]

            def throw(mob, dt):
                # FadeIn copies keep this function; only the live sprite owns the clock.
                if mob is not ball:
                    return
                age[0] += dt
                alpha = min(age[0] / 2.4, 1)
                mob.move_to(path.point_from_proportion(alpha))
                if alpha < 1:
                    mob.rotate(-dt * 3)

            ball.add_updater(throw)
            group.add(path, floor, rim, ball, text(f"+{points}", 30, color).move_to([2.45, 0, 0]))
        elif mode == "outcomes":
            hits = 6 if index == 0 else 4
            for attempt in range(6):
                x = -2.6 + attempt * 1.04
                ball = make_basketball_sprite(0.54).move_to([x, 0, 0])
                marker = text("✓" if attempt < hits else "×", 26, green if attempt < hits else red)
                marker.move_to([x, -0.5, 0])
                group.add(ball, marker)
            group.add(text(f"{hits}/6  →  {hits * points}", 38, color).move_to([0, -1.02, 0]))
        elif mode == "distribution":
            group.remove(header)
            group.add(
                text(f"{labels['a' if index == 0 else 'b']} · {int(probability * 100)}%", 24, color, 3.7).move_to(
                    [-1.65, 1.18, 0]
                )
            )
            chance = float(win_probability(6, points, probability, 10) * 100)
            group.add(text(labels["chance"], 16, green, 2.6).move_to([2, 1.47, 0]))
            group.add(text(f"≈ {chance:.1f}%", 35, green).move_to([2, 1.0, 0]))
            baseline = -0.68

            def x_for(score):
                return -2.7 + score * 0.3

            group.add(Line([-2.9, baseline, 0], [2.95, baseline, 0], color=theme.text_muted))
            for score, mass in score_distribution(6, points, probability).items():
                height = float(mass) * 3.4
                bar = Rectangle(
                    width=0.4,
                    height=height,
                    stroke_width=0,
                    fill_color=green if score > 10 else color,
                    fill_opacity=1 if score > 10 else 0.38,
                )
                bar.move_to([x_for(score), baseline + height / 2, 0])
                group.add(bar)
            threshold = DashedLine([x_for(10), baseline - 0.03, 0], [x_for(10), 0.8, 0], color=red, dash_length=0.09)
            group.add(threshold)
            group.add(text("10", 17, red).move_to([x_for(10), 0.98, 0]))
            group.add(text("40%", 15, theme.text_muted).move_to([-3.17, baseline + 0.4 * 3.4, 0]))
            for score in (0, 6, 12, 18):
                group.add(text(score, 19, theme.text_muted).move_to([x_for(score), -1.0, 0]))
            group.add(text(labels["axis"], 18, theme.text_muted).move_to([0, -1.38, 0]))
        elif mode == "challenge":
            group.add(text("6 × 2 = 12" if index == 0 else "5 × 3 = 15", 45, color).move_to([0, 0, 0]))
            group.add(
                text(labels["tie" if index == 0 else "win"], 25, red if index == 0 else green).move_to([0, -1.0, 0])
            )
        return group

    if mode == "nba_streak":
        panel_a = Group(
            card(red), text("27", 110, red).move_to([0, 0.6, 0]), text(labels["misses"], 28, red).move_to([0, -0.35, 0])
        )
        for k in range(27):
            panel_a.add(Dot([-2.4 + (k % 9) * 0.6, -0.8 - (k // 9) * 0.24, 0], radius=0.065, color=red))
        panel_b = Group(card(gold), text("\n".join(textwrap.wrap(labels["question"], 26)), 36, gold))
    else:
        panel_a, panel_b = panel(0), panel(1)
    panel_a.shift(np.array([0, 1.8, 0]))
    panel_b.shift(np.array([0, -1.95, 0]))
    return {"title": title, "body": body, "panel_a": panel_a, "panel_b": panel_b, "footer": footer}


def register() -> None:
    register_visual_block(
        VisualBlockSpec(
            name="basketball_risk",
            pack="basketball",
            description="Independent-shot plans and exact score distributions.",
            cue_targets=frozenset({"title", "body", "panel_a", "panel_b", "footer"}),
            params_schema={"mode": "nba_streak | setup | outcomes | distribution | challenge"},
            validate_params=validate_params,
            build=build,
            source_file=Path(__file__),
        )
    )
