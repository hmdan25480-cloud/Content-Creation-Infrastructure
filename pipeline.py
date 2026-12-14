#!/usr/bin/env python3
"""الخط الكامل: موضوع -> سكربت -> تعليق صوتي -> صور -> فيديو بترجمة.

مثال:
    python pipeline.py --topic "٣ أخطاء في التصوير بالموبايل"
    python pipeline.py --topic "موضوع" --backend diffusers --scenes 8
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def step(title: str) -> None:
    print("\n" + "=" * 60)
    print(title)
    print("=" * 60, flush=True)


def run(cmd: list[str]) -> None:
    print("> " + " ".join(cmd), flush=True)
    subprocess.run(cmd, check=True)


def slugify(text: str) -> str:
    slug = re.sub(r"[^\w\u0600-\u06FF-]+", "-", text.strip())
    return slug.strip("-")[:40] or "project"


def main() -> int:
    p = argparse.ArgumentParser(description="من موضوع لفيديو كامل")
    p.add_argument("--topic", required=True, help="موضوع الفيديو")
    p.add_argument("--out", default=None, help="مجلد المشروع (الافتراضي: projects/<الموضوع>)")
    p.add_argument("--scenes", type=int, default=6, help="عدد المشاهد")
    p.add_argument("--model", default="qwen2.5:7b", help="موديل Ollama")
    p.add_argument("--voice", default=str(ROOT / "voices" / "ar_JO-kareem-medium.onnx"))
    p.add_argument("--backend", default="placeholder", choices=["placeholder", "diffusers"])
    p.add_argument("--font", default=None, help="ملف خط عربي لصور placeholder")
    p.add_argument("--sources", default=None,
                   help="ملف نصي فيه مصادر أو ملاحظات يبني عليها السكربت")
    p.add_argument("--no-subtitles", action="store_true", help="من غير ترجمة")
    p.add_argument("--no-images", action="store_true", help="من غير صور (خلفية سادة)")
    args = p.parse_args()

    out = Path(args.out) if args.out else ROOT / "projects" / slugify(args.topic)
    out.mkdir(parents=True, exist_ok=True)
    py = sys.executable

    step("١) السكربت")
    script_cmd = [py, str(ROOT / "Scripts" / "make_script.py"),
                  "--topic", args.topic, "--out-dir", str(out),
                  "--scenes", str(args.scenes), "--model", args.model]
    if args.sources:
        script_cmd += ["--sources", args.sources]
    run(script_cmd)

    step("٢) التعليق الصوتي")
    run([py, str(ROOT / "Audio" / "make_voiceover.py"),
         "--text-file", str(out / "script.txt"),
         "--out", str(out / "voice.wav"),
         "--voice", args.voice])

    images_dir = out / "images"
    if not args.no_images:
        step("٣) الصور")
        cmd = [py, str(ROOT / "Visuals" / "make_images.py"),
               "--scenes", str(out / "scenes.json"),
               "--out-dir", str(images_dir), "--backend", args.backend]
        if args.font:
            cmd += ["--font", args.font]
        run(cmd)

    step("٤) تركيب الفيديو")
    video = out / "video_no_subs.mp4"
    run([py, str(ROOT / "Video_Automation" / "assemble_video.py"),
         "--images", str(images_dir), "--audio", str(out / "voice.wav"),
         "--out", str(video)])

    final = video
    if not args.no_subtitles:
        step("٥) الترجمة من الصوت")
        run([py, str(ROOT / "Audio" / "transcribe.py"),
             "--audio", str(out / "voice.wav"),
             "--srt", str(out / "subtitles.srt")])
        step("٦) حرق الترجمة على الفيديو")
        final = out / "final.mp4"
        run(["bash", str(ROOT / "Video_Automation" / "burn_subtitles.sh"),
             str(video), str(out / "subtitles.srt"), str(final)])

    print(f"\nخلصت. الفيديو جاهز هنا: {final}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
