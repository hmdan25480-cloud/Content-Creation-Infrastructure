# Video_Automation: الفيديو

المرحلة الأخيرة: بنركّب الصور مع الصوت في فيديو، وبنحرق الترجمة عليه.

## الأدوات

| الأداة | بتعمل إيه | الرخصة | المستودع | التثبيت | التشغيل |
|---|---|---|---|---|---|
| FFmpeg | تركيب وتحويل وحرق ترجمة | LGPL-2.1 أو أحدث | https://github.com/FFmpeg/FFmpeg | `sudo apt install ffmpeg` أو `brew install ffmpeg` | `bash Video_Automation/burn_subtitles.sh video.mp4 subs.srt final.mp4` |
| MoviePy | تركيب الفيديو بكود بايثون | MIT | https://github.com/Zulko/moviepy | `pip install "moviepy>=2.0"` | `python Video_Automation/assemble_video.py --images images --audio voice.wav --out video.mp4` |
| faster-whisper | عمل ملف الترجمة من الصوت | MIT | https://github.com/SYSTRAN/faster-whisper | `pip install faster-whisper` | `python Audio/transcribe.py --audio voice.wav --srt subs.srt` |

## تركيب الفيديو

```bash
python Video_Automation/assemble_video.py --images projects/test/images --audio projects/test/voice.wav --out projects/test/video.mp4
```

بيركّب كل صورة معاها مدة متساوية من الصوت، وبيطلع فيديو MP4 جاهز.

خيارات:

- `--size 1080x1920`: مقاس الفيديو (افتراضي). استخدم `1920x1080` لو الفيديو أفقي.
- `--fps 30`: عدد الإطارات في الثانية.
- `--zoom`: حركة زوم بطيئة على كل صورة.
- `--image-duration 4`: مدة ثابتة لكل صورة بالثواني، بدل التقسيم على طول الصوت.

## حرق الترجمة

```bash
bash Video_Automation/burn_subtitles.sh projects/test/video.mp4 projects/test/subtitles.srt projects/test/final.mp4
```

الترجمة بتتحرق على الفيديو يعني بتتشال منه للأبد، فالفيديو بيطلع شغال على أي مشغّل ومن غير ملف ترجمة لوحده.

## خط عربي للترجمة

عشان الترجمة العربية تطلع صح ومتقطّعة، لازم يكون على الجهاز خط عربي:

1. نزّل خط Cairo أو Amiri من https://fonts.google.com
2. حطّ ملف الخط في مجلد `~/.fonts` (اعمله لو مش موجود).
3. نفّذ `fc-cache -f`.
4. لو اسم الخط مختلف، مرّره كوسيط رابع: `bash Video_Automation/burn_subtitles.sh video.mp4 subs.srt final.mp4 "Cairo"`.

على ماك مفيش أداة `fc-match`، فالسكربت مش هيقدر يتأكد من الخط ولا يدوّر على بديل، وهيطبع تحذير. ساعتها مرّر اسم خط عربي متسطّب عندك بنفسك كوسيط رابع، زي `Geeza` أو اسم الخط اللي نزّلته.

لو الترجمة طلعت مربعات فاضية، يعني الخط مش متسطّب أو الاسم غلط.

## نصيحة

حرق الترجمة آخر خطوة دايما، عشان لو عدّلت الصوت أو الترجمة متعملش الفيديو من الأول.
