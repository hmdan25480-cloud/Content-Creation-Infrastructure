#!/usr/bin/env bash
# تثبيت كل حاجة مرة واحدة. شغّله من جوه مجلد المستودع:  bash install.sh
set -uo pipefail

echo "== ١) بايثون =="
if ! command -v python3 >/dev/null 2>&1; then
  echo "محتاج تسطّب Python 3.10 أو أحدث من python.org الأول."
  exit 1
fi
if ! python3 -c 'import sys; raise SystemExit(0 if sys.version_info >= (3, 10) else 1)'; then
  echo "النسخة اللي عندك قديمة: $(python3 -V 2>&1)"
  echo "المستودع محتاج Python 3.10 أو أحدث. نزّلها من python.org."
  exit 1
fi
python3 --version

echo
echo "== ٢) ffmpeg =="
if ! command -v ffmpeg >/dev/null 2>&1; then
  echo "محتاج تسطّب ffmpeg الأول:"
  echo "  لينكس:  sudo apt install ffmpeg"
  echo "  ماك:    brew install ffmpeg"
  echo "  ويندوز: نزّله من ffmpeg.org وحطه في PATH"
  exit 1
fi
ffmpeg -version | head -1

echo
echo "== ٣) بيئة بايثون =="
python3 -m venv .venv || { echo "مش قدرت أعمل البيئة. جرب: sudo apt install python3-venv"; exit 1; }
# shellcheck disable=SC1091
. .venv/bin/activate
python -m pip install --upgrade pip

echo
echo "== ٤) المكتبات الأساسية =="
echo "   النسخ دي مثبتة في requirements.txt"
pip install -r requirements.txt || { echo "فشل تثبيت المكتبات الأساسية."; exit 1; }

echo
echo "-- مكتبات اختيارية (مش هتوقف التثبيت لو فشلت) --"
echo "   تحذير: DeepFilterNet بيسحب PyTorch كامل، يعني حوالي ٢ جيجا تحميل."
echo "   لو مش عايزه، اوقف التثبيت دلوقتي وسطّب اللي محتاجه بس من requirements-optional.txt."
pip install rembg onnxruntime || echo "تحذير: rembg مش اتسطبت، إزالة الخلفية مش هتشتغل."
pip install deepfilternet || echo "تحذير: DeepFilterNet مش اتسطبت، تنظيف الصوت مش هتشتغل."

echo
echo "   توليد الصور مش بيتسطّب لوحده، لأنه محتاج كارت شاشة بحوالي ٢٤ جيجا ذاكرة"
echo "   وبيحمّل أوزان الموديل حوالي ٢٤ جيجا أول مرة. لو عندك الكارت ده:"
echo "     1) سطّب torch من https://pytorch.org/get-started/locally/ (اختار نسخة كارتك)"
echo "     2) pip install diffusers transformers accelerate safetensors"
echo "   من غير كده استخدم --backend placeholder وهيطلع صور بسيطة بالكلام عليها."

echo
echo "== ٥) الصوت العربي =="
mkdir -p voices
BASE="https://huggingface.co/rhasspy/piper-voices/resolve/main/ar/ar_JO/kareem/medium"
size_of() { wc -c < "$1" 2>/dev/null | tr -d ' '; }

fetch() {  # fetch <اسم الملف> <الحد الأدنى للحجم بالبايت>
  local name="$1" min="$2" tmp="voices/.$1.part"
  if [ -f "voices/$name" ] && [ "$(size_of "voices/$name")" -ge "$min" ]; then
    echo "  $name موجود وسليم."
    return 0
  fi
  if [ -f "voices/$name" ]; then
    echo "  $name الموجود ناقص أو تالف، هعيد تنزيله."
  fi
  if ! command -v curl >/dev/null 2>&1; then
    echo "  محتاج curl لتنزيل $name، أو نزّله بنفسك من:"
    echo "  https://huggingface.co/rhasspy/piper-voices/tree/main/ar/ar_JO/kareem/medium"
    return 1
  fi
  if ! curl -fL --retry 3 --max-time 600 "$BASE/$name" -o "$tmp"; then
    rm -f "$tmp"
    echo "  فشل تنزيل $name."
    return 1
  fi
  if [ "$(size_of "$tmp")" -lt "$min" ]; then
    rm -f "$tmp"
    echo "  الملف اللي نزل حجمه مش متوقع، مسحته."
    return 1
  fi
  mv "$tmp" "voices/$name"
  echo "  نزل $name."
}

fetch ar_JO-kareem-medium.onnx 20000000
fetch ar_JO-kareem-medium.onnx.json 500
fetch MODEL_CARD 200

echo
echo "   رخصة الصوت: ملف MODEL_CARD اللي نزل جنبه في voices/ هو المصدر الوحيد"
echo "   لرخصة الصوت ده، ومكتوب فيه License: See URL، يعني الرخصة مش موثقة."
echo "   متستخدمش الصوت ده في شغل تجاري باسم المكتب قبل ما تتأكد من الرخصة."

echo
echo "== ٦) مجلدات المشاريع =="
mkdir -p projects

echo
echo "خلصنا التثبيت. فاضل خطوتين:"
echo "  1) سطّب Ollama من https://ollama.com/download"
echo "  2) ollama pull qwen2.5:7b"
echo
echo "وبعد كده كل فيديو جديد:"
echo "  . .venv/bin/activate"
echo "  python pipeline.py --topic \"موضوع الفيديو\""
echo
echo "حاجات لسه بتتحمل من الإنترنت أول مرة بس:"
echo "  - موديل الترجمة بتاع faster-whisper (بيتحمل أول مرة تعمل ترجمة، تقريبا ٥٠٠ ميجا)"
echo "  - موديل إزالة الخلفية u2net (أول مرة تستخدم remove_background.py)"
echo "  - أوزان FLUX (أول مرة تستخدم --backend diffusers، حوالي ٢٤ جيجا)"
