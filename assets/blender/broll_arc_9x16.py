"""Headless Blender 5.2+ EEVEE 9:16 animated 3D B-roll clip (3.5s @ 30fps = 105 frames).

Camera sweeps dynamically around the 3D glass backboard, metallic orange rim, and glowing
54.1 deg golden rainbow vs 41.8 deg red flat arc while the 3D basketball flies cleanly
along the evolved golden arc and drops through the rim!
"""

from __future__ import annotations

import argparse
import math
import subprocess
import sys
import tempfile
from pathlib import Path

import bpy  # type: ignore[import-not-found]
from mathutils import Vector  # type: ignore[import-not-found]


def parse_args() -> argparse.Namespace:
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    parser = argparse.ArgumentParser(description="Render 9:16 EEVEE 3D B-roll clip")
    parser.add_argument("--out", required=True, help="Output MP4 path")
    parser.add_argument("--frames", type=int, default=105, help="Total frames (default 105 = 3.5s @ 30fps)")
    return parser.parse_args(argv)


def hex_rgba(hex_str: str, alpha: float = 1.0) -> tuple[float, float, float, float]:
    h = hex_str.lstrip("#")
    r, g, b = (int(h[i : i + 2], 16) / 255.0 for i in (0, 2, 4))
    return (r**2.2, g**2.2, b**2.2, alpha)


def make_principled(
    name: str,
    hex_color: str,
    *,
    metallic: float = 0.0,
    roughness: float = 0.35,
    coat: float = 0.0,
    transmission: float = 0.0,
    alpha: float = 1.0,
):
    mat = bpy.data.materials.new(name=name)
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = hex_rgba(hex_color, alpha)
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["Roughness"].default_value = roughness
        if "Coat Weight" in bsdf.inputs:
            bsdf.inputs["Coat Weight"].default_value = coat
        if "Transmission Weight" in bsdf.inputs:
            bsdf.inputs["Transmission Weight"].default_value = transmission
        if "Alpha" in bsdf.inputs:
            bsdf.inputs["Alpha"].default_value = alpha
    return mat


def make_emission(name: str, hex_color: str, strength: float = 6.0):
    mat = bpy.data.materials.new(name=name)
    nodes = mat.node_tree.nodes
    nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial")
    em = nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = hex_rgba(hex_color)
    em.inputs["Strength"].default_value = strength
    mat.node_tree.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return mat


def add_arc_tube(name: str, points: list[tuple[float, float, float]], *, radius: float, material) -> None:
    curve_data = bpy.data.curves.new(name=f"{name}_curve", type="CURVE")
    curve_data.dimensions = "3D"
    curve_data.bevel_depth = radius
    curve_data.bevel_resolution = 5
    spline = curve_data.splines.new("POLY")
    spline.points.add(len(points) - 1)
    for idx, (x, y, z) in enumerate(points):
        spline.points[idx].co = (x, y, z, 1.0)
    obj = bpy.data.objects.new(name, curve_data)
    bpy.context.scene.collection.objects.link(obj)
    obj.data.materials.append(material)


def sample_arc(
    speed: float,
    angle_deg: float,
    *,
    x_start: float = -3.6,
    z_start: float = 2.35,
    z_rim: float = 3.05,
    y_offset: float = 0.0,
    n_pts: int = 56,
    extra_drop_t: float = 0.0,
) -> list[tuple[float, float, float]]:
    g = 9.81
    rad = math.radians(angle_deg)
    vx = speed * math.cos(rad)
    vz = speed * math.sin(rad)
    dh = z_rim - z_start
    disc = max(0.01, vz * vz - 2.0 * g * dh)
    t_end = (vz + math.sqrt(disc)) / g + extra_drop_t
    pts = []
    for i in range(n_pts):
        t = (i / (n_pts - 1)) * t_end
        x = x_start + vx * t
        z = z_start + vz * t - 0.5 * g * t * t
        pts.append((x, y_offset, z))
    return pts


def point_at(obj, target: tuple[float, float, float]) -> None:
    direction = Vector(target) - obj.location
    obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def build_hoop(rim_x: float, rim_z: float) -> None:
    rim_r = 0.2286
    bpy.ops.mesh.primitive_torus_add(
        major_radius=rim_r, minor_radius=0.014, major_segments=48, minor_segments=12, location=(rim_x, 0.0, rim_z)
    )
    rim = bpy.context.active_object
    rim.data.materials.append(make_principled("RimOrange", "#FF5A1F", metallic=0.75, roughness=0.22))

    board_x = rim_x + rim_r + 0.15
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(board_x, 0.0, rim_z + 0.38))
    board = bpy.context.active_object
    board.scale = (0.04, 1.83, 1.07)
    board.data.materials.append(make_principled("GlassBoard", "#334155", metallic=0.1, roughness=0.12, alpha=0.45))

    white_glow = make_emission("BoardGlow", "#E2E8F0", strength=2.6)
    frame_x = board_x - 0.025
    bw, bh, cz = 0.915, 0.535, rim_z + 0.38
    add_arc_tube(
        "BoardFrame",
        [
            (frame_x, -bw, cz - bh),
            (frame_x, bw, cz - bh),
            (frame_x, bw, cz + bh),
            (frame_x, -bw, cz + bh),
            (frame_x, -bw, cz - bh),
        ],
        radius=0.015,
        material=white_glow,
    )
    sw, sh, sz = 0.30, 0.22, rim_z + 0.24
    add_arc_tube(
        "Square",
        [
            (frame_x, -sw, sz - sh),
            (frame_x, sw, sz - sh),
            (frame_x, sw, sz + sh),
            (frame_x, -sw, sz + sh),
            (frame_x, -sw, sz - sh),
        ],
        radius=0.013,
        material=make_emission("SquareCyan", "#38BDF8", strength=4.0),
    )
    net_mat = make_principled("NetWhite", "#F1F5F9", roughness=0.5)
    for i in range(12):
        a0 = 2.0 * math.pi * i / 12
        a1 = 2.0 * math.pi * (i + 0.5) / 12
        p_top = (rim_x + rim_r * math.cos(a0), rim_r * math.sin(a0), rim_z - 0.01)
        p_mid = (rim_x + (rim_r * 0.76) * math.cos(a1), (rim_r * 0.76) * math.sin(a1), rim_z - 0.22)
        p_bot = (rim_x + (rim_r * 0.58) * math.cos(a0), (rim_r * 0.58) * math.sin(a0), rim_z - 0.42)
        add_arc_tube(f"Net_{i}", [p_top, p_mid, p_bot], radius=0.005, material=net_mat)

    bpy.ops.mesh.primitive_cylinder_add(radius=0.07, depth=3.6, location=(board_x + 0.45, 0.0, 1.8))
    bpy.context.active_object.data.materials.append(make_principled("Pole", "#1E293B", metallic=0.8, roughness=0.35))


def main() -> None:
    args = parse_args()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    n_frames = args.frames

    world = bpy.data.worlds.new("HybridWorld")
    scene.world = world
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = hex_rgba("#040914")
        bg.inputs["Strength"].default_value = 0.85

    x_start = -3.60
    rim_x = x_start + 7.24
    rim_z = 3.05
    build_hoop(rim_x, rim_z)

    # Red flat robot arc (41.8 deg) + golden evolved rainbow arc (54.1 deg)
    red_mat = make_emission("RedArc", "#FB7185", strength=4.5)
    gold_mat = make_emission("GoldArc", "#F5C451", strength=8.5)
    mint_mat = make_emission("MintArc", "#34D399", strength=3.2)

    add_arc_tube("FlatArc", sample_arc(8.94, 41.8, x_start=x_start), radius=0.018, material=red_mat)
    for dy in (-0.08, 0.08):
        add_arc_tube(f"Mint_{dy}", sample_arc(8.97, 54.1, x_start=x_start, y_offset=dy), radius=0.012, material=mint_mat)
    hero_pts = sample_arc(8.97, 54.1, x_start=x_start, n_pts=n_frames, extra_drop_t=0.18)
    add_arc_tube("GoldHero", hero_pts[: int(n_frames * 0.88)], radius=0.028, material=gold_mat)

    # Animated 3D basketball parented to Empty for clean spin + motion along arc
    ball_root = bpy.data.objects.new("BallRoot", None)
    scene.collection.objects.link(ball_root)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=36, ring_count=24, radius=0.16, location=(0.0, 0.0, 0.0))
    ball = bpy.context.active_object
    bpy.ops.object.shade_smooth()
    ball.data.materials.append(make_principled("BallMat", "#EA580C", metallic=0.05, roughness=0.4, coat=0.3))
    ball.parent = ball_root

    seam_mat = make_principled("Seam", "#0B0F19", roughness=0.7)
    for rot in ((0.0, 0.0, 0.0), (math.pi / 2, 0.0, 0.0)):
        bpy.ops.mesh.primitive_torus_add(
            major_radius=0.161, minor_radius=0.005, major_segments=48, minor_segments=8, rotation=rot
        )
        seam = bpy.context.active_object
        seam.data.materials.append(seam_mat)
        seam.parent = ball_root

    # Studio lights
    for name, loc, col, energy in (
        ("Key", (-0.5, -5.0, 6.0), "#7DD3FC", 900.0),
        ("RimLight", (4.8, 2.6, 5.2), "#F5C451", 1100.0),
    ):
        ld = bpy.data.lights.new(name=name, type="AREA")
        ld.energy = energy
        ld.size = 3.0
        ld.color = hex_rgba(col)[:3]
        lo = bpy.data.objects.new(name=name, object_data=ld)
        scene.collection.objects.link(lo)
        lo.location = loc
        point_at(lo, (2.2, 0.0, 3.2))

    # Sweeping 9:16 vertical camera tracking the ball from mid-arc down into the rim
    cam_data = bpy.data.cameras.new("VertCam")
    cam_data.lens = 30.0
    cam_obj = bpy.data.objects.new("VertCam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    for f in range(1, n_frames + 1):
        u = (f - 1) / max(1, n_frames - 1)
        # Ball travels along the last 65% of the arc into the rim & through the net
        idx = min(len(hero_pts) - 1, int((0.28 + 0.72 * u) * (len(hero_pts) - 1)))
        bx, by, bz = hero_pts[idx]
        ball_root.location = (bx, by, bz)
        ball_root.rotation_euler = (0.0, u * math.pi * 6.0, 0.0)
        ball_root.keyframe_insert(data_path="location", frame=f)
        ball_root.keyframe_insert(data_path="rotation_euler", frame=f)

        # Smooth orbital camera sweep toward the hoop
        cx = 0.6 + 1.9 * u
        cy = -5.6 + 1.4 * u
        cz = 3.6 - 0.35 * u
        cam_obj.location = (cx, cy, cz)
        tx = 1.6 + 1.6 * u
        tz = 3.35 - 0.30 * u
        point_at(cam_obj, (tx, 0.0, tz))
        cam_obj.keyframe_insert(data_path="location", frame=f)
        cam_obj.keyframe_insert(data_path="rotation_euler", frame=f)

    # Fast 9:16 EEVEE render (540x960 @ 30fps, 12 samples -> crisp when scaled with Remotion HUD overlay)
    scene.render.resolution_x = 540
    scene.render.resolution_y = 960
    scene.render.resolution_percentage = 100
    scene.render.fps = 30
    scene.frame_start = 1
    scene.frame_end = n_frames
    scene.view_settings.view_transform = "AgX"

    available = {item.identifier for item in scene.render.bl_rna.properties["engine"].enum_items}
    scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in available else "BLENDER_EEVEE"
    if hasattr(scene, "eevee"):
        scene.eevee.taa_render_samples = 12

    out_path = Path(args.out).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out_path.parent) as tmpdir:
        scene.render.image_settings.file_format = "PNG"
        scene.render.filepath = str(Path(tmpdir) / "frame_")
        bpy.ops.render.render(animation=True)
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-framerate",
                "30",
                "-i",
                str(Path(tmpdir) / "frame_%04d.png"),
                "-c:v",
                "libx264",
                "-pix_fmt",
                "yuv420p",
                "-crf",
                "18",
                "-movflags",
                "+faststart",
                str(out_path),
            ],
            check=True,
        )


if __name__ == "__main__":
    main()
