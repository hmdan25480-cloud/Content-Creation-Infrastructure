#!/usr/bin/env python3
"""يحوّل ملف صوت لنص وملف ترجمة .srt باستخدام faster-whisper.

مثال:
    python Audio/transcribe.py --audio voice.wav --srt subtitles.srt
    python Audio/transcribe.py --audio voice.wav --srt subs.srt --model medium
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path


def stamp(seconds: float) -> str:
    ms = int(round(max(seconds, 0) * 1000))
    hours, ms = divmod(ms, 3_600_000)
    minutes, ms = divmod(ms, 60_000)
    secs, ms = divmod(ms, 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{ms:03d}"


def main() -> int:
    p = argparse.ArgumentParser(description="صوت -> نص + ترجمة")
    p.add_argument("--audio", required=True, help="ملف الصوت")
    p.add_argument("--srt", required=True, help="ملف الترجمة الناتج")
    p.add_argument("--txt", default=None, help="ملف النص (افتراضي: جنب ملف الترجمة)")
    p.add_argument("--model", default="small",
                   help="small أو medium أو large-v3 (أدق وأبطأ)")
    p.add_argument("--language", default="ar", help="لغة الكلام")
    p.add_argument("--device", default="auto", help="auto أو cpu أو cuda")
    args = p.parse_args()

    try:
        from faster_whisper import WhisperModel
    except ImportError:
        sys.exit("مش لاقي faster-whisper. ثبّته بـ: pip install faster-whisper")

    audio = Path(args.audio)
    if not audio.exists():
        sys.exit(f"مش لاقي ملف الصوت: {audio}")

    print(f"بحمّل موديل {args.model} (أول مرة بينزّله، بعد كده بيبقى عندك) ...", flush=True)
    model = WhisperModel(args.model, device=args.device, compute_type="default")

    print("بسمع الصوت وأكتب ...", flush=True)
    segments, info = model.transcribe(
        str(audio), language=args.language, vad_filter=True, beam_size=5
    )

    srt_lines: list[str] = []
    plain: list[str] = []
    count = 0
    for seg in segments:
        text = seg.text.strip()
        if not text:
            continue
        count += 1
        srt_lines.append(
            f"{count}\n{stamp(seg.start)} --> {stamp(seg.end)}\n{text}\n"
        )
        plain.append(text)

    srt = Path(args.srt)
    srt.parent.mkdir(parents=True, exist_ok=True)
    srt.write_text("\n".join(srt_lines), encoding="utf-8")

    txt = Path(args.txt) if args.txt else srt.with_suffix(".txt")
    txt.write_text("\n".join(plain) + "\n", encoding="utf-8")

    print(f"تم. {count} مقطع، اللغة {info.language}.")
    print(f"  {srt}")
    print(f"  {txt}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
