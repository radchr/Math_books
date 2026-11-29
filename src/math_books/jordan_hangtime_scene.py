"""9:16 vertical Manim scene: Jordan's Hang-Time Illusion (1 / sqrt(2) ≈ 70.7% in upper half of any jump)."""

from __future__ import annotations

import math

import numpy as np
from manim import (
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Axes,
    Circle,
    Create,
    DashedLine,
    Dot,
    FadeIn,
    FadeOut,
    Group,
    ImageMobject,
    LaggedStart,
    Line,
    MathTex,
    Rectangle,
    RoundedRectangle,
    Text,
    ValueTracker,
    VGroup,
    Write,
    always_redraw,
)

from math_books.image_assets import resolve_image_asset
from math_books.themes import VisualTheme, get_theme
from math_books.topics import project_root
from math_books.video_ui import (
    VerticalShortScene,
    configure_vertical_9_16,
    make_basketball_sprite,
)

configure_vertical_9_16()

UPPER_HALF_TIME_FRACTION = 1.0 / math.sqrt(2.0)  # ≈ 0.70710678 (70.7%)
EXAMPLE_HEIGHT_M = 0.60
GRAVITY_M_S2 = 9.8


def total_hang_time_s(height_m: float = EXAMPLE_HEIGHT_M, g: float = GRAVITY_M_S2) -> float:
    return 2.0 * math.sqrt(2.0 * height_m / g)


class JordanHangtimeBasketball(VerticalShortScene):
    def construct(self) -> None:
        durations = self._load_durations("videos/video_jordan_hangtime")
        self.run_segment(self.scene_01_hook, durations["01_hook"])
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.4)
        self.run_segment(self.scene_02_split_height, durations["02_split_height"])
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.4)
        self.run_segment(self.scene_03_seventy_percent, durations["03_seventy_percent"])
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.4)
        self.run_segment(self.scene_04_real_numbers, durations["04_real_numbers"])
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.4)
        self.run_segment(self.scene_05_challenge, durations["05_challenge"])
        self.wait(0.3)

    def _section_header(self, label: str, theme: VisualTheme) -> VGroup:
        """Compact persistent section tag inspired by clean whiteboard explainers."""
        txt = Text(label, font=theme.font, font_size=22, weight="BOLD", color=theme.accent_positive)
        if txt.width > 7.0:
            txt.scale_to_fit_width(7.0)
        ul = Line(LEFT * (txt.width / 2), RIGHT * (txt.width / 2), color=theme.accent_positive, stroke_width=3.0)
        ul.next_to(txt, DOWN, buff=0.08)
        grp = VGroup(txt, ul)
        grp.move_to(UP * 6.85)
        return grp

    def _marker_pill(self, text: str, theme: VisualTheme, *, bg: str, fg: str = "#0B132B") -> VGroup:
        """High-contrast marker-highlighted punchline (2-4 words)."""
        txt = Text(text, font=theme.font, font_size=34, weight="BOLD", color=fg)
        if txt.width > 6.8:
            txt.scale_to_fit_width(6.8)
        hl = RoundedRectangle(
            corner_radius=0.14,
            width=txt.width + 0.44,
            height=txt.height + 0.26,
            fill_color=bg,
            fill_opacity=0.96,
            stroke_width=0,
        )
        txt.move_to(hl.get_center())
        return VGroup(hl, txt)

    def _hand_underline(self, mob: VGroup | Text | MathTex, color: str) -> Line:
        """Crisp slightly-tilted accent underline under a key number or verdict."""
        w = mob.width + 0.25
        y = mob.get_bottom()[1] - 0.14
        cx = mob.get_center()[0]
        return Line(
            np.array([cx - w / 2, y - 0.03, 0.0]),
            np.array([cx + w / 2, y + 0.03, 0.0]),
            color=color,
            stroke_width=5.5,
        )

    def scene_01_hook(self, duration: float) -> None:
        theme = get_theme("basketball_dark")
        self.camera.background_color = theme.bg  # ty: ignore[invalid-assignment]

        header = self._section_header("Иллюзия зависания", theme)
        jordan_path, _ = resolve_image_asset(project_root(), "jordan_portrait")
        portrait_img = ImageMobject(str(jordan_path)).scale_to_fit_width(3.6).move_to(UP * 3.35)
        ring = Circle(
            radius=portrait_img.width / 2 + 0.14,
            fill_color=theme.card_bg,
            fill_opacity=0.88,
            stroke_color=theme.secondary,
            stroke_width=5.0,
        ).move_to(portrait_img.get_center())
        portrait = Group(ring, portrait_img)

        beat_1 = Text("Майкл Джордан", font=theme.font, font_size=38, weight="BOLD", color=theme.text_primary)
        beat_1.move_to(UP * 0.45)

        beat_2 = self._marker_pill("Завис в воздухе?", theme, bg=theme.secondary)
        beat_2.move_to(DOWN * 0.95)

        beat_3 = Text("Нет — это парабола!", font=theme.font, font_size=34, weight="BOLD", color=theme.accent_positive)
        beat_3.move_to(DOWN * 2.55)
        ul = self._hand_underline(beat_3, theme.accent_warning)

        self.play(FadeIn(header, shift=DOWN * 0.15), FadeIn(portrait, scale=0.9), FadeIn(beat_1), run_time=1.1)
        self.play(FadeIn(beat_2, shift=UP * 0.15), run_time=0.8)

        t_no = self.word_timestamp("01_hook", "нет", fallback=duration * 0.62, after_s=2.2)
        wait_s = max(
            0.0, float(t_no if t_no is not None else duration * 0.62) - (self.renderer.time - self._segment_start)
        )
        if wait_s > 0.1:
            self.wait(wait_s)

        self.play(FadeIn(beat_3, shift=UP * 0.15), Create(ul), run_time=0.9)
        self._pad(duration)

    def scene_02_split_height(self, duration: float) -> None:
        theme = get_theme("basketball_dark")
        self.camera.background_color = theme.bg  # ty: ignore[invalid-assignment]

        header = self._section_header("Делим прыжок пополам", theme)

        # Left visual: vertical jump lane split cleanly into Top 50% and Bottom 50%
        lane_box = RoundedRectangle(
            corner_radius=0.26,
            width=7.4,
            height=5.2,
            fill_color=theme.card_bg,
            fill_opacity=0.92,
            stroke_color=theme.primary,
            stroke_width=2.2,
        ).move_to(UP * 2.85)

        bot_y = lane_box.get_bottom()[1] + 0.55
        top_y = lane_box.get_top()[1] - 0.55
        mid_y = (bot_y + top_y) / 2.0
        half_h = (top_y - bot_y) / 2.0

        upper_band = Rectangle(
            width=6.8, height=half_h, fill_color=theme.accent_positive, fill_opacity=0.16, stroke_width=0
        ).move_to(np.array([0.0, mid_y + half_h / 2.0, 0.0]))
        lower_band = Rectangle(
            width=6.8, height=half_h, fill_color=theme.accent_warning, fill_opacity=0.12, stroke_width=0
        ).move_to(np.array([0.0, mid_y - half_h / 2.0, 0.0]))
        mid_line = DashedLine(
            np.array([-3.4, mid_y, 0.0]), np.array([3.4, mid_y, 0.0]), color=theme.secondary, stroke_width=3.0
        )

        lbl_top = Text("Верхние 50%", font=theme.font, font_size=26, weight="BOLD", color=theme.accent_positive)
        lbl_top.move_to(np.array([1.3, mid_y + half_h / 2.0, 0.0]))
        lbl_bot = Text("Нижние 50%", font=theme.font, font_size=26, weight="BOLD", color=theme.accent_warning)
        lbl_bot.move_to(np.array([1.3, mid_y - half_h / 2.0, 0.0]))

        t_tracker = ValueTracker(0.0)
        ball = always_redraw(
            lambda: make_basketball_sprite(diameter=0.82, z_index=10.0).move_to(
                np.array(
                    [-1.8, bot_y + (top_y - bot_y) * (4.0 * t_tracker.get_value() * (1.0 - t_tracker.get_value())), 0.0]
                )
            )
        )

        # Ultra-short beats below
        q_beat = self._marker_pill("Время наверху = 50%?", theme, bg=theme.secondary).move_to(DOWN * 1.45)
        no_beat = Text("Намного больше!", font=theme.font, font_size=36, weight="BOLD", color=theme.accent_positive)
        no_beat.move_to(DOWN * 3.15)
        ul = self._hand_underline(no_beat, theme.accent_positive)

        self.play(
            LaggedStart(
                FadeIn(header),
                FadeIn(lane_box),
                FadeIn(lower_band),
                FadeIn(upper_band),
                Create(mid_line),
                FadeIn(lbl_bot),
                FadeIn(lbl_top),
                lag_ratio=0.12,
            ),
            run_time=1.3,
        )
        self.add(ball)
        self.play(t_tracker.animate.set_value(1.0), run_time=2.2)
        self.play(FadeIn(q_beat, shift=UP * 0.15), run_time=0.8)

        t_more = self.word_timestamp("02_split_height", "деле", fallback=duration * 0.72, after_s=4.5)
        target_t = min(float(t_more if t_more is not None else duration * 0.72), duration - 0.95)
        wait_s = max(0.0, target_t - (self.renderer.time - self._segment_start))
        if wait_s > 0.1:
            self.wait(wait_s)

        self.play(FadeIn(no_beat, shift=UP * 0.15), Create(ul), run_time=0.8)
        self._pad(duration)

    def scene_03_seventy_percent(self, duration: float) -> None:
        theme = get_theme("basketball_dark")
        self.camera.background_color = theme.bg  # ty: ignore[invalid-assignment]

        header = self._section_header("Закон параболы", theme)

        # Synchronized parabola showing upper half spans [0.146, 0.854] = 70.7% of total time!
        graph_box = RoundedRectangle(
            corner_radius=0.26,
            width=7.4,
            height=4.8,
            fill_color=theme.card_bg,
            fill_opacity=0.92,
            stroke_color=theme.secondary,
            stroke_width=2.2,
        ).move_to(UP * 3.05)

        axes = Axes(
            x_range=[0, 1.0, 0.25],
            y_range=[0, 1.15, 0.5],
            x_length=6.0,
            y_length=3.3,
            tips=False,
            axis_config={"color": theme.text_muted, "stroke_width": 2.2, "include_numbers": False},
        ).move_to(graph_box.get_center() + DOWN * 0.15 + RIGHT * 0.12)

        t1 = (1.0 - UPPER_HALF_TIME_FRACTION) / 2.0  # 0.1464
        t2 = 1.0 - t1  # 0.8536

        mid_h = DashedLine(axes.c2p(0, 0.5), axes.c2p(1.0, 0.5), color=theme.secondary, stroke_width=2.5)
        curve_l = axes.plot(lambda t: 4 * t * (1 - t), x_range=[0.0, t1], color=theme.accent_warning).set_stroke(
            width=5
        )
        curve_top = axes.plot(lambda t: 4 * t * (1 - t), x_range=[t1, t2], color=theme.accent_positive).set_stroke(
            width=7
        )
        curve_r = axes.plot(lambda t: 4 * t * (1 - t), x_range=[t2, 1.0], color=theme.accent_warning).set_stroke(
            width=5
        )

        area_top = axes.get_area(curve_top, x_range=[t1, t2], color=theme.accent_positive, opacity=0.22)
        dot_apex = Dot(axes.c2p(0.5, 1.0), radius=0.10, color=theme.accent_positive)
        apex_lbl = Text("v ≈ 0", font=theme.font, font_size=22, weight="BOLD", color=theme.accent_positive).next_to(
            dot_apex, UP, buff=0.14
        )
        t_lbl = Text("время t", font=theme.font, font_size=19, color=theme.text_muted).next_to(
            axes.x_axis.get_end(), DOWN, buff=0.12, aligned_edge=RIGHT
        )

        # Ultra-short punchy beats + marker + underline
        big_stat = self._marker_pill("Верхняя половина: 70.7%", theme, bg=theme.accent_positive).move_to(DOWN * 1.1)
        ul = self._hand_underline(big_stat, theme.secondary)
        formula = MathTex(r"\frac{1}{\sqrt{2}} \approx 70.7\%", font_size=46, color=theme.text_primary).move_to(
            DOWN * 2.65
        )
        low_stat = Text("Взлёт + падение внизу: 29.3%", font=theme.font, font_size=26, color=theme.accent_warning)
        low_stat.move_to(DOWN * 4.25)

        self.play(FadeIn(header), FadeIn(graph_box), Create(axes), FadeIn(t_lbl), Create(mid_h), run_time=1.0)
        self.play(Create(curve_l), Create(curve_top), Create(curve_r), run_time=1.8)
        self.play(FadeIn(area_top), FadeIn(dot_apex), FadeIn(apex_lbl), run_time=0.8)
        self.play(FadeIn(big_stat, shift=UP * 0.15), Create(ul), Write(formula), run_time=1.2)

        t_low = self.word_timestamp("03_seventy_percent", "внизу", fallback=duration * 0.65, after_s=5.0)
        wait_s = max(
            0.0, float(t_low if t_low is not None else duration * 0.65) - (self.renderer.time - self._segment_start)
        )
        if wait_s > 0.1:
            self.wait(wait_s)

        self.play(FadeIn(low_stat, shift=UP * 0.15), run_time=0.8)
        self._pad(duration)

    def scene_04_real_numbers(self, duration: float) -> None:
        theme = get_theme("basketball_dark")
        self.camera.background_color = theme.bg  # ty: ignore[invalid-assignment]

        header = self._section_header("Реальные цифры прыжка", theme)

        t_tot = total_hang_time_s(EXAMPLE_HEIGHT_M, GRAVITY_M_S2)
        t_top = t_tot * UPPER_HALF_TIME_FRACTION

        card = RoundedRectangle(
            corner_radius=0.28,
            width=7.4,
            height=4.4,
            fill_color=theme.card_bg,
            fill_opacity=0.95,
            stroke_color=theme.primary,
            stroke_width=2.5,
        ).move_to(UP * 2.8)

        row1 = Text("Прыжок: 60 см", font=theme.font, font_size=34, weight="BOLD", color=theme.text_primary)
        row2 = Text(f"Весь полёт: {t_tot:.2f} с", font=theme.font, font_size=32, color=theme.text_muted)
        row3 = self._marker_pill(f"Наверху: {t_top:.2f} с!", theme, bg=theme.secondary)
        VGroup(row1, row2, row3).arrange(DOWN, buff=0.52).move_to(card.get_center())

        jordan_path, _ = resolve_image_asset(project_root(), "jordan_portrait")
        mini_img = ImageMobject(str(jordan_path)).scale_to_fit_width(1.75).move_to(DOWN * 1.45 + LEFT * 2.35)
        mini_ring = Circle(
            radius=mini_img.width / 2 + 0.08,
            fill_color=theme.card_bg,
            fill_opacity=0.88,
            stroke_color=theme.accent_positive,
            stroke_width=3.5,
        ).move_to(mini_img.get_center())
        mini_portrait = Group(mini_ring, mini_img)

        tip_1 = Text("+ поджатые ноги", font=theme.font, font_size=28, weight="BOLD", color=theme.accent_positive)
        tip_2 = Text("= эффект зависания", font=theme.font, font_size=26, color=theme.text_primary)
        tip_grp = VGroup(tip_1, tip_2).arrange(DOWN, aligned_edge=LEFT, buff=0.22).move_to(DOWN * 1.45 + RIGHT * 1.05)

        note = Text(
            "Парабола описывает движение центра масс",
            font=theme.font,
            font_size=21,
            color=theme.text_muted,
        ).move_to(DOWN * 4.35)

        self.play(FadeIn(header), FadeIn(card), FadeIn(row1), run_time=0.9)
        self.play(FadeIn(row2, shift=UP * 0.15), run_time=0.8)
        self.play(FadeIn(row3, scale=0.92), run_time=0.9)

        t_legs = self.word_timestamp("04_real_numbers", "ноги", fallback=duration * 0.58, after_s=3.0)
        wait_s = max(
            0.0, float(t_legs if t_legs is not None else duration * 0.58) - (self.renderer.time - self._segment_start)
        )
        if wait_s > 0.1:
            self.wait(wait_s)

        self.play(FadeIn(mini_portrait, scale=0.9), FadeIn(tip_grp, shift=LEFT * 0.15), FadeIn(note), run_time=1.0)
        self._pad(duration)

    def scene_05_challenge(self, duration: float) -> None:
        theme = get_theme("basketball_dark")
        self.camera.background_color = theme.bg  # ty: ignore[invalid-assignment]

        header = self._section_header("Твой ход!", theme)

        q_txt = Text(
            "Прыжок в 2 раза выше.\nДоля времени наверху вырастет?", font=theme.font, font_size=29, line_spacing=1.25
        )
        if q_txt.width > 6.8:
            q_txt.scale_to_fit_width(6.8)
        q_box = RoundedRectangle(
            corner_radius=0.26,
            width=7.4,
            height=q_txt.height + 0.75,
            fill_color=theme.card_bg,
            fill_opacity=0.95,
            stroke_color=theme.secondary,
            stroke_width=2.8,
        )
        q_txt.move_to(q_box.get_center())
        q_card = VGroup(q_box, q_txt).move_to(UP * 3.7)

        ans_pill = self._marker_pill("Нет! Всегда 70.7%", theme, bg=theme.accent_positive).move_to(UP * 0.65)
        ans_ul = self._hand_underline(ans_pill, theme.secondary)
        ans_eq = MathTex(
            r"\frac{t_{\text{top}}}{T} = \frac{\sqrt{H/g}}{\sqrt{2H/g}} = \frac{1}{\sqrt{2}}",
            font_size=44,
            color=theme.text_primary,
        ).move_to(DOWN * 1.45)
        takeaway = Text(
            "Высота H сокращается — доля одинакова всегда!",
            font=theme.font,
            font_size=23,
            weight="BOLD",
            color=theme.secondary,
        )
        if takeaway.width > 7.2:
            takeaway.scale_to_fit_width(7.2)
        takeaway.move_to(DOWN * 3.8)

        self.play(FadeIn(header), FadeIn(q_card, shift=UP * 0.18), run_time=1.0)

        t_ans = self.word_timestamp("05_challenge", "ответ", fallback=duration * 0.48, after_s=2.0)
        wait_s = max(
            0.0, float(t_ans if t_ans is not None else duration * 0.48) - (self.renderer.time - self._segment_start)
        )
        if wait_s > 0.1:
            self.wait(wait_s)

        self.play(FadeIn(ans_pill, scale=0.9), Create(ans_ul), run_time=0.9)
        self.play(Write(ans_eq), FadeIn(takeaway, shift=UP * 0.15), run_time=1.1)
        self._pad(duration)
