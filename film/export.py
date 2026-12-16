"""Produce a shareable H.264 film, stills and accessible WebVTT descriptions."""

import argparse
import os
import shutil
import subprocess
from pathlib import Path

from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

from sound import soundtrack
from timeline import CUTS, DURATION, FPS

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
MEDIA = ROOT / "docs/assets/media"
STILLS = [
    ("start", 6),
    ("fry", 87),
    ("drain", 165),
    ("fillet", 258),
    ("lift", 372),
    ("burger", 396),
    ("poster", 492),
    ("tray", 558),
]
CAPTIONS = {
    "en": [
        "A robot in a red KFC cap grips the fryer basket. [Order chime]",
        "The gripper lowers the fries into bubbling oil. [Sizzling]",
        "The robot raises the basket and gives it a shake. [Oil dripping]",
        "A gripper moves the crispy chicken onto lettuce and tomato. [Servo motors]",
        "The other gripper lifts the sesame bun.",
        "It lowers the bun onto the chicken and opens its jaws.",
        "Both arms slide the meal across the counter. [Tray sliding]",
        "The robot lets go. A chicken burger, fries and a drink are ready. [Double chime]",
    ],
    "zh": [
        "【接单提示音】戴着 KFC 红帽的机器人握住炸篮。",
        "【油炸声】夹爪放下炸篮，薯条浸入油锅。",
        "【油滴声】机械臂提起炸篮，轻轻抖动沥油。",
        "【电机声】夹爪将炸鸡排放到铺有生菜和番茄的底包上。",
        "另一侧夹爪夹起芝麻顶包。",
        "夹爪对准鸡排，放下顶包后松开。",
        "【托盘滑动声】双臂一起把套餐推向取餐口。",
        "【两声取餐铃】夹爪松开，鸡腿堡、薯条和饮料已上桌。",
    ],
}


def ffmpeg(*args):
    exe = os.environ.get("FFMPEG") or shutil.which("ffmpeg")
    if not exe:
        from imageio_ffmpeg import get_ffmpeg_exe

        exe = get_ffmpeg_exe()
    subprocess.run([exe, "-loglevel", "error", "-nostdin", "-y", *map(str, args)], check=True)


def captions():
    def stamp(n):
        return f"00:00:{n:06.3f}"

    for lang, lines in CAPTIONS.items():
        with open(MEDIA / f"robokfc.{lang}.vtt", "w", encoding="utf-8") as out:
            print("WEBVTT\n", file=out)
            for i, ((start, *_), line) in enumerate(zip(CUTS, lines, strict=True)):
                end = CUTS[i + 1][0] if i + 1 < len(CUTS) else DURATION
                if i:
                    print(file=out)
                print(f"{stamp(start)} --> {stamp(end)}\n{line}", file=out)


def graphics(width):
    # This transparent layer is generated independently of the rendered frames.
    height = round(width * 9 / 16)
    scale = width / 1920
    font = TTFont(ROOT / "docs/assets/font/plex.woff2")
    font.flavor = None
    font.save(BUILD / "slate.ttf")
    mono = ImageFont.truetype(str(BUILD / "slate.ttf"), round(23 * scale))
    for i, (_, view, action, *_) in enumerate(CUTS):
        overlay = Image.new("RGBA", (width, height))
        draw = ImageDraw.Draw(overlay)

        def px(n):
            return round(n * scale)

        def label(x, text, dot=False, draw=draw):
            pad = px(18)
            w = pad * 2 + draw.textlength(text, font=mono) + (px(25) if dot else 0)
            x = x if x > 0 else width - w + x
            draw.rounded_rectangle((x, px(36), x + w, px(88)), px(8), fill=(8, 12, 17, 190))
            if dot:
                draw.ellipse((x + px(18), px(55), x + px(32), px(69)), fill="#ff4433")
            draw.text(
                (x + pad + (px(25) if dot else 0), px(61)),
                text,
                font=mono,
                fill="#f7f7f7",
                anchor="lm",
            )

        label(px(39), "RoBoKfc  /  SIMULATION", True)
        label(-px(39), view + "  /  " + action.upper())
        overlay.save(BUILD / f"slate-{i}.png")


def export_stills(frames):
    for name, n in STILLS:
        src = frames / f"{n:04d}.png"
        if not src.exists():
            raise FileNotFoundError(src)
        width = 1600 if name in ("poster", "start") else 760
        ffmpeg(
            "-i",
            src,
            "-vf",
            f"scale={width}:-2:flags=lanczos",
            "-frames:v",
            "1",
            "-q:v",
            "2",
            MEDIA / (name + ".jpg"),
        )


def export_movie(frames):
    missing = [n for n in range(FPS * DURATION) if not (frames / f"{n:04d}.png").is_file()]
    if missing:
        raise FileNotFoundError(f"Missing {len(missing)} frames, starting at {missing[0]}")
    with Image.open(frames / "0000.png") as shot:
        width = shot.width
    graphics(width)
    soundtrack(BUILD / "foley.wav")
    options = ["-framerate", FPS, "-i", frames / "%04d.png", "-i", BUILD / "foley.wav"]
    filters = ["[0:v]format=yuv444p,eq=contrast=1.035:saturation=1.07[cam0]"]
    for i, (start, *_) in enumerate(CUTS):
        end = CUTS[i + 1][0] if i + 1 < len(CUTS) else DURATION
        options.extend(["-i", BUILD / f"slate-{i}.png"])
        filters.append(
            f"[cam{i}][{i + 2}:v]overlay=format=yuv444:enable='gte(t,{start})*lt(t,{end})'[cam{i + 1}]"
        )
    filters.append(f"[cam{len(CUTS)}]format=yuv420p[video]")
    target = MEDIA / "robokfc.mp4"
    temp = BUILD / "mix.mp4"
    ffmpeg(
        *options,
        "-filter_complex_threads",
        "6",
        "-filter_complex",
        ";".join(filters),
        "-map",
        "[video]",
        "-map",
        "1:a",
        "-c:v",
        "libx264",
        "-preset",
        "medium",
        "-crf",
        "16",
        "-threads",
        "10",
        "-profile:v",
        "high",
        "-movflags",
        "+faststart",
        "-g",
        FPS * 2,
        "-force_key_frames",
        ",".join(str(x[0]) for x in CUTS),
        "-c:a",
        "aac",
        "-b:a",
        "160k",
        "-t",
        DURATION,
        "-metadata",
        "title=RoBoKfc | Crazy Thursday (Simulation)",
        "-metadata",
        "artist=Donghao Fu",
        temp,
    )
    temp.replace(target)
    # Deliver a lighter version on small screens. Keep the full film downloadable.
    ffmpeg(
        "-i",
        target,
        "-vf",
        "scale=1280:-2:flags=lanczos",
        "-c:v",
        "libx264",
        "-crf",
        "20",
        "-preset",
        "medium",
        "-threads",
        "8",
        "-movflags",
        "+faststart",
        "-g",
        FPS * 2,
        "-force_key_frames",
        ",".join(str(x[0]) for x in CUTS),
        "-c:a",
        "copy",
        MEDIA / "robokfc-mobile.mp4",
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--frames", type=Path, default=BUILD / "frames")
    ap.add_argument("--stills-only", action="store_true")
    args = ap.parse_args()
    BUILD.mkdir(exist_ok=True)
    MEDIA.mkdir(exist_ok=True, parents=True)
    captions()
    export_stills(args.frames)
    if not args.stills_only:
        export_movie(args.frames)
