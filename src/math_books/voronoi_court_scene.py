"""9:16 vertical Manim scene: Voronoi Diagrams & Geometry of Open Space on a Basketball Court."""

from __future__ import annotations

import math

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
    FadeIn,
    FadeOut,
    Group,
    LaggedStart,
    Line,
    MathTex,
    Polygon,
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

# Normalized court coordinates in meters: 15 m wide ([-7.5, +7.5]) x 14 m half-court ([-7.0, +7.0]).
COURT_BOUNDS: tuple[float, float, float, float] = (-7.5, 7.5, -7.0, 7.0)
COURT_AREA_M2: float = (COURT_BOUNDS[1] - COURT_BOUNDS[0]) * (COURT_BOUNDS[3] - COURT_BOUNDS[2])

# 5 offensive players (blue/cyan) and 5 defensive players (red/coral) in court meters.
OFFENSE_BASE: list[tuple[float, float]] = [
    (0.0, -4.4),  # O0: Point guard (ball handler, top of key)
    (-5.6, -2.6),  # O1: Left wing
    (5.6, -2.6),  # O2: Right wing
    (-6.2, 4.4),  # O3: Left corner
    (6.2, 4.4),  # O4: Right corner
]
DEFENSE_BASE: list[tuple[float, float]] = [
    (0.0, 0.4),  # D0: On-ball defender (steps forward to (0.0, -3.4) during press)
    (-3.0, 2.0),  # D1: Left help defender (forms circumcircle triangle with D2, D3)
    (3.0, 2.0),  # D2: Right help defender
    (-4.2, 4.8),  # D3: Left low defender
    (4.2, 4.8),  # D4: Right low defender
]
DEFENDER_PRESS_START: tuple[float, float] = (0.0, 0.4)
DEFENDER_PRESS_END: tuple[float, float] = (0.0, -3.4)

# Three defenders used for the exact Voronoi vertex (circumcenter) demonstration in Scene 6.
VERTEX_TRIANGLE_DEFENDERS: tuple[tuple[float, float], tuple[float, float], tuple[float, float]] = (
    (-3.0, 2.0),
    (3.0, 2.0),
    (0.0, -2.0),
)


def clip_polygon_halfplane(
    poly: list[tuple[float, float]],
    site_a: tuple[float, float],
    site_b: tuple[float, float],
) -> list[tuple[float, float]]:
    """Clip a 2D convex polygon to the closed half-plane closer to site_a than site_b."""
    if not poly:
        return []
    mx = 0.5 * (site_a[0] + site_b[0])
    my = 0.5 * (site_a[1] + site_b[1])
    nx = site_b[0] - site_a[0]
    ny = site_b[1] - site_a[1]

    def signed_dist(pt: tuple[float, float]) -> float:
        return (pt[0] - mx) * nx + (pt[1] - my) * ny

    out: list[tuple[float, float]] = []
    n = len(poly)
    for i in range(n):
        p1 = poly[i]
        p2 = poly[(i + 1) % n]
        d1 = signed_dist(p1)
        d2 = signed_dist(p2)
        in1 = d1 <= 1e-9
        in2 = d2 <= 1e-9
        if in1 and in2:
            out.append(p2)
        elif in1 and not in2:
            denom = d1 - d2
            if abs(denom) > 1e-12:
                t = d1 / denom
                out.append((p1[0] + t * (p2[0] - p1[0]), p1[1] + t * (p2[1] - p1[1])))
        elif not in1 and in2:
            denom = d1 - d2
            if abs(denom) > 1e-12:
                t = d1 / denom
                out.append((p1[0] + t * (p2[0] - p1[0]), p1[1] + t * (p2[1] - p1[1])))
            out.append(p2)
    return out


def compute_voronoi_cells(
    sites: list[tuple[float, float]],
    bounds: tuple[float, float, float, float] = COURT_BOUNDS,
) -> list[list[tuple[float, float]]]:
    """Compute exact Euclidean Voronoi polygons clipped to the rectangular court bounds."""
    xmin, xmax, ymin, ymax = bounds
    box = [(xmin, ymin), (xmax, ymin), (xmax, ymax), (xmin, ymax)]
    cells: list[list[tuple[float, float]]] = []
    for i, si in enumerate(sites):
        poly = list(box)
        for j, sj in enumerate(sites):
            if i == j:
                continue
            poly = clip_polygon_halfplane(poly, si, sj)
            if not poly:
                break
        cells.append(poly)
    return cells


def polygon_area(poly: list[tuple[float, float]]) -> float:
    """Exact area of a 2D simple polygon via the shoelace formula."""
    if len(poly) < 3:
        return 0.0
    acc = 0.0
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        acc += x1 * y2 - x2 * y1
    return 0.5 * abs(acc)


def circumcenter_and_radius(
    p1: tuple[float, float],
    p2: tuple[float, float],
    p3: tuple[float, float],
) -> tuple[float, float, float]:
    """Return exact (vx, vy, radius) of the circumcircle passing through three non-collinear points."""
    x1, y1 = p1
    x2, y2 = p2
    x3, y3 = p3
    d = 2.0 * (x1 * (y2 - y3) + x2 * (y3 - y1) + x3 * (y1 - y2))
    if abs(d) < 1e-12:
        raise ValueError("Collinear points do not define a finite Voronoi vertex")
    s1 = x1 * x1 + y1 * y1
    s2 = x2 * x2 + y2 * y2
    s3 = x3 * x3 + y3 * y3
    vx = (s1 * (y2 - y3) + s2 * (y3 - y1) + s3 * (y1 - y2)) / d
    vy = (s1 * (x3 - x2) + s2 * (x1 - x3) + s3 * (x2 - x1)) / d
    radius = math.hypot(vx - x1, vy - y1)
    return vx, vy, radius


def press_area_summary() -> dict[str, float]:
    """Single source of truth for ball-handler Voronoi area before and after defender press."""
    sites_before = [*OFFENSE_BASE, *DEFENSE_BASE]
    defense_after = [DEFENDER_PRESS_END, *DEFENSE_BASE[1:]]
    sites_after = [*OFFENSE_BASE, *defense_after]
    cells_before = compute_voronoi_cells(sites_before)
    cells_after = compute_voronoi_cells(sites_after)
    area_before = polygon_area(cells_before[0])
    area_after = polygon_area(cells_after[0])
    pct_drop = (area_before - area_after) / area_before * 100.0 if area_before > 0 else 0.0
    return {
        "area_before_m2": area_before,
        "area_after_m2": area_after,
        "pct_before": area_before / COURT_AREA_M2 * 100.0,
        "pct_after": area_after / COURT_AREA_M2 * 100.0,
        "pct_drop": pct_drop,
    }


class VoronoiCourtBasketball(VerticalShortScene):
    STAGE_CENTER = UP * 1.45
    STAGE_W = 7.2
    STAGE_H = 6.72

    def construct(self) -> None:
        durations = self._load_durations("videos/video_voronoi_court")
        self.run_segment(self.scene_01_hook, durations["01_hook"])
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.4)
        self.run_segment(self.scene_02_bisector, durations["02_bisector"])
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.4)
        self.run_segment(self.scene_03_waves, durations["03_waves"])
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.4)
        self.run_segment(self.scene_04_voronoi, durations["04_voronoi"])
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.4)
        self.run_segment(self.scene_05_press, durations["05_press"])
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.4)
        self.run_segment(self.scene_06_vertex, durations["06_vertex"])
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.4)
        self.run_segment(self.scene_07_finale, durations["07_finale"])
        self.wait(0.3)

    def _court_to_scene(self, x_m: float, y_m: float) -> np.ndarray:
        xmin, xmax, ymin, ymax = COURT_BOUNDS
        nx = (x_m - xmin) / (xmax - xmin) - 0.5
        ny = (y_m - ymin) / (ymax - ymin) - 0.5
        return self.STAGE_CENTER + RIGHT * (nx * self.STAGE_W) + UP * (ny * self.STAGE_H)

    def _scale_m_to_scene(self, meters: float) -> float:
        xmin, xmax, _, _ = COURT_BOUNDS
        return meters * (self.STAGE_W / (xmax - xmin))

    def _section_header(self, label: str, theme: VisualTheme) -> VGroup:
        txt = Text(label, font=theme.font, font_size=22, weight="BOLD", color=theme.accent_positive)
        if txt.width > 7.2:
            txt.scale_to_fit_width(7.2)
        ul = Line(LEFT * (txt.width / 2), RIGHT * (txt.width / 2), color=theme.accent_positive, stroke_width=3.0)
        ul.next_to(txt, DOWN, buff=0.08)
        return VGroup(txt, ul).move_to(UP * 6.85)

    def _bottom_pill(self, text: str, theme: VisualTheme, *, bg: str, fg: str = "#0B132B", y: float = -3.35) -> VGroup:
        txt = Text(text, font=theme.font, font_size=28, weight="BOLD", color=fg)
        if txt.width > 6.8:
            txt.scale_to_fit_width(6.8)
        pill = RoundedRectangle(
            corner_radius=0.16,
            width=txt.width + 0.5,
            height=txt.height + 0.3,
            fill_color=bg,
            fill_opacity=0.95,
            stroke_width=0,
        )
        txt.move_to(pill.get_center())
        return VGroup(pill, txt).move_to(UP * y)

    def _make_futuristic_court(self, theme: VisualTheme) -> VGroup:
        bg = Rectangle(
            width=self.STAGE_W,
            height=self.STAGE_H,
            fill_color="#101B33",
            fill_opacity=0.95,
            stroke_color="#38BDF8",
            stroke_width=2.4,
        ).move_to(self.STAGE_CENTER)

        # Paint / key near top baseline (y_m = +7.0)
        paint_w = self._scale_m_to_scene(4.9)
        paint_h = self._scale_m_to_scene(5.8)
        top_y = self.STAGE_CENTER[1] + self.STAGE_H / 2
        paint = Rectangle(
            width=paint_w,
            height=paint_h,
            stroke_color="#475569",
            stroke_width=1.8,
            fill_color="#162544",
            fill_opacity=0.45,
        ).move_to(np.array([0.0, top_y - paint_h / 2, 0.0]))

        ft_circle = Circle(
            radius=self._scale_m_to_scene(1.8),
            stroke_color="#475569",
            stroke_width=1.6,
        ).move_to(np.array([0.0, top_y - paint_h, 0.0]))

        # Three-point arc
        three_pt = Arc(
            radius=self._scale_m_to_scene(6.4),
            start_angle=-math.pi + 0.24,
            angle=math.pi - 0.48,
            stroke_color="#64748B",
            stroke_width=2.0,
        ).move_arc_center_to(self._court_to_scene(0.0, 5.75))

        # Backboard and rim
        backboard = Line(
            self._court_to_scene(-0.9, 6.2),
            self._court_to_scene(0.9, 6.2),
            stroke_color="#E2E8F0",
            stroke_width=3.5,
        )
        rim = Circle(
            radius=0.14,
            stroke_color=theme.primary,
            stroke_width=3.2,
        ).move_to(self._court_to_scene(0.0, 5.75))

        # Subtle half-court center arc at bottom
        center_arc = Arc(
            radius=self._scale_m_to_scene(1.8),
            start_angle=0.0,
            angle=math.pi,
            stroke_color="#475569",
            stroke_width=1.6,
        ).move_arc_center_to(self._court_to_scene(0.0, -7.0))

        return VGroup(bg, paint, ft_circle, three_pt, center_arc, backboard, rim)

    def _make_player_dots(
        self,
        offense: list[tuple[float, float]],
        defense: list[tuple[float, float]],
        *,
        z_index: float = 8.0,
    ) -> VGroup:
        dots = VGroup()
        for pt in offense:
            pos = self._court_to_scene(*pt)
            halo = Circle(radius=0.22, fill_color="#38BDF8", fill_opacity=0.25, stroke_width=0).move_to(pos)
            core = Dot(pos, radius=0.11, color="#38BDF8", stroke_color="#E0F2FE", stroke_width=1.8)
            dots.add(VGroup(halo, core))
        for pt in defense:
            pos = self._court_to_scene(*pt)
            halo = Circle(radius=0.22, fill_color="#FB7185", fill_opacity=0.25, stroke_width=0).move_to(pos)
            core = Dot(pos, radius=0.11, color="#FB7185", stroke_color="#FFE4E6", stroke_width=1.8)
            dots.add(VGroup(halo, core))
        dots.set_z_index(z_index)
        return dots

    def _make_voronoi_layer(
        self,
        offense: list[tuple[float, float]],
        defense: list[tuple[float, float]],
        *,
        fill_opacity: float = 0.28,
        highlight_idx: int | None = None,
        z_index: float = 3.0,
    ) -> VGroup:
        sites = [*offense, *defense]
        n_off = len(offense)
        cells = compute_voronoi_cells(sites)
        layer = VGroup()
        for idx, poly in enumerate(cells):
            if len(poly) < 3:
                continue
            pts_3d = [self._court_to_scene(x, y) for x, y in poly]
            is_off = idx < n_off
            color = "#38BDF8" if is_off else "#FB7185"
            op = fill_opacity + (0.24 if idx == highlight_idx else 0.0)
            sw = 3.2 if idx == highlight_idx else 1.8
            stroke = "#FACC15" if idx == highlight_idx else ("#7DD3FC" if is_off else "#FDA4AF")
            layer.add(
                Polygon(
                    *pts_3d,
                    fill_color=color,
                    fill_opacity=op,
                    stroke_color=stroke,
                    stroke_width=sw,
                )
            )
        layer.set_z_index(z_index)
        return layer

    def scene_01_hook(self, duration: float) -> None:
        theme = get_theme("basketball_dark")
        self.camera.background_color = theme.bg  # ty: ignore[invalid-assignment]

        header = self._section_header("Сетка свободного пространства", theme)
        court = self._make_futuristic_court(theme)
        dots = self._make_player_dots(OFFENSE_BASE, DEFENSE_BASE)

        # Show clean (x, y) coordinate tags next to 3 representative players to avoid clutter
        coord_specs = [
            (OFFENSE_BASE[0], "(0, -4.4)", DOWN * 0.34, "#7DD3FC"),
            (DEFENSE_BASE[0], "(0, 0.4)", UP * 0.34, "#FDA4AF"),
            (OFFENSE_BASE[2], "(5.6, -2.6)", DOWN * 0.34, "#7DD3FC"),
        ]
        coords = VGroup()
        for pt, label, offset, col in coord_specs:
            t = MathTex(label, font_size=24, color=col).move_to(self._court_to_scene(*pt) + offset)
            t.set_z_index(10.0)
            coords.add(t)

        legend_off = Text("● 5 атака", font=theme.font, font_size=24, weight="BOLD", color="#38BDF8")
        legend_def = Text("● 5 защита", font=theme.font, font_size=24, weight="BOLD", color="#FB7185")
        legend = VGroup(legend_off, legend_def).arrange(RIGHT, buff=0.9).move_to(DOWN * 2.55)
        pill = self._bottom_pill("Площадка глазами геометрии", theme, bg=theme.secondary, y=-3.7)

        self.play(FadeIn(header, shift=DOWN * 0.15), Create(court), run_time=1.2)
        self.play(LaggedStart(*[FadeIn(d, scale=0.4) for d in dots], lag_ratio=0.08), run_time=1.3)
        self.play(FadeIn(coords), FadeIn(legend), run_time=0.9)
        self.play(FadeIn(pill, shift=UP * 0.15), run_time=0.8)
        self._pad(duration)

    def scene_02_bisector(self, duration: float) -> None:
        theme = get_theme("basketball_dark")
        self.camera.background_color = theme.bg  # ty: ignore[invalid-assignment]

        header = self._section_header("Серединный перпендикуляр", theme)
        stage = RoundedRectangle(
            corner_radius=0.26,
            width=7.2,
            height=6.2,
            fill_color="#101B33",
            fill_opacity=0.95,
            stroke_color="#38BDF8",
            stroke_width=2.2,
        ).move_to(UP * 1.6)

        cy = stage.get_center()[1]
        p_a = np.array([-2.1, cy, 0.0])
        p_b = np.array([2.1, cy, 0.0])
        mid = np.array([0.0, cy, 0.0])

        left_zone = Rectangle(
            width=3.58,
            height=6.16,
            fill_color="#38BDF8",
            fill_opacity=0.18,
            stroke_width=0,
        ).move_to(np.array([-1.8, cy, 0.0]))
        right_zone = Rectangle(
            width=3.58,
            height=6.16,
            fill_color="#FB7185",
            fill_opacity=0.18,
            stroke_width=0,
        ).move_to(np.array([1.8, cy, 0.0]))

        dot_a = Dot(p_a, radius=0.18, color="#38BDF8", stroke_color="#E0F2FE", stroke_width=2.5).set_z_index(8)
        dot_b = Dot(p_b, radius=0.18, color="#FB7185", stroke_color="#FFE4E6", stroke_width=2.5).set_z_index(8)
        lbl_a = Text("Ты", font=theme.font, font_size=26, weight="BOLD", color="#7DD3FC").next_to(
            dot_a, DOWN, buff=0.22
        )
        lbl_b = Text("Защитник", font=theme.font, font_size=24, weight="BOLD", color="#FDA4AF").next_to(
            dot_b, DOWN, buff=0.22
        )

        seg = DashedLine(p_a, p_b, color="#CBD5E1", stroke_width=3.0).set_z_index(5)
        mid_dot = Dot(mid, radius=0.1, color="#FACC15").set_z_index(9)
        bisector = Line(
            np.array([0.0, cy - 2.95, 0.0]),
            np.array([0.0, cy + 2.95, 0.0]),
            color="#FACC15",
            stroke_width=5.0,
        ).set_z_index(7)
        right_angle = VGroup(
            Line(mid + UP * 0.34, mid + UP * 0.34 + RIGHT * 0.34, color="#FACC15", stroke_width=3.0),
            Line(mid + RIGHT * 0.34, mid + UP * 0.34 + RIGHT * 0.34, color="#FACC15", stroke_width=3.0),
        ).set_z_index(7)
        deg_lbl = MathTex(r"90^\circ", font_size=30, color="#FACC15").move_to(mid + UP * 0.62 + RIGHT * 0.62)

        tag_left = Text("Твоя зона", font=theme.font, font_size=24, weight="BOLD", color="#7DD3FC").move_to(
            np.array([-1.8, cy + 2.2, 0.0])
        )
        tag_right = Text("Зона риска", font=theme.font, font_size=24, weight="BOLD", color="#FDA4AF").move_to(
            np.array([1.8, cy + 2.2, 0.0])
        )
        formula = MathTex(r"d(P, A) = d(P, B)", font_size=40, color="#FACC15").move_to(DOWN * 2.45)
        pill = self._bottom_pill("Граница равных расстояний", theme, bg=theme.secondary, y=-3.7)

        self.play(FadeIn(header, shift=DOWN * 0.15), FadeIn(stage), run_time=0.8)
        self.play(FadeIn(dot_a, scale=0.6), FadeIn(dot_b, scale=0.6), FadeIn(lbl_a), FadeIn(lbl_b), run_time=0.8)
        self.play(Create(seg), FadeIn(mid_dot, scale=0.5), run_time=0.8)
        self.play(Create(bisector), Create(right_angle), FadeIn(deg_lbl), run_time=1.0)
        self.play(FadeIn(left_zone), FadeIn(right_zone), FadeIn(tag_left), FadeIn(tag_right), run_time=0.9)
        self.play(Write(formula), FadeIn(pill, shift=UP * 0.15), run_time=0.9)
        self._pad(duration)

    def scene_03_waves(self, duration: float) -> None:
        theme = get_theme("basketball_dark")
        self.camera.background_color = theme.bg  # ty: ignore[invalid-assignment]

        header = self._section_header("Волновой фронт (равная скорость)", theme)
        court = self._make_futuristic_court(theme)
        dots = self._make_player_dots(OFFENSE_BASE, DEFENSE_BASE)

        r_tracker = ValueTracker(0.05)

        def build_waves() -> VGroup:
            r = r_tracker.get_value()
            group = VGroup()
            for idx, pt in enumerate([*OFFENSE_BASE, *DEFENSE_BASE]):
                col = "#38BDF8" if idx < len(OFFENSE_BASE) else "#FB7185"
                pos = self._court_to_scene(*pt)
                for mult, op in ((1.0, 0.85), (0.68, 0.45), (0.38, 0.25)):
                    rr = r * mult
                    if rr > 0.06:
                        group.add(
                            Circle(
                                radius=rr,
                                stroke_color=col,
                                stroke_width=2.6 if mult == 1.0 else 1.5,
                                stroke_opacity=op,
                            ).move_to(pos)
                        )
            group.set_z_index(4.0)
            return group

        waves = always_redraw(build_waves)
        formula = MathTex(r"r = v \cdot t", font_size=42, color="#38BDF8").move_to(DOWN * 2.55)
        pill = self._bottom_pill("Все 10 кругов растут одинаково", theme, bg=theme.secondary, y=-3.7)

        self.play(FadeIn(header, shift=DOWN * 0.15), FadeIn(court), FadeIn(dots), run_time=0.9)
        self.add(waves)
        self.play(Write(formula), FadeIn(pill, shift=UP * 0.15), run_time=0.8)
        expand_time = max(1.8, min(4.2, duration - 2.4))
        self.play(r_tracker.animate.set_value(1.22), run_time=expand_time)
        self._pad(duration)

    def scene_04_voronoi(self, duration: float) -> None:
        theme = get_theme("basketball_dark")
        self.camera.background_color = theme.bg  # ty: ignore[invalid-assignment]

        header = self._section_header("Диаграмма Вороного", theme)
        court = self._make_futuristic_court(theme)
        dots = self._make_player_dots(OFFENSE_BASE, DEFENSE_BASE)
        voronoi = self._make_voronoi_layer(OFFENSE_BASE, DEFENSE_BASE, fill_opacity=0.30)

        caption = Text(
            "При равной скорости: каждый многоугольник —\nзона ближайшего игрока",
            font=theme.font,
            font_size=24,
            color=theme.text_primary,
            line_spacing=1.2,
        )
        if caption.width > 7.4:
            caption.scale_to_fit_width(7.4)
        caption.move_to(DOWN * 2.65)
        pill = self._bottom_pill("Мозаика контроля площадки", theme, bg=theme.accent_positive, y=-3.95)

        self.play(FadeIn(header, shift=DOWN * 0.15), FadeIn(court), FadeIn(dots), run_time=0.8)
        self.play(LaggedStart(*[FadeIn(cell, scale=0.92) for cell in voronoi], lag_ratio=0.07), run_time=1.8)
        self.play(FadeIn(caption), FadeIn(pill, shift=UP * 0.15), run_time=0.9)
        self._pad(duration)

    def scene_05_press(self, duration: float) -> None:
        theme = get_theme("basketball_dark")
        self.camera.background_color = theme.bg  # ty: ignore[invalid-assignment]

        header = self._section_header("Защитный прессинг", theme)
        court = self._make_futuristic_court(theme)
        t_tracker = ValueTracker(0.0)

        def current_defense() -> list[tuple[float, float]]:
            t = t_tracker.get_value()
            dx = DEFENDER_PRESS_START[0] + t * (DEFENDER_PRESS_END[0] - DEFENDER_PRESS_START[0])
            dy = DEFENDER_PRESS_START[1] + t * (DEFENDER_PRESS_END[1] - DEFENDER_PRESS_START[1])
            return [(dx, dy), *DEFENSE_BASE[1:]]

        voronoi_dyn = always_redraw(
            lambda: self._make_voronoi_layer(OFFENSE_BASE, current_defense(), fill_opacity=0.30, highlight_idx=0)
        )
        dots_dyn = always_redraw(lambda: self._make_player_dots(OFFENSE_BASE, current_defense()))

        def build_meter() -> VGroup:
            sites = [*OFFENSE_BASE, *current_defense()]
            area_m2 = polygon_area(compute_voronoi_cells(sites)[0])
            pct = area_m2 / COURT_AREA_M2 * 100.0
            txt = Text(
                f"Зона игрока с мячом: {area_m2:.1f} м² ({pct:.1f}%)",
                font=theme.font,
                font_size=26,
                weight="BOLD",
                color="#FACC15",
            )
            if txt.width > 7.2:
                txt.scale_to_fit_width(7.2)
            box = RoundedRectangle(
                corner_radius=0.16,
                width=txt.width + 0.5,
                height=txt.height + 0.3,
                fill_color=theme.card_bg,
                fill_opacity=0.95,
                stroke_color="#FACC15",
                stroke_width=2.2,
            )
            txt.move_to(box.get_center())
            return VGroup(box, txt).move_to(DOWN * 2.75)

        meter = always_redraw(build_meter)
        summary = press_area_summary()
        drop_pill = self._bottom_pill(
            f"Два шага вперёд = −{summary['pct_drop']:.0f}% пространства!",
            theme,
            bg=theme.accent_warning,
            fg="#0B132B",
            y=-4.0,
        )

        self.play(FadeIn(header, shift=DOWN * 0.15), FadeIn(court), run_time=0.7)
        self.add(voronoi_dyn, dots_dyn, meter)
        self.wait(0.6)
        self.play(t_tracker.animate.set_value(1.0), run_time=2.4)
        self.play(FadeIn(drop_pill, shift=UP * 0.15), run_time=0.8)
        self._pad(duration)

    def scene_06_vertex(self, duration: float) -> None:
        theme = get_theme("basketball_dark")
        self.camera.background_color = theme.bg  # ty: ignore[invalid-assignment]

        header = self._section_header("Геометрический чит-код", theme)
        court = self._make_futuristic_court(theme)

        # Place the three exact defenders forming the Voronoi vertex at (0, 9/8), R = 25/8
        d_tri = list(VERTEX_TRIANGLE_DEFENDERS)
        defense_s6 = [d_tri[2], d_tri[0], d_tri[1], DEFENSE_BASE[3], DEFENSE_BASE[4]]
        voronoi = self._make_voronoi_layer(OFFENSE_BASE, defense_s6, fill_opacity=0.22)
        dots = self._make_player_dots(OFFENSE_BASE, defense_s6)

        vx, vy, radius_m = circumcenter_and_radius(*VERTEX_TRIANGLE_DEFENDERS)
        v_scene = self._court_to_scene(vx, vy)
        r_scene = self._scale_m_to_scene(radius_m)

        empty_circle = Circle(
            radius=r_scene,
            stroke_color="#34D399",
            stroke_width=3.2,
            fill_color="#34D399",
            fill_opacity=0.14,
        ).move_to(v_scene)
        empty_circle.set_z_index(5.0)

        spokes = VGroup(
            *[
                DashedLine(v_scene, self._court_to_scene(*d), color="#34D399", stroke_width=2.2)
                for d in VERTEX_TRIANGLE_DEFENDERS
            ]
        ).set_z_index(6.0)

        vertex_ring = Circle(radius=0.28, stroke_color="#34D399", stroke_width=3.5).move_to(v_scene).set_z_index(9)
        vertex_dot = Dot(v_scene, radius=0.13, color="#34D399").set_z_index(10)
        v_lbl = MathTex(r"d_1 = d_2 = d_3", font_size=28, color="#6EE7B7").move_to(v_scene + UP * 0.52).set_z_index(10)

        pass_start = self._court_to_scene(*OFFENSE_BASE[0])
        pass_line = DashedLine(pass_start, v_scene, color="#FACC15", stroke_width=4.0).set_z_index(6.0)
        pass_path = Line(pass_start, v_scene)
        ball = make_basketball_sprite(diameter=0.46, z_index=12.0).move_to(pass_start)

        pill = self._bottom_pill("Вершина Вороного = точка для паса", theme, bg=theme.accent_positive, y=-3.45)

        self.play(FadeIn(header, shift=DOWN * 0.15), FadeIn(court), FadeIn(voronoi), FadeIn(dots), run_time=0.9)
        self.play(
            Create(empty_circle), Create(spokes), FadeIn(vertex_ring, scale=0.4), FadeIn(vertex_dot), run_time=1.2
        )
        self.play(FadeIn(v_lbl), Create(pass_line), FadeIn(ball, scale=0.6), run_time=0.9)
        spin_along_path(self, ball, pass_path, run_time=1.2, turns=2.0, direction="cw")
        self.play(FadeIn(pill, shift=UP * 0.15), run_time=0.8)
        self._pad(duration)

    def scene_07_finale(self, duration: float) -> None:
        theme = get_theme("basketball_dark")
        self.camera.background_color = theme.bg  # ty: ignore[invalid-assignment]

        header = self._section_header("Быстрая проверка!", theme)
        court = self._make_futuristic_court(theme)
        voronoi = self._make_voronoi_layer(OFFENSE_BASE, DEFENSE_BASE, fill_opacity=0.20)
        dots = self._make_player_dots(OFFENSE_BASE, DEFENSE_BASE)

        note = Text(
            "В реальной игре важны ещё скорость и инерция",
            font=theme.font,
            font_size=22,
            color="#CBD5E1",
        )
        if note.width > 7.4:
            note.scale_to_fit_width(7.4)
        note.move_to(DOWN * 2.35)

        question = self._bottom_pill(
            "Защитник шагнул к тебе: твоя зона...",
            theme,
            bg=theme.secondary,
            y=-3.35,
        )
        answer = self._bottom_pill(
            "Сжимается! Ищи стык чужих зон ✓",
            theme,
            bg=theme.accent_positive,
            y=-4.55,
        )

        # Ball flying from Voronoi vertex to the rim
        vx, vy, _ = circumcenter_and_radius(*VERTEX_TRIANGLE_DEFENDERS)
        shot_path = Line(self._court_to_scene(vx, vy), self._court_to_scene(0.0, 5.75))
        ball = make_basketball_sprite(diameter=0.44, z_index=12.0).move_to(shot_path.get_start())

        self.play(FadeIn(header, shift=DOWN * 0.15), FadeIn(court), FadeIn(voronoi), FadeIn(dots), run_time=0.9)
        self.play(FadeIn(note), FadeIn(question, shift=UP * 0.15), run_time=0.9)

        t_ans = self.word_timestamp("07_finale", "конечно", fallback=duration * 0.62, after_s=2.0)
        target_t = min(float(t_ans if t_ans is not None else duration * 0.62), duration - 1.6)
        wait_s = max(0.0, target_t - (self.renderer.time - self._segment_start))
        if wait_s > 0.1:
            self.wait(wait_s)

        self.play(FadeIn(answer, shift=UP * 0.15), FadeIn(ball, scale=0.6), run_time=0.6)
        spin_along_path(self, ball, shot_path, run_time=0.9, turns=1.8, direction="cw")
        self._pad(duration)
