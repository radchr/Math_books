"""9:16 vertical Manim scene (RU): Ape Index & the Cube Law of Defensive Reach (+10% arms -> +33% 3D volume)."""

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
    Circle,
    Create,
    DashedLine,
    Dot,
    Ellipse,
    FadeIn,
    FadeOut,
    Group,
    LaggedStart,
    Line,
    MathTex,
    ParametricFunction,
    RoundedRectangle,
    Sector,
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

# Victor Wembanyama official NBA measurements: 7'4" (~224 cm) height, 8'0" (~244 cm) wingspan.
WEMBY_HEIGHT_CM: int = 224
WEMBY_WINGSPAN_CM: int = 244
WEMBY_APE_INDEX_CM: int = WEMBY_WINGSPAN_CM - WEMBY_HEIGHT_CM  # +20 cm


def reach_scaling_metrics(factor: Fraction) -> dict[str, Fraction]:
    """Exact 1D, 2D (area), and 3D (hemisphere/sphere volume) scaling factors for a linear reach multiplier."""
    if factor <= 0:
        raise ValueError("Reach scaling factor must be positive")
    area_factor = factor * factor
    vol_factor = factor * factor * factor
    return {
        "linear_factor": factor,
        "area_factor": area_factor,
        "volume_factor": vol_factor,
        "linear_gain_pct": (factor - 1) * 100,
        "area_gain_pct": (area_factor - 1) * 100,
        "volume_gain_pct": (vol_factor - 1) * 100,
    }


def hemisphere_volume_m3(radius_m: float) -> float:
    """Volume of a 3D defensive reach hemisphere above the court floor: V = (2/3) * pi * r^3."""
    if radius_m < 0:
        raise ValueError("Radius must be non-negative")
    return (2.0 / 3.0) * math.pi * (radius_m**3)


class ApeIndexBasketball(VerticalShortScene):
    def construct(self) -> None:
        durations = self._load_durations("videos/video_ape_index")
        self.run_segment(self.scene_01_hook, durations["01_hook"])
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.4)
        self.run_segment(self.scene_02_square_law, durations["02_square_law"])
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.4)
        self.run_segment(self.scene_03_cube_law, durations["03_cube_law"])
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.4)
        self.run_segment(self.scene_04_home_test, durations["04_home_test"])
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.4)
        self.run_segment(self.scene_05_challenge, durations["05_challenge"])
        self.wait(0.3)

    def _section_header(self, label: str, theme: VisualTheme) -> VGroup:
        txt = Text(label, font=theme.font, font_size=22, weight="BOLD", color=theme.accent_positive)
        if txt.width > 7.2:
            txt.scale_to_fit_width(7.2)
        ul = Line(LEFT * (txt.width / 2), RIGHT * (txt.width / 2), color=theme.accent_positive, stroke_width=3.0)
        ul.next_to(txt, DOWN, buff=0.08)
        return VGroup(txt, ul).move_to(UP * 6.85)

    def _pill(self, text: str, theme: VisualTheme, *, bg: str, fg: str = "#0B132B", y: float = -3.65) -> VGroup:
        txt = Text(text, font=theme.font, font_size=26, weight="BOLD", color=fg)
        if txt.width > 6.8:
            txt.scale_to_fit_width(6.8)
        box = RoundedRectangle(
            corner_radius=0.16,
            width=txt.width + 0.5,
            height=txt.height + 0.3,
            fill_color=bg,
            fill_opacity=0.95,
            stroke_width=0,
        )
        txt.move_to(box.get_center())
        return VGroup(box, txt).move_to(UP * y)

    def _make_stick_defender(self, origin: np.ndarray, arm_half: float, color: str) -> VGroup:
        head = Circle(radius=0.22, stroke_color=color, stroke_width=4.0, fill_color="#0B132B", fill_opacity=1.0)
        head.move_to(origin + UP * 1.35)
        body = Line(origin + UP * 1.13, origin + UP * 0.25, color=color, stroke_width=4.5)
        arms = Line(
            origin + LEFT * arm_half + UP * 0.92, origin + RIGHT * arm_half + UP * 0.92, color=color, stroke_width=5.0
        )
        leg_l = Line(origin + UP * 0.25, origin + LEFT * 0.36 + DOWN * 0.55, color=color, stroke_width=4.2)
        leg_r = Line(origin + UP * 0.25, origin + RIGHT * 0.36 + DOWN * 0.55, color=color, stroke_width=4.2)
        hands = VGroup(
            Dot(origin + LEFT * arm_half + UP * 0.92, radius=0.08, color=color),
            Dot(origin + RIGHT * arm_half + UP * 0.92, radius=0.08, color=color),
        )
        return VGroup(head, body, arms, leg_l, leg_r, hands)

    def scene_01_hook(self, duration: float) -> None:
        theme = get_theme("basketball_dark")
        self.camera.background_color = theme.bg  # ty: ignore[invalid-assignment]

        header = self._section_header("Закон куба в защите (Ape Index)", theme)
        star = Text("ВИКТОР ВЕМБАНЬЯМА", font=theme.font, font_size=34, weight="BOLD", color=theme.text_primary)
        if star.width > 7.2:
            star.scale_to_fit_width(7.2)
        star.move_to(UP * 5.65)

        stage = RoundedRectangle(
            corner_radius=0.24,
            width=7.3,
            height=5.2,
            fill_color="#101B33",
            fill_opacity=0.95,
            stroke_color="#38BDF8",
            stroke_width=2.2,
        ).move_to(UP * 2.15)

        center = stage.get_center() + DOWN * 0.45
        defender = self._make_stick_defender(center, arm_half=2.55, color="#34D399")
        h_line = DashedLine(
            center + LEFT * 2.95 + DOWN * 0.55,
            center + LEFT * 2.95 + UP * 1.57,
            color="#38BDF8",
            stroke_width=3.0,
        )
        h_lbl = Text("Рост\n224 см", font=theme.font, font_size=20, weight="BOLD", color="#7DD3FC").next_to(
            h_line, RIGHT, buff=0.14
        )
        w_line = DashedLine(
            center + LEFT * 2.55 + UP * 1.95,
            center + RIGHT * 2.55 + UP * 1.95,
            color="#FACC15",
            stroke_width=3.5,
        )
        w_lbl = Text("Размах рук: 244 см (+20 см!)", font=theme.font, font_size=23, weight="BOLD", color="#FACC15")
        w_lbl.next_to(w_line, UP, buff=0.12)

        badge = self._pill("+10% длины рук = +33% защиты?!", theme, bg=theme.secondary, y=-1.85)
        sub = Text(
            "Почему лишние сантиметры превращают игрока в стену?",
            font=theme.font,
            font_size=24,
            color=theme.text_primary,
        )
        if sub.width > 7.2:
            sub.scale_to_fit_width(7.2)
        sub.move_to(DOWN * 3.25)

        self.play(FadeIn(header, shift=DOWN * 0.15), FadeIn(star), FadeIn(stage), run_time=1.0)
        self.play(Create(defender), Create(h_line), FadeIn(h_lbl), run_time=1.1)
        self.play(Create(w_line), FadeIn(w_lbl), run_time=0.9)
        self.play(FadeIn(badge, shift=UP * 0.15), FadeIn(sub), run_time=0.9)
        self._pad(duration)

    def scene_02_square_law(self, duration: float) -> None:
        theme = get_theme("basketball_dark")
        self.camera.background_color = theme.bg  # ty: ignore[invalid-assignment]

        header = self._section_header("Шаг 1: Площадь перехвата (2D)", theme)
        stage = RoundedRectangle(
            corner_radius=0.24,
            width=7.3,
            height=5.4,
            fill_color="#101B33",
            fill_opacity=0.95,
            stroke_color="#38BDF8",
            stroke_width=2.2,
        ).move_to(UP * 2.0)

        floor_y = stage.get_bottom()[1] + 0.85
        base_pt = np.array([0.0, floor_y, 0.0])
        floor = Line(np.array([-3.3, floor_y, 0.0]), np.array([3.3, floor_y, 0.0]), color="#64748B", stroke_width=2.5)

        r0 = 2.45
        scale_tr = ValueTracker(1.0)

        base_semi = Sector(
            radius=r0,
            angle=math.pi,
            start_angle=0.0,
            arc_center=base_pt,
            fill_color="#38BDF8",
            fill_opacity=0.22,
            stroke_color="#38BDF8",
            stroke_width=2.8,
        ).set_z_index(2)

        dyn_semi = always_redraw(
            lambda: Sector(
                radius=r0 * scale_tr.get_value(),
                angle=math.pi,
                start_angle=0.0,
                arc_center=base_pt,
                fill_color="#34D399",
                fill_opacity=0.22,
                stroke_color="#34D399",
                stroke_width=4.0,
            ).set_z_index(3)
        )
        pct_lbl = always_redraw(
            lambda: Text(
                f"Площадь щита: {scale_tr.get_value() ** 2 * 100:.0f}%",
                font=theme.font,
                font_size=26,
                weight="BOLD",
                color="#6EE7B7",
            ).move_to(stage.get_top() + DOWN * 0.48)
        )
        defender = self._make_stick_defender(base_pt + UP * 0.55, arm_half=1.4, color="#E2E8F0").set_z_index(6)

        eq = MathTex(r"1.1^2 = 1.21 \;\Rightarrow\; +21\%", font_size=42, color="#FACC15").move_to(DOWN * 1.95)
        pill = self._pill("В 2D стена паса растёт на +21%!", theme, bg=theme.secondary, y=-3.3)

        self.play(FadeIn(header, shift=DOWN * 0.15), FadeIn(stage), Create(floor), Create(defender), run_time=0.9)
        self.play(FadeIn(base_semi), run_time=0.6)
        self.add(dyn_semi, pct_lbl)
        self.play(scale_tr.animate.set_value(1.10), run_time=2.2)
        self.play(Write(eq), FadeIn(pill, shift=UP * 0.15), run_time=1.0)
        self._pad(duration)

    def scene_03_cube_law(self, duration: float) -> None:
        theme = get_theme("basketball_dark")
        self.camera.background_color = theme.bg  # ty: ignore[invalid-assignment]

        header = self._section_header("Шаг 2: Объём воздуха (3D-купол)", theme)
        stage = RoundedRectangle(
            corner_radius=0.24,
            width=7.3,
            height=5.5,
            fill_color="#101B33",
            fill_opacity=0.95,
            stroke_color="#34D399",
            stroke_width=2.2,
        ).move_to(UP * 2.0)

        floor_y = stage.get_bottom()[1] + 1.05
        base_pt = np.array([0.0, floor_y, 0.0])
        r0 = 2.35
        scale_tr = ValueTracker(1.0)

        # 3D hemisphere dome visual: base ellipse + outer dome arc + meridian ellipse
        def make_dome(r: float, color: str, fill_op: float, sw: float) -> VGroup:
            base_ell = Ellipse(
                width=2 * r,
                height=0.58 * r,
                stroke_color=color,
                stroke_width=sw * 0.75,
                fill_color=color,
                fill_opacity=fill_op * 0.6,
            ).move_to(base_pt)
            dome_arc = Arc(
                radius=r,
                start_angle=0.0,
                angle=math.pi,
                arc_center=base_pt,
                stroke_color=color,
                stroke_width=sw,
            )
            meridian = Arc(
                radius=r,
                start_angle=0.0,
                angle=math.pi,
                arc_center=base_pt,
                stroke_color=color,
                stroke_width=sw * 0.55,
                stroke_opacity=0.55,
            ).stretch(0.45, dim=0, about_point=base_pt)
            return VGroup(base_ell, dome_arc, meridian)

        inner_dome = make_dome(r0, "#38BDF8", 0.25, 2.8).set_z_index(2)
        outer_dome = always_redraw(lambda: make_dome(r0 * scale_tr.get_value(), "#34D399", 0.28, 4.2).set_z_index(3))
        vol_lbl = always_redraw(
            lambda: Text(
                f"3D-объём контроля: {scale_tr.get_value() ** 3 * 100:.1f}%",
                font=theme.font,
                font_size=26,
                weight="BOLD",
                color="#6EE7B7",
            ).move_to(stage.get_top() + DOWN * 0.45)
        )
        defender = self._make_stick_defender(base_pt + UP * 0.52, arm_half=1.35, color="#E2E8F0").set_z_index(6)

        # Basketball lob arc skimming right outside the 3D dome
        lob_arc = ParametricFunction(
            lambda t: np.array([-3.0 + 6.0 * t, floor_y + 0.4 + 2.75 * 4 * t * (1 - t), 0.0]),
            t_range=[0.0, 1.0],
            color="#FACC15",
            stroke_width=3.0,
        ).set_z_index(4)
        ball = make_basketball_sprite(diameter=0.48, z_index=12.0).move_to(lob_arc.get_start())

        eq = MathTex(r"1.1^3 = 1.331 \;\Rightarrow\; +33\%", font_size=44, color="#34D399").move_to(DOWN * 2.0)
        pill = self._pill("Лишние 10% рук = на треть больше воздуха!", theme, bg=theme.accent_positive, y=-3.35)

        self.play(FadeIn(header, shift=DOWN * 0.15), FadeIn(stage), Create(defender), FadeIn(inner_dome), run_time=0.9)
        self.add(outer_dome, vol_lbl)
        self.play(scale_tr.animate.set_value(1.10), run_time=2.2)
        self.play(Write(eq), FadeIn(pill, shift=UP * 0.15), Create(lob_arc), FadeIn(ball, scale=0.6), run_time=1.0)
        spin_along_path(self, ball, lob_arc, run_time=1.2, turns=1.8, direction="cw")
        self._pad(duration)

    def scene_04_home_test(self, duration: float) -> None:
        theme = get_theme("basketball_dark")
        self.camera.background_color = theme.bg  # ty: ignore[invalid-assignment]

        header = self._section_header("Проверь свой Ape Index дома!", theme)
        card = RoundedRectangle(
            corner_radius=0.24,
            width=7.3,
            height=4.8,
            fill_color=theme.card_bg,
            fill_opacity=0.95,
            stroke_color=theme.secondary,
            stroke_width=2.6,
        ).move_to(UP * 2.45)

        formula = MathTex(r"\text{Ape Index} = \text{Wingspan} - \text{Height}", font_size=34, color="#FACC15")
        formula.move_to(card.get_top() + DOWN * 0.72)
        r1 = Text("•  Обычный человек:  ≈ 0 см", font=theme.font, font_size=25, color="#E2E8F0")
        r2 = Text("•  Средний игрок НБА:  +10…+12 см", font=theme.font, font_size=25, color="#7DD3FC")
        r3 = Text("•  Виктор Вембаньяма:  +20 см!", font=theme.font, font_size=26, weight="BOLD", color="#6EE7B7")
        rows = VGroup(r1, r2, r3).arrange(DOWN, aligned_edge=LEFT, buff=0.45).move_to(card.get_center() + DOWN * 0.35)

        limit = self._pill("Но без быстрых ног длинные руки не спасут!", theme, bg=theme.accent_warning, y=-1.65)
        tip = Text(
            "Измерь дома свой рост и размах рук рулеткой!",
            font=theme.font,
            font_size=25,
            weight="BOLD",
            color=theme.secondary,
        )
        if tip.width > 7.2:
            tip.scale_to_fit_width(7.2)
        tip.move_to(DOWN * 3.2)

        self.play(FadeIn(header, shift=DOWN * 0.15), FadeIn(card), Write(formula), run_time=1.0)
        self.play(LaggedStart(*[FadeIn(r, shift=RIGHT * 0.15) for r in rows], lag_ratio=0.25), run_time=1.4)
        self.play(FadeIn(limit, shift=UP * 0.15), FadeIn(tip), run_time=1.0)
        self._pad(duration)

    def scene_05_challenge(self, duration: float) -> None:
        theme = get_theme("basketball_dark")
        self.camera.background_color = theme.bg  # ty: ignore[invalid-assignment]

        header = self._section_header("Быстрая проверка!", theme)
        q_txt = Text(
            "Если размах рук больше на 20% (×1.2),\nна сколько вырастет 3D-объём защиты?",
            font=theme.font,
            font_size=27,
            color=theme.text_primary,
            line_spacing=1.25,
        )
        if q_txt.width > 6.9:
            q_txt.scale_to_fit_width(6.9)
        q_box = RoundedRectangle(
            corner_radius=0.24,
            width=7.3,
            height=q_txt.height + 0.75,
            fill_color=theme.card_bg,
            fill_opacity=0.95,
            stroke_color=theme.secondary,
            stroke_width=2.6,
        )
        q_txt.move_to(q_box.get_center())
        q_card = VGroup(q_box, q_txt).move_to(UP * 3.7)

        hint = MathTex(r"1.2^3 = \; ?", font_size=50, color=theme.primary).move_to(UP * 1.15)
        ans_eq = MathTex(r"1.2^3 = 1.728 \;\Rightarrow\; +73\%!", font_size=44, color=theme.accent_positive).move_to(
            DOWN * 1.05
        )
        ans_pill = self._pill("Почти на три четверти больше пространства ✓", theme, bg=theme.accent_positive, y=-2.95)
        limit_note = Text(
            "Геометрическая модель полусферы без учёта скорости ног",
            font=theme.font,
            font_size=19,
            color=theme.text_muted,
        )
        if limit_note.width > 7.2:
            limit_note.scale_to_fit_width(7.2)
        limit_note.move_to(DOWN * 4.55)

        self.play(FadeIn(header, shift=DOWN * 0.15), FadeIn(q_card, shift=UP * 0.15), Write(hint), run_time=1.3)

        t_ans = self.word_timestamp("05_challenge", "ответ", fallback=duration * 0.50, after_s=2.4)
        target_t = min(float(t_ans if t_ans is not None else duration * 0.50), duration - 2.0)
        wait_s = max(0.0, target_t - (self.renderer.time - self._segment_start))
        if wait_s > 0.1:
            self.wait(wait_s)

        self.play(Write(ans_eq), FadeIn(ans_pill, shift=UP * 0.15), FadeIn(limit_note), run_time=1.2)
        self._pad(duration)
