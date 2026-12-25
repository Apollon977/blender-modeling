"""Render fixed diagnostic views in a disposable, headless Blender process."""

import argparse
import json
import math
from pathlib import Path
import sys
import bpy
from mathutils import Vector, Matrix

def options():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--center", type=float, nargs=3, required=True)
    parser.add_argument("--height", type=float, required=True)
    parser.add_argument("--angles", type=float, nargs="+", default=[0, 45, 90])
    parser.add_argument("--size", type=int, default=768)
    parser.add_argument("--samples", type=int, default=16)
    parser.add_argument("--hide", action="append", default=[], help="Collection name")
    parser.add_argument("--neutral-light", action="store_true")
    parser.add_argument("--distance", type=float, help="Camera distance in scene units")
    parser.add_argument("--clay", action="store_true")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1 :])
    if args.distance is None:
        args.distance = 4 * args.height
    values = [* args.center, args.height, args.distance, * args.angles]
    if args.distance <= 0.001 * args.height:
        parser.error("Choose a distance greater than the camera near plane.")
    if (not all(map(math.isfinite, values)) or min(args.height, args.size, args.samples) <= 0):
        parser.error("Use finite coordinates and positive height, size and samples.")
    collections = {c.name for c in bpy.context.scene.collection.children_recursive}
    missing = set(args.hide).difference(collections)
    if missing:
        parser.error(f"Missing collections: {sorted(missing)}")
    return args

def neutral_surface(layer):
    mat = bpy.data.materials.new("Character check • matte")
    mat.use_nodes = True
    shader = mat.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = (0.36, 0.36, 0.36, 1)
    shader.inputs["Roughness"].default_value = 0.68
    layer.material_override = mat

def reference_lights(scene, height):
    for obj in scene.objects:
        if obj.type == "LIGHT":
            obj.hide_render = True
    scene.world = bpy.data.worlds.new("Character check • ambient")
    scene.world.color = (0.18, 0.18, 0.18)
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = 0
    scene.view_settings.gamma = 1
    scene.view_settings.use_curve_mapping = False
    scene.render.film_transparent = False
    sources = []
    for side, depth, up, size, power in [(-0.9, 1.1, 0.95, 1.05, 78), (0.86, 0.86, 0.15, 1.35, 29), (0.45, -0.64, 0.72, 0.6, 48)]:
        data = bpy.data.lights.new("Character check • softbox", "AREA")
        data.size = height * size
        data.energy = power * height ** 2
        obj = bpy.data.objects.new(data.name, data)
        scene.collection.objects.link(obj)
        sources.append((obj, Vector((side, -depth, up)) * height))
    return sources

def render_views(args):
    scene = bpy.context.scene
    args.out.mkdir(parents=True, exist_ok=False)
    for name in args.hide:
        bpy.data.collections[name].hide_render = True
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = args.samples
    scene.cycles.use_denoising = True
    scene.render.use_compositing = False
    scene.render.use_sequencer = False
    scene.render.use_border = False
    scene.render.use_multiview = False
    scene.render.resolution_x = scene.render.resolution_y = args.size
    scene.render.resolution_percentage = 100
    scene.render.pixel_aspect_x = scene.render.pixel_aspect_y = 1
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    if args.clay:
        neutral_surface(bpy.context.view_layer)
    data = bpy.data.cameras.new("Character check")
    data.type = "ORTHO"
    data.ortho_scale = args.height
    data.clip_start = args.height * 0.001
    data.clip_end = args.distance + args.height * 40
    camera = bpy.data.objects.new("Character check", data)
    scene.collection.objects.link(camera)
    scene.camera = camera
    lights = reference_lights(scene, args.height) if args.neutral_light else []
    frames = []
    for index, degrees in enumerate(args.angles):
        angle = math.radians(degrees)
        delta = Vector((math.sin(angle), -math.cos(angle), 0)) * args.distance
        for obj, offset in lights:
            relative = Matrix.Rotation(angle, 3, "Z") @ offset
            obj.location = Vector(args.center) + relative
            obj.rotation_euler = (-relative).to_track_quat("-Z", "Y").to_euler()
        camera.location = Vector(args.center) + delta
        camera.rotation_euler = (-delta).to_track_quat("-Z", "Y").to_euler()
        image = args.out / f"view-{index:02d}.png"
        scene.render.filepath = str(image.resolve())
        bpy.ops.render.render(write_still=True, layer=bpy.context.view_layer.name)
        if not image.is_file():
            raise RuntimeError(f"No rendered PNG at {image}")
        frames.append(dict(angle=degrees, image=image.name))
    record = dict(
        source=bpy.data.filepath,
        blender=bpy.app.version_string,
        frame=scene.frame_current,
        center=args.center,
        height=args.height,
        size=args.size,
        samples=args.samples,
        hide=args.hide,
        clay=args.clay,
        distance=args.distance,
        neutral_light=args.neutral_light,
        views=frames,
        transform=scene.view_settings.view_transform,
        look=scene.view_settings.look,
        exposure=scene.view_settings.exposure
    )
    (args.out / "views.json").write_text(json.dumps(record, indent=2, ensure_ascii=False), encoding="utf-8")

if __name__ == "__main__":
    if not bpy.app.background:
        raise RuntimeError("Run as a standalone background process.")
    render_views(options())
