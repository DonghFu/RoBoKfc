"""Offline Blender/Cycles renderer. Render selected stills or a resumable sequence."""

import argparse
from pathlib import Path

import bpy

from geometry import BUILD, init_scene, node
from kitchen import lighting, wall
from materials import Palette
from story import Shift
from timeline import DURATION, FPS


def setup(args):
    scene = init_scene()
    scene.render.engine = "CYCLES"
    scene.render.fps = FPS
    if args.device != "CPU":
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = args.device
        prefs.refresh_devices()
        gpu = False
        for d in prefs.devices:
            d.use = d.type == args.device
            gpu |= d.use
            if d.use:
                print(f"Rendering via {d.type} on {d.name}", flush=True)
        if not gpu:
            raise RuntimeError("No device found for " + args.device)
        scene.cycles.device = "GPU"
    scene.cycles.samples = args.samples
    scene.cycles.max_bounces = 4
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 3
    scene.cycles.use_denoising = True
    scene.cycles.use_animated_seed = False
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.045
    scene.cycles.adaptive_min_samples = 4
    scene.cycles.sample_clamp_indirect = 3
    scene.render.use_persistent_data = True
    scene.render.resolution_x = args.width
    scene.render.resolution_y = args.width * 9 // 16
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.image_settings.compression = 15
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = -0.48
    p = Palette()
    wall(p)
    lighting()
    camera = bpy.data.cameras.new("Demo cameras")
    camera.dof.use_dof = True
    scene.camera = node("Tripod", camera)
    return scene, Shift(p, scene.camera)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--device", default="CPU", choices=["CPU", "METAL", "CUDA", "OPTIX", "HIP", "ONEAPI"]
    )
    ap.add_argument("--width", type=int, default=1920)
    ap.add_argument("--samples", type=int, default=24)
    ap.add_argument("--out", type=Path, default=BUILD / "frames")
    ap.add_argument("--at", nargs="+", type=float, help="Times of stills, in seconds")
    ap.add_argument("--start", type=int, default=0, help="First frame, inclusive")
    ap.add_argument("--end", type=int, default=FPS * DURATION, help="End frame, exclusive")
    ap.add_argument(
        "--stride", type=int, default=1, help="Frame increment for interleaved rendering"
    )
    ap.add_argument("--overwrite", action="store_true")
    args = ap.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    frames = (
        [round(t * FPS) for t in args.at] if args.at else range(args.start, args.end, args.stride)
    )
    scene, shift = setup(args)
    for n in frames:
        dest = args.out.resolve() / f"{n:04d}.png"
        if not args.overwrite and dest.exists():
            continue
        shift.frame(n / FPS)
        scene.render.filepath = str(dest.with_suffix(".new.png"))
        print(f"Frame {n} / {FPS * DURATION} @ {n / FPS:.3f}s", flush=True)
        bpy.ops.render.render(write_still=True)
        Path(scene.render.filepath).replace(dest)


if __name__ == "__main__":
    main()
