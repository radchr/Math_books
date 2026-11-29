"""Headless Blender 5.2+ studio 3D thumbnail generator for 'AI Learns Basketball From Scratch'.

Shows the exact contrast from `genetic_shooter.py`:
- Faint red flat robot arc (41.8 deg) heading dangerously close to the front rim
- Luminous golden/mint evolved rainbow arc (54.1 deg) soaring high and diving cleanly into the rim
- 3D glass backboard, metallic orange rim, 3D net cords, ribbed basketball, dark obsidian studio floor

Usage:
  blender --background --python assets/blender/genetic_shooter_thumb.py -- --mode preview --out /tmp/thumb_preview.png
  blender --background --python assets/blender/genetic_shooter_thumb.py -- --mode thumbnail --out videos/video_genetic_shooter/thumbnail_3d.png
"""

from __future__ import annotations

import argparse
import math
import sys

import bpy  # type: ignore[import-not-found]
from mathutils import Vector  # type: ignore[import-not-found]


def parse_args() -> argparse.Namespace:
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    parser = argparse.ArgumentParser(description="Render 3D studio thumbnail for genetic_shooter")
    parser.add_argument("--mode", choices=("preview", "thumbnail"), default="preview")
    parser.add_argument("--out", required=True, help="Output PNG path")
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


def add_arc_tube(
    name: str,
    points: list[tuple[float, float, float]],
    *,
    radius: float,
    material,
) -> None:
    curve_data = bpy.data.curves.new(name=f"{name}_curve", type="CURVE")
    curve_data.dimensions = "3D"
    curve_data.bevel_depth = radius
    curve_data.bevel_resolution = 6
    spline = curve_data.splines.new("POLY")
    spline.points.add(len(points) - 1)
    for idx, (x, y, z) in enumerate(points):
        spline.points[idx].co = (x, y, z, 1.0)
    obj = bpy.data.objects.new(name, curve_data)
    bpy.context.scene.collection.objects.link(obj)
    obj.data.materials.append(material)


def sample_ballistic_arc(
    speed: float,
    angle_deg: float,
    *,
    x_start: float = -3.6,
    z_start: float = 2.35,
    z_rim: float = 3.05,
    y_offset: float = 0.0,
    n_pts: int = 48,
) -> list[tuple[float, float, float]]:
    g = 9.81
    rad = math.radians(angle_deg)
    vx = speed * math.cos(rad)
    vz = speed * math.sin(rad)
    dh = z_rim - z_start
    disc = max(0.01, vz * vz - 2.0 * g * dh)
    t_end = (vz + math.sqrt(disc)) / g
    pts = []
    for i in range(n_pts):
        t = (i / (n_pts - 1)) * t_end
        x = x_start + vx * t
        z = z_start + vz * t - 0.5 * g * t * t
        pts.append((x, y_offset, z))
    return pts


def build_hoop(rim_x: float, rim_z: float) -> None:
    rim_r = 0.2286

    # Orange metallic rim
    bpy.ops.mesh.primitive_torus_add(
        major_radius=rim_r,
        minor_radius=0.014,
        major_segments=64,
        minor_segments=16,
        location=(rim_x, 0.0, rim_z),
    )
    rim = bpy.context.active_object
    rim.name = "BasketballRim"
    rim.data.materials.append(make_principled("RimOrange", "#FF5A1F", metallic=0.75, roughness=0.22, coat=0.5))

    # Rim mounting bracket
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(rim_x + rim_r + 0.075, 0.0, rim_z - 0.01))
    bracket = bpy.context.active_object
    bracket.scale = (0.15, 0.14, 0.06)
    bracket.data.materials.append(make_principled("Bracket", "#FF5A1F", metallic=0.8, roughness=0.3))

    # Glass backboard
    board_x = rim_x + rim_r + 0.15
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(board_x, 0.0, rim_z + 0.38))
    board = bpy.context.active_object
    board.name = "GlassBackboard"
    board.scale = (0.04, 1.83, 1.07)
    board.data.materials.append(
        make_principled("GlassBoard", "#94A3B8", metallic=0.05, roughness=0.08, transmission=0.78, alpha=0.35)
    )

    # Glowing white outer frame & shooter's square on backboard
    white_glow = make_emission("BoardGlow", "#E2E8F0", strength=2.6)
    frame_x = board_x - 0.025
    # Outer border
    bw, bh = 0.915, 0.535
    cz = rim_z + 0.38
    add_arc_tube(
        "BoardOuterFrame",
        [
            (frame_x, -bw, cz - bh),
            (frame_x, bw, cz - bh),
            (frame_x, bw, cz + bh),
            (frame_x, -bw, cz + bh),
            (frame_x, -bw, cz - bh),
        ],
        radius=0.014,
        material=white_glow,
    )
    # Shooter's square
    sw, sh = 0.30, 0.22
    sz = rim_z + 0.24
    add_arc_tube(
        "ShootersSquare",
        [
            (frame_x, -sw, sz - sh),
            (frame_x, sw, sz - sh),
            (frame_x, sw, sz + sh),
            (frame_x, -sw, sz + sh),
            (frame_x, -sw, sz - sh),
        ],
        radius=0.012,
        material=make_emission("SquareCyan", "#38BDF8", strength=3.5),
    )

    # Procedural white basketball net (12 crisp tapered cords + diamond rings)
    net_mat = make_principled("NetWhite", "#F1F5F9", roughness=0.55)
    n_cords = 12
    net_h = 0.42
    bot_r = rim_r * 0.58
    for i in range(n_cords):
        a0 = 2.0 * math.pi * i / n_cords
        a1 = 2.0 * math.pi * (i + 0.5) / n_cords
        p_top = (rim_x + rim_r * math.cos(a0), rim_r * math.sin(a0), rim_z - 0.01)
        p_mid = (rim_x + (rim_r * 0.76) * math.cos(a1), (rim_r * 0.76) * math.sin(a1), rim_z - net_h * 0.52)
        p_bot = (rim_x + bot_r * math.cos(a0), bot_r * math.sin(a0), rim_z - net_h)
        add_arc_tube(f"NetCord_{i}", [p_top, p_mid, p_bot], radius=0.0045, material=net_mat)

    # Support pole behind backboard
    bpy.ops.mesh.primitive_cylinder_add(radius=0.07, depth=3.6, location=(board_x + 0.45, 0.0, 1.8))
    pole = bpy.context.active_object
    pole.data.materials.append(make_principled("PoleDark", "#1E293B", metallic=0.85, roughness=0.35))


def build_basketball(loc: tuple[float, float, float]) -> None:
    r = 0.22  # Hero-scaled for YouTube thumbnail pop
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=32, radius=r, location=loc)
    ball = bpy.context.active_object
    ball.name = "HeroBasketball"
    bpy.ops.object.shade_smooth()
    ball.data.materials.append(make_principled("BallLeather", "#EA580C", metallic=0.05, roughness=0.42, coat=0.25))

    # Crisp black rubber seams (2 perpendicular meridian hoops)
    seam_mat = make_principled("SeamBlack", "#0B0F19", roughness=0.7)
    for rot in ((0.0, 0.0, 0.0), (math.pi / 2, 0.0, 0.0), (0.0, math.pi / 2, 0.0)):
        bpy.ops.mesh.primitive_torus_add(
            major_radius=r + 0.001,
            minor_radius=0.0042,
            major_segments=64,
            minor_segments=8,
            location=loc,
            rotation=rot,
        )
        seam = bpy.context.active_object
        seam.data.materials.append(seam_mat)


def point_camera_at(cam_obj, target: tuple[float, float, float]) -> None:
    direction = Vector(target) - cam_obj.location
    rot_quat = direction.to_track_quat("-Z", "Y")
    cam_obj.rotation_euler = rot_quat.to_euler()


def build_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene

    # Deep obsidian backdrop
    world = bpy.data.worlds.new("AksiomaWorld")
    scene.world = world
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = hex_rgba("#03060D")
        bg.inputs["Strength"].default_value = 0.8

    # Subtle glossy dark court floor
    bpy.ops.mesh.primitive_plane_add(size=24.0, location=(0.0, 0.0, 0.0))
    floor = bpy.context.active_object
    floor.data.materials.append(make_principled("ObsidianFloor", "#07101E", metallic=0.25, roughness=0.22))

    # Rim sits at x = +3.64 (7.24 m from shooter at x = -3.60)
    x_start = -3.60
    rim_x = x_start + 7.24
    rim_z = 3.05
    build_hoop(rim_x, rim_z)

    # Real trajectories from genetic_shooter.py:
    # 1) Ghost cloud of chaotic/failed flat robot shots (coral red)
    red_dim = make_emission("FlatRedDim", "#FB7185", strength=1.8)
    red_main = make_emission("FlatRedMain", "#FB7185", strength=5.5)
    for da, dv, dy in ((-1.1, -0.008, -0.14), (1.0, 0.007, 0.14), (-0.7, 0.006, -0.07)):
        pts = sample_ballistic_arc(8.94 * (1.0 + dv), 41.8 + da, x_start=x_start, y_offset=dy)
        add_arc_tube(f"FlatMiss_{da}", pts, radius=0.012, material=red_dim)
    flat_pts = sample_ballistic_arc(8.94, 41.8, x_start=x_start, y_offset=0.0)
    add_arc_tube("FlatRobotMain", flat_pts, radius=0.022, material=red_main)

    # 2) Evolved 54.1 deg golden rainbow bundle + hero arc
    mint_glow = make_emission("EvolvedMint", "#34D399", strength=3.0)
    gold_glow = make_emission("EvolvedGold", "#F5C451", strength=9.0)
    for da, dv, dy in ((-0.7, -0.004, -0.10), (0.7, 0.004, 0.10), (-0.4, 0.003, 0.05), (0.4, -0.003, -0.05)):
        pts = sample_ballistic_arc(8.97 * (1.0 + dv), 54.1 + da, x_start=x_start, y_offset=dy)
        add_arc_tube(f"EvolvedBundle_{da}_{dy}", pts, radius=0.013, material=mint_glow)

    hero_pts = sample_ballistic_arc(8.97, 54.1, x_start=x_start, y_offset=0.0)
    add_arc_tube("EvolvedHeroArc", hero_pts, radius=0.032, material=gold_glow)

    # Place hero 3D basketball soaring near the descent of the golden rainbow (72% along arc)
    ball_pos = hero_pts[int(len(hero_pts) * 0.72)]
    build_basketball(ball_pos)

    # Dramatic 3-point studio lighting (cool cyan key + warm gold rim light)
    def add_area_light(name: str, loc: tuple[float, float, float], target: tuple[float, float, float], color_hex: str, energy: float, size: float) -> None:
        ldata = bpy.data.lights.new(name=name, type="AREA")
        ldata.energy = energy
        ldata.size = size
        ldata.color = hex_rgba(color_hex)[:3]
        lobj = bpy.data.objects.new(name=name, object_data=ldata)
        scene.collection.objects.link(lobj)
        lobj.location = loc
        point_camera_at(lobj, target)

    add_area_light("CyanKey", (-1.5, -5.0, 6.2), (1.8, 0.0, 3.2), "#7DD3FC", energy=900.0, size=3.5)
    add_area_light("GoldRim", (4.8, 2.8, 5.4), (2.5, 0.0, 3.4), "#F5C451", energy=1200.0, size=2.5)
    add_area_light("FillBottom", (0.5, -4.5, 1.4), (2.2, 0.0, 3.0), "#38BDF8", energy=350.0, size=4.0)

    # Hero 3/4 cinematic camera framing the sweeping arc -> ball -> full backboard & rim
    cam_data = bpy.data.cameras.new("HeroCam")
    cam_data.lens = 28.0
    cam_data.dof.use_dof = True
    cam_data.dof.focus_distance = 6.2
    cam_data.dof.aperture_fstop = 5.6
    cam_obj = bpy.data.objects.new("HeroCam", cam_data)
    scene.collection.objects.link(cam_obj)
    cam_obj.location = (0.65, -6.5, 3.0)
    point_camera_at(cam_obj, (1.15, 0.0, 3.35))
    scene.camera = cam_obj


def configure_and_render(mode: str, out_path: str) -> None:
    scene = bpy.context.scene
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.resolution_percentage = 50 if mode == "preview" else 100
    scene.frame_start = 1
    scene.frame_end = 1
    scene.view_settings.view_transform = "AgX"

    if mode == "thumbnail":
        scene.render.engine = "CYCLES"
        scene.cycles.device = "CPU"
        scene.cycles.samples = 64
        scene.cycles.use_denoising = True
    else:
        available = {item.identifier for item in scene.render.bl_rna.properties["engine"].enum_items}
        scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in available else "BLENDER_EEVEE"
        if hasattr(scene, "eevee"):
            scene.eevee.taa_render_samples = 24

    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = out_path
    bpy.ops.render.render(write_still=True)


def main() -> None:
    args = parse_args()
    build_scene()
    configure_and_render(args.mode, args.out)


if __name__ == "__main__":
    main()
