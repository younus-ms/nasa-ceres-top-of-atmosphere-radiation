# توازن الإشعاع الأرضي (ناسا) — NASA CERES top-of-atmosphere radiation

![لقطة من البرنامج / Screenshot](shots/en-overview.png)

**أسئلة يجيبها:** هل تتسع فجوة الطاقة؟ وأي منطقة تحبس الحرارة أكثر؟
**Questions it answers:** Is the energy imbalance widening, and which region traps the most heat?


**ملف واحد يعمل بلا إنترنت · عربي وإنجليزي · 110 تحليلًا مرقّمًا · 6 محاكاة**
**One offline file · Arabic and English · 110 numbered analyses · 6 simulations**

---

## عربي

### ما هذا؟
تطبيق واحد (`CERES-TOA.html`) تفتحه بالنقر المزدوج فيعمل بلا إنترنت. يحلّل إشعاع **CERES** عند قمة الغلاف الجوي: الشمس الواردة، والمنعكس، والحرارة الصاعدة، وصافي الميزان، والبياض، وأثر السحاب — شهريًا، على شبكة درجة واحدة، من مارس 2000 إلى سبتمبر 2025 (307 شهرًا).

### كيف تفتحه
انقر نقرًا مزدوجًا على `CERES-TOA.html`. لا يحتاج إنترنت ولا تثبيت. اللغة والاتجاه (RTL) قابلان للتبديل من الشريط العلوي، واللغة الافتراضية تُحفظ في المتصفح.

### الشاشات
1. **نظرة عامة** — أرقام الميزان العالمي، خط الصافي السنوي مع الاتجاه، خريطة الصافي، مصر مقابل مراجع عالمية.
2. **السلاسل** — أي متغيّر × أي صندوق (34 صندوقًا)، مع المتوسط والأدنى والأعلى والاتجاه والجدول السنوي.
3. **المقارنة** — ترتيب كل الصناديق على أي مقياس، وجدول الحدود وعدد الخلايا.
4. **المحاكاة** — ست محاكيات، كل واحدة تطبع معادلتها بأرقامها، وتفصل المقيس عن المتوقع، وتعطي حسابًا عكسيًا.
5. **التحليلات المرقّمة** — 110 تحليلًا في تسعة أقسام، لكل تحليل أرقامه ومعادلته وافتراضه وخلاصته.
6. **المصادر والمنهج** — الترخيص بنصه، وDOI، ومسارات التنزيل وتاريخها، وتعريف كل صندوق، والحدود، وجدول التحقق.

### المصدر
- المنتج: **CERES EBAF-TOA Edition 4.2.1** (obs4MIPs/CMORised)، شهري، 1°×1°.
- الجهة: NASA-LaRC / NASA-GISS، توزيع ESGF obs4MIPs.
- DOI: `10.5067/TERRA-AQUA-NOAA20/CERES/EBAF_L3B004.2.1`.
- الترخيص: **CC BY 4.0** مع الإسناد إلى NASA-LaRC؛ الاستخدام التجاري مسموح بشرط الإسناد.
- تاريخ التنزيل: 2026-12-26 · الإصدار: `v20260220` (استرجاع بيانات 20260130).
- الملفات: سبعة ملفات NetCDF (~224 ميجابايت) من بوابة obs4MIPs؛ المسار الكامل داخل التطبيق وفي `LOG.md`.

**لماذا ليس منتج ES-9 المذكور في صفحة data.nasa.gov؟** لأن ملفات ES-9 محفوظة في حاوية ASDC محمية ولا تُنزَّل إلا بحساب Earthdata Login، ونموذج إنشاء الحساب كان معطلًا من جهة ناسا في 26 ديسمبر 2026 (أداة reCAPTCHA ترجع «Invalid key type»، وكل تسجيل ينتهي بـ «reCAPTCHA verification failed»). جُرّب التسجيل آليًا وفي متصفح حقيقي. لذلك استُخدم منتج CERES آخر من العائلة نفسها، متاح بترخيص مفتوح وقابل للتحقق. التفصيل في `LOG.md` وفي شاشة المصادر.

### المنهج
- الشبكة: 180×360 خلية، مركز كل خلية عند نصف درجة.
- الترجيح: جيب تمام العرض لكل خلية، مرة واحدة لكل شهر.
- البياض = rsut ÷ rsdt، ويُستبعد الشهر إذا كان rsdt أقل من 20 W m⁻² (الليل القطبي) ويُذكر الاستبعاد.
- الاتجاهات: انحدار المربعات الصغرى على متوسطات السنوات الكاملة فقط (2001–2024)؛ 2000 و2025 ناقصتان ولا تدخلان.
- لا استكمال ولا تقدير: أي فراغ يبقى فراغًا مسمّى.

### مصر أولًا
صندوق مصر: **22.0–31.7 شمالًا، 24.7–36.9 شرقًا** (120 خلية). المتوسطات (2000-03 – 2025-09):
- صافي الإشعاع: **−23.23 W m⁻²** (مصدر صافٍ للطاقة).
- البياض: **0.295** مقابل 0.290 عالميًا.
- الإشعاع الأرضي الصاعد: **289.36 W m⁻²** مقابل 240.59 عالميًا.
- أثر السحاب الصافي: **+4.98 W m⁻²**.
- الاتجاه: +0.099 W m⁻² لكل عقد (r² = 0.004) — لا اتجاه موثوق.
الصندوق مستطيل ويشمل ما يقع داخله من مياه؛ لم يُطبَّق قناع بر/بحر لأن المنتج لا يحمل قناعًا.

### التحقق
- سكربت مستقل (`src/verify.py`) يقرأ ملفات NetCDF بكود منفصل ويعيد حساب **41 رقمًا**، ثم يقارنها بما يطبعه التطبيق في متصفح Chrome حقيقي: **41/41 مطابقة**.
- اختبار ذاتي داخل التطبيق: **870 خطوة** (كل شاشة، كل قائمة، كل شريط تمرير، كل تحليل، باللغتين) — **صفر أخطاء JavaScript**.
- مراجعة بصرية بلقطات حقيقية لكل شاشة باللغتين، وأُصلحت كل الملاحظات (انظر `LOG.md`).

### حدود
- EBAF منتج موزون (Energy Balanced)، فالصافي العالمي مضبوط ليتوافق مع حرارة المحيط ولا يُستخدم لاستنتاج الاختلال من الصفر.
- الصناديق مستطيلة تخلط البر والبحر عند الحواف؛ الصناديق الصغيرة (<20 خلية) حساسة.
- البياض القطبي من الأشهر المضاءة فقط.
- دقة درجة واحدة لا تُظهر ظواهر أصغر من نحو 100 كم.
- البيانات مدمجة كملخص موثّق؛ ملفات NetCDF الأصلية تُنزَّل من المسار المذكور.

### محتويات المجلد
```
CERES-TOA.html                     التطبيق (يعمل بلا إنترنت)
CERES-TOA-source.zip               الكود الكامل + الملخص + أدوات التحقق
README.md                          هذا الملف (عربي + إنجليزي)
LOG.md                             سجل البناء والقرارات والأخطاء التي أُصلحت
CODE-GUIDE.md                      شرح كل ملف وكل دالة
screenshots/                       لقطات حقيقية لكل شاشة باللغتين
```

---

## English

### What this is
One file (`CERES-TOA.html`) that runs offline on a double click. It analyses NASA **CERES** top-of-atmosphere radiation: incoming sunlight, reflected sunlight, outgoing heat, the net balance, albedo and the cloud effect, monthly, on a one-degree grid, March 2000 to September 2025 (307 months).

### Open it
Double-click `CERES-TOA.html`. No internet, no install. Language and text direction switch from the top bar, and the default language is remembered in the browser.

### Screens
Overview, Series, Comparison, Simulation, Numbered analyses, Sources and method. Every screen, chart, table and control carries a collapsed plain-language explanation.

### Source
- Product: **CERES EBAF-TOA Edition 4.2.1** (obs4MIPs/CMORised), monthly, 1°×1°.
- Institution: NASA-LaRC / NASA-GISS, distributed through ESGF obs4MIPs.
- DOI: `10.5067/TERRA-AQUA-NOAA20/CERES/EBAF_L3B004.2.1`.
- Licence: **CC BY 4.0** with attribution to NASA-LaRC; commercial use permitted with attribution.
- Downloaded 2026-12-26, version `v20260220` (source data retrieval 20260130), seven NetCDF files (~224 MB).

The ES-9 product named on the data.nasa.gov page could not be used: its files sit in a protected ASDC bucket behind Earthdata Login, and NASA's signup form was broken on 26 December 2026 (reCAPTCHA returns "Invalid key type", every submission fails with "reCAPTCHA verification failed"). Scripted and real-browser signup were both attempted. A different CERES product from the same family, openly licensed and verifiable, was used instead.

### Method
1°×1° grid, cosine-of-latitude weighting, albedo as rsut ÷ rsdt with polar-night months (rsdt < 20 W m⁻²) excluded and stated, trends by least squares on complete annual means only (2001–2024), no interpolation or gap filling anywhere.

### Egypt first
Box 22.0–31.7N, 24.7–36.9E (120 cells). Net −23.23 W m⁻², albedo 0.295, outgoing longwave 289.36 W m⁻², net cloud effect +4.98 W m⁻², net trend +0.099 W m⁻² per decade (r² = 0.004, not dependable).

### Verification
An independent script recomputes 41 figures from the raw NetCDF files with separate code and compares them with what the page prints in real Chrome: 41 of 41 match. The in-app self-test runs 870 steps across every screen, select, slider and analysis in both languages with zero JavaScript errors. Real screenshots of every screen in both languages are in `screenshots/`.

### Limits
EBAF is an energy-balanced product, so the global net is tuned to ocean heat content and cannot be used to derive the imbalance from scratch. Boxes are rectangles that mix land and sea at their edges; small boxes are sensitive. Polar albedo uses sunlit months only. One-degree resolution hides features below roughly 100 km. The app carries a documented summary snapshot; the raw files come from the download path recorded inside the app and in `LOG.md`.

### Attribution
NASA-LaRC CERES EBAF-TOA Edition 4.2.1 (2025), DOI 10.5067/TERRA-AQUA-NOAA20/CERES/EBAF_L3B004.2.1, CC BY 4.0. This app is an independent analysis and is not endorsed by NASA.

## لينكس / Linux

```bash
bash run.sh
```

البيانات غير مضمّنة هنا، فالسكربت يتأكد من بايثون ويترجم سكربتات البناء ويطبع أمر البناء `python3 src/build.py` بعد تنزيل البيانات من المصدر.

```bash
bash run.sh
```

The data is not included, so the script checks python3, compiles the build scripts and prints the build command `python3 src/build.py` to run after fetching the data from the source.
