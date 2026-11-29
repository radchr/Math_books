"""Headless Blender (bpy) starter template for Math_books 3D thumbnails & EEVEE B-roll clips.

Usage:
  blender --background --python render_math_scene_template.py -- --mode preview --out /tmp/preview.png
  blender --background --python render_math_scene_template.py -- --mode thumbnail --out /tmp/thumb.png
  blender --background --python render_math_scene_template.py -- --mode clip --out /tmp/broll.mp4 --aspect 16x9
"""

from __future__ import annotations

import argparse
import math
import sys

import bpy  # type: ignore[import-not-found]


def parse_args() -> argparse.Namespace:
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    parser = argparse.ArgumentParser(description="Math_books headless Blender renderer")
    parser.add_argument("--mode", choices=("preview", "thumbnail", "clip"), default="preview")
    parser.add_argument("--aspect", choices=("16x9", "9x16"), default="16x9")
    parser.add_argument("--out", required=True, help="Output PNG or MP4 path")
    parser.add_argument("--frames", type=int, default=120, help="Frame count for clip mode (default 4s @ 30fps)")
    return parser.parse_args(argv)


def hex_to_rgba(hex_str: str, alpha: float = 1.0) -> tuple[float, float, float, float]:
    h = hex_str.lstrip("#")
    r, g, b = (int(h[i : i + 2], 16) / 255.0 for i in (0, 2, 4))
    # Approximate sRGB -> linear for Blender shaders
    return (r**2.2, g**2.2, b**2.2, alpha)


def clear_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_emission_material(name: str, hex_color: str, strength: float = 4.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial")
    em = nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = hex_to_rgba(hex_color)
    em.inputs["Strength"].default_value = strength
    mat.node_tree.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return mat


def make_principled_material(name: str, hex_color: str, *, metallic: float = 0.2, roughness: float = 0.35):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = hex_to_rgba(hex_color)
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["Roughness"].default_value = roughness
    return mat


def configure_render(scene, *, mode: str, aspect: str, out_path: str, frames: int) -> None:
    width, height = (1920, 1080) if aspect == "16x9" else (1080, 1920)
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.render.resolution_percentage = 50 if mode == "preview" else 100
    scene.render.fps = 30
    scene.frame_start = 1
    scene.frame_end = 1 if mode in ("preview", "thumbnail") else frames

    # Dark obsidian world matching AksiomaCinema (#030508)
    world = bpy.data.worlds.new("MathBooksWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = hex_to_rgba("#030508")
        bg.inputs["Strength"].default_value = 1.0

    # Engine selection optimized for integrated GPU (EEVEE for clips/previews, Cycles CPU+denoise for thumbnails)
    if mode == "thumbnail":
        scene.render.engine = "CYCLES"
        scene.cycles.device = "CPU"
        scene.cycles.samples = 64
        scene.cycles.use_denoising = True
    else:
        available = {item.identifier for item in scene.render.bl_rna.properties["engine"].enum_items}
        scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in available else "BLENDER_EEVEE"
        if hasattr(scene, "eevee"):
            scene.eevee.taa_render_samples = 16 if mode == "preview" else 32

    scene.render.filepath = out_path
    if mode == "clip":
        scene.render.image_settings.file_format = "FFMPEG"
        scene.render.ffmpeg.format = "MPEG4"
        scene.render.ffmpeg.codec = "H264"
        scene.render.ffmpeg.constant_rate_factor = "HIGH"
    else:
        scene.render.image_settings.file_format = "PNG"


def build_demo_geometry(scene) -> None:
    """Example dark-studio 3D rim + glowing golden arc (replace with your STEM scene)."""
    # Camera
    cam_data = bpy.data.cameras.new("Camera")
    cam_obj = bpy.data.objects.new("Camera", cam_data)
    scene.collection.objects.link(cam_obj)
    cam_obj.location = (0.0, -5.5, 2.2)
    cam_obj.rotation_euler = (math.radians(74), 0.0, 0.0)
    scene.camera = cam_obj

    # Key + rim studio lights
    key_data = bpy.data.lights.new("KeyLight", type="AREA")
    key_data.energy = 320.0
    key_data.color = (0.95, 0.97, 1.0)
    key_obj = bpy.data.objects.new("KeyLight", key_data)
    key_obj.location = (-3.0, -2.5, 4.5)
    scene.collection.objects.link(key_obj)

    # Orange basketball rim (torus)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.2286, minor_radius=0.012, location=(0.0, 0.0, 1.0))
    rim = bpy.context.active_object
    rim.data.materials.append(make_principled_material("RimOrange", "#FF6B35", metallic=0.6, roughness=0.25))

    # Glowing golden sphere (ball)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.12, location=(-0.9, 0.0, 1.8))
    ball = bpy.context.active_object
    ball.data.materials.append(make_emission_material("GoldGlow", "#F5C451", strength=3.0))


def main() -> None:
    args = parse_args()
    clear_scene()
    scene = bpy.context.scene
    build_demo_geometry(scene)
    configure_render(scene, mode=args.mode, aspect=args.aspect, out_path=args.out, frames=args.frames)
    bpy.ops.render.render(animation=(args.mode == "clip"), write_still=(args.mode != "clip"))


if __name__ == "__main__":
    main()
