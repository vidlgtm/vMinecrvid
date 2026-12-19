# vMinecrvid · استوديو أفلام المكعّبات

[افتح دفتر الإنتاج في Colab](https://colab.research.google.com/github/vidlgtm/vMinecrvid/blob/main/Render.ipynb) · [السيناريو الجاهز](story.json) · [إعدادات الاتجاه](settings.json) · [سجل البناء والاستئناف](JOURNAL.md)

مصنع مشاهد مكعّبة أصلية، لا يستعمل صورًا ثابتة ولا ملفات لعبة. المهمة النصية منفصلة عن الرندر: يملأ النموذج القصة، ويولّد المحرك الهندسة وحركة المفاصل والكاميرا والظلال والصوت. هذه قوالب محدودة وليست نظامًا يفهم أي وصف بصري حر. النموذج الذي يكتب نصًا ضعيفًا لن يصلح المحرك قصته تلقائيًا.

## المسار الأسرع من مستودع GitHub

1. للاختبار الأول لا تغيّر شيئًا. للمشاريع الجديدة أعطِ النموذج [AGENTS.md](AGENTS.md) و[قاموس الاختيارات](public/catalog.json) و[القالب](story.json). التعليمات المقترحة: **«اطلب مني السكريبت فقط، ثم التزم بـ AGENTS.md. املأ story.json وحده واحفظه في main. لا تختبر ولا ترندر. أخبرني بتشغيل الخلايا.»** هذه تعليمات للنموذج وليست منعًا أمنيًا؛ امنحه صلاحية محدودة إن كانت أداتك تدعمها. النموذج النصي دون صلاحية مستودع يرجع JSON تنسخه بنفسك. لا تضع نصوصًا سرية في مستودع عام.
2. غيّر بنفسك [settings.json](settings.json) واحفظه في `main`: `orientation` = `landscape` للأفقي 16:9 أو `portrait` للعمودي 9:16. `height` طول الضلع القصير 720 أو 1080، و`fps` يساوي 24 أو 30. الافتراضي أفقي 1920×1080 بمعدل 30. ابدأ بـ720 و24 للمشاريع الكبيرة. تكيّف الكاميرا مسافتها في الوضع العمودي لكن قد تخرج أطراف السلاح من الكادر.
3. افتح رابط الدفتر أعلاه واختر **Runtime → Change runtime type → T4 GPU** ثم **Run all**. الخلية الأولى تفحص البطاقة وتنسخ آخر `main`، الثانية تثبّت Python 3.11 والحزم المعزولة وتجمع نواة CUDA، والثالثة تحمّل أوزان الصوت وترندر وتدمج وتبدأ تنزيل `movie.mp4`. لا يحتاج مستودع GitHub العام إلى رمز وصول. اقرأ الخلايا وافحص مصدر الفرع قبل التشغيل.
4. إذا منع المتصفح التنزيل، افتح Files في Colab ثم مجلد المشروع المطبوع في الخلية الأولى وحمّل `movie.mp4`. إذا توقفت الخلية الأخيرة أعد تشغيل **الأخيرة فقط** داخل الجلسة نفسها لإعادة استخدام ملفات `renders/`. لا تعد تشغيل الخلية الأولى لأنها تنشئ مجلدًا جديدًا. انقطاع الجلسة وحذف القرص يفقدان الكاش. استمرار توفر T4 المجاني أو إتمام فيلم طويل في جلسة واحدة ليس مضمونًا. لا يوجد تحويل صامت للرندر النهائي إلى CPU. توليد المشهد وإدارة الملفات وترميز H.264 تستخدم CPU، والرسم والصوت في الإنتاج يستخدمان GPU.

## المقاطع العشرة — تنزيل مباشر

هذه فيديوهات سريعة مولّدة محليًا لا صور. مدة كل منها 3 ثوانٍ (960×540، 24 fps) بمسار معاينة CPU وصوت Kokoro، وليست نتائج جلسة Colab أو GitHub Actions أو عينات وسوم Turbo. تتشارك القوالب لغة بصرية وهيكل حركة. اضغط اسم الفيديو للتنزيل أو رقم المثال لقراءة وصفه.

| القالب | الفيديو | العالم | الحركة |
|---|---|---|---|
| [01](examples/01.json) | [The Lost Citadel](https://raw.githubusercontent.com/vidlgtm/vMinecrvid/main/public/clips/0.mp4) | Emerald Vale | Sword rush |
| [02](examples/02.json) | [Whiteout](https://raw.githubusercontent.com/vidlgtm/vMinecrvid/main/public/clips/1.mp4) | Frost Peak | Vault |
| [03](examples/03.json) | [Heart of Fire](https://raw.githubusercontent.com/vidlgtm/vMinecrvid/main/public/clips/2.mp4) | Ember Rift | Spin strike |
| [04](examples/04.json) | [The Sand Key](https://raw.githubusercontent.com/vidlgtm/vMinecrvid/main/public/clips/3.mp4) | Dune Ruins | Power leap |
| [05](examples/05.json) | [Petal Runner](https://raw.githubusercontent.com/vidlgtm/vMinecrvid/main/public/clips/4.mp4) | Cherry Heights | Scout |
| [06](examples/06.json) | [Midnight Signal](https://raw.githubusercontent.com/vidlgtm/vMinecrvid/main/public/clips/5.mp4) | Moon Harbor | Thunder slam |
| [07](examples/07.json) | [The Last Hunt](https://raw.githubusercontent.com/vidlgtm/vMinecrvid/main/public/clips/6.mp4) | Amber Wood | Dash |
| [08](examples/08.json) | [Shattered Skies](https://raw.githubusercontent.com/vidlgtm/vMinecrvid/main/public/clips/7.mp4) | Crystal Isles | Cross guard |
| [09](examples/09.json) | [Thunder Watch](https://raw.githubusercontent.com/vidlgtm/vMinecrvid/main/public/clips/8.mp4) | Storm Keep | Signal |
| [10](examples/10.json) | [The Sun Gate](https://raw.githubusercontent.com/vidlgtm/vMinecrvid/main/public/clips/9.mp4) | Sunspire | Sprint |

## واجهة الاستوديو

الواجهة تطبيق Next.js، لا يعمل مباشرة عبر GitHub Pages. شغّله على Node.js 22 مع PostgreSQL: عرّف `DATABASE_URL` في `.env` محلي غير مرفوع، ثم `npm ci`، ثم `npx drizzle-kit push`، ثم `npm run dev`. افتح `http://localhost:3000`. لا يلزم هذا المسار لمن يستعمل دفتر GitHub فقط.

- **Studio**: انقر عنوان المشروع لتغييره. زرّا 16:9 و9:16 يبدلان الاتجاه. انقر المشهد في Timeline لفتح إعداداته، واسحب لإعادة الترتيب. قائمة النقاط للتكرار والنقل والحذف. `Hero #` يغيّر بذرة الشخصية. `Audio tag` يضيف وسمًا. يتم حفظ مسودة واحدة مرتبطة بملف تعريف ارتباط على الخادم. الواجهة للاستخدام الخاص؛ أضف حسابات وحدود طلبات قبل فتح خادمك للعموم.
- **Templates**: معاينة وتنزيل MP4 أو تطبيق قالب. **Voices**: استمع إلى المراجع الإنجليزية العشرين. التعديل لا يعيد الرندر في المتصفح؛ المشغّل والمدة يعرضان مثال العالم الجاهز فقط. الحركة والصوت والشخصية النهائية والتوقيت حسب النص تظهر بعد الإنتاج.
- **Render in Colab**: اضبط الدقة والإطارات ثم نزّل الدفتر المخصص وارفعه إلى Colab عبر File → Upload notebook. الخلية الأولى تطبق مسودتك بعد النسخ، فلا تحتاج دفع نصك إلى GitHub. يحتوي الدفتر على نصك قابلًا للقراءة؛ لا تنشره إن كان خاصًا. **Export** ينزّل ملفي القصة والإعدادات منفصلين إذا كنت تفضل تحديث GitHub يدويًا.

## عقد اللقطات وحدود المحرك

- `title` عنوان واحد و`scenes` قائمة غير فارغة. لكل لقطة: `world` و`action` و`camera` و`voice` من القاموس حرفيًا، و`hero` عدد صحيح بين 0 و9999 و`line` جملة إنجليزية ASCII بين كلمة و12 كلمة بحد 100 محرف. لا تعني 10 آلاف بذرة 10 آلاف مجسم مستقل؛ تتكرر بعض التركيبات. ثبّت `hero` و`voice` لاستمرارية المتحدث. لا يوجد سقف زمني ثابت للفيلم؛ قسّم الحوار إلى لقطات قصيرة. أضف قطعًا أكثر للمشاهد الطويلة.
- متحدث مرئي واحد في كل لقطة، عشرة عوالم وعشر حركات وخمس كاميرات. تتولّد الزينة والنباتات والأبراج والبلورات وبعض الحيوانات بحسب البيئة. لا يوجد توليد حر لأي حيوان أو غرض، ولا قتال بين عدة شخصيات. لإضافة حركة عدّل بيانات `factory/catalog.py` وتنفيذ `factory/scene.py` ومثال الفيديو معًا. لا تشغّل منشئ القاموس فوق قصة لم تحفظ نسخة منها.
- [Chatterbox Turbo](https://huggingface.co/ResembleAI/chatterbox-turbo): الوسوم المعتمدة في هذا القالب `[laugh]` و`[chuckle]` و`[cough]` داخل السطر. المزامنة من طول الموجة الحقيقية وشدتها، وليست مطابقة فونيمات. لا تُقتطع الجملة لمساواة مؤقت المعاينة. قد يختلف الأداء أو نطق الكلمات. [مصدر الأصوات والترخيص](VOICES.md).
- هندسة قابلة للفحص، وليست محاكاة فيزيائية كاملة. التحريك يعتمد على مسارات محددة، حركة أرجل وذراعين ورأس وسلاح، قفزات مقوسة، وفحص حدود الجسم والأرض. لا ضمان لانعدام التداخلات أو انزلاق القدم. سرعة القطع مرتبطة بقصر الجمل.

## صيانة واستئناف

`factory/render.py` منسق الإنتاج، `scene.py` هندسة العالم، `raster.cu` نواة الرسم، `requirements.lock` قفل الحزم. حدّث `Render.ipynb.json` مع `Render.ipynb` حرفيًا. فحوص الصيانة للمطور فقط: `python factory/check.py` مع NumPy وSoundFile. لتجديد المراجع استخدم بيئة منفصلة مع kokoro-onnx 0.6.1 وملفي [النموذج](VOICES.md) في `/tmp` ثم `python factory/references.py /tmp`. لتجديد المقاطع المحلية فقط، ثبّت FFmpeg أو imageio-ffmpeg، واجمع `g++ -x c++ -std=c++17 -O3 -shared -fPIC factory/raster.cu -o /tmp/preview.so` ثم `python factory/render.py --demo 0` للأول حتى `9` للأخير. **ليست هذه أوامر النموذج الذي يملأ القالب.** راجع [السجل](JOURNAL.md) لنتائج الاختبارات وما لم يختبر.
