#!/usr/bin/env bash
# يحرق ملف الترجمة على الفيديو.
# الاستخدام: bash Video_Automation/burn_subtitles.sh <الفيديو> <الترجمة.srt> <الناتج.mp4> [اسم الخط]
set -euo pipefail

if [ "$#" -lt 3 ]; then
  echo "الاستخدام: bash burn_subtitles.sh video.mp4 subtitles.srt final.mp4 [Cairo]"
  exit 1
fi

VIDEO="$1"
SRT="$2"
OUT="$3"
FONT="${4:-Cairo}"

for f in "$VIDEO" "$SRT"; do
  if [ ! -f "$f" ]; then
    echo "مش لاقي الملف: $f"
    exit 1
  fi
done

if ! command -v ffmpeg >/dev/null 2>&1; then
  echo "محتاج ffmpeg: sudo apt install ffmpeg (أو brew install ffmpeg)"
  exit 1
fi

# لو الخط المطلوب مش متسطّب، بندوّر على أي خط عربي موجود
if command -v fc-match >/dev/null 2>&1; then
  MATCHED="$(fc-match -f '%{family}' "$FONT" 2>/dev/null | cut -d, -f1)"
  if [ "$MATCHED" != "$FONT" ]; then
    ARABIC_FONT="$(fc-list : family 2>/dev/null | awk 'tolower($0) ~ /arabic|amiri|cairo/ && !found {print; found=1}' | cut -d, -f1 || true)"
    if [ -n "${ARABIC_FONT:-}" ]; then
      echo "الخط $FONT مش متسطّب على الجهاز، هستخدم $ARABIC_FONT."
      FONT="$ARABIC_FONT"
    else
      echo "تحذير: مفيش خط عربي متسطّب، الترجمة ممكن تطلع مربعات. نزّل Cairo من fonts.google.com."
    fi
  fi
fi

# تنسيق الترجمة: خط عربي، حدود سودا، في النص تحت
STYLE="FontName=${FONT},FontSize=20,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,BorderStyle=1,Outline=2,Shadow=0,Alignment=2,MarginV=70"

echo "بحرق الترجمة على الفيديو ..."
ffmpeg -y -hide_banner -loglevel warning \
  -i "$VIDEO" \
  -vf "subtitles=${SRT}:force_style='${STYLE}'" \
  -c:v libx264 -preset medium -crf 20 -pix_fmt yuv420p \
  -c:a aac -b:a 192k \
  "$OUT"

echo "تم. الفيديو النهائي: $OUT"
