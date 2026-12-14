# Audio: الصوت

المرحلة دي بتاخد الكلام المكتوب وتحوّله لصوت، بتنضّف التسجيل لو سجلت بصوتك، وبتحوّل الصوت لنص عشان الترجمة.

## الأدوات

| الأداة | بتعمل إيه | الرخصة | المستودع | التثبيت | التشغيل |
|---|---|---|---|---|---|
| Piper | تحويل النص لكلام، سريع وخفيف | **GPL-3.0-or-later** | https://github.com/OHF-Voice/piper1-gpl | `pip install piper-tts` | `python Audio/make_voiceover.py --text-file script.txt --out voice.wav` |
| faster-whisper | تحويل الكلام لنص + ملف ترجمة | MIT | https://github.com/SYSTRAN/faster-whisper | `pip install faster-whisper` | `python Audio/transcribe.py --audio voice.wav --srt subtitles.srt` |
| Whisper | الموديل الأصلي اللي faster-whisper مبني عليه | MIT | https://github.com/openai/whisper | مش لازم | مش لازم |
| DeepFilterNet | إزالة دوشة الخلفية من التسجيل | MIT أو Apache-2.0 | https://github.com/Rikorose/DeepFilterNet | `pip install deepfilternet` (بيسحب PyTorch، حوالي ٢ جيجا) | `deepFilter in.wav -o cleaned/` |
| FFmpeg | توصيل المقاطع وظبط مستوى الصوت | LGPL-2.1 أو أحدث | https://github.com/FFmpeg/FFmpeg | `sudo apt install ffmpeg` | `ffmpeg -version` |

## الأصوات

الصوت العربي المتاح مجانا اسمه `ar_JO-kareem-medium` وبيتنزّل مع `bash install.sh` في مجلد `voices/`.
كل الأصوات هنا: https://huggingface.co/rhasspy/piper-voices

رخصة الصوت: ملف `MODEL_CARD` اللي بيتنزّل جنب الصوت هو المصدر الوحيد لرخصته، ومكتوب فيه `License: See URL`، يعني الرخصة مش موثقة. مشروع Piper نفسه بيقول إنه مش بيمنح أي رخصة على الأصوات. متستخدمش الصوت ده في شغل تجاري باسم المكتب قبل ما تحل النقطة دي.

## التعليق الصوتي

شغّل الأوامر دي من جوه مجلد المستودع، لأن ملف الصوت الافتراضي بيتلقى في `voices/` بالنسبة لمكان التشغيل.

```bash
python Audio/make_voiceover.py --text-file projects/test/script.txt --out projects/test/voice.wav
```

السكربت بيقسّم النص جمل، بيسجّل كل جملة لوحدها، بيوصّلهم، وبعدين بيظبط مستوى الصوت على مستوى مناسب للنشر.

خيارات:

- `--voice voices/ar_JO-kareem-medium.onnx`: صوت تاني.
- `--speed 0.9`: أسرع. الرقم ده بيتضرب في مدة النطق، فـ 0.9 بيقصّر المدة (كلام أسرع) و 1.1 بيطوّلها (كلام أبطأ). 1.0 عادي. اتقاس على نفس النص: 0.9 طلّع ١٥.٣ ثانية، 1.0 طلّع ١٦.٤، 1.1 طلّع ١٧.٨.
- `--keep-chunks`: يسيب مقاطع الجمل لو عايز تعدّل واحدة.

## لو سجلت بصوتك انت

```bash
deepFilter my_recording.wav -o cleaned/
ffmpeg -y -i cleaned/my_recording.wav -af loudnorm=I=-16:TP=-1.5:LRA=11 -ar 48000 -ac 1 voice.wav
```

ودي أحسن طريقة لو عايز نبرة مصرية طبيعية، لأن الصوت المجاني المتاح فصحى.

## الترجمة

```bash
python Audio/transcribe.py --audio projects/test/voice.wav --srt projects/test/subtitles.srt
```

بيطلع `subtitles.srt` جاهز للحرق على الفيديو، ومعاه `subtitles.txt` بالنص لو حبيت تراجعه.

- `--model small`: أسرع ودقة أقل. `medium` أدق وأبطأ. `large-v3` الأدق.
- `--language ar`: اللغة العربية (افتراضي).
