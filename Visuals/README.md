# Visuals: الصور

المرحلة دي بتطلع صورة لكل مشهد، وبتشيل خلفية الصور لو محتاج تحط عنصر على خلفية تانية.

## الأدوات

| الأداة | بتعمل إيه | الرخصة | المستودع | التثبيت | التشغيل |
|---|---|---|---|---|---|
| diffusers | تشغيل موديلات توليد الصور بكود بايثون | Apache-2.0 | https://github.com/huggingface/diffusers | سطّب torch الأول من pytorch.org وبعدين `pip install diffusers transformers accelerate safetensors` | `python Visuals/make_images.py --scenes scenes.json --backend diffusers` |
| FLUX.1-schnell | الموديل اللي بيولّد الصور، سريع ورخصته مفتوحة | Apache-2.0 | https://huggingface.co/black-forest-labs/FLUX.1-schnell | بيتنزّل تلقائي أول مرة | جوه السكربت |
| ComfyUI | واجهة رسومية لتوليد الصور من غير كود | GPL-3.0 | https://github.com/Comfy-Org/ComfyUI | من صفحة المستودع | `python main.py` |
| rembg | إزالة خلفية الصورة | MIT | https://github.com/danielgatis/rembg | `pip install rembg onnxruntime` | `python Visuals/remove_background.py --image in.png --out out.png` |
| Pillow | قص، تكبير، كتابة على الصور | MIT-CMU | https://github.com/python-pillow/Pillow | `pip install pillow` | بيشتغل جوه السكربتات |

## قبل ما تبدأ: كارت الشاشة

توليد الصور بالذكاء الاصطناعي محتاج كارت شاشة (GPU) بحوالي ٢٤ جيجا ذاكرة. السكربت بيحمّل FLUX.1-schnell بدقة bf16 من غير تصغير ولا تفريغ للذاكرة، فكارت ٨ جيجا هيقف بـ out of memory. من غير الكارت ده، استخدم الطريقة البسيطة:

```bash
# صور بسيطة فيها كلام المشهد، بتشتغل على أي جهاز
python Visuals/make_images.py --scenes projects/test/scenes.json --out-dir projects/test/images --backend placeholder
```

ودي كويسة كبداية، أو كخلفيات تحط عليها صورك انت.

لو الكلام العربي طلع مربعات فاضية، السكربت ملقاش خط عربي على الجهاز. نزّل خط Cairo أو Amiri من https://fonts.google.com ومرّره: `--font "مسار/الخط.ttf"`.

## توليد صور حقيقية

```bash
# مرة واحدة: نزّل موديل FLUX.1-schnell (رخصته Apache-2.0، حوالي ٢٤ جيجا تحميل)
# محتاج torch متسطّب من pytorch.org بنسخة كارتك

python Visuals/make_images.py --scenes projects/test/scenes.json --out-dir projects/test/images --backend diffusers --width 1080 --height 1920
```

خيارات:

- `--steps 4`: خطوات التوليد (FLUX.1-schnell مصمم على ٤).
- `--seed 42`: نفس الرقم بيدي نفس الصورة، عشان تقدر تعيد نفس النتيجة.
- `--width` و `--height`: مقاس الصورة (١٠٨٠×١٩٢٠ للريلز والشورتس).
- `--model`: موديل تاني من Hugging Face لو عندك واحد.

الصور بتتحفظ بأسماء مرقّمة على ترتيب المشاهد: `001.png`, `002.png` وهكذا، عشان تركيب الفيديو يمشي بالترتيب.

## إزالة الخلفية

```bash
python Visuals/remove_background.py --image in.png --out out.png
python Visuals/remove_background.py --image in.png --out out.png --background "#101820" --size 1080x1920
```

مفيدة لما تحب تحط صورة الشخص أو المنتج على خلفية بلونك أو على صورة تانية.
