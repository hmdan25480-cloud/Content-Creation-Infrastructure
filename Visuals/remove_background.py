#!/usr/bin/env python3
"""يشيل خلفية صورة، ويحطها على خلفية لون أو مقاس تاني.

مثال:
    python Visuals/remove_background.py --image in.png --out out.png
    python Visuals/remove_background.py --image in.png --out out.png --background "#101820" --size 1080x1920
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path


def main() -> int:
    p = argparse.ArgumentParser(description="إزالة خلفية صورة")
    p.add_argument("--image", required=True, help="الصورة الأصلية")
    p.add_argument("--out", required=True, help="الصورة الناتجة")
    p.add_argument("--background", default=None,
                   help="لون الخلفية الجديدة زي #101820 (من غيرها بتطلع شفافة)")
    p.add_argument("--size", default=None, help="مقاس نهائي زي 1080x1920")
    p.add_argument("--model", default="u2net", help="موديل rembg (u2net أو isnet-general-use)")
    args = p.parse_args()

    try:
        from rembg import remove, new_session
        from PIL import Image
    except ImportError:
        sys.exit("مش لاقي rembg. ثبّته بـ: pip install rembg onnxruntime pillow")

    src = Path(args.image)
    if not src.exists():
        sys.exit(f"مش لاقي الصورة: {src}")

    print("بشيل الخلفية ...", flush=True)
    session = new_session(args.model)
    cut = remove(Image.open(src).convert("RGBA"), session=session)

    if args.background:
        color = args.background.lstrip("#")
        rgb = tuple(int(color[i:i + 2], 16) for i in (0, 2, 4))
        canvas = Image.new("RGBA", cut.size, rgb + (255,))
        canvas.alpha_composite(cut)
        cut = canvas

    if args.size:
        width, height = (int(v) for v in args.size.lower().split("x"))
        cut.thumbnail((width, height))
        canvas = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        if args.background:
            color = args.background.lstrip("#")
            rgb = tuple(int(color[i:i + 2], 16) for i in (0, 2, 4))
            canvas = Image.new("RGBA", (width, height), rgb + (255,))
        canvas.alpha_composite(
            cut, ((width - cut.width) // 2, (height - cut.height) // 2)
        )
        cut = canvas

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    cut.save(out)
    print(f"تم. {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
