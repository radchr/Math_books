"""2D basketball ballistics & two-phase genetic algorithm for noise-robust shooting.

Single source of truth for the "AI Learns Basketball From Scratch" simulation:
- Exact analytical 2D projectile motion (vacuum model, no air drag/spin/backboard).
- Exact clean-swish rim-clearance geometry: |x_err| < R_rim - r_ball / sin(alpha_entry).
- Phase 1 (zero noise, 10 gens x 50 clones = 500 shots): greedy fastest-swish robot converges
  to a low, flat trajectory (~41-42 deg release) that hits 100% with zero hand tremor.
- Phase 2 (human hand tremor: angle_std=0.8 deg, speed_std=0.5%, 50 gens x 50 clones x 20
  noisy trials = 50,000 shots): evolution organically lifts the arc to the noise-robust
  NBA 3-point optimum (~52-54 deg release, ~47-50 deg entry), nearly quadrupling clean swishes.
"""

from __future__ import annotations

import dataclasses
import math

import numpy as np

GRAVITY: float = 9.81  # m/s^2
RIM_HEIGHT: float = 3.05  # m (10 ft)
RIM_DIAMETER: float = 0.4572  # m (18 in)
RIM_RADIUS: float = RIM_DIAMETER / 2.0  # 0.2286 m
BALL_DIAMETER: float = 0.24  # m (~size 7 basketball)
BALL_RADIUS: float = BALL_DIAMETER / 2.0  # 0.12 m

DEFAULT_SHOT_DISTANCE: float = 7.24  # m (NBA 3-point arc, 23 ft 9 in)
DEFAULT_RELEASE_HEIGHT: float = 2.35  # m (typical jump-shot release height)


@dataclasses.dataclass(frozen=True)
class ShotConfig:
    distance_m: float = DEFAULT_SHOT_DISTANCE
    release_height_m: float = DEFAULT_RELEASE_HEIGHT
    rim_height_m: float = RIM_HEIGHT
    rim_radius_m: float = RIM_RADIUS
    ball_radius_m: float = BALL_RADIUS
    gravity: float = GRAVITY
    min_speed: float = 6.5
    max_speed: float = 13.0
    min_angle_deg: float = 20.0
    max_angle_deg: float = 76.0


@dataclasses.dataclass(frozen=True)
class ShotOutcome:
    speed: float
    angle_deg: float
    reaches_rim: bool
    swish: bool
    x_error_m: float
    entry_angle_deg: float
    swish_margin_m: float
    flight_time_s: float
    apex_height_m: float


@dataclasses.dataclass(frozen=True)
class GenerationSnapshot:
    phase: int
    generation: int
    cumulative_shots: int
    best_speed: float
    best_angle_deg: float
    best_entry_angle_deg: float
    best_swish_rate: float
    mean_angle_deg: float
    sample_genomes: tuple[tuple[float, float], ...]  # (speed, angle_deg)


@dataclasses.dataclass(frozen=True)
class EvolutionReport:
    config: ShotConfig
    angle_noise_deg: float
    speed_noise_rel: float
    phase1_shots: int
    phase2_shots: int
    total_shots: int
    robot_speed: float
    robot_angle_deg: float
    robot_entry_angle_deg: float
    robot_zero_noise_swish: bool
    robot_noisy_swish_rate: float
    evolved_speed: float
    evolved_angle_deg: float
    evolved_entry_angle_deg: float
    evolved_noisy_swish_rate: float
    snapshots: tuple[GenerationSnapshot, ...]


def evaluate_shot(speed: float, angle_deg: float, cfg: ShotConfig = ShotConfig()) -> ShotOutcome:
    """Evaluate a single 2D vacuum projectile against exact clean-swish rim geometry."""
    rad = math.radians(angle_deg)
    vx = speed * math.cos(rad)
    vy = speed * math.sin(rad)
    dh = cfg.rim_height_m - cfg.release_height_m
    apex = cfg.release_height_m + (vy * vy) / (2.0 * cfg.gravity) if vy > 0 else cfg.release_height_m

    disc = vy * vy - 2.0 * cfg.gravity * dh
    if disc <= 0.0 or vx <= 1e-6:
        # Never reaches rim plane on descent; compute closest horizontal approach at apex/ground.
        t_land = (vy + math.sqrt(max(0.0, vy * vy + 2.0 * cfg.gravity * cfg.release_height_m))) / cfg.gravity
        x_land = vx * t_land
        return ShotOutcome(
            speed=speed,
            angle_deg=angle_deg,
            reaches_rim=False,
            swish=False,
            x_error_m=x_land - cfg.distance_m,
            entry_angle_deg=0.0,
            swish_margin_m=-cfg.rim_radius_m,
            flight_time_s=t_land,
            apex_height_m=apex,
        )

    sqrt_disc = math.sqrt(disc)
    t_down = (vy + sqrt_disc) / cfg.gravity
    x_cross = vx * t_down
    x_err = x_cross - cfg.distance_m
    vy_down = sqrt_disc  # magnitude of downward vertical velocity at rim plane
    entry_rad = math.atan2(vy_down, vx)
    entry_deg = math.degrees(entry_rad)
    sin_entry = math.sin(entry_rad)
    # Exact clean-swish clearance: perpendicular distance from ball center path to front & back rim > r_ball
    margin = cfg.rim_radius_m - (cfg.ball_radius_m / sin_entry) if sin_entry > 1e-6 else -cfg.rim_radius_m
    swish = margin > 0.0 and abs(x_err) < margin
    return ShotOutcome(
        speed=speed,
        angle_deg=angle_deg,
        reaches_rim=True,
        swish=swish,
        x_error_m=x_err,
        entry_angle_deg=entry_deg,
        swish_margin_m=margin,
        flight_time_s=t_down,
        apex_height_m=apex,
    )


def evaluate_batch_vectorized(
    speeds: np.ndarray,
    angles_deg: np.ndarray,
    cfg: ShotConfig = ShotConfig(),
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Vectorized batch evaluation returning (swish_mask, abs_x_err, flight_time, entry_angle_deg)."""
    rad = np.deg2rad(angles_deg)
    vx = speeds * np.cos(rad)
    vy = speeds * np.sin(rad)
    dh = cfg.rim_height_m - cfg.release_height_m
    disc = vy * vy - 2.0 * cfg.gravity * dh
    reaches = (disc > 0.0) & (vx > 1e-6)

    safe_disc = np.where(reaches, disc, 0.0)
    sqrt_disc = np.sqrt(safe_disc)
    t_down = np.where(reaches, (vy + sqrt_disc) / cfg.gravity, 5.0)
    x_cross = vx * t_down
    x_err = np.where(reaches, np.abs(x_cross - cfg.distance_m), cfg.distance_m + 5.0)

    entry_rad = np.where(reaches, np.arctan2(sqrt_disc, np.maximum(vx, 1e-6)), 0.0)
    sin_entry = np.sin(entry_rad)
    margin = np.where(sin_entry > 1e-6, cfg.rim_radius_m - (cfg.ball_radius_m / np.maximum(sin_entry, 1e-6)), -1.0)
    swish = reaches & (margin > 0.0) & (x_err < margin)
    return swish, x_err, t_down, np.rad2deg(entry_rad)


def noisy_swish_rate(
    speed: float,
    angle_deg: float,
    *,
    angle_noise_deg: float = 1.5,
    speed_noise_rel: float = 0.02,
    n_trials: int = 2000,
    seed: int = 42,
    cfg: ShotConfig = ShotConfig(),
) -> float:
    """Estimate exact clean-swish probability under Gaussian hand tremor."""
    rng = np.random.default_rng(seed)
    noisy_v = speed * (1.0 + rng.normal(0.0, speed_noise_rel, size=n_trials))
    noisy_a = angle_deg + rng.normal(0.0, angle_noise_deg, size=n_trials)
    swish, _, _, _ = evaluate_batch_vectorized(noisy_v, noisy_a, cfg)
    return float(np.mean(swish))


def sample_trajectory_points(
    speed: float,
    angle_deg: float,
    *,
    n_points: int = 60,
    cfg: ShotConfig = ShotConfig(),
) -> list[tuple[float, float]]:
    """Return (x_m, y_m) points along the trajectory up to rim crossing or floor impact."""
    out = evaluate_shot(speed, angle_deg, cfg)
    t_end = out.flight_time_s
    rad = math.radians(angle_deg)
    vx = speed * math.cos(rad)
    vy = speed * math.sin(rad)
    ts = np.linspace(0.0, max(0.05, t_end), n_points)
    xs = vx * ts
    ys = cfg.release_height_m + vy * ts - 0.5 * cfg.gravity * ts * ts
    return [(float(x), float(y)) for x, y in zip(xs, ys, strict=True)]


def exact_speed_for_angle(angle_deg: float, cfg: ShotConfig = ShotConfig()) -> float | None:
    """Analytical speed required to pass through exact rim center (distance_m, rim_height_m)."""
    rad = math.radians(angle_deg)
    cos_a = math.cos(rad)
    tan_a = math.tan(rad)
    denom = 2.0 * (cos_a * cos_a) * (cfg.distance_m * tan_a - (cfg.rim_height_m - cfg.release_height_m))
    if denom <= 0.0:
        return None
    return math.sqrt((cfg.gravity * cfg.distance_m * cfg.distance_m) / denom)


def run_two_phase_evolution(
    *,
    cfg: ShotConfig = ShotConfig(),
    pop_size: int = 50,
    elite_count: int = 5,
    phase1_generations: int = 10,
    phase2_generations: int = 50,
    phase2_trials_per_clone: int = 20,
    angle_noise_deg: float = 0.8,
    speed_noise_rel: float = 0.005,
    seed: int = 2026,
) -> EvolutionReport:
    """Run the two-phase genetic algorithm:
    - Phase 1 (zero noise, greedy fastest-swish robot): pop_size * phase1_generations shots (default 500).
    - Phase 2 (human hand tremor): pop_size * phase2_generations * phase2_trials_per_clone shots (default 50,000).
    """
    rng = np.random.default_rng(seed)

    # Initial random population (chaos: shots into floor, ceiling, way short, way long)
    speeds = rng.uniform(cfg.min_speed, cfg.max_speed, size=pop_size)
    angles = rng.uniform(cfg.min_angle_deg, cfg.max_angle_deg, size=pop_size)

    snapshots: list[GenerationSnapshot] = []
    cumulative_shots = 0

    def _record(phase: int, gen: int, best_idx: int, best_rate: float) -> None:
        bv = float(speeds[best_idx])
        ba = float(angles[best_idx])
        bout = evaluate_shot(bv, ba, cfg)
        snapshots.append(
            GenerationSnapshot(
                phase=phase,
                generation=gen,
                cumulative_shots=cumulative_shots,
                best_speed=bv,
                best_angle_deg=ba,
                best_entry_angle_deg=bout.entry_angle_deg,
                best_swish_rate=best_rate,
                mean_angle_deg=float(np.mean(angles)),
                sample_genomes=tuple((float(v), float(a)) for v, a in zip(speeds, angles, strict=True)),
            )
        )

    def _evolve_next(
        elites_v: np.ndarray, elites_a: np.ndarray, *, v_mut: float, a_mut: float
    ) -> tuple[np.ndarray, np.ndarray]:
        next_v = np.empty(pop_size, dtype=np.float64)
        next_a = np.empty(pop_size, dtype=np.float64)
        # Elitism: preserve top clones directly
        next_v[:elite_count] = elites_v
        next_a[:elite_count] = elites_a
        # Crossover + Gaussian mutation for remaining clones
        for i in range(elite_count, pop_size):
            p1 = int(rng.integers(0, elite_count))
            p2 = int(rng.integers(0, elite_count))
            alpha = float(rng.uniform(0.0, 1.0))
            v = alpha * elites_v[p1] + (1.0 - alpha) * elites_v[p2] + float(rng.normal(0.0, v_mut))
            a = alpha * elites_a[p1] + (1.0 - alpha) * elites_a[p2] + float(rng.normal(0.0, a_mut))
            next_v[i] = float(np.clip(v, cfg.min_speed, cfg.max_speed))
            next_a[i] = float(np.clip(a, cfg.min_angle_deg, cfg.max_angle_deg))
        return next_v, next_a

    # ---- PHASE 1: Zero-noise greedy robot (prefers fastest clean swish — minimal flight time) ----
    best_p1_idx = 0
    for gen in range(1, phase1_generations + 1):
        swish, x_err, flight_t, _ = evaluate_batch_vectorized(speeds, angles, cfg)
        cumulative_shots += pop_size
        # Fitness: strongly reward clean swish & minimal flight time (flat, fast robot shot);
        # otherwise reward proximity to rim center.
        fitness = np.where(swish, 100.0 - 35.0 * flight_t - 20.0 * x_err, -x_err - 0.5 * flight_t)
        order = np.argsort(fitness)[::-1]
        best_p1_idx = int(order[0])
        if gen in (1, 3, phase1_generations):
            _record(1, gen, best_p1_idx, 1.0 if bool(swish[best_p1_idx]) else 0.0)
        if gen < phase1_generations:
            # Keep exploration wide enough in early gens to find the flattest fast swish
            scale = max(0.3, 1.0 - 0.7 * (gen - 1) / max(1, phase1_generations))
            speeds, angles = _evolve_next(
                speeds[order[:elite_count]],
                angles[order[:elite_count]],
                v_mut=0.55 * scale,
                a_mut=6.0 * scale,
            )

    robot_v = float(speeds[best_p1_idx])
    robot_a = float(angles[best_p1_idx])
    robot_out = evaluate_shot(robot_v, robot_a, cfg)
    robot_noisy_rate = noisy_swish_rate(
        robot_v,
        robot_a,
        angle_noise_deg=angle_noise_deg,
        speed_noise_rel=speed_noise_rel,
        n_trials=4000,
        seed=seed + 101,
        cfg=cfg,
    )
    phase1_shots = cumulative_shots

    # ---- PHASE 2: Human hand tremor twist (robust optimization) ----
    # Seed Phase 2 directly from the Phase 1 robot population so viewer watches the arc lift organically!
    speeds = np.clip(robot_v + rng.normal(0.0, 0.35, size=pop_size), cfg.min_speed, cfg.max_speed)
    angles = np.clip(robot_a + rng.normal(0.0, 2.5, size=pop_size), cfg.min_angle_deg, cfg.max_angle_deg)
    speeds[0] = robot_v
    angles[0] = robot_a

    best_p2_idx = 0
    best_p2_rate = 0.0
    p2_capture_gens = {1, 5, 15, 30, phase2_generations}

    for gen in range(1, phase2_generations + 1):
        # Evaluate all (pop_size x phase2_trials_per_clone) noisy throws at once
        v_grid = speeds[:, None] * (1.0 + rng.normal(0.0, speed_noise_rel, size=(pop_size, phase2_trials_per_clone)))
        a_grid = angles[:, None] + rng.normal(0.0, angle_noise_deg, size=(pop_size, phase2_trials_per_clone))
        swish_grid, err_grid, _, _ = evaluate_batch_vectorized(v_grid, a_grid, cfg)
        cumulative_shots += pop_size * phase2_trials_per_clone

        swish_rates = np.mean(swish_grid, axis=1)
        mean_err = np.mean(err_grid, axis=1)
        # Primary objective: swish rate under tremor; small tie-breaker on mean distance to center
        fitness = swish_rates - 0.02 * mean_err
        order = np.argsort(fitness)[::-1]
        best_p2_idx = int(order[0])
        best_p2_rate = float(swish_rates[best_p2_idx])

        if gen in p2_capture_gens:
            _record(2, gen, best_p2_idx, best_p2_rate)

        if gen < phase2_generations:
            # Gradual annealing so population explores upward then settles tightly on the optimum
            progress = gen / float(phase2_generations)
            v_mut = 0.25 * (1.0 - 0.65 * progress)
            a_mut = 2.8 * (1.0 - 0.65 * progress)
            speeds, angles = _evolve_next(
                speeds[order[:elite_count]],
                angles[order[:elite_count]],
                v_mut=v_mut,
                a_mut=a_mut,
            )

    evolved_v = float(speeds[best_p2_idx])
    evolved_a = float(angles[best_p2_idx])
    evolved_out = evaluate_shot(evolved_v, evolved_a, cfg)
    evolved_noisy_rate = noisy_swish_rate(
        evolved_v,
        evolved_a,
        angle_noise_deg=angle_noise_deg,
        speed_noise_rel=speed_noise_rel,
        n_trials=4000,
        seed=seed + 202,
        cfg=cfg,
    )

    return EvolutionReport(
        config=cfg,
        angle_noise_deg=angle_noise_deg,
        speed_noise_rel=speed_noise_rel,
        phase1_shots=phase1_shots,
        phase2_shots=cumulative_shots - phase1_shots,
        total_shots=cumulative_shots,
        robot_speed=robot_v,
        robot_angle_deg=robot_a,
        robot_entry_angle_deg=robot_out.entry_angle_deg,
        robot_zero_noise_swish=robot_out.swish,
        robot_noisy_swish_rate=robot_noisy_rate,
        evolved_speed=evolved_v,
        evolved_angle_deg=evolved_a,
        evolved_entry_angle_deg=evolved_out.entry_angle_deg,
        evolved_noisy_swish_rate=evolved_noisy_rate,
        snapshots=tuple(snapshots),
    )


if __name__ == "__main__":
    rep = run_two_phase_evolution()
    print(f"Total simulated shots: {rep.total_shots:,} (Phase 1: {rep.phase1_shots}, Phase 2: {rep.phase2_shots:,})")
    print(
        f"Phase 1 Robot:  v={rep.robot_speed:.2f} m/s, release={rep.robot_angle_deg:.1f} deg, "
        f"entry={rep.robot_entry_angle_deg:.1f} deg | 0-noise swish={rep.robot_zero_noise_swish} | "
        f"with tremor (+/-{rep.angle_noise_deg:.1f} deg, +/-{rep.speed_noise_rel * 100:.1f}% v): "
        f"{rep.robot_noisy_swish_rate * 100:.1f}%"
    )
    print(
        f"Phase 2 Evolved: v={rep.evolved_speed:.2f} m/s, release={rep.evolved_angle_deg:.1f} deg, "
        f"entry={rep.evolved_entry_angle_deg:.1f} deg | "
        f"with tremor: {rep.evolved_noisy_swish_rate * 100:.1f}%"
    )
    print("\nGlobal angle sweep (exact center-aiming speed per release angle):")
    for deg in range(38, 66, 2):
        v = exact_speed_for_angle(float(deg), rep.config)
        if v is None:
            continue
        out = evaluate_shot(v, float(deg), rep.config)
        rate = noisy_swish_rate(
            v,
            float(deg),
            angle_noise_deg=rep.angle_noise_deg,
            speed_noise_rel=rep.speed_noise_rel,
            n_trials=4000,
            seed=999,
            cfg=rep.config,
        )
        print(
            f"  release={deg:2d} deg | entry={out.entry_angle_deg:4.1f} deg | v={v:5.2f} m/s | "
            f"margin={out.swish_margin_m * 100:4.1f} cm | noisy swish={rate * 100:5.1f}%"
        )
