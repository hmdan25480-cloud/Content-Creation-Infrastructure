#!/usr/bin/env python3
"""يركّب صور مع تعليق صوتي في فيديو واحد.

مثال:
    python Video_Automation/assemble_video.py --images projects/test/images --audio projects/test/voice.wav --out projects/test/video.mp4
    python Video_Automation/assemble_video.py --images images --audio voice.wav --out video.mp4 --size 1920x1080 --zoom
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

IMAGE_EXT = {".png", ".jpg", ".jpeg", ".webp", ".bmp"}


def main() -> int:
    p = argparse.ArgumentParser(description="صور + صوت = فيديو")
    p.add_argument("--images", required=True, help="مجلد الصور (بترتيب الأسماء)")
    p.add_argument("--audio", required=True, help="ملف الصوت")
    p.add_argument("--out", required=True, help="ملف الفيديو الناتج")
    p.add_argument("--size", default="1080x1920", help="مقاس الفيديو زي 1080x1920")
    p.add_argument("--fps", type=int, default=30)
    p.add_argument("--zoom", action="store_true", help="زوم بطيء على كل صورة")
    p.add_argument("--image-duration", type=float, default=None,
                   help="مدة ثابتة لكل صورة بالثواني")
    args = p.parse_args()

    try:
        from moviepy import AudioFileClip, ColorClip, CompositeVideoClip, ImageClip, concatenate_videoclips
    except ImportError:
        sys.exit('مش لاقي MoviePy. ثبّته بـ: pip install "moviepy>=2.0"')

    width, height = (int(v) for v in args.size.lower().split("x"))
    audio_path = Path(args.audio)
    if not audio_path.exists():
        sys.exit(f"مش لاقي ملف الصوت: {audio_path}")

    audio = AudioFileClip(str(audio_path))
    total = audio.duration

    images_dir = Path(args.images)
    files = sorted(
        f for f in images_dir.glob("*") if f.suffix.lower() in IMAGE_EXT
    ) if images_dir.exists() else []

    if files:
        per_image = args.image_duration or max(total / len(files), 1.0)
        clips = []
        for path in files:
            clip = ImageClip(str(path)).with_duration(per_image)
            scale = max(width / clip.w, height / clip.h)
            clip = clip.resized(scale)
            clip = clip.cropped(
                x_center=clip.w / 2, y_center=clip.h / 2, width=width, height=height
            )
            if args.zoom:
                try:
                    from moviepy import vfx
                    clip = clip.with_effects([vfx.Resize(lambda t: 1 + 0.02 * t)])
                    clip = clip.with_position("center").with_duration(per_image)
                    base = ColorClip((width, height), color=(0, 0, 0)).with_duration(per_image)
                    clip = CompositeVideoClip([base, clip])
                except Exception as exc:  # noqa: BLE001
                    print(f"تحذير: الزوم مش شغال على النسخة دي ({exc}). كمّلت من غيره.")
            clips.append(clip)
        video = concatenate_videoclips(clips, method="compose")
    else:
        print("مفيش صور في المجلد، بطلع فيديو بخلفية سادة.")
        video = ColorClip((width, height), color=(15, 20, 28)).with_duration(total)

    if video.duration > total:
        video = video.subclipped(0, total)
    video = video.with_audio(audio)

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    print(f"بصدّر الفيديو ({total:.1f} ثانية) ...", flush=True)
    video.write_videofile(
        str(out),
        fps=args.fps,
        codec="libx264",
        audio_codec="aac",
        preset="medium",
        threads=4,
    )
    print(f"تم. {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
