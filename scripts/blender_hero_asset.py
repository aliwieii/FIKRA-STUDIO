#!/usr/bin/env python3
"""FIKRA STUDIO V5.0 PRO — Headless Blender Studio Hero Asset Generator.

Usage:
  blender --background --python scripts/blender_hero_asset.py -- \
    --out /path/to/frame_dir_or_png --width 900 --height 900 \
    --frames 1 --samples 24 --mode single

Creates a studio-lit 3D beveled midnight-navy glass & brushed-gold geometric
hero emblem with orbiting metallic gold rings and transparent RGBA output.
Note: Disables OpenImageDenoiser automatically for Linux headless builds
compiled without OIDN.
"""

from __future__ import annotations

import argparse
import math
import os
import sys


def parse_args() -> argparse.Namespace:
    argv = sys.argv
    if "--" in argv:
        argv = argv[argv.index("--") + 1 :]
    else:
        argv = []
    parser = argparse.ArgumentParser(description="Render FIKRA V5 3D studio hero asset.")
    parser.add_argument("--out", required=True, help="Output PNG file (frames=1) or directory (frames>1)")
    parser.add_argument("--width", type=int, default=800)
    parser.add_argument("--height", type=int, default=800)
    parser.add_argument("--frames", type=int, default=1)
    parser.add_argument("--samples", type=int, default=20)
    parser.add_argument("--start-angle", type=float, default=0.0, help="Initial rotation angle in degrees")
    parser.add_argument("--end-angle", type=float, default=180.0, help="Final rotation angle in degrees")
    return parser.parse_args(argv)


def make_material_gold(bpy):
    mat = bpy.data.materials.new("FikraGold")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.93, 0.72, 0.28, 1.0)
    bsdf.inputs["Metallic"].default_value = 1.0
    bsdf.inputs["Roughness"].default_value = 0.16
    return mat


def make_material_navy_glass(bpy):
    mat = bpy.data.materials.new("FikraNavyGlass")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.04, 0.09, 0.22, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.55
    bsdf.inputs["Roughness"].default_value = 0.08
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 1.0
        bsdf.inputs["Coat Roughness"].default_value = 0.03
    if "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (0.08, 0.22, 0.55, 1.0)
        bsdf.inputs["Emission Strength"].default_value = 0.28
    return mat


def make_material_core_glow(bpy):
    mat = bpy.data.materials.new("FikraCoreGlow")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.98, 0.80, 0.36, 1.0)
    if "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (1.0, 0.78, 0.32, 1.0)
        bsdf.inputs["Emission Strength"].default_value = 6.5
    return mat


def build_scene(bpy):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene

    # World — subtle studio gradient for glossy metallic reflections
    world = bpy.data.worlds.new("StudioWorld")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    bg = nt.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.03, 0.05, 0.11, 1.0)
    bg.inputs["Strength"].default_value = 1.2

    mat_gold = make_material_gold(bpy)
    mat_navy = make_material_navy_glass(bpy)
    mat_glow = make_material_core_glow(bpy)

    # Parent rig empty
    bpy.ops.object.empty_add(type="PLAIN_AXES", location=(0, 0, 0))
    rig = bpy.context.object
    rig.name = "HeroRig"

    # Outer beveled midnight-navy cube
    bpy.ops.mesh.primitive_cube_add(size=1.85, location=(0, 0, 0))
    cube = bpy.context.object
    cube.name = "NavyHeroCube"
    bev = cube.modifiers.new(name="Bevel", type="BEVEL")
    bev.width = 0.16
    bev.segments = 4
    bpy.ops.object.shade_smooth()
    cube.data.materials.append(mat_navy)
    cube.parent = rig

    # Gold wireframe trim frame slightly outside cube
    bpy.ops.mesh.primitive_cube_add(size=1.96, location=(0, 0, 0))
    frame = bpy.context.object
    frame.name = "GoldEdgeFrame"
    wf = frame.modifiers.new(name="Wireframe", type="WIREFRAME")
    wf.thickness = 0.045
    wf.use_replace = True
    frame.data.materials.append(mat_gold)
    frame.parent = rig

    # Glowing inner diamond octahedron (seen through edges/reflections)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.58, location=(0, 0, 0))
    core = bpy.context.object
    core.name = "CoreEmblem"
    core.data.materials.append(mat_glow)
    core.parent = rig

    # Orbiting brushed gold ring 1
    bpy.ops.mesh.primitive_torus_add(
        major_radius=1.82,
        minor_radius=0.048,
        major_segments=72,
        minor_segments=16,
        rotation=(math.radians(68), math.radians(18), 0),
    )
    ring1 = bpy.context.object
    ring1.name = "OrbitRingA"
    bpy.ops.object.shade_smooth()
    ring1.data.materials.append(mat_gold)
    ring1.parent = rig

    # Orbiting brushed gold ring 2
    bpy.ops.mesh.primitive_torus_add(
        major_radius=2.12,
        minor_radius=0.026,
        major_segments=72,
        minor_segments=12,
        rotation=(math.radians(-52), math.radians(32), 0),
    )
    ring2 = bpy.context.object
    ring2.name = "OrbitRingB"
    bpy.ops.object.shade_smooth()
    ring2.data.materials.append(mat_gold)
    ring2.parent = rig

    # Studio 3-point area lighting (warm key, cool cyan rim, soft gold fill)
    lights = [
        ("KeyLight", (4.8, -4.2, 4.6), 380.0, (1.0, 0.90, 0.72), 3.2),
        ("RimLight", (-4.5, 3.8, 3.2), 340.0, (0.38, 0.70, 1.0), 3.0),
        ("FillLight", (0.0, -5.0, -1.8), 110.0, (0.95, 0.74, 0.35), 4.0),
        ("TopKick", (0.0, 0.8, 5.2), 200.0, (1.0, 0.96, 0.88), 2.5),
    ]
    for name, loc, energy, color, size in lights:
        bpy.ops.object.light_add(type="AREA", location=loc)
        lgt = bpy.context.object
        lgt.name = name
        lgt.data.energy = energy
        lgt.data.color = color
        lgt.data.size = size
        direction = (0 - loc[0], 0 - loc[1], 0 - loc[2])
        from mathutils import Vector
        lgt.rotation_euler = Vector(direction).to_track_quat("-Z", "Y").to_euler()

    # Camera
    bpy.ops.object.camera_add(location=(0.0, -6.4, 2.2))
    cam = bpy.context.object
    cam.name = "HeroCamera"
    cam.data.lens = 48
    from mathutils import Vector
    cam.rotation_euler = (Vector((0, 0, 0)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam

    return scene, rig, ring1, ring2


def main() -> int:
    import bpy

    args = parse_args()
    scene, rig, ring1, ring2 = build_scene(bpy)

    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = args.samples
    scene.cycles.use_denoising = False  # Safe for Ubuntu headless builds without OIDN
    scene.render.resolution_x = args.width
    scene.render.resolution_y = args.height
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = True
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"

    if args.frames <= 1:
        out_dir = os.path.dirname(os.path.abspath(args.out))
        os.makedirs(out_dir, exist_ok=True)
        rig.rotation_euler = (
            math.radians(22),
            math.radians(14),
            math.radians(args.start_angle + 34),
        )
        scene.render.filepath = os.path.abspath(args.out)
        bpy.ops.render.render(write_still=True)
        print(f"BLENDER_HERO_SINGLE_OK: {args.out}")
        return 0

    os.makedirs(args.out, exist_ok=True)
    for i in range(args.frames):
        t = i / max(1, args.frames - 1)
        # Smooth cubic ease inside rotation drift so loop/motion feels premium
        ang = args.start_angle + (args.end_angle - args.start_angle) * t
        rig.rotation_euler = (
            math.radians(20 + 6 * math.sin(2 * math.pi * t)),
            math.radians(12 + 5 * math.cos(2 * math.pi * t)),
            math.radians(ang),
        )
        ring1.rotation_euler = (
            math.radians(68 + 10 * math.sin(2 * math.pi * t)),
            math.radians(18 + 360 * t * 0.5),
            0,
        )
        ring2.rotation_euler = (
            math.radians(-52 + 8 * math.cos(2 * math.pi * t)),
            math.radians(32 - 360 * t * 0.35),
            0,
        )
        scene.render.filepath = os.path.join(args.out, f"hero_{i:04d}.png")
        bpy.ops.render.render(write_still=True)
    print(f"BLENDER_HERO_SEQ_OK: {args.frames} frames -> {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
