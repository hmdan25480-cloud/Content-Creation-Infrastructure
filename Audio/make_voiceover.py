#!/usr/bin/env python3
"""يحوّل ملف نص لتعليق صوتي واحد باستخدام Piper، وبعدين يظبط مستوى الصوت.

مثال:
    python Audio/make_voiceover.py --text-file script.txt --out voice.wav
    python Audio/make_voiceover.py --text-file script.txt --out voice.wav --speed 0.95
"""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

MAX_CHARS = 240
SENTENCE_END = re.compile(r"(?<=[.!?؟।])\s+|\n+")


def split_text(text: str) -> list[str]:
    """يقسّم النص لمقاطع قصيرة، لأن Piper بيقرأ أحسن في مقاطع."""
    parts: list[str] = []
    for piece in SENTENCE_END.split(text.strip()):
        piece = " ".join(piece.split())
        if not piece:
            continue
        while len(piece) > MAX_CHARS:
            cut = piece.rfind(" ", 0, MAX_CHARS)
            cut = cut if cut > 40 else MAX_CHARS
            parts.append(piece[:cut].strip())
            piece = piece[cut:].strip()
        if piece:
            parts.append(piece)
    return parts


def need(binary: str, hint: str) -> None:
    if shutil.which(binary) is None:
        sys.exit(f"مش لاقي الأمر {binary}.\n{hint}")


def main() -> int:
    p = argparse.ArgumentParser(description="نص -> تعليق صوتي")
    p.add_argument("--text-file", required=True, help="ملف النص")
    p.add_argument("--out", required=True, help="ملف الصوت الناتج (wav)")
    p.add_argument("--voice", default="voices/ar_JO-kareem-medium.onnx",
                   help="ملف الصوت بتاع Piper")
    p.add_argument("--speed", type=float, default=1.0,
                   help="١.٠ عادي. الرقم ده مدة النطق: 0.9 أسرع، 1.1 أبطأ")
    p.add_argument("--keep-chunks", action="store_true", help="يسيب مقاطع الجمل")
    args = p.parse_args()

    need("piper", "ثبّته بـ: pip install piper-tts")
    need("ffmpeg", "ثبّته: sudo apt install ffmpeg (أو brew install ffmpeg)")

    text = Path(args.text_file).read_text(encoding="utf-8")
    chunks = split_text(text)
    if not chunks:
        sys.exit("ملف النص فاضي.")

    voice = Path(args.voice)
    if not voice.exists():
        sys.exit(f"مش لاقي ملف الصوت: {voice}\nشغّل bash install.sh بينزّله، أو مرّر --voice بمسار صوت عندك.")

    # مسار مطلق ضروري: ffmpeg بيقرا ملف اللستة وبيحل المسارات اللي جواه
    # بالنسبة لمجلد اللستة نفسها، فالمسار النسبي بيتضاعف ومش بيتلاقى.
    out = Path(args.out).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    work = out.parent / "audio_chunks"
    work.mkdir(exist_ok=True)

    print(f"بسجّل {len(chunks)} مقطع بصوت {voice.name} ...", flush=True)
    wavs: list[Path] = []
    for i, chunk in enumerate(chunks, start=1):
        wav = work / f"{i:04d}.wav"
        cmd = ["piper", "-m", str(voice), "-f", str(wav)]
        if args.speed != 1.0:
            cmd += ["--length_scale", str(args.speed)]
        subprocess.run(cmd, input=chunk.encode("utf-8"), check=True)
        wavs.append(wav)

    listing = work / "list.txt"
    listing.write_text(
        "\n".join(f"file '{w.as_posix()}'" for w in wavs) + "\n", encoding="utf-8"
    )

    joined = work / "joined.wav"
    subprocess.run(
        ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
         "-f", "concat", "-safe", "0", "-i", str(listing), "-c", "copy", str(joined)],
        check=True,
    )

    subprocess.run(
        ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(joined),
         "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "1", str(out)],
        check=True,
    )

    if not args.keep_chunks:
        for w in wavs + [listing, joined]:
            Path(w).unlink(missing_ok=True)
        try:
            work.rmdir()
        except OSError:
            pass

    size_mb = out.stat().st_size / (1024 * 1024)
    print(f"تم. الصوت: {out} ({size_mb:.1f} ميجا)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
