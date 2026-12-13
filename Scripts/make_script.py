#!/usr/bin/env python3
"""يكتب سكربت فيديو من موضوع، ويقسمه مشاهد مع وصف صورة لكل مشهد.

بيشتغل مع Ollama اللي شغال على جهازك.

مثال:
    python Scripts/make_script.py --topic "٣ أخطاء في التصوير بالموبايل" --out-dir projects/test
    python Scripts/make_script.py --topic "موضوع" --sources notes.txt --scenes 8
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

OLLAMA_URL = "http://127.0.0.1:11434/api/generate"

PROMPT = """انت كاتب سكربتات فيديو قصيرة بالعربي المصري البسيط.

الموضوع: {topic}

{sources_block}
اكتب سكربت فيديو عن الموضوع ده في {scenes} مشاهد.
قواعد:
- كل مشهد من جملتين لثلاث جمل قصيرة، بالعامية المصرية، سهلة ومباشرة.
- ابدأ في الموضوع على طول، من غير مقدمات ولا خاتمة طويلة.
- كل مشهد معاه وصف صورة بالإنجليزي يوصف المشهد نفسه.

رجّع JSON بس، من غير أي كلام قبله أو بعده، بالشكل ده:
{{"title": "عنوان قصير", "scenes": [{{"narration": "الكلام اللي هيتقال", "image_prompt": "english image description"}}]}}
"""


def call_ollama(model: str, prompt: str, temperature: float) -> str:
    payload = json.dumps({
        "model": model,
        "prompt": prompt,
        "stream": False,
        "format": "json",
        "options": {"temperature": temperature},
    }).encode("utf-8")
    req = urllib.request.Request(
        OLLAMA_URL, data=payload, headers={"Content-Type": "application/json"}
    )
    try:
        with urllib.request.urlopen(req, timeout=600) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.URLError as exc:
        sys.exit(
            "مش لاقي Ollama شغال على جهازك.\n"
            "١) سطّبه من https://ollama.com/download\n"
            "٢) شغّله، وبعدين نفّذ: ollama pull qwen2.5:7b\n"
            f"(التفاصيل: {exc})"
        )
    return data.get("response", "")


def extract_json(text: str) -> dict:
    text = text.strip()
    text = re.sub(r"^```(?:json)?|```$", "", text, flags=re.MULTILINE).strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    start, end = text.find("{"), text.rfind("}")
    if start != -1 and end > start:
        try:
            return json.loads(text[start:end + 1])
        except json.JSONDecodeError:
            pass
    sys.exit("الموديل رجّع كلام مش JSON. جرّب تشغّله تاني أو تستخدم موديل أكبر (--model qwen2.5:14b).")


def main() -> int:
    p = argparse.ArgumentParser(description="كتابة سكربت فيديو من موضوع")
    p.add_argument("--topic", required=True, help="موضوع الفيديو")
    p.add_argument("--out-dir", required=True, help="مجلد المشروع")
    p.add_argument("--scenes", type=int, default=6, help="عدد المشاهد")
    p.add_argument("--model", default="qwen2.5:7b", help="موديل Ollama")
    p.add_argument("--temperature", type=float, default=0.7)
    p.add_argument("--sources", default=None, help="ملف نصي فيه مصادر أو ملاحظات تبني عليها")
    args = p.parse_args()

    sources_block = ""
    if args.sources:
        sources = Path(args.sources).read_text(encoding="utf-8")
        sources_block = f"اعتمد على المعلومات دي وامشِ عليها:\n{sources}\n"

    prompt = PROMPT.format(topic=args.topic, scenes=args.scenes, sources_block=sources_block)
    print(f"بكتب السكربت بموديل {args.model} ...", flush=True)
    raw = call_ollama(args.model, prompt, args.temperature)
    data = extract_json(raw)

    scenes = data.get("scenes") or []
    if not scenes:
        sys.exit("الموديل رجّع مشاهد فاضية. جرّب موضوع أوضح أو عدد مشاهد أقل.")

    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)

    clean = []
    for i, scene in enumerate(scenes, start=1):
        narration = str(scene.get("narration", "")).strip()
        if not narration:
            continue
        clean.append({
            "index": len(clean) + 1,
            "narration": narration,
            "image_prompt": str(scene.get("image_prompt", args.topic)).strip(),
        })

    script = "\n\n".join(s["narration"] for s in clean) + "\n"
    (out / "script.txt").write_text(script, encoding="utf-8")
    (out / "scenes.json").write_text(
        json.dumps({"title": data.get("title", args.topic), "scenes": clean},
                   ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    print(f"تم. {len(clean)} مشهد.")
    print(f"  {out / 'script.txt'}")
    print(f"  {out / 'scenes.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
