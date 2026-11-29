"""9:16 vertical Manim scene: Why the NBA Corner Three-Pointer Is a Geometry Cheat Code (-53 cm)."""

from __future__ import annotations

import math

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
    Dot,
    FadeIn,
    FadeOut,
    Group,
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

from math_books.themes import VisualTheme, get_theme
from math_books.video_ui import (
    VerticalShortScene,
    configure_vertical_9_16,
    make_basketball_sprite,
    spin_along_path,
)

configure_vertical_9_16()

# Official NBA and FIBA three-point dimensions (exact meters from feet/official rules).
FT_TO_M: float = 0.3048
NBA_HALF_WIDTH_M: float = 25.0 * FT_TO_M  # 7.62 m (50 ft / 2)
NBA_ARC_RADIUS_M: float = 23.75 * FT_TO_M  # 7.239 m (23 ft 9 in)
NBA_CORNER_DIST_M: float = 22.0 * FT_TO_M  # 6.7056 m (22 ft)

FIBA_HALF_WIDTH_M: float = 7.50
FIBA_ARC_RADIUS_M: float = 6.75
FIBA_CORNER_DIST_M: float = 6.60

# Half-court coordinate window in meters for visual rendering (x in [-7.62, +7.62], y in [-1.6, +12.0] relative to rim).
# Rim sits at (0.0, 0.0); baseline is at y = -1.60 m (5.25 ft behind rim); top of key is at y = +7.24 m.
COURT_X_HALF_M: float = NBA_HALF_WIDTH_M
COURT_Y_MIN_M: float = -1.60
COURT_Y_MAX_M: float = 11.40


def nba_three_point_metrics() -> dict[str, float]:
    """Exact NBA three-point geometry metrics derived from official 50 ft / 23.75 ft / 22 ft rules."""
    gap_uncut_m = NBA_HALF_WIDTH_M - NBA_ARC_RADIUS_M
    gap_cut_m = NBA_HALF_WIDTH_M - NBA_CORNER_DIST_M
    saved_m = NBA_ARC_RADIUS_M - NBA_CORNER_DIST_M
    break_y_m = math.sqrt(NBA_ARC_RADIUS_M**2 - NBA_CORNER_DIST_M**2)
    return {
        "half_width_m": NBA_HALF_WIDTH_M,
        "arc_radius_m": NBA_ARC_RADIUS_M,
        "corner_dist_m": NBA_CORNER_DIST_M,
        "gap_uncut_cm": gap_uncut_m * 100.0,
        "gap_cut_cm": gap_cut_m * 100.0,
        "saved_cm": saved_m * 100.0,
        "break_y_m": break_y_m,
    }


def fiba_three_point_metrics() -> dict[str, float]:
    """Exact FIBA three-point geometry metrics (15 m wide, 6.75 m arc, 6.60 m corner)."""
    return {
        "half_width_m": FIBA_HALF_WIDTH_M,
        "arc_radius_m": FIBA_ARC_RADIUS_M,
        "corner_dist_m": FIBA_CORNER_DIST_M,
        "gap_uncut_cm": (FIBA_HALF_WIDTH_M - FIBA_ARC_RADIUS_M) * 100.0,
        "gap_cut_cm": (FIBA_HALF_WIDTH_M - FIBA_CORNER_DIST_M) * 100.0,
        "saved_cm": (FIBA_ARC_RADIUS_M - FIBA_CORNER_DIST_M) * 100.0,
    }


def corner_line_distance_m(corner_x_m: float, dy_m: float) -> float:
    """Distance from rim (0, 0) to a point (corner_x_m, dy_m) along the straight corner 3-point line."""
    return math.hypot(corner_x_m, dy_m)


class CornerThreeBasketball(VerticalShortScene):
    STAGE_CENTER = UP * 1.65
    STAGE_W = 7.2
    STAGE_H = 6.15

    def construct(self) -> None:
        durations = self._load_durations("videos/video_corner_three")
        self.run_segment(self.scene_01_hook, durations["01_hook"])
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.4)
        self.run_segment(self.scene_02_circle_trap, durations["02_circle_trap"])
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.4)
        self.run_segment(self.scene_03_cut_arc, durations["03_cut_arc"])
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.4)
        self.run_segment(self.scene_04_compare, durations["04_compare"])
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.4)
        self.run_segment(self.scene_05_limits, durations["05_limits"])
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.4)
        self.run_segment(self.scene_06_challenge, durations["06_challenge"])
        self.wait(0.3)

    def _m_to_scene(self, x_m: float, y_m: float) -> np.ndarray:
        """Map court meters (rim at (0,0), baseline at y=-1.60, top of key at y=+7.24) to Manim 9:16 coords.

        Baseline is at the TOP of the stage so the court opens downward toward the viewer.
        """
        scale = self.STAGE_W / (2.0 * COURT_X_HALF_M)
        top_y = self.STAGE_CENTER[1] + self.STAGE_H / 2.0
        sx = x_m * scale
        sy = top_y - (y_m - COURT_Y_MIN_M) * scale
        return np.array([sx, sy, 0.0])

    def _scale_m(self, meters: float) -> float:
        return meters * (self.STAGE_W / (2.0 * COURT_X_HALF_M))

    def _section_header(self, label: str, theme: VisualTheme) -> VGroup:
        txt = Text(label, font=theme.font, font_size=22, weight="BOLD", color=theme.accent_positive)
        if txt.width > 7.2:
            txt.scale_to_fit_width(7.2)
        ul = Line(LEFT * (txt.width / 2), RIGHT * (txt.width / 2), color=theme.accent_positive, stroke_width=3.0)
        ul.next_to(txt, DOWN, buff=0.08)
        return VGroup(txt, ul).move_to(UP * 6.85)

    def _pill(self, text: str, theme: VisualTheme, *, bg: str, fg: str = "#0B132B", y: float = -3.45) -> VGroup:
        txt = Text(text, font=theme.font, font_size=27, weight="BOLD", color=fg)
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

    def _make_court_shell(self, theme: VisualTheme, *, show_3pt: bool = True) -> VGroup:
        bg = Rectangle(
            width=self.STAGE_W,
            height=self.STAGE_H,
            fill_color="#101B33",
            fill_opacity=0.95,
            stroke_color="#38BDF8",
            stroke_width=2.4,
        ).move_to(self.STAGE_CENTER)

        paint_w = self._scale_m(4.88)
        paint_h = self._scale_m(5.79)
        top_y = self.STAGE_CENTER[1] + self.STAGE_H / 2.0
        paint = Rectangle(
            width=paint_w,
            height=paint_h,
            stroke_color="#475569",
            stroke_width=1.8,
            fill_color="#162544",
            fill_opacity=0.45,
        ).move_to(np.array([0.0, top_y - paint_h / 2.0, 0.0]))

        ft_circle = Circle(
            radius=self._scale_m(1.83),
            stroke_color="#475569",
            stroke_width=1.6,
        ).move_to(np.array([0.0, top_y - paint_h, 0.0]))

        backboard = Line(
            self._m_to_scene(-0.91, -0.38),
            self._m_to_scene(0.91, -0.38),
            stroke_color="#E2E8F0",
            stroke_width=3.5,
        )
        rim = Circle(
            radius=0.14,
            stroke_color=theme.primary,
            stroke_width=3.4,
        ).move_to(self._m_to_scene(0.0, 0.0))

        group = VGroup(bg, paint, ft_circle, backboard, rim)
        if show_3pt:
            group.add(self._make_nba_3pt_line(color="#FACC15", stroke_width=3.4))
        return group

    def _make_nba_3pt_line(self, *, color: str = "#FACC15", stroke_width: float = 3.4) -> VGroup:
        m = nba_three_point_metrics()
        bx = m["corner_dist_m"]
        by = m["break_y_m"]
        theta = math.atan2(by, bx)  # angle below horizontal in court-down coords
        arc = Arc(
            radius=self._scale_m(m["arc_radius_m"]),
            start_angle=-math.pi + theta,
            angle=math.pi - 2.0 * theta,
            stroke_color=color,
            stroke_width=stroke_width,
        ).move_arc_center_to(self._m_to_scene(0.0, 0.0))
        left_line = Line(
            self._m_to_scene(-bx, COURT_Y_MIN_M),
            self._m_to_scene(-bx, by),
            stroke_color=color,
            stroke_width=stroke_width,
        )
        right_line = Line(
            self._m_to_scene(bx, COURT_Y_MIN_M),
            self._m_to_scene(bx, by),
            stroke_color=color,
            stroke_width=stroke_width,
        )
        return VGroup(left_line, right_line, arc)

    def scene_01_hook(self, duration: float) -> None:
        theme = get_theme("basketball_dark")
        self.camera.background_color = theme.bg  # ty: ignore[invalid-assignment]

        header = self._section_header("Чит-код трёхочковой дуги", theme)
        court = self._make_court_shell(theme, show_3pt=True)

        rim_pt = self._m_to_scene(0.0, 0.0)
        top_pt = self._m_to_scene(0.0, NBA_ARC_RADIUS_M)
        corner_pt = self._m_to_scene(NBA_CORNER_DIST_M, 0.0)

        top_arrow = DashedLine(rim_pt, top_pt, color="#38BDF8", stroke_width=3.2)
        corner_arrow = Line(rim_pt, corner_pt, color="#34D399", stroke_width=4.2)

        top_dot = Dot(top_pt, radius=0.14, color="#38BDF8")
        corner_dot = Dot(corner_pt, radius=0.15, color="#34D399")
        corner_ring = Circle(radius=0.28, stroke_color="#34D399", stroke_width=3.0).move_to(corner_pt)

        lbl_top = MathTex(r"7.24\text{ m}", font_size=30, color="#7DD3FC").move_to(
            self._m_to_scene(0.0, NBA_ARC_RADIUS_M + 0.95)
        )
        lbl_corner = MathTex(r"6.71\text{ m}", font_size=30, color="#6EE7B7").move_to(self._m_to_scene(3.6, 0.65))

        badge = self._pill("Угол ближе на 53 см — а очка всё те же 3!", theme, bg=theme.accent_positive, y=-2.7)
        sub = Text(
            "Почему дуга НБА «сломана» по краям?",
            font=theme.font,
            font_size=26,
            weight="BOLD",
            color="#FACC15",
        )
        if sub.width > 7.2:
            sub.scale_to_fit_width(7.2)
        sub.move_to(DOWN * 3.9)

        self.play(FadeIn(header, shift=DOWN * 0.15), Create(court), run_time=1.2)
        self.play(
            Create(top_arrow),
            FadeIn(top_dot),
            FadeIn(lbl_top),
            Create(corner_arrow),
            FadeIn(corner_dot),
            FadeIn(corner_ring, scale=0.5),
            FadeIn(lbl_corner),
            run_time=1.3,
        )
        self.play(FadeIn(badge, shift=UP * 0.15), FadeIn(sub), run_time=0.9)
        self._pad(duration)

    def scene_02_circle_trap(self, duration: float) -> None:
        theme = get_theme("basketball_dark")
        self.camera.background_color = theme.bg  # ty: ignore[invalid-assignment]

        header = self._section_header("Ловушка идеального круга", theme)
        court = self._make_court_shell(theme, show_3pt=False)
        rim_pt = self._m_to_scene(0.0, 0.0)
        r_scene = self._scale_m(NBA_ARC_RADIUS_M)

        angle_tracker = ValueTracker(0.05)

        def build_compass() -> VGroup:
            ang = angle_tracker.get_value()
            arc = Arc(
                radius=r_scene,
                start_angle=-math.pi,
                angle=ang,
                stroke_color="#38BDF8",
                stroke_width=3.6,
            ).move_arc_center_to(rim_pt)
            end_x = rim_pt[0] + r_scene * math.cos(-math.pi + ang)
            end_y = rim_pt[1] + r_scene * math.sin(-math.pi + ang)
            arm = Line(rim_pt, np.array([end_x, end_y, 0.0]), color="#FACC15", stroke_width=2.8)
            tip = Dot(np.array([end_x, end_y, 0.0]), radius=0.09, color="#FACC15")
            return VGroup(arc, arm, tip)

        compass = always_redraw(build_compass)

        # Highlight the tiny 38 cm strip on the right sideline between circle (7.24 m) and sideline (7.62 m)
        strip_w = self._scale_m(NBA_HALF_WIDTH_M - NBA_ARC_RADIUS_M)
        strip_h = self._scale_m(3.4)
        strip_x = 0.5 * (self._m_to_scene(NBA_ARC_RADIUS_M, 0.0)[0] + self._m_to_scene(NBA_HALF_WIDTH_M, 0.0)[0])
        strip_y = self._m_to_scene(0.0, 0.2)[1]
        danger_strip = Rectangle(
            width=max(strip_w, 0.14),
            height=strip_h,
            fill_color="#FB7185",
            fill_opacity=0.65,
            stroke_color="#FB7185",
            stroke_width=2.0,
        ).move_to(np.array([strip_x, strip_y, 0.0]))

        formula = MathTex(r"7.62 - 7.24 = 0.38\text{ m}", font_size=36, color="#FB7185").move_to(DOWN * 2.2)
        callout = self._pill("Всего 38 см до аута — нога не поместится!", theme, bg=theme.accent_warning, y=-3.4)

        self.play(FadeIn(header, shift=DOWN * 0.15), FadeIn(court), run_time=0.8)
        self.add(compass)
        self.play(angle_tracker.animate.set_value(math.pi), run_time=2.4)
        self.play(FadeIn(danger_strip), Write(formula), FadeIn(callout, shift=UP * 0.15), run_time=1.1)
        self._pad(duration)

    def scene_03_cut_arc(self, duration: float) -> None:
        theme = get_theme("basketball_dark")
        self.camera.background_color = theme.bg  # ty: ignore[invalid-assignment]

        header = self._section_header("Решение: срезать дугу!", theme)
        court = self._make_court_shell(theme, show_3pt=False)
        rim_pt = self._m_to_scene(0.0, 0.0)
        r_scene = self._scale_m(NBA_ARC_RADIUS_M)

        full_arc = Arc(
            radius=r_scene,
            start_angle=-math.pi,
            angle=math.pi,
            stroke_color="#64748B",
            stroke_width=2.4,
            stroke_opacity=0.55,
        ).move_arc_center_to(rim_pt)

        nba_3pt = self._make_nba_3pt_line(color="#34D399", stroke_width=4.2)

        # Highlight widened 91 cm corner corridor on both sides
        m = nba_three_point_metrics()
        corr_w = self._scale_m(NBA_HALF_WIDTH_M - NBA_CORNER_DIST_M)
        corr_h = self._scale_m(m["break_y_m"] - COURT_Y_MIN_M)
        corr_y = 0.5 * (self._m_to_scene(0.0, COURT_Y_MIN_M)[1] + self._m_to_scene(0.0, m["break_y_m"])[1])
        right_cx = 0.5 * (self._m_to_scene(NBA_CORNER_DIST_M, 0.0)[0] + self._m_to_scene(NBA_HALF_WIDTH_M, 0.0)[0])
        left_cx = -right_cx
        corr_r = Rectangle(
            width=corr_w,
            height=corr_h,
            fill_color="#34D399",
            fill_opacity=0.30,
            stroke_width=0,
        ).move_to(np.array([right_cx, corr_y, 0.0]))
        corr_l = corr_r.copy().move_to(np.array([left_cx, corr_y, 0.0]))

        cut_lbl = MathTex(r"7.62 - 6.71 = 0.91\text{ m}", font_size=36, color="#6EE7B7").move_to(DOWN * 2.2)
        pill = self._pill("Коридор 91 см — и угол стал ближе!", theme, bg=theme.accent_positive, y=-3.4)

        self.play(FadeIn(header, shift=DOWN * 0.15), FadeIn(court), Create(full_arc), run_time=1.0)
        self.play(Create(nba_3pt), FadeIn(corr_l), FadeIn(corr_r), run_time=1.5)
        self.play(Write(cut_lbl), FadeIn(pill, shift=UP * 0.15), run_time=1.0)
        self._pad(duration)

    def scene_04_compare(self, duration: float) -> None:
        theme = get_theme("basketball_dark")
        self.camera.background_color = theme.bg  # ty: ignore[invalid-assignment]

        header = self._section_header("Точные цифры: НБА и ФИБА", theme)
        court = self._make_court_shell(theme, show_3pt=True)

        rim_pt = self._m_to_scene(0.0, 0.0)
        corner_pt = self._m_to_scene(NBA_CORNER_DIST_M, 0.0)
        shot_line = Line(corner_pt, rim_pt)
        shot_dash = DashedLine(corner_pt, rim_pt, color="#FACC15", stroke_width=3.6).set_z_index(5)
        ball = make_basketball_sprite(diameter=0.46, z_index=12.0).move_to(corner_pt)

        # Compact two-card comparison below court
        nba_card = RoundedRectangle(
            corner_radius=0.18,
            width=7.1,
            height=1.25,
            fill_color=theme.card_bg,
            fill_opacity=0.95,
            stroke_color="#34D399",
            stroke_width=2.4,
        ).move_to(DOWN * 2.45)
        nba_txt = Text(
            "НБА:  7.24 м  →  6.71 м   (−53 см!)",
            font=theme.font,
            font_size=26,
            weight="BOLD",
            color="#6EE7B7",
        )
        if nba_txt.width > 6.6:
            nba_txt.scale_to_fit_width(6.6)
        nba_txt.move_to(nba_card.get_center())

        fiba_card = RoundedRectangle(
            corner_radius=0.18,
            width=7.1,
            height=1.15,
            fill_color=theme.card_bg,
            fill_opacity=0.95,
            stroke_color="#38BDF8",
            stroke_width=2.2,
        ).move_to(DOWN * 3.95)
        fiba_txt = Text(
            "ФИБА (Европа):  6.75 м  →  6.60 м   (−15 см)",
            font=theme.font,
            font_size=24,
            weight="BOLD",
            color="#7DD3FC",
        )
        if fiba_txt.width > 6.6:
            fiba_txt.scale_to_fit_width(6.6)
        fiba_txt.move_to(fiba_card.get_center())

        self.play(FadeIn(header, shift=DOWN * 0.15), FadeIn(court), run_time=0.8)
        self.play(Create(shot_dash), FadeIn(ball, scale=0.6), run_time=0.8)
        spin_along_path(self, ball, shot_line, run_time=1.2, turns=2.2, direction="ccw")
        self.play(FadeIn(nba_card), FadeIn(nba_txt), run_time=0.9)
        self.play(FadeIn(fiba_card), FadeIn(fiba_txt), run_time=0.9)
        self._pad(duration)

    def scene_05_limits(self, duration: float) -> None:
        theme = get_theme("basketball_dark")
        self.camera.background_color = theme.bg  # ty: ignore[invalid-assignment]

        header = self._section_header("Обратная сторона угла", theme)
        court = self._make_court_shell(theme, show_3pt=True)

        # Highlight sideline & baseline walls trapping the corner shooter
        top_y = self.STAGE_CENTER[1] + self.STAGE_H / 2.0
        right_x = self.STAGE_W / 2.0
        wall_side = Line(
            np.array([right_x, top_y, 0.0]),
            np.array([right_x, top_y - 2.6, 0.0]),
            color="#FB7185",
            stroke_width=7.0,
        )
        wall_base = Line(
            np.array([right_x, top_y, 0.0]),
            np.array([right_x - 2.4, top_y, 0.0]),
            color="#FB7185",
            stroke_width=7.0,
        )
        shooter = Dot(self._m_to_scene(NBA_CORNER_DIST_M, 0.0), radius=0.15, color="#38BDF8").set_z_index(8)
        trap_arrow = Arrow(
            self._m_to_scene(4.5, 1.4),
            self._m_to_scene(6.1, 0.35),
            color="#FB7185",
            stroke_width=4.0,
            buff=0.05,
        )

        lim1 = self._pill("1. Боковая линия запирает проход", theme, bg=theme.accent_warning, y=-2.5)
        lim2 = self._pill("2. Щит не помогает (угол 0°)", theme, bg=theme.secondary, y=-3.75)

        self.play(FadeIn(header, shift=DOWN * 0.15), FadeIn(court), FadeIn(shooter), run_time=0.9)
        self.play(Create(wall_side), Create(wall_base), Create(trap_arrow), run_time=1.1)
        self.play(FadeIn(lim1, shift=UP * 0.15), run_time=0.9)
        self.play(FadeIn(lim2, shift=UP * 0.15), run_time=0.9)
        self._pad(duration)

    def scene_06_challenge(self, duration: float) -> None:
        theme = get_theme("basketball_dark")
        self.camera.background_color = theme.bg  # ty: ignore[invalid-assignment]

        header = self._section_header("Геометрическая проверка!", theme)
        court = self._make_court_shell(theme, show_3pt=True)

        rim_pt = self._m_to_scene(0.0, 0.0)
        p0 = self._m_to_scene(NBA_CORNER_DIST_M, 0.0)
        p1 = self._m_to_scene(NBA_CORNER_DIST_M, 2.0)
        d0 = corner_line_distance_m(NBA_CORNER_DIST_M, 0.0)
        d1 = corner_line_distance_m(NBA_CORNER_DIST_M, 2.0)

        leg_a = Line(rim_pt, p0, color="#34D399", stroke_width=3.6)
        leg_b = Line(p0, p1, color="#FACC15", stroke_width=4.0)
        hyp = DashedLine(rim_pt, p1, color="#FB7185", stroke_width=3.8)
        dot0 = Dot(p0, radius=0.13, color="#34D399").set_z_index(8)
        dot1 = Dot(p1, radius=0.14, color="#FB7185").set_z_index(8)

        lbl_d0 = MathTex(rf"{d0:.2f}\text{{ m}}", font_size=26, color="#6EE7B7").move_to(self._m_to_scene(3.3, -0.55))
        lbl_d1 = MathTex(rf"{d1:.2f}\text{{ m}}", font_size=26, color="#FDA4AF").move_to(self._m_to_scene(3.1, 1.55))

        q_pill = self._pill("Шаг вверх по прямой: ближе или дальше?", theme, bg=theme.secondary, y=-2.55)
        ans_pill = self._pill("Дальше! Перпендикуляр короче гипотенузы ✓", theme, bg=theme.accent_positive, y=-3.85)

        self.play(FadeIn(header, shift=DOWN * 0.15), FadeIn(court), run_time=0.8)
        self.play(Create(leg_a), FadeIn(dot0), FadeIn(lbl_d0), Create(leg_b), FadeIn(dot1), run_time=1.1)
        self.play(FadeIn(q_pill, shift=UP * 0.15), run_time=0.8)

        t_ans = self.word_timestamp("06_challenge", "конечно", fallback=duration * 0.58, after_s=2.4)
        target_t = min(float(t_ans if t_ans is not None else duration * 0.58), duration - 1.5)
        wait_s = max(0.0, target_t - (self.renderer.time - self._segment_start))
        if wait_s > 0.1:
            self.wait(wait_s)

        self.play(Create(hyp), FadeIn(lbl_d1), FadeIn(ans_pill, shift=UP * 0.15), run_time=1.0)
        self._pad(duration)
