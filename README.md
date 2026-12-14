# ورشة صناعة المحتوى

المستودع ده هو الورشة بتاعتك. فيه كل الأدوات اللي بتحوّل فكرة في دماغك لفيديو كامل: كلام مكتوب، بعدين صوت، بعدين صور، وبعدين فيديو جاهز وعليه ترجمة.

كل الأدوات اللي هنا مجانية ومفتوحة المصدر، رخصها MIT أو Apache-2.0 أو GPL، وكلها بتشتغل على جهازك. مفيش اشتراك، ومفيش مفتاح مدفوع، ومفيش خدمة خارجية بتدفع عليها.

## يعني إيه "مستودع" (Repository)؟

المستودع مجلد كبير على GitHub فيه ملفاتك وتاريخ كل تغيير عملته. زي أرشيف للورشة. بتنزّله على جهازك مرة واحدة، وبعد كده بتشتغل عليه عادي.

## المجلدات

| المجلد | المرحلة | الأدوات |
|---|---|---|
| `Scripts` | الفكرة والبحث والسكربت | Ollama + موديل Qwen2.5 |
| `Audio` | التعليق الصوتي، تنظيف الصوت، تحويل الكلام لنص | Piper, DeepFilterNet, FFmpeg, faster-whisper |
| `Visuals` | توليد الصور، إزالة الخلفية، معالجة الصور | ComfyUI أو diffusers + FLUX.1-schnell, rembg, Pillow |
| `Video_Automation` | تركيب الفيديو، الترجمة، حرق الترجمة | FFmpeg, MoviePy |

كل مجلد فيه ملف `README.md` صغير بيشرح أدواته بالأوامر الجاهزة.

## الأدوات واحدة واحدة

### 1. Ollama (بيشغّل موديل ذكاء اصطناعي على جهازك)

- بيعمل إيه: بيشغّل موديلات لغوية على جهازك من غير إنترنت. بيكتب لك أفكار المواضيع والسكربت.
- الرخصة: MIT
- المستودع: https://github.com/ollama/ollama
- التثبيت: نزّل من https://ollama.com/download وبعدين `ollama pull qwen2.5:7b`
- التشغيل: `ollama run qwen2.5:7b`

### 2. Qwen2.5 (الموديل نفسه)

- بيعمل إيه: الموديل اللي بيكتب السكربت. شغال بالعربي كويس.
- الرخصة: Apache-2.0
- المستودع: https://huggingface.co/Qwen/Qwen2.5-7B-Instruct
- التثبيت: بيتم مع أمر `ollama pull qwen2.5:7b` فوق
- التشغيل: بيتشغّل تلقائي لما أي سكربت هنا يكلم Ollama

### 3. Piper (تحويل النص لكلام)

- بيعمل إيه: بيقرأ النص بصوت طبيعي ويسجّله ملف صوت. سريع وخفيف وبشتغل من غير كارت شاشة.
- الرخصة: **GPL-3.0-or-later** (مش MIT)
- المستودع: https://github.com/OHF-Voice/piper1-gpl
- ملاحظة مهمة: المستودع القديم rhasspy/piper اتقفل، والتطوير انتقل للمستودع اللي فوق. الأمر `pip install piper-tts` بقى بينزّل النسخة الجديدة، ورخصتها GPL. استخدامها على جهازك عادي، لكنها مش MIT، ولو يوم من الأيام وزّعت نسخة معدلة منها عليك التزامات GPL.
- الأصوات: https://huggingface.co/rhasspy/piper-voices
- التثبيت: `pip install piper-tts` وبعدين `bash install.sh` بينزّل الصوت العربي
- التشغيل: `python Audio/make_voiceover.py --text-file script.txt --out voice.wav`

### 4. faster-whisper (تحويل الكلام لنص وترجمة)

- بيعمل إيه: بيسمع ملف الصوت ويكتب اللي اتقال، ويطلع ملف ترجمة `.srt` بالتايمنج. ده اللي بيخلي الفيديو عليه ترجمة.
- الرخصة: MIT
- المستودع: https://github.com/SYSTRAN/faster-whisper
- التثبيت: `pip install faster-whisper`
- التشغيل: `python Audio/transcribe.py --audio voice.wav --srt subtitles.srt`

### 5. Whisper (الأصل)

- بيعمل إيه: الموديل الأصلي من OpenAI اللي faster-whisper بيشتغل بيه بس بشكل أسرع.
- الرخصة: MIT
- المستودع: https://github.com/openai/whisper
- التثبيت: مش لازم، faster-whisper بيعمل نفس الشغل
- التشغيل: مش لازم

### 6. DeepFilterNet (تنظيف الصوت)

- بيعمل إيه: بيشيل دوشة الخلفية والتشويش من التسجيل، لو سجلت بصوتك انت.
- الرخصة: MIT أو Apache-2.0 (المستودع فيه الاتنين)
- المستودع: https://github.com/Rikorose/DeepFilterNet
- التثبيت: `pip install deepfilternet`
- التشغيل: `deepFilter input.wav -o cleaned/`

### 7. FFmpeg (كل حاجة في الصوت والفيديو)

- بيعمل إيه: المقص واللزق بتاع الصوت والفيديو. بيوصل الصوت، بيحوّل الصيغ، بيحرق الترجمة على الفيديو.
- الرخصة: LGPL-2.1 أو أحدث (أجزاء معينة GPL)
- المستودع: https://github.com/FFmpeg/FFmpeg
- التثبيت: `sudo apt install ffmpeg` على لينكس، أو `brew install ffmpeg` على ماك، أو من ffmpeg.org على ويندوز
- التشغيل: `ffmpeg -version` للتأكد إنه متسطب

### 8. diffusers + FLUX.1-schnell (توليد الصور)

- بيعمل إيه: بيولّد صور من وصف مكتوب. FLUX.1-schnell سريع ومجاني ورخصته Apache-2.0.
- الرخصة: diffusers: Apache-2.0، FLUX.1-schnell: Apache-2.0
- المستودع: https://github.com/huggingface/diffusers و https://huggingface.co/black-forest-labs/FLUX.1-schnell
- التثبيت: سطّب torch الأول من https://pytorch.org/get-started/locally/ (اختار نسخة كارتك)، وبعدين `pip install diffusers transformers accelerate safetensors`
- التشغيل: `python Visuals/make_images.py --scenes scenes.json --backend diffusers`
- ملاحظة عن الكارت: FLUX.1-schnell موديل ١٢ مليار بارامتر، والسكربت بيحمّله بدقة bf16 من غير أي تصغير أو تفريغ للذاكرة، فمحتاج كارت شاشة بحوالي **٢٤ جيجا ذاكرة**. على كارت ٨ جيجا هيقف بـ out of memory بعد ما يكون حمّل حوالي ٢٤ جيجا أوزان.
- لو مفيش الكارت ده، استخدم `--backend placeholder` وهيطلع صور بسيطة بالكلام عليها بدل الصور المولّدة.

### 9. ComfyUI (بديل بواجهة للموديلات)

- بيعمل إيه: واجهة رسومية بتشغّل موديلات الصور خطوة بخطوة من غير كود.
- الرخصة: GPL-3.0
- المستودع: https://github.com/Comfy-Org/ComfyUI
- التثبيت: من صفحة المستودع (clone + `pip install -r requirements.txt`)
- التشغيل: `python main.py` وبعدين تفتح المتصفح

### 10. rembg (إزالة الخلفية)

- بيعمل إيه: بيشيل خلفية الصورة ويسيب العنصر لوحده، عشان تحطه على خلفية تانية.
- الرخصة: MIT
- المستودع: https://github.com/danielgatis/rembg
- التثبيت: `pip install rembg pillow`
- التشغيل: `python Visuals/remove_background.py --image in.png --out out.png`

### 11. Pillow (معالجة الصور)

- بيعمل إيه: بتقص وتكبّر وتحط كلام على الصور، وبتعمل الصور البديلة لما مفيش GPU.
- الرخصة: MIT-CMU
- المستودع: https://github.com/python-pillow/Pillow
- التثبيت: `pip install pillow`
- التشغيل: بيشتغل جوه سكربتات `Visuals`

### 12. MoviePy (تركيب الفيديو بكود)

- بيعمل إيه: بيركّب الصور مع الصوت ويعمل فيديو، ويضيف حركة زوم بسيطة.
- الرخصة: MIT
- المستودع: https://github.com/Zulko/moviepy
- التثبيت: `pip install "moviepy>=2.0"`
- التشغيل: `python Video_Automation/assemble_video.py --images images/ --audio voice.wav --out video.mp4`

## الخط الكامل من الفكرة للفيديو

الأمر الواحد ده بيعمل كل حاجة لوحده:

```bash
python pipeline.py --topic "أشهر ٣ أخطاء في التصوير بالموبايل"
```

بيعمل مجلد في `projects/` فيه:

1. `script.txt` و `scenes.json`: السكربت مقسوم مشاهد، وكل مشهد معاه وصف الصورة بتاعته.
2. `voice.wav`: التعليق الصوتي.
3. `images/`: صورة لكل مشهد.
4. `subtitles.srt`: الترجمة بالتايمنج.
5. `final.mp4`: الفيديو النهائي وعليه الترجمة محروقة.

ولو عندك مصادر أو ملاحظات عايز الموديل يبني السكربت عليها بدل ما يخترع: `--sources notes.txt`.

ولو عايز كل مرحلة لوحدها:

```bash
# شغّل الأوامر دي من جوه مجلد المستودع
python Scripts/make_script.py --topic "موضوع الفيديو" --out-dir projects/test
python Audio/make_voiceover.py --text-file projects/test/script.txt --out projects/test/voice.wav
python Visuals/make_images.py --scenes projects/test/scenes.json --out-dir projects/test/images
python Video_Automation/assemble_video.py --images projects/test/images --audio projects/test/voice.wav --out projects/test/video.mp4
python Audio/transcribe.py --audio projects/test/voice.wav --srt projects/test/subtitles.srt
bash Video_Automation/burn_subtitles.sh projects/test/video.mp4 projects/test/subtitles.srt projects/test/final.mp4
```

كل خطوة بتاخد مخرجات اللي قبلها. ترتيب assemble_video قبل transcribe زي ما pipeline.py بيعمل بالظبط، والاتنين بيقروا نفس ملف الصوت فمفيش فرق لو عكستهم.

## اللي بتعمله مرة واحدة بس

1. تسطّب Python 3.10 أو أحدث من python.org.
2. تسطّب FFmpeg.
3. تسطّب Ollama وتنزّل الموديل: `ollama pull qwen2.5:7b`.
4. تشغّل `bash install.sh` جوه مجلد المستودع، وهو بيعمل الباقي: بيجهّز بيئة بايثون، بيثبّت المكتبات، بينزّل الصوت العربي، وبيجهّز مجلدات المشاريع.

بعد كده كل فيديو جديد بيبدأ بأمر واحد.

## حاجات لازم تعرفها بصراحة

- **الصور المولّدة محتاجة كارت شاشة كبير.** حوالي ٢٤ جيجا ذاكرة لكارت الشاشة، وحوالي ٢٤ جيجا تحميل لأوزان الموديل أول مرة. لو مش موجود، استخدم `--backend placeholder` وهيطلع كروت مكتوب عليها كلام المشهد، وتقدر تحط مكانها صور من عندك.
- **الصوت العربي المتاح مجاني بس بالفصحى.** صوت `ar_JO-kareem` من Piper واضح ومفهوم، بس نبرته فصحى مش مصرية. لو عايز صوتك انت، سجّل بنفسك ونظّفه بـ DeepFilterNet، والخط بيقبل ملف صوت جاهز.
- **رخصة الصوت العربي مش موثقة، وده مش تفصيلة صغيرة.** ملف `MODEL_CARD` بتاع `ar_JO-kareem` مكتوب فيه عن بيانات التدريب `License: See URL` بس، ومشروح إن البيانات جاية من مستودع على جيت هاب من غير رخصة مكتوبة. مشروع Piper نفسه بيقول إنه مش بيمنح أي رخصة على الأصوات، وإن الأصوات اللي ورقتها مكتوب فيها "See URL" لسه ما اتراجعتش. يعني: متستخدمش الصوت ده في شغل تجاري باسم المكتب قبل ما تتأكد من الرخصة. `install.sh` بينزّل ملف `MODEL_CARD` جنب الصوت في `voices/` عشان يبقى معاك.
- **مفيش بحث أونلاين أوتوماتيك.** عشان مفيش خدمات خارجية، البحث بيبقى إنك تجيب المصادر بنفسك وتلزقها للموديل، وهو يكتب السكربت منها.
- **أول مرة بس محتاج إنترنت**، بس مش كل حاجة بتتحمّل مع `install.sh`. اللي لسه بيتحمّل بعد كده:
  - موديل الترجمة بتاع faster-whisper، أول مرة تعمل ترجمة (تقريبا ٥٠٠ ميجا لموديل small).
  - موديل إزالة الخلفية u2net، أول مرة تستخدم `remove_background.py`.
  - أوزان FLUX، أول مرة تستخدم `--backend diffusers` (حوالي ٢٤ جيجا).
  - موديل Ollama، بأمر `ollama pull qwen2.5:7b`.
  بعد ما الأربعة دول يبقوا على الجهاز، الشغل كله أوفلاين.
- **الموديلات نفسها ليها رخص.** Qwen2.5 و FLUX.1-schnell رخصتهم Apache-2.0 وبتسمح بالاستخدام التجاري. راجع رخصة أي موديل جديد تنزّله قبل ما تستخدمه في شغل مدفوع.

## القواعد اللي ماشية على المستودع

- مفيش كلمات سر ولا مفاتيح ولا توكنات في أي ملف، ومفيش أي مرحلة في الخط محتاجة مفتاح. ملف `.env` متجاهل في `.gitignore` لو حبيت تحط فيه حاجة بنفسك، بس اعرف إن مفيش سكربت هنا بيقراه.
- مفيش أي أمر بيبعت بياناتك لأي مكان. كل حاجة بتشتغل على جهازك.
- **مش كل الأدوات برخص متساوية.** Ollama و faster-whisper و MoviePy و Pillow رخصهم MIT، و Qwen2.5 و FLUX.1-schnell رخصهم Apache-2.0، و FFmpeg تحت LGPL-2.1 أو أحدث. لكن **Piper رخصته GPL-3.0-or-later** مش MIT، وصوت `ar_JO-kareem` رخصته مش موثقة أصلاً (شوف البند فوق). استخدامك للأدوات على جهازك عادي في الحالتين، لكن لو هتوزّع الفيديو أو المستودع على حد، أو هتستخدمه في شغل مدفوع، دي حاجة تستحق مراجعة.

## الرخصة

ملفات المستودع دي تحت رخصة MIT. كل أداة بتستخدمها ليها الرخصة المكتوبة جنبها في الجدول فوق، وخد بالك من التلاتة دول:

- **Piper**: GPL-3.0-or-later، مش MIT.
- **FFmpeg**: LGPL-2.1 أو أحدث، وأجزاء منه GPL حسب نسخة البناء.
- **أصوات Piper**: مفيش رخصة من مشروع Piper على الأصوات نفسها. الرخصة بتيجي من بيانات التدريب، و`ar_JO-kareem` رخصته مكتوبة "See URL" بس. متبنيش شغل تجاري عليه قبل ما تحلها.

النسخ المثبتة من المكتبات موجودة في `requirements.txt` و `requirements-optional.txt`.
