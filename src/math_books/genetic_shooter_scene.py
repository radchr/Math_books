"""Parameterized 9:16 Manim scene (RU & EN): AI Learns Basketball From Scratch (500 vs 50,000 shots).

Driven 100% by real NumPy simulation data from `math_books.genetic_shooter.run_two_phase_evolution()`.
"""

from __future__ import annotations

import numpy as np
from manim import (
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Create,
    DashedLine,
    Dot,
    FadeIn,
    FadeOut,
    Group,
    Integer,
    LaggedStart,
    Line,
    MathTex,
    Rectangle,
    RoundedRectangle,
    Text,
    VGroup,
    VMobject,
    Write,
)

from math_books.genetic_shooter import (
    EvolutionReport,
    ShotConfig,
    evaluate_shot,
    exact_speed_for_angle,
    noisy_swish_rate,
    run_two_phase_evolution,
    sample_trajectory_points,
)
from math_books.video_ui import (
    ACCENT_CYAN,
    ACCENT_GOLD,
    ACCENT_MINT,
    ACCENT_ORANGE,
    CARD_BG,
    FONT,
    VerticalShortScene,
    configure_vertical_9_16,
    make_badge,
    make_basketball_sprite,
    make_caption,
    make_subtitle,
    spin_along_path,
)

ACCENT_RED = "#FB7185"
MUTED_TEXT = "#94A3B8"
TEXT_COLOR = "#F8FAFC"

configure_vertical_9_16()

STRINGS: dict[str, dict[str, str]] = {
    "ru": {
        "b1": "ЭВОЛЮЦИЯ • ШАГ 1",
        "s1": "50 случайных клонов — 0 знаний физики",
        "c1": "Выживают только 5 ближайших к кольцу",
        "shots_lbl": "БРОСКОВ:",
        "gen1_stat": "Поколение 1  •  50 клонов  •  Топ-5",
        "b2": "СЕРИЯ #500 • РОБОТ",
        "s2": "Самый быстрый чистый свиш: 41.8°",
        "c2": "100% попаданий — но только без дрожания руки",
        "robot_tag": "РОБОТ 41.8°  •  0 ШУМА  •  100%",
        "b3": "ПЛОТ-ТВИСТ • ШУМ РУКИ",
        "s3": "Добавим ошибку ±0.8° и ±0.5% силы",
        "c3": "Плоская дуга ломается: 100% → 14.5%!",
        "tremor_tag": "ДРОЖАНИЕ: ±0.8° | ±0.5% СИЛЫ",
        "rim_zoom_title": "Запас входа при 41.8°: всего 2.0 см",
        "b4": "БРОСОК #50 500 • ЭВОЛЮЦИЯ",
        "s4": "Алгоритм сам поднял дугу до 54.1°!",
        "c4": "Чистые свиши: 14.5% → 56.4% (почти в 4×!)",
        "evo_tag": "2D-МОДЕЛЬ (БЕЗ ВЕТРА И ВРАЩЕНИЯ)",
        "b5": "ПРОВЕРЬ ИНТУИЦИЮ",
        "s5": "Почему не 64°? Слишком круто = ошибка силы!",
        "c5": "Твой мозг — алгоритм: промах отсекает слабый бросок",
        "q5": "Почему не 64°?",
        "a5": "Слишком круто → сильнее ошибка скорости!",
        "bar_flat": "42° Плоский",
        "bar_opt": "54° Оптимум",
        "bar_steep": "64° Слишком круто",
        "answer_word": "ответ",
    },
    "en": {
        "b1": "EVOLUTION • GEN 1",
        "s1": "50 random clones — 0 physics equations",
        "c1": "Only the 5 closest to the rim survive",
        "shots_lbl": "SHOTS:",
        "gen1_stat": "Generation 1  •  50 clones  •  Top 5",
        "b2": "SHOT #500 • ROBOT",
        "s2": "Fastest clean swish: 41.8° flat arc",
        "c2": "100% accuracy — if your hand never trembles",
        "robot_tag": "ROBOT 41.8°  •  0 NOISE  •  100%",
        "b3": "PLOT TWIST • TREMOR",
        "s3": "Add human noise: ±0.8° & ±0.5% speed",
        "c3": "Flat shot collapses: 100% → 14.5%!",
        "tremor_tag": "HAND TREMOR: ±0.8° | ±0.5% SPEED",
        "rim_zoom_title": "Swish margin at 41.8°: only 2.0 cm",
        "b4": "SHOT #50,500 • EVOLVED",
        "s4": "Evolution lifted the arc to 54.1°!",
        "c4": "Clean swishes: 14.5% → 56.4% (nearly 4×!)",
        "evo_tag": "2D VACUUM MODEL (NO DRAG OR SPIN)",
        "b5": "QUICK CHECK",
        "s5": "Why not 64°? Too steep magnifies speed error!",
        "c5": "Your brain = evolution: every miss trims weak shots",
        "q5": "Why not 64°?",
        "a5": "Too steep → magnifies speed error!",
        "bar_flat": "42° Flat",
        "bar_opt": "54° Optimum",
        "bar_steep": "64° Too steep",
        "answer_word": "answer",
    },
}


class _BaseGeneticShooterScene(VerticalShortScene):
    LANG: str = "ru"
    VIDEO_DIR_NAME: str = "videos/video_genetic_shooter"

    def _s(self, key: str) -> str:
        return STRINGS[self.LANG][key]

    @staticmethod
    def _court_to_scene(x_m: float, y_m: float) -> np.ndarray:
        """Map real court meters (x in [0..7.24], y in [0..6.2]) into 9:16 stage coords."""
        # x: 0m -> -3.3, 7.24m -> +3.1 (scale ~0.884 units/m)
        # y: 0m -> -2.55, 3.05m -> +0.05, 5.5m -> +2.15 (scale ~0.85 units/m)
        sx = -3.3 + x_m * 0.884
        sy = -2.55 + y_m * 0.85
        return np.array([sx, sy, 0.0])

    def _build_court_stage(self, cfg: ShotConfig) -> tuple[VGroup, np.ndarray, np.ndarray]:
        """Draw clean side-view 3-point court, shooter marker, backboard, rim, and net."""
        floor_y = self._court_to_scene(0.0, 0.0)[1]
        floor = Line(
            np.array([-3.85, floor_y, 0.0]),
            np.array([3.85, floor_y, 0.0]),
            color="#334155",
            stroke_width=3.5,
        )
        # Shooter silhouette (minimalist vertical figure)
        rel_pt = self._court_to_scene(0.0, cfg.release_height_m)
        foot_pt = self._court_to_scene(0.0, 0.0)
        body = Line(foot_pt, rel_pt + DOWN * 0.35, color="#94A3B8", stroke_width=5)
        head = Dot(rel_pt + DOWN * 0.22 + LEFT * 0.05, radius=0.14, color="#E2E8F0")
        arm = Line(rel_pt + DOWN * 0.45, rel_pt, color=ACCENT_CYAN, stroke_width=4)

        # Backboard & rim on right
        rim_center = self._court_to_scene(cfg.distance_m, cfg.rim_height_m)
        rim_left = self._court_to_scene(cfg.distance_m - cfg.rim_radius_m, cfg.rim_height_m)
        rim_right = self._court_to_scene(cfg.distance_m + cfg.rim_radius_m, cfg.rim_height_m)
        rim_line = Line(rim_left, rim_right, color=ACCENT_ORANGE, stroke_width=7, z_index=4)

        board_x = rim_right[0] + 0.14
        backboard = Line(
            np.array([board_x, rim_center[1] - 0.12, 0.0]),
            np.array([board_x, rim_center[1] + 0.95, 0.0]),
            color="#F8FAFC",
            stroke_width=6,
        )
        pole = Line(
            np.array([board_x + 0.08, floor_y, 0.0]),
            np.array([board_x + 0.08, rim_center[1] + 0.4, 0.0]),
            color="#475569",
            stroke_width=4,
        )
        # Minimal crisp net
        net = VGroup(
            Line(rim_left, rim_center + DOWN * 0.38 + LEFT * 0.12, color="#CBD5E1", stroke_width=1.8),
            Line(rim_right, rim_center + DOWN * 0.38 + RIGHT * 0.12, color="#CBD5E1", stroke_width=1.8),
            Line(rim_center, rim_center + DOWN * 0.38, color="#CBD5E1", stroke_width=1.4),
        )
        dist_lbl = Text("7.24 m", font=FONT, font_size=22, color=MUTED_TEXT)
        dist_lbl.move_to(np.array([-0.1, floor_y - 0.32, 0.0]))

        stage = VGroup(floor, body, head, arm, pole, backboard, net, rim_line, dist_lbl)
        return stage, rel_pt, rim_center

    def _make_arc(
        self,
        speed: float,
        angle_deg: float,
        cfg: ShotConfig,
        *,
        color: str,
        stroke_width: float = 2.5,
        stroke_opacity: float = 0.85,
        z_index: float = 2.0,
    ) -> VMobject:
        pts_m = sample_trajectory_points(speed, angle_deg, n_points=42, cfg=cfg)
        scene_pts = []
        for xm, ym in pts_m:
            # Clamp visually inside stage so wild generation-1 shots don't clip out of frame
            cx = min(max(xm, -0.4), cfg.distance_m + 0.95)
            cy = min(max(ym, 0.0), 6.1)
            scene_pts.append(self._court_to_scene(cx, cy))
        arc = VMobject(color=color, stroke_width=stroke_width, stroke_opacity=stroke_opacity)
        arc.set_points_smoothly(scene_pts)
        arc.set_z_index(z_index)
        return arc

    def _make_counter_pill(self, initial_val: int, accent: str = ACCENT_CYAN) -> tuple[VGroup, Integer]:
        pill = RoundedRectangle(
            corner_radius=0.22,
            width=4.9,
            height=0.72,
            fill_color=CARD_BG,
            fill_opacity=0.95,
            stroke_color=accent,
            stroke_width=2.5,
        )
        lbl = Text(self._s("shots_lbl"), font=FONT, font_size=24, weight="BOLD", color=MUTED_TEXT)
        num = Integer(initial_val, font_size=34, color=accent)
        content = VGroup(lbl, num).arrange(RIGHT, buff=0.22)
        content.move_to(pill)
        grp = VGroup(pill, content).move_to(np.array([0.0, 3.85, 0.0]))
        return grp, num

    def construct(self) -> None:
        self.report: EvolutionReport = run_two_phase_evolution(seed=2026)
        self.cfg: ShotConfig = self.report.config
        durations = self._load_durations(self.VIDEO_DIR_NAME)

        self.run_segment(self.scene_01_hook, durations["01_hook"])
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.4)

        self.run_segment(self.scene_02_robot_500, durations["02_robot_500"])
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.4)

        self.run_segment(self.scene_03_tremor_twist, durations["03_tremor_twist"])
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.4)

        self.run_segment(self.scene_04_evolution_50k, durations["04_evolution_50k"])
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.4)

        self.run_segment(self.scene_05_challenge, durations["05_challenge"])
        self.wait(0.3)

    def scene_01_hook(self, duration: float) -> None:
        badge = make_badge(self._s("b1"), ACCENT_CYAN)
        sub = make_subtitle(self._s("s1"))
        cap = make_caption(self._s("c1"), color=ACCENT_GOLD)
        stage, _, _ = self._build_court_stage(self.cfg)
        counter, num = self._make_counter_pill(1, ACCENT_CYAN)

        self.play(FadeIn(badge), FadeIn(sub), FadeIn(stage), FadeIn(counter), run_time=0.7)

        # Real Generation 1 snapshot (50 random clones)
        gen1 = self.report.snapshots[0]
        scored = sorted(
            [(abs(evaluate_shot(v, a, self.cfg).x_error_m), v, a) for v, a in gen1.sample_genomes],
            key=lambda item: item[0],
        )
        elites = scored[:5]
        losers = scored[5:]

        palette = [ACCENT_CYAN, ACCENT_ORANGE, "#A855F7", "#F472B6", "#38BDF8"]
        loser_arcs = VGroup(
            *[
                self._make_arc(
                    v,
                    a,
                    self.cfg,
                    color=palette[i % len(palette)],
                    stroke_width=1.8,
                    stroke_opacity=0.35,
                    z_index=1.0,
                )
                for i, (_, v, a) in enumerate(losers)
            ]
        )
        elite_arcs = VGroup(
            *[
                self._make_arc(v, a, self.cfg, color=ACCENT_GOLD, stroke_width=3.6, stroke_opacity=0.95, z_index=3.0)
                for _, v, a in elites
            ]
        )

        self.play(
            LaggedStart(*[Create(a) for a in loser_arcs], lag_ratio=0.02),
            LaggedStart(*[Create(a) for a in elite_arcs], lag_ratio=0.05),
            num.animate.set_value(50),
            run_time=2.4,
        )

        # Selection: dim the 45 losing trajectories, keep top 5 glowing gold
        stat = Text(self._s("gen1_stat"), font=FONT, font_size=24, color=ACCENT_GOLD)
        if stat.width > 7.4:
            stat.scale_to_fit_width(7.4)
        stat.move_to(np.array([0.0, 3.05, 0.0]))
        self.play(
            loser_arcs.animate.set_stroke(color="#475569", opacity=0.14),
            FadeIn(stat),
            FadeIn(cap),
            run_time=1.0,
        )
        self._pad(duration)

    def scene_02_robot_500(self, duration: float) -> None:
        badge = make_badge(self._s("b2"), ACCENT_ORANGE)
        sub = make_subtitle(self._s("s2"))
        cap = make_caption(self._s("c2"), color=ACCENT_ORANGE)
        stage, rel_pt, _ = self._build_court_stage(self.cfg)
        counter, num = self._make_counter_pill(50, ACCENT_ORANGE)

        self.play(FadeIn(badge), FadeIn(sub), FadeIn(stage), FadeIn(counter), run_time=0.6)

        # Show Phase 1 final snapshot tightening around the flat 41.8 deg robot arc
        p1_final = [s for s in self.report.snapshots if s.phase == 1][-1]
        cloud = VGroup(
            *[
                self._make_arc(v, a, self.cfg, color="#FB923C", stroke_width=1.6, stroke_opacity=0.22, z_index=1.0)
                for v, a in p1_final.sample_genomes[:35]
            ]
        )
        robot_arc = self._make_arc(
            self.report.robot_speed,
            self.report.robot_angle_deg,
            self.cfg,
            color=ACCENT_RED,
            stroke_width=5.0,
            stroke_opacity=1.0,
            z_index=3.0,
        )
        ball = make_basketball_sprite(diameter=0.42, z_index=10.0)
        ball.move_to(rel_pt)

        self.play(
            LaggedStart(*[Create(a) for a in cloud], lag_ratio=0.02),
            num.animate.set_value(self.report.phase1_shots),
            run_time=1.8,
        )
        self.play(Create(robot_arc), FadeIn(ball), run_time=0.7)
        spin_along_path(self, ball, robot_arc, run_time=1.05, turns=2.5, direction="ccw")

        tag = Text(self._s("robot_tag"), font=FONT, font_size=26, weight="BOLD", color=ACCENT_MINT)
        if tag.width > 7.4:
            tag.scale_to_fit_width(7.4)
        tag.move_to(np.array([0.0, 3.05, 0.0]))
        self.play(FadeIn(tag), FadeIn(cap), run_time=0.6)
        self._pad(duration)

    def scene_03_tremor_twist(self, duration: float) -> None:
        badge = make_badge(self._s("b3"), ACCENT_RED)
        sub = make_subtitle(self._s("s3"))
        cap = make_caption(self._s("c3"), color=ACCENT_RED)
        stage, _, _ = self._build_court_stage(self.cfg)

        warn = RoundedRectangle(
            corner_radius=0.2,
            width=7.2,
            height=0.72,
            fill_color="#2A0F18",
            fill_opacity=0.95,
            stroke_color=ACCENT_RED,
            stroke_width=2.5,
        ).move_to(np.array([0.0, 3.85, 0.0]))
        warn_txt = Text(self._s("tremor_tag"), font=FONT, font_size=24, weight="BOLD", color=ACCENT_RED)
        if warn_txt.width > 6.8:
            warn_txt.scale_to_fit_width(6.8)
        warn_txt.move_to(warn)
        warn_grp = VGroup(warn, warn_txt)

        self.play(FadeIn(badge), FadeIn(sub), FadeIn(stage), FadeIn(warn_grp), run_time=0.7)

        # Fan of 12 real noisy shots from the Phase 1 flat robot genome
        rng = np.random.default_rng(77)
        noisy_arcs = VGroup()
        for _ in range(12):
            nv = self.report.robot_speed * (1.0 + float(rng.normal(0.0, self.report.speed_noise_rel)))
            na = self.report.robot_angle_deg + float(rng.normal(0.0, self.report.angle_noise_deg))
            out = evaluate_shot(nv, na, self.cfg)
            col = ACCENT_MINT if out.swish else ACCENT_RED
            noisy_arcs.add(
                self._make_arc(nv, na, self.cfg, color=col, stroke_width=2.6, stroke_opacity=0.72, z_index=2.0)
            )
        self.play(LaggedStart(*[Create(a) for a in noisy_arcs], lag_ratio=0.06), run_time=1.8)

        # Rim zoom-in card at top-left/center showing the razor-thin 2.0 cm margin & 100% -> 14.5% drop
        zoom_card = RoundedRectangle(
            corner_radius=0.24,
            width=7.2,
            height=1.65,
            fill_color=CARD_BG,
            fill_opacity=0.95,
            stroke_color=ACCENT_RED,
            stroke_width=2.2,
        ).move_to(np.array([0.0, 2.35, 0.0]))
        z_title = Text(self._s("rim_zoom_title"), font=FONT, font_size=22, color=MUTED_TEXT)
        if z_title.width > 6.6:
            z_title.scale_to_fit_width(6.6)
        z_title.move_to(zoom_card.get_top() + DOWN * 0.36)

        stat_math = MathTex(r"100\% \;\longrightarrow\; 14.5\%", font_size=50, color=ACCENT_RED)
        stat_math.move_to(zoom_card.get_bottom() + UP * 0.56)

        self.play(FadeIn(zoom_card), FadeIn(z_title), Write(stat_math), FadeIn(cap), run_time=1.0)
        self._pad(duration)

    def scene_04_evolution_50k(self, duration: float) -> None:
        badge = make_badge(self._s("b4"), ACCENT_MINT)
        sub = make_subtitle(self._s("s4"))
        cap = make_caption(self._s("c4"), color=ACCENT_MINT)
        stage, rel_pt, _ = self._build_court_stage(self.cfg)
        counter, num = self._make_counter_pill(self.report.phase1_shots, ACCENT_MINT)

        self.play(FadeIn(badge), FadeIn(sub), FadeIn(stage), FadeIn(counter), run_time=0.6)

        # Reference faint flat robot arc so the viewer sees the upward lift clearly
        flat_ref = self._make_arc(
            self.report.robot_speed,
            self.report.robot_angle_deg,
            self.cfg,
            color=ACCENT_RED,
            stroke_width=2.8,
            stroke_opacity=0.45,
            z_index=1.0,
        )
        self.play(Create(flat_ref), run_time=0.5)

        # Animate Phase 2 snapshots lifting from ~42 deg up to 54.1 deg!
        p2_snaps = [s for s in self.report.snapshots if s.phase == 2]
        mid_snap = p2_snaps[len(p2_snaps) // 2]
        final_snap = p2_snaps[-1]

        mid_cloud = VGroup(
            *[
                self._make_arc(v, a, self.cfg, color=ACCENT_GOLD, stroke_width=1.7, stroke_opacity=0.25, z_index=1.5)
                for v, a in mid_snap.sample_genomes[:25]
            ]
        )
        self.play(
            LaggedStart(*[Create(a) for a in mid_cloud], lag_ratio=0.02),
            num.animate.set_value(mid_snap.cumulative_shots),
            run_time=1.4,
        )

        # Final evolved 54.1 deg rainbow bundle + hero arc + spinning basketball
        final_cloud = VGroup(
            *[
                self._make_arc(v, a, self.cfg, color=ACCENT_MINT, stroke_width=1.8, stroke_opacity=0.28, z_index=2.0)
                for v, a in final_snap.sample_genomes[:28]
            ]
        )
        hero_arc = self._make_arc(
            self.report.evolved_speed,
            self.report.evolved_angle_deg,
            self.cfg,
            color=ACCENT_GOLD,
            stroke_width=5.2,
            stroke_opacity=1.0,
            z_index=4.0,
        )
        ball = make_basketball_sprite(diameter=0.42, z_index=10.0)
        ball.move_to(rel_pt)

        self.play(
            FadeOut(mid_cloud),
            LaggedStart(*[Create(a) for a in final_cloud], lag_ratio=0.02),
            Create(hero_arc),
            num.animate.set_value(self.report.total_shots),
            run_time=1.8,
        )
        self.play(FadeIn(ball), run_time=0.25)
        spin_along_path(self, ball, hero_arc, run_time=1.15, turns=3.0, direction="ccw")

        model_note = Text(self._s("evo_tag"), font=FONT, font_size=19, color=MUTED_TEXT)
        if model_note.width > 7.4:
            model_note.scale_to_fit_width(7.4)
        model_note.move_to(np.array([0.0, 3.12, 0.0]))
        self.play(FadeIn(model_note), FadeIn(cap), run_time=0.6)
        self._pad(duration)

    def scene_05_challenge(self, duration: float) -> None:
        badge = make_badge(self._s("b5"), ACCENT_GOLD)
        sub = make_subtitle(self._s("s5"))
        cap = make_caption(self._s("c5"), color=ACCENT_GOLD)

        self.play(FadeIn(badge), FadeIn(sub), run_time=0.6)

        # Data-driven bar comparison from exact physics (42 deg vs 54 deg vs 64 deg)
        v64 = exact_speed_for_angle(64.0, self.cfg)
        assert v64 is not None
        rate_64 = noisy_swish_rate(
            v64,
            64.0,
            angle_noise_deg=self.report.angle_noise_deg,
            speed_noise_rel=self.report.speed_noise_rel,
            n_trials=4000,
            seed=999,
            cfg=self.cfg,
        )
        rows = [
            (self._s("bar_flat"), self.report.robot_noisy_swish_rate * 100.0, ACCENT_RED),
            (self._s("bar_opt"), self.report.evolved_noisy_swish_rate * 100.0, ACCENT_MINT),
            (self._s("bar_steep"), rate_64 * 100.0, ACCENT_GOLD),
        ]

        bars = VGroup()
        max_bar_w = 5.2
        for idx, (label, pct, col) in enumerate(rows):
            y = 2.65 - idx * 1.45
            lbl = Text(label, font=FONT, font_size=26, weight="BOLD", color=TEXT_COLOR)
            if lbl.width > 4.8:
                lbl.scale_to_fit_width(4.8)
            lbl.move_to(np.array([-3.45 + lbl.width / 2, y + 0.36, 0.0]))

            bg_bar = RoundedRectangle(
                corner_radius=0.14,
                width=max_bar_w,
                height=0.46,
                fill_color=CARD_BG,
                fill_opacity=0.9,
                stroke_color="#334155",
                stroke_width=1.5,
            )
            bg_bar.move_to(np.array([-3.45 + max_bar_w / 2, y - 0.14, 0.0]))

            fill_w = max(0.35, (pct / 65.0) * max_bar_w)
            fg_bar = Rectangle(width=fill_w, height=0.42, fill_color=col, fill_opacity=0.92, stroke_width=0)
            fg_bar.move_to(np.array([-3.45 + fill_w / 2, y - 0.14, 0.0]))

            val_txt = Text(f"{pct:.1f}%", font=FONT, font_size=28, weight="BOLD", color=col)
            val_txt.move_to(np.array([2.65, y - 0.14, 0.0]))
            bars.add(VGroup(lbl, bg_bar, fg_bar, val_txt))

        self.play(LaggedStart(*[FadeIn(b) for b in bars], lag_ratio=0.18), run_time=1.4)

        # Question / answer card synced to spoken "ответ" / "answer"
        q_card = RoundedRectangle(
            corner_radius=0.22,
            width=7.4,
            height=1.55,
            fill_color=CARD_BG,
            fill_opacity=0.95,
            stroke_color=ACCENT_GOLD,
            stroke_width=2.4,
        ).move_to(np.array([0.0, -2.05, 0.0]))
        q_txt = Text(self._s("q5"), font=FONT, font_size=30, weight="BOLD", color=ACCENT_GOLD)
        q_txt.move_to(q_card.get_top() + DOWN * 0.45)

        a_txt = Text(self._s("a5"), font=FONT, font_size=24, weight="BOLD", color=ACCENT_MINT)
        if a_txt.width > 6.9:
            a_txt.scale_to_fit_width(6.9)
        a_txt.move_to(q_card.get_bottom() + UP * 0.46)

        sep = DashedLine(
            np.array([-3.2, q_card.get_center()[1], 0.0]),
            np.array([3.2, q_card.get_center()[1], 0.0]),
            color="#475569",
        )
        self.play(FadeIn(q_card), FadeIn(q_txt), Create(sep), run_time=0.7)

        elapsed = self.renderer.time - self._segment_start
        ans_t = self.word_timestamp("05_challenge", self._s("answer_word"), fallback=duration * 0.42, after_s=elapsed)
        wait_s = max(0.2, (ans_t if ans_t is not None else duration * 0.42) - elapsed)
        self.wait(wait_s)
        self.play(FadeIn(a_txt), FadeIn(cap), run_time=0.6)
        self._pad(duration)


class GeneticShooterBasketball(_BaseGeneticShooterScene):
    LANG = "ru"
    VIDEO_DIR_NAME = "videos/video_genetic_shooter"


class GeneticShooterEnBasketball(_BaseGeneticShooterScene):
    LANG = "en"
    VIDEO_DIR_NAME = "videos/video_genetic_shooter_en"
