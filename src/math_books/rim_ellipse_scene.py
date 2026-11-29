"""9:16 vertical Manim scene: The Rim Size Paradox (apparent ellipse b = 45 * sin(alpha))."""

from __future__ import annotations

import math
from fractions import Fraction

import numpy as np
from manim import (
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Arc,
    Arrow,
    Circle,
    Create,
    DashedLine,
    Ellipse,
    FadeIn,
    FadeOut,
    Group,
    LaggedStart,
    Line,
    MathTex,
    ParametricFunction,
    RoundedRectangle,
    Text,
    ValueTracker,
    VGroup,
    Write,
    always_redraw,
)

from math_books.themes import VisualTheme, get_theme
from math_books.video_ui import (
    VerticalShortScene,
    configure_vertical_9_16,
    make_basketball_sprite,
    spin_along_path,
)

configure_vertical_9_16()

RIM_DIAMETER_CM = Fraction(45, 1)
BALL_DIAMETER_CM = Fraction(24, 1)
FLAT_ANGLE_DEG = 30
OPTIMAL_ANGLE_DEG = 45


def rim_opening_cm(angle_deg: float) -> float:
    """Projected minor axis b = 45 * sin(alpha) of a 45 cm basketball rim."""
    return float(RIM_DIAMETER_CM) * math.sin(math.radians(angle_deg))


def critical_swish_angle_deg() -> float:
    """Minimum straight-line entry angle arcsin(24 / 45) for a clean swish."""
    return math.degrees(math.asin(float(BALL_DIAMETER_CM / RIM_DIAMETER_CM)))


class RimEllipseBasketball(VerticalShortScene):
    def construct(self) -> None:
        durations = self._load_durations("videos/video_rim_ellipse")
        self.run_segment(self.scene_01_hook, durations["01_hook"])
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.4)
        self.run_segment(self.scene_02_perspective, durations["02_perspective"])
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.4)
        self.run_segment(self.scene_03_flat_trap, durations["03_flat_trap"])
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.4)
        self.run_segment(self.scene_04_optimal_arc, durations["04_optimal_arc"])
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.4)
        self.run_segment(self.scene_05_challenge, durations["05_challenge"])
        self.wait(0.3)

    def _fit_title(self, text: str, theme: VisualTheme, y: float = 6.3) -> Text:
        title = Text(text, font=theme.font, font_size=36, weight="BOLD", color=theme.secondary)
        if title.width > 7.6:
            title.scale_to_fit_width(7.6)
        title.move_to(UP * y)
        return title

    def _pill(self, text: str, theme: VisualTheme, color: str, y: float = -4.9) -> VGroup:
        txt = Text(text, font=theme.font, font_size=23, weight="BOLD", color=color)
        if txt.width > 6.8:
            txt.scale_to_fit_width(6.8)
        box = RoundedRectangle(
            corner_radius=0.22,
            width=max(txt.width + 0.65, 5.0),
            height=txt.height + 0.40,
            fill_color=theme.card_bg,
            fill_opacity=0.95,
            stroke_color=color,
            stroke_width=2.5,
        )
        txt.move_to(box.get_center())
        return VGroup(box, txt).move_to(UP * y)

    def scene_01_hook(self, duration: float) -> None:
        theme = get_theme("basketball_dark")
        self.camera.background_color = theme.bg  # ty: ignore[invalid-assignment]

        title = self._fit_title("ПАРАДОКС КОЛЬЦА", theme, y=6.3)
        sub = Text("Вид сверху: 45 см против 24 см", font=theme.font, font_size=24, color=theme.text_muted)
        if sub.width > 7.4:
            sub.scale_to_fit_width(7.4)
        sub.move_to(UP * 5.25)

        rim_d = 4.5
        ball_d = rim_d * float(BALL_DIAMETER_CM / RIM_DIAMETER_CM)
        center = UP * 1.15
        rim = (
            Circle(
                radius=rim_d / 2,
                fill_color=theme.card_bg,
                fill_opacity=0.65,
                stroke_color=theme.primary,
                stroke_width=8.0,
            )
            .move_to(center)
            .set_z_index(2)
        )
        ball1 = make_basketball_sprite(diameter=ball_d, z_index=10.0).move_to(center + LEFT * (rim_d / 2 - ball_d / 2))
        ball2 = make_basketball_sprite(diameter=ball_d, z_index=9.0).move_to(
            center + LEFT * (rim_d / 2 - ball_d / 2) + RIGHT * ball_d
        )
        ball2.set_opacity(0.45)

        dim = DashedLine(
            center + LEFT * (rim_d / 2) + DOWN * (rim_d / 2 + 0.45),
            center + RIGHT * (rim_d / 2) + DOWN * (rim_d / 2 + 0.45),
            color=theme.secondary,
            stroke_width=3.0,
        )
        ratio = float(RIM_DIAMETER_CM / BALL_DIAMETER_CM)
        dim_lbl = Text(
            f"45 см  (≈ {ratio:.2f} мяча)", font=theme.font, font_size=26, weight="BOLD", color=theme.secondary
        ).next_to(dim, DOWN, buff=0.22)
        cap = self._pill("Почему плоский бросок бьётся о дужку?", theme, theme.primary, y=-4.6)

        self.play(LaggedStart(FadeIn(title, shift=UP * 0.2), FadeIn(sub), Create(rim), lag_ratio=0.18), run_time=1.3)
        self.play(FadeIn(ball1, scale=0.85), FadeIn(ball2, scale=0.85), run_time=1.0)
        self.play(Create(dim), FadeIn(dim_lbl, shift=UP * 0.1), FadeIn(cap, shift=UP * 0.2), run_time=1.1)
        self._pad(duration)

    def _build_split_panels(self, theme: VisualTheme, angle_tracker: ValueTracker) -> tuple[VGroup, VGroup, list]:
        top_box = RoundedRectangle(
            corner_radius=0.25,
            width=7.4,
            height=3.35,
            fill_color=theme.card_bg,
            fill_opacity=0.92,
            stroke_color=theme.primary,
            stroke_width=2.2,
        ).move_to(UP * 3.85)
        top_lbl = Text("Вид сбоку: угол входа α", font=theme.font, font_size=21, color=theme.text_muted).move_to(
            top_box.get_top() + DOWN * 0.28
        )
        rim_center_top = np.array([0.85, top_box.get_bottom()[1] + 0.68, 0.0])
        rim_side = Line(
            rim_center_top + LEFT * 1.15,
            rim_center_top + RIGHT * 1.15,
            color=theme.primary,
            stroke_width=8.0,
        ).set_z_index(3)
        horiz_ref = DashedLine(
            rim_center_top + LEFT * 3.1,
            rim_center_top + RIGHT * 1.4,
            color=theme.text_muted,
            stroke_width=2.0,
        ).set_z_index(1)

        def _col() -> str:
            a = angle_tracker.get_value()
            if rim_opening_cm(a) < float(BALL_DIAMETER_CM):
                return theme.accent_warning
            if a >= 43.0:
                return theme.accent_positive
            return theme.secondary

        entry_ray = always_redraw(
            lambda: Arrow(
                start=rim_center_top
                + np.array(
                    [
                        -2.2 * math.cos(math.radians(angle_tracker.get_value())),
                        2.2 * math.sin(math.radians(angle_tracker.get_value())),
                        0.0,
                    ]
                ),
                end=rim_center_top,
                buff=0.05,
                color=_col(),
                stroke_width=5.0,
                max_tip_length_to_length_ratio=0.14,
            ).set_z_index(5)
        )
        angle_arc = always_redraw(
            lambda: Arc(
                radius=0.82,
                start_angle=math.pi - math.radians(angle_tracker.get_value()),
                angle=math.radians(angle_tracker.get_value()),
                arc_center=rim_center_top,
                color=_col(),
                stroke_width=3.0,
            ).set_z_index(4)
        )
        angle_txt = always_redraw(
            lambda: Text(
                f"α = {angle_tracker.get_value():.0f}°",
                font=theme.font,
                font_size=27,
                weight="BOLD",
                color=_col(),
            ).move_to(np.array([-2.3, top_box.get_center()[1] - 0.1, 0.0]))
        )

        bot_box = RoundedRectangle(
            corner_radius=0.25,
            width=7.4,
            height=4.65,
            fill_color=theme.card_bg,
            fill_opacity=0.92,
            stroke_color=theme.secondary,
            stroke_width=2.2,
        ).move_to(DOWN * 0.72)
        bot_lbl = Text("Глазами мяча: эллипс кольца", font=theme.font, font_size=21, color=theme.text_muted).move_to(
            bot_box.get_top() + DOWN * 0.28
        )
        ell_center = bot_box.get_center() + DOWN * 0.04
        ell_w = 3.8
        ball_d = ell_w * float(BALL_DIAMETER_CM / RIM_DIAMETER_CM)
        rim_ellipse = always_redraw(
            lambda: (
                Ellipse(
                    width=ell_w,
                    height=max(0.12, ell_w * math.sin(math.radians(angle_tracker.get_value()))),
                    stroke_color=_col(),
                    stroke_width=7.0,
                    fill_color=theme.bg,
                    fill_opacity=0.6,
                )
                .move_to(ell_center)
                .set_z_index(6)
            )
        )
        ball_probe = make_basketball_sprite(diameter=ball_d, z_index=4.0).move_to(ell_center)
        gap_txt = always_redraw(
            lambda: Text(
                f"Окно b = {rim_opening_cm(angle_tracker.get_value()):.1f} см   (мяч 24.0 см)",
                font=theme.font,
                font_size=23,
                weight="BOLD",
                color=_col(),
            ).move_to(bot_box.get_bottom() + UP * 0.36)
        )
        static_top = VGroup(top_box, top_lbl, horiz_ref, rim_side)
        static_bot = VGroup(bot_box, bot_lbl)
        dynamic = [entry_ray, angle_arc, angle_txt, ball_probe, rim_ellipse, gap_txt]
        return static_top, static_bot, dynamic

    def scene_02_perspective(self, duration: float) -> None:
        theme = get_theme("basketball_dark")
        self.camera.background_color = theme.bg  # ty: ignore[invalid-assignment]

        title = self._fit_title("ТОЧКА ЗРЕНИЯ МЯЧА", theme, y=6.35)
        tracker = ValueTracker(90.0)
        static_top, static_bot, dynamic = self._build_split_panels(theme, tracker)
        formula = MathTex(r"b = 45 \cdot \sin(\alpha)", font_size=46, color=theme.text_primary).move_to(DOWN * 4.15)
        cap = self._pill("Ниже угол входа → уже видимое окно", theme, theme.secondary, y=-5.35)

        self.play(FadeIn(title, shift=UP * 0.2), FadeIn(static_top), FadeIn(static_bot), run_time=1.0)
        self.add(*dynamic)
        self.play(tracker.animate.set_value(38.0), run_time=3.2)
        self.play(Write(formula), FadeIn(cap, shift=UP * 0.2), run_time=1.2)
        self._pad(duration)

    def scene_03_flat_trap(self, duration: float) -> None:
        theme = get_theme("basketball_dark")
        self.camera.background_color = theme.bg  # ty: ignore[invalid-assignment]

        title = self._fit_title("ЛОВУШКА ПЛОСКОГО БРОСКА", theme, y=6.35)
        tracker = ValueTracker(40.0)
        static_top, static_bot, dynamic = self._build_split_panels(theme, tracker)
        eq = MathTex(r"b = 45 \cdot \sin(30^\circ) = 22.5 < 24", font_size=40, color=theme.accent_warning).move_to(
            DOWN * 4.15
        )
        cap = self._pill("22.5 см < 24 см: чистый swish невозможен!", theme, theme.accent_warning, y=-5.35)

        self.play(FadeIn(title, shift=UP * 0.2), FadeIn(static_top), FadeIn(static_bot), run_time=0.9)
        self.add(*dynamic)
        self.play(tracker.animate.set_value(float(FLAT_ANGLE_DEG)), run_time=2.0)
        self.play(Write(eq), run_time=1.2)
        self.play(FadeIn(cap, shift=UP * 0.2), run_time=0.8)
        self._pad(duration)

    def scene_04_optimal_arc(self, duration: float) -> None:
        theme = get_theme("basketball_dark")
        self.camera.background_color = theme.bg  # ty: ignore[invalid-assignment]

        title = self._fit_title("ВЫСОКАЯ ДУГА = ШИРОКОЕ ОКНО", theme, y=6.35)
        tracker = ValueTracker(float(FLAT_ANGLE_DEG))
        static_top, static_bot, dynamic = self._build_split_panels(theme, tracker)
        eq = MathTex(r"45 \cdot \sin(45^\circ) \approx 31.8\ \text{cm}", font_size=42, color=theme.accent_positive)
        eq.move_to(DOWN * 4.15)
        cap = self._pill("Запас +7.8 см • Оптимум: 45°–50°", theme, theme.accent_positive, y=-5.35)

        self.play(FadeIn(title, shift=UP * 0.2), FadeIn(static_top), FadeIn(static_bot), run_time=0.8)
        self.add(*dynamic)
        self.play(tracker.animate.set_value(float(OPTIMAL_ANGLE_DEG)), run_time=2.4)
        self.play(Write(eq), FadeIn(cap, shift=UP * 0.2), run_time=1.2)

        # Quick transition to high-arc spinning ball entering the rim at ~48°
        arc_t = self.word_timestamp("04_optimal_arc", "почему", fallback=duration * 0.56, after_s=4.6)
        wait_before = max(
            0.0, float(arc_t if arc_t is not None else duration * 0.56) - (self.renderer.time - self._segment_start)
        )
        if wait_before > 0.1:
            self.wait(wait_before)

        self.play(FadeOut(Group(static_top, static_bot, *dynamic, eq)), run_time=0.45)

        backboard = Line(np.array([3.3, 0.8, 0.0]), np.array([3.3, 2.8, 0.0]), color=theme.text_primary, stroke_width=6)
        rim = Line(np.array([2.25, 1.35, 0.0]), np.array([3.28, 1.35, 0.0]), color=theme.primary, stroke_width=7)
        rim.set_z_index(12)
        floor = DashedLine(np.array([-3.6, -2.1, 0.0]), np.array([3.6, -2.1, 0.0]), color=theme.text_muted)
        floor.set_z_index(1)

        # Parabola with true ~48° entry slope into rim center (2.76, 1.35):
        # y(t) = -1.2 + 2.55*t + 8.9*t*(1-t) -> y'(1) = 2.55 - 8.9 = -6.35; dx = 5.76 -> atan(6.35/5.76) = 47.8°
        arc = ParametricFunction(
            lambda t: np.array([-3.0 + 5.76 * t, -1.2 + 2.55 * t + 8.9 * t * (1 - t), 0.0]),
            t_range=[0.0, 1.0],
            color=theme.accent_positive,
            stroke_width=4.0,
        ).set_z_index(2)
        ball = make_basketball_sprite(diameter=0.82, z_index=10.0).move_to(arc.get_start())
        tradeoff = Text(
            "Слишком круто (>60°) → труднее контроль",
            font=theme.font,
            font_size=23,
            color=theme.text_muted,
        ).move_to(DOWN * 3.35)

        self.play(Create(floor), Create(backboard), Create(rim), Create(arc), FadeIn(ball, scale=0.8), run_time=0.7)
        spin_along_path(self, ball, arc, run_time=1.35, turns=1.5, direction="cw")
        self.play(FadeIn(tradeoff, shift=UP * 0.15), run_time=0.6)
        self._pad(duration)

    def scene_05_challenge(self, duration: float) -> None:
        theme = get_theme("basketball_dark")
        self.camera.background_color = theme.bg  # ty: ignore[invalid-assignment]

        title = self._fit_title("ТВОЙ ХОД!", theme, y=6.2)
        q_txt = Text(
            "Минимальный угол входа,\nчтобы мяч 24 см прошёл в кольцо 45 см?",
            font=theme.font,
            font_size=28,
            color=theme.text_primary,
            line_spacing=1.25,
        )
        if q_txt.width > 7.0:
            q_txt.scale_to_fit_width(7.0)
        q_box = RoundedRectangle(
            corner_radius=0.26,
            width=7.4,
            height=q_txt.height + 0.7,
            fill_color=theme.card_bg,
            fill_opacity=0.95,
            stroke_color=theme.secondary,
            stroke_width=2.8,
        )
        q_txt.move_to(q_box.get_center())
        q_card = VGroup(q_box, q_txt).move_to(UP * 3.6)

        hint = MathTex(r"45 \cdot \sin(\alpha_{\min}) = 24", font_size=44, color=theme.primary).move_to(UP * 1.1)

        ans_eq = MathTex(
            r"\alpha_{\min} = \arcsin\left(\frac{24}{45}\right) \approx 32.2^\circ",
            font_size=42,
            color=theme.accent_positive,
        ).move_to(DOWN * 1.35)
        ans_pill = self._pill("Ниже 32° — только через отскок от дужки/щита", theme, theme.accent_positive, y=-3.25)
        limit_txt = Text(
            "Идеальная модель прямолинейного входа без вращения",
            font=theme.font,
            font_size=20,
            color=theme.text_muted,
        )
        if limit_txt.width > 7.2:
            limit_txt.scale_to_fit_width(7.2)
        limit_txt.move_to(DOWN * 4.85)

        self.play(FadeIn(title, shift=UP * 0.2), FadeIn(q_card, shift=UP * 0.18), run_time=1.0)
        self.play(Write(hint), run_time=0.9)

        ans_t = self.word_timestamp("05_challenge", "ответ", fallback=duration * 0.52, after_s=2.5)
        wait_s = max(
            0.0, float(ans_t if ans_t is not None else duration * 0.52) - (self.renderer.time - self._segment_start)
        )
        if wait_s > 0.1:
            self.wait(wait_s)

        self.play(Write(ans_eq), run_time=1.0)
        self.play(FadeIn(ans_pill, shift=UP * 0.2), FadeIn(limit_txt), run_time=0.8)
        self._pad(duration)
