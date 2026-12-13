#!/usr/bin/env bash
# تثبيت كل حاجة مرة واحدة. شغّله من جوه مجلد المستودع:  bash install.sh
set -uo pipefail

echo "== ١) بايثون =="
if ! command -v python3 >/dev/null 2>&1; then
  echo "محتاج تسطّب Python 3.10 أو أحدث من python.org الأول."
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
echo "== ٤) المكتبات =="
pip install piper-tts faster-whisper "moviepy>=2.0" pillow || { echo "فشل تثبيت المكتبات الأساسية."; exit 1; }

echo
echo "-- مكتبات اختيارية (مش هتوقف التثبيت لو فشلت) --"
pip install diffusers transformers accelerate safetensors || echo "تحذير: مكتبات توليد الصور مش اتسطبت. الخط هيشتغل بـ --backend placeholder."
pip install rembg onnxruntime || echo "تحذير: rembg مش اتسطبت، إزالة الخلفية مش هتشتغل."
pip install deepfilternet || echo "تحذير: DeepFilterNet مش اتسطبت، تنظيف الصوت مش هتشتغل."

echo
echo "== ٥) الصوت العربي =="
mkdir -p voices
BASE="https://huggingface.co/rhasspy/piper-voices/resolve/main/ar/ar_JO/kareem/medium"
if [ ! -f voices/ar_JO-kareem-medium.onnx ]; then
  if command -v curl >/dev/null 2>&1; then
    curl -L "$BASE/ar_JO-kareem-medium.onnx" -o voices/ar_JO-kareem-medium.onnx
    curl -L "$BASE/ar_JO-kareem-medium.onnx.json" -o voices/ar_JO-kareem-medium.onnx.json
  else
    echo "محتاج curl أو تنزّل الصوت بنفسك من: https://huggingface.co/rhasspy/piper-voices"
  fi
else
  echo "الصوت موجود بالفعل."
fi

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
