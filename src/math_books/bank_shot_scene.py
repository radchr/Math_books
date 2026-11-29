"""9:16 vertical Manim scene: Secret of the Backboard Square (Bank Shot via Mirror-Rim Geometry)."""

from __future__ import annotations

import math

import numpy as np
from manim import (
    DOWN,
    LEFT,
    RIGHT,
    UP,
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
    spin_along_path,
)

configure_vertical_9_16()

RIM_OFFSET_CM = 38.0  # ~15 cm bracket + 22.5 cm rim radius
BOX_WIDTH_CM = 59.0
BOX_HEIGHT_CM = 45.0


def mirror_hit_x_cm(x_shooter_cm: float, y_shooter_cm: float, d_cm: float = RIM_OFFSET_CM) -> float:
    """Horizontal backboard hit coordinate where straight ray to mirror rim (0, -d) crosses y = 0."""
    return x_shooter_cm * d_cm / (y_shooter_cm + d_cm)


class BankShotBasketball(VerticalShortScene):
    def construct(self) -> None:
        durations = self._load_durations("videos/video_bank_shot")
        self.run_segment(self.scene_01_hook, durations["01_hook"])
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.4)
        self.run_segment(self.scene_02_mirror_rim, durations["02_mirror_rim"])
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.4)
        self.run_segment(self.scene_03_angle_45, durations["03_angle_45"])
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.4)
        self.run_segment(self.scene_04_real_game, durations["04_real_game"])
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.4)
        self.run_segment(self.scene_05_challenge, durations["05_challenge"])
        self.wait(0.3)

    def _section_header(self, label: str, theme: VisualTheme) -> VGroup:
        txt = Text(label, font=theme.font, font_size=22, weight="BOLD", color=theme.accent_positive)
        if txt.width > 7.0:
            txt.scale_to_fit_width(7.0)
        ul = Line(LEFT * (txt.width / 2), RIGHT * (txt.width / 2), color=theme.accent_positive, stroke_width=3.0)
        ul.next_to(txt, DOWN, buff=0.08)
        return VGroup(txt, ul).move_to(UP * 6.85)

    def _marker_pill(self, text: str, theme: VisualTheme, *, bg: str, fg: str = "#0B132B") -> VGroup:
        txt = Text(text, font=theme.font, font_size=32, weight="BOLD", color=fg)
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

        header = self._section_header("Секрет щита (банк-шот)", theme)
        duncan_path, _ = resolve_image_asset(project_root(), "duncan_portrait")
        portrait_img = ImageMobject(str(duncan_path)).scale_to_fit_width(3.4).move_to(UP * 3.55)
        ring = Circle(
            radius=portrait_img.width / 2 + 0.14,
            fill_color=theme.card_bg,
            fill_opacity=0.88,
            stroke_color=theme.secondary,
            stroke_width=5.0,
        ).move_to(portrait_img.get_center())
        portrait = Group(ring, portrait_img)

        name = Text("Тим Данкан", font=theme.font, font_size=36, weight="BOLD", color=theme.text_primary).move_to(
            UP * 0.9
        )
        beat_1 = self._marker_pill("Квадрат 59 × 45 см", theme, bg=theme.secondary).move_to(DOWN * 0.5)
        beat_2 = Text("45°: чистый отскок ✓", font=theme.font, font_size=30, weight="BOLD", color=theme.accent_positive)
        beat_2.move_to(DOWN * 2.05)
        beat_3 = Text(
            "0° (угол): не работает ✗", font=theme.font, font_size=30, weight="BOLD", color=theme.accent_warning
        )
        beat_3.move_to(DOWN * 3.25)
        ul = self._hand_underline(beat_3, theme.accent_warning)

        self.play(FadeIn(header, shift=DOWN * 0.15), FadeIn(portrait, scale=0.9), FadeIn(name), run_time=1.1)
        self.play(FadeIn(beat_1, shift=UP * 0.15), run_time=0.8)

        t_why = self.word_timestamp("01_hook", "почему", fallback=duration * 0.58, after_s=2.4)
        target_t = min(float(t_why if t_why is not None else duration * 0.58), duration - 1.3)
        wait_s = max(0.0, target_t - (self.renderer.time - self._segment_start))
        if wait_s > 0.1:
            self.wait(wait_s)

        self.play(FadeIn(beat_2, shift=UP * 0.12), FadeIn(beat_3, shift=UP * 0.12), Create(ul), run_time=1.0)
        self._pad(duration)

    def scene_02_mirror_rim(self, duration: float) -> None:
        theme = get_theme("basketball_dark")
        self.camera.background_color = theme.bg  # ty: ignore[invalid-assignment]

        header = self._section_header("Метод зеркального кольца", theme)

        stage = RoundedRectangle(
            corner_radius=0.26,
            width=7.4,
            height=6.2,
            fill_color=theme.card_bg,
            fill_opacity=0.92,
            stroke_color=theme.primary,
            stroke_width=2.2,
        ).move_to(UP * 2.25)

        board_y = stage.get_center()[1] + 0.85
        board = Line(
            np.array([-2.8, board_y, 0.0]), np.array([2.8, board_y, 0.0]), color=theme.text_primary, stroke_width=7.0
        ).set_z_index(4)
        board_lbl = Text("Щит = зеркало", font=theme.font, font_size=21, color=theme.text_muted).move_to(
            np.array([1.75, board_y + 0.35, 0.0])
        )

        d_vis = 1.05  # visual representation of 38 cm offset
        rim_pos = np.array([0.0, board_y - d_vis, 0.0])
        mirror_pos = np.array([0.0, board_y + d_vis, 0.0])

        rim = Circle(radius=0.42, color=theme.primary, stroke_width=5.5).move_to(rim_pos).set_z_index(5)
        rim_dot = Dot(rim_pos, radius=0.07, color=theme.primary).set_z_index(6)
        mirror_rim = Circle(radius=0.42, color=theme.accent_positive, stroke_width=3.5).move_to(mirror_pos)
        mirror_rim.set_stroke(opacity=0.65).set_z_index(3)
        mirror_dot = Dot(mirror_pos, radius=0.08, color=theme.accent_positive).set_z_index(6)
        mirror_lbl = Text("Зеркальное кольцо", font=theme.font, font_size=20, color=theme.accent_positive).next_to(
            mirror_rim, UP, buff=0.14
        )
        sym_line = DashedLine(rim_pos, mirror_pos, color=theme.text_muted, stroke_width=2.0).set_z_index(1)
        d_tag = Text("38 см", font=theme.font, font_size=19, color=theme.secondary).move_to(
            np.array([0.55, board_y - d_vis / 2, 0.0])
        )

        # Shooter at 45° wing
        shooter = np.array([-2.35, board_y - 2.35, 0.0])
        shooter_dot = Dot(shooter, radius=0.12, color=theme.secondary).set_z_index(6)
        # Intersection of line(shooter -> mirror_pos) with y = board_y
        hit_x = shooter[0] * d_vis / ((board_y - shooter[1]) + d_vis)
        hit_pt = np.array([hit_x, board_y, 0.0])
        hit_dot = Dot(hit_pt, radius=0.10, color=theme.accent_positive).set_z_index(7)

        ray_in = Line(shooter, hit_pt, color=theme.secondary, stroke_width=4.0).set_z_index(2)
        ray_ghost = DashedLine(hit_pt, mirror_pos, color=theme.accent_positive, stroke_width=2.8).set_z_index(2)
        ray_out = Line(hit_pt, rim_pos, color=theme.accent_positive, stroke_width=4.0).set_z_index(2)

        formula = MathTex(r"\angle_{\text{in}} = \angle_{\text{out}}", font_size=44, color=theme.text_primary).move_to(
            DOWN * 2.15
        )
        pill = self._marker_pill("Прямая к зеркалу = точка удара", theme, bg=theme.accent_positive).move_to(DOWN * 3.75)

        self.play(
            FadeIn(header), FadeIn(stage), Create(board), FadeIn(board_lbl), Create(rim), FadeIn(rim_dot), run_time=1.1
        )
        self.play(
            Create(sym_line), FadeIn(d_tag), FadeIn(mirror_rim), FadeIn(mirror_dot), FadeIn(mirror_lbl), run_time=1.1
        )
        self.play(FadeIn(shooter_dot), Create(ray_in), Create(ray_ghost), FadeIn(hit_dot), run_time=1.2)
        self.play(Create(ray_out), Write(formula), FadeIn(pill, shift=UP * 0.15), run_time=1.2)
        self._pad(duration)

    def scene_03_angle_45(self, duration: float) -> None:
        theme = get_theme("basketball_dark")
        self.camera.background_color = theme.bg  # ty: ignore[invalid-assignment]

        header = self._section_header("45° против 0° (лицевая)", theme)

        stage = RoundedRectangle(
            corner_radius=0.26,
            width=7.4,
            height=5.8,
            fill_color=theme.card_bg,
            fill_opacity=0.92,
            stroke_color=theme.secondary,
            stroke_width=2.2,
        ).move_to(UP * 2.55)

        board_y = stage.get_top()[1] - 1.15
        board = Line(
            np.array([-2.9, board_y, 0.0]), np.array([2.9, board_y, 0.0]), color=theme.text_primary, stroke_width=7.0
        ).set_z_index(4)
        d_vis = 0.95
        rim_pos = np.array([0.0, board_y - d_vis, 0.0])
        rim = Circle(radius=0.40, color=theme.primary, stroke_width=5.5).move_to(rim_pos).set_z_index(5)

        angle_tracker = ValueTracker(45.0)
        dist = 3.1

        def _shooter_pt() -> np.ndarray:
            a = math.radians(angle_tracker.get_value())
            return np.array([-dist * math.cos(a), board_y - dist * math.sin(a), 0.0])

        def _is_good() -> bool:
            return angle_tracker.get_value() >= 22.0

        def _col() -> str:
            return theme.accent_positive if _is_good() else theme.accent_warning

        def _hit_pt() -> np.ndarray:
            s = _shooter_pt()
            dy = max(board_y - s[1], 0.08)
            hx = s[0] * d_vis / (dy + d_vis)
            hx = max(-2.7, min(2.7, hx))
            return np.array([hx, board_y, 0.0])

        ray_in = always_redraw(lambda: Line(_shooter_pt(), _hit_pt(), color=_col(), stroke_width=4.5).set_z_index(2))
        ray_out = always_redraw(
            lambda: Line(
                _hit_pt(),
                rim_pos if _is_good() else np.array([2.6, board_y - 0.18, 0.0]),
                color=_col(),
                stroke_width=4.5,
            ).set_z_index(2)
        )
        s_dot = always_redraw(lambda: Dot(_shooter_pt(), radius=0.13, color=_col()).set_z_index(6))
        h_dot = always_redraw(lambda: Dot(_hit_pt(), radius=0.10, color=_col()).set_z_index(7))
        ang_lbl = always_redraw(
            lambda: Text(
                f"Угол атаки: {angle_tracker.get_value():.0f}°",
                font=theme.font,
                font_size=26,
                weight="BOLD",
                color=_col(),
            ).move_to(stage.get_bottom() + UP * 0.42)
        )

        # Bank shot demo ball along the 45° path first
        s45 = np.array([-dist * math.cos(math.radians(45.0)), board_y - dist * math.sin(math.radians(45.0)), 0.0])
        h45 = np.array([s45[0] * d_vis / ((board_y - s45[1]) + d_vis), board_y, 0.0])
        seg1 = Line(s45, h45)
        seg2 = Line(h45, rim_pos)
        ball = make_basketball_sprite(diameter=0.58, z_index=10.0).move_to(s45)

        good_pill = self._marker_pill("45° → точно в кольцо!", theme, bg=theme.accent_positive).move_to(DOWN * 1.65)
        bad_pill = self._marker_pill("0° → скользит мимо!", theme, bg=theme.accent_warning, fg="#FFFFFF").move_to(
            DOWN * 3.25
        )
        ul_bad = self._hand_underline(bad_pill, theme.accent_warning)

        self.play(FadeIn(header), FadeIn(stage), Create(board), Create(rim), run_time=0.9)
        self.add(ray_in, ray_out, s_dot, h_dot, ang_lbl, ball)
        spin_along_path(self, ball, seg1, run_time=0.85, turns=0.9, direction="cw")
        spin_along_path(self, ball, seg2, run_time=0.65, turns=0.7, direction="ccw")
        self.play(FadeIn(good_pill, shift=UP * 0.15), FadeOut(ball), run_time=0.7)

        t_zero = self.word_timestamp("03_angle_45", "лицевой", fallback=duration * 0.52, after_s=3.4)
        target_t = min(float(t_zero if t_zero is not None else duration * 0.52), duration - 2.6)
        wait_s = max(0.0, target_t - (self.renderer.time - self._segment_start))
        if wait_s > 0.1:
            self.wait(wait_s)

        self.play(angle_tracker.animate.set_value(4.0), run_time=1.6)
        self.play(FadeIn(bad_pill, shift=UP * 0.15), Create(ul_bad), run_time=0.8)
        self._pad(duration)

    def scene_04_real_game(self, duration: float) -> None:
        theme = get_theme("basketball_dark")
        self.camera.background_color = theme.bg  # ty: ignore[invalid-assignment]

        header = self._section_header("Куда целиться на щите", theme)

        # Front view of backboard + 59x45 cm shooter's square + rim
        board_outer = RoundedRectangle(
            corner_radius=0.18,
            width=6.6,
            height=4.0,
            fill_color=theme.card_bg,
            fill_opacity=0.9,
            stroke_color=theme.text_primary,
            stroke_width=4.0,
        ).move_to(UP * 3.15)
        inner_box = Rectangle(width=2.36, height=1.80, stroke_color=theme.text_primary, stroke_width=4.5).move_to(
            board_outer.get_bottom() + UP * 1.25
        )
        rim_front = Line(
            inner_box.get_bottom() + LEFT * 0.90 + DOWN * 0.08,
            inner_box.get_bottom() + RIGHT * 0.90 + DOWN * 0.08,
            color=theme.primary,
            stroke_width=8.0,
        )

        # Center X (common mistake) vs Upper-left corner target (exact bank point!)
        center_dot = Dot(inner_box.get_center(), radius=0.10, color=theme.accent_warning)
        corner_pt = inner_box.get_corner(UP + LEFT) + RIGHT * 0.12 + DOWN * 0.12
        target_ring = Circle(radius=0.28, color=theme.accent_positive, stroke_width=4.5).move_to(corner_pt)
        target_dot = Dot(corner_pt, radius=0.11, color=theme.accent_positive)

        aim_pill = self._marker_pill("Цель: верхний угол!", theme, bg=theme.secondary).move_to(DOWN * 0.45)
        aim_ul = self._hand_underline(aim_pill, theme.accent_positive)

        duncan_path, _ = resolve_image_asset(project_root(), "duncan_portrait")
        mini_img = ImageMobject(str(duncan_path)).scale_to_fit_width(1.65).move_to(DOWN * 2.55 + LEFT * 2.35)
        mini_ring = Circle(
            radius=mini_img.width / 2 + 0.08,
            fill_color=theme.card_bg,
            fill_opacity=0.88,
            stroke_color=theme.accent_positive,
            stroke_width=3.5,
        ).move_to(mini_img.get_center())
        mini = Group(mini_ring, mini_img)

        spin_1 = Text("+ обратное вращение", font=theme.font, font_size=26, weight="BOLD", color=theme.accent_positive)
        spin_2 = Text("= мягкий отскок в кольцо", font=theme.font, font_size=24, color=theme.text_primary)
        spin_grp = (
            VGroup(spin_1, spin_2).arrange(DOWN, aligned_edge=LEFT, buff=0.20).move_to(DOWN * 2.55 + RIGHT * 1.05)
        )

        limit_note = Text(
            "Базовая модель без вращения; в игре помогает backspin",
            font=theme.font,
            font_size=19,
            color=theme.text_muted,
        )
        if limit_note.width > 7.2:
            limit_note.scale_to_fit_width(7.2)
        limit_note.move_to(DOWN * 4.75)

        self.play(
            LaggedStart(
                FadeIn(header),
                Create(board_outer),
                Create(inner_box),
                Create(rim_front),
                FadeIn(center_dot),
                lag_ratio=0.15,
            ),
            run_time=1.3,
        )
        self.play(
            Create(target_ring), FadeIn(target_dot), FadeIn(aim_pill, shift=UP * 0.15), Create(aim_ul), run_time=1.0
        )

        t_spin = self.word_timestamp("04_real_game", "вращение", fallback=duration * 0.60, after_s=2.8)
        target_t = min(float(t_spin if t_spin is not None else duration * 0.60), duration - 1.3)
        wait_s = max(0.0, target_t - (self.renderer.time - self._segment_start))
        if wait_s > 0.1:
            self.wait(wait_s)

        self.play(FadeIn(mini, scale=0.9), FadeIn(spin_grp, shift=LEFT * 0.15), FadeIn(limit_note), run_time=1.0)
        self._pad(duration)

    def scene_05_challenge(self, duration: float) -> None:
        theme = get_theme("basketball_dark")
        self.camera.background_color = theme.bg  # ty: ignore[invalid-assignment]

        header = self._section_header("Твой ход!", theme)

        q_txt = Text(
            "Ты стоишь строго по центру\nнапротив кольца.\nКуда целиться на щите?",
            font=theme.font,
            font_size=28,
            line_spacing=1.25,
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
        q_card = VGroup(q_box, q_txt).move_to(UP * 3.85)

        ans_pill = self._marker_pill("Строго по центру квадрата!", theme, bg=theme.accent_positive).move_to(UP * 0.65)
        ans_ul = self._hand_underline(ans_pill, theme.secondary)
        ans_eq = MathTex(
            r"x_{\text{hit}} = 0 \cdot \frac{d}{y + d} = 0", font_size=44, color=theme.text_primary
        ).move_to(DOWN * 1.25)
        takeaway = Text(
            "Угол 90° → луч отражается точно назад в кольцо!",
            font=theme.font,
            font_size=23,
            weight="BOLD",
            color=theme.secondary,
        )
        if takeaway.width > 7.2:
            takeaway.scale_to_fit_width(7.2)
        takeaway.move_to(DOWN * 3.55)

        self.play(FadeIn(header), FadeIn(q_card, shift=UP * 0.18), run_time=1.0)

        t_ans = self.word_timestamp("05_challenge", "ответ", fallback=duration * 0.48, after_s=2.0)
        target_t = min(float(t_ans if t_ans is not None else duration * 0.48), duration - 2.3)
        wait_s = max(0.0, target_t - (self.renderer.time - self._segment_start))
        if wait_s > 0.1:
            self.wait(wait_s)

        self.play(FadeIn(ans_pill, scale=0.9), Create(ans_ul), run_time=0.9)
        self.play(Write(ans_eq), FadeIn(takeaway, shift=UP * 0.15), run_time=1.1)
        self._pad(duration)
