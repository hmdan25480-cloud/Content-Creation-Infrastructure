#!/usr/bin/env python3
"""يطلع صورة لكل مشهد من ملف scenes.json.

طريقتين:
  --backend placeholder  صور بسيطة بكلام المشهد (بتشتغل على أي جهاز، من غير GPU)
  --backend diffusers    صور مولّدة بموديل FLUX.1-schnell (محتاج كارت شاشة)

مثال:
    python Visuals/make_images.py --scenes projects/test/scenes.json --out-dir projects/test/images
    python Visuals/make_images.py --scenes scenes.json --out-dir images --backend diffusers
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

PALETTE = [
    ((16, 42, 67), (52, 120, 148)),
    ((45, 20, 60), (120, 60, 120)),
    ((20, 55, 40), (70, 140, 100)),
    ((70, 30, 20), (160, 90, 50)),
    ((25, 25, 35), (80, 90, 130)),
    ((60, 40, 15), (150, 120, 60)),
]


def load_scenes(path: Path) -> list[dict]:
    data = json.loads(path.read_text(encoding="utf-8"))
    scenes = data.get("scenes", data if isinstance(data, list) else [])
    if not scenes:
        sys.exit(f"مفيش مشاهد في الملف: {path}")
    return scenes


def gradient(size: tuple[int, int], top: tuple[int, int, int], bottom: tuple[int, int, int]):
    from PIL import Image, ImageDraw
    width, height = size
    img = Image.new("RGB", size)
    draw = ImageDraw.Draw(img)
    for y in range(height):
        t = y / max(height - 1, 1)
        color = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        draw.line([(0, y), (width, y)], fill=color)
    return img


def wrap(text: str, font, max_width: int, draw) -> list[str]:
    words = text.split()
    lines: list[str] = []
    current = ""
    for word in words:
        trial = f"{current} {word}".strip()
        if draw.textlength(trial, font=font) <= max_width or not current:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf",
    "/usr/share/fonts/truetype/noto/NotoSansArabic-CondensedThin.ttf",
    "/usr/share/fonts/truetype/amiri/Amiri-Regular.ttf",
    "/System/Library/Fonts/GeezaPro.ttc",
    "C:/Windows/Fonts/arial.ttf",
]


def find_font(explicit: str | None) -> str | None:
    """يدوّر على خط عربي على الجهاز لو المستخدم مدّاش خط."""
    if explicit:
        return explicit
    for candidate in FONT_CANDIDATES:
        if Path(candidate).exists():
            return candidate
    return None


def make_placeholder(scene: dict, out: Path, size: tuple[int, int], font_path: str | None) -> None:
    from PIL import Image, ImageDraw, ImageFont

    top, bottom = PALETTE[(int(scene.get("index", 1)) - 1) % len(PALETTE)]
    img = gradient(size, top, bottom)
    draw = ImageDraw.Draw(img)
    width, height = size

    number_font = ImageFont.load_default(size=int(height * 0.09))
    draw.text((width * 0.06, height * 0.06), f"{scene.get('index', '')}",
              font=number_font, fill=(255, 255, 255))

    text = scene.get("narration", "").strip()
    if text:
        font = None
        if font_path and Path(font_path).exists():
            try:
                font = ImageFont.truetype(font_path, int(height * 0.045))
            except OSError:
                font = None
        if font is None:
            font = ImageFont.load_default(size=int(height * 0.03))
        lines = wrap(text, font, int(width * 0.86), draw)
        y = height * 0.62
        for line in lines:
            try:
                draw.text((width * 0.07, y), line, font=font, fill=(255, 255, 255),
                          direction="rtl")
            except Exception:
                draw.text((width * 0.07, y), line, font=font, fill=(255, 255, 255))
            y += int(height * 0.055)

    img.save(out, "PNG")


def make_diffusers(scenes: list[dict], out_dir: Path, args) -> None:
    try:
        import torch
        from diffusers import FluxPipeline
    except ImportError:
        sys.exit(
            "مش لاقي مكتبات توليد الصور.\n"
            "ثبّت: pip install torch diffusers transformers accelerate safetensors\n"
            "أو استخدم --backend placeholder من غير كارت شاشة."
        )

    device = "cuda" if torch.cuda.is_available() else "cpu"
    if device == "cpu":
        print("تحذير: مفيش كارت شاشة، التوليد على المعالج بطيء جدا.")

    print(f"بحمّل الموديل {args.model} ...", flush=True)
    pipe = FluxPipeline.from_pretrained(
        args.model, torch_dtype=torch.bfloat16 if device == "cuda" else torch.float32
    )
    pipe.to(device)

    for scene in scenes:
        prompt = scene.get("image_prompt") or scene.get("narration", "")
        seed = args.seed + int(scene.get("index", 1))
        generator = torch.Generator(device=device).manual_seed(seed)
        print(f"  صورة {scene.get('index')}: {prompt[:60]}", flush=True)
        image = pipe(
            prompt=prompt,
            width=args.width,
            height=args.height,
            num_inference_steps=args.steps,
            guidance_scale=0.0,
            generator=generator,
            max_sequence_length=256,
        ).images[0]
        image.save(out_dir / f"{int(scene.get('index', 1)):03d}.png")


def main() -> int:
    p = argparse.ArgumentParser(description="صور لكل مشهد")
    p.add_argument("--scenes", required=True, help="ملف scenes.json")
    p.add_argument("--out-dir", required=True, help="مجلد الصور")
    p.add_argument("--backend", default="placeholder", choices=["placeholder", "diffusers"])
    p.add_argument("--width", type=int, default=1080)
    p.add_argument("--height", type=int, default=1920)
    p.add_argument("--steps", type=int, default=4)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--model", default="black-forest-labs/FLUX.1-schnell")
    p.add_argument("--font", default=None, help="ملف خط عربي لصور placeholder")
    args = p.parse_args()

    args.font = find_font(args.font)
    scenes = load_scenes(Path(args.scenes))
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    if args.backend == "diffusers":
        make_diffusers(scenes, out_dir, args)
    else:
        try:
            from PIL import Image  # noqa: F401
        except ImportError:
            sys.exit("مش لاقي Pillow. ثبّته بـ: pip install pillow")
        for scene in scenes:
            out = out_dir / f"{int(scene.get('index', 1)):03d}.png"
            make_placeholder(scene, out, (args.width, args.height), args.font)
            print(f"  {out}", flush=True)

    print(f"تم. {len(scenes)} صورة في {out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
