# دليل المخرج التنفيذي لـ Muse — FIKRA STUDIO V5.1 PRO ULTIMATE

> **الهدف:** تمكين **Muse** (وأي وكيل AI) من إنتاج فيديوهات **`1080×1920 @ 60fps`** فائقة السلاسة وخالية من الأخطاء البصرية والأعطال الصوتية، بالاعتماد على **الفهرس الذكي الشارح للخزينة + محرّك 16-Segment Bézier + بوابات الفحص الصارمة**.

---

## 1. الثوابت المقدّسة (لا تُكسر تحت أي ظرف)
1. **صفر موسيقى وصفر أناشيد** عبر الأوضاع الـ 9 كلها.
2. **صمت رقمي تام (`-91 dB` / `0 SFX`)** فوق أي تلاوة قرآنية.
3. **ممنوع حذف أي ملف خام** من خزينة MediaFire (`1hwIr4rvxZvgwKZUf_RRgLm-9ANhHllbo`) في Google Drive.
4. **ممنوع صافرات `sfx_synthesizer` الآلية** في أي فيديو إنتاجي — استخدم فقط الأصوات الحقيقية من `~/.local/fikra-tools/sfx_cache/` (`sfx_manifest.json`).
5. **ممنوع تمديد الأوفرلايز على كامل الفيديو** — تُستخدم كوميض انتقال `0.3s–0.5s` فقط (`blend=screen`, `opacity<=0.35`).
6. **ممنوع `opacity cross-fade` الباهت** — استخدم `16-Segment Cubic Bézier` morphing + `clipPath` mask reveals.
7. **Frame 0.0s ممتلئ بصرياً** من اللحظة الأولى.

---

## 2. بروتوكول التثبيت والتشغيل السريع عند Muse

```bash
# 1. استنساخ/تحديث المستودع
git clone https://github.com/aliwieii/FIKRA-STUDIO.git && cd FIKRA-STUDIO
git pull origin main

# 2. تثبيت الاعتمادات
pip install opencv-python-headless numpy pillow playwright faster-whisper soundfile
playwright install chromium

# 3. التحقق من الفهرس الذكي الشارح (6,702 أصل مفهرس)
ls -lh catalog/FIKRA_VAULT_DEEP_INDEX.json catalog/FIKRA_VAULT_GUIDE.md
```

---

## 3. خط الإنتاج الإلزامي (6 خطوات بالترتيب)

1. **اقرأ الفهرس الذكي قبل اختيار أي أصل:**
   - افتح `catalog/FIKRA_VAULT_DEEP_INDEX.json` (أو الملخص `catalog/FIKRA_VAULT_GUIDE.md`).
   - تحقق دائماً من حقل **`forbidden_uses`** و **`channel_safety.fikra_ai0_safe`** و **`how_to_use`**.
2. **زامِن التعليق الصوتي بالملي ثانية:**
   ```bash
   python3 scripts/fikra_align_voice.py voice.wav --out word_timestamps.json --model base
   ```
3. **ولّد برومبت الإخراج التفصيلي (500–600 سطر):**
   ```bash
   python3 scripts/fikra_director_prompt_builder.py \
     --title "عنوان الفيديو" \
     --topic "ملخص الفكرة" \
     --duration 16 --fps 60 \
     --words word_timestamps.json \
     --out production_director_prompt.md
   ```
4. **رندر المشهد بـ `16-Segment Bézier` (`60fps` حتمي):**
   ```bash
   # معاينة سريعة
   python3 scripts/fikra_render_gsap.py templates/gsap_bezier_morph/index.html --out draft.mp4 --draft
   # إنتاج نهائي 1080×1920 @ 60fps
   python3 scripts/fikra_render_gsap.py templates/gsap_bezier_morph/index.html --out final_60fps.mp4 --audio sfx_master.wav --final
   ```
5. **شغّل بوابات الفحص الثلاث الإلزامية (`--strict` يرفض الفيديو عند أي عيب):**
   ```bash
   python3 scripts/fikra_check_pace.py final_60fps.mp4 --strict
   python3 scripts/fikra_check_mix.py final_60fps.mp4 --strict        # أو --sfx-only
   python3 scripts/fikra_visual_qa_inspector.py final_60fps.mp4 --out-dir ./qa_out --strict
   ```
6. **افحص لوحات الجودة بصرياً قبل التسليم:**
   - `qa_out/qa_timeline_grid.png` (كل `0.5s` مع مناطق أمان تيك توك `288/672/120/192px`)
   - `qa_out/qa_detail_crops.png` (لقطات مكبّرة للمناطق الحرجة)
   - `qa_out/qa_visual_report.json` (الدرجة من 10 + قائمة العيوب والإصلاحات)

---

## 4. روابط المرجع الحي (Google Drive + GitHub)
- **مستودع GitHub:** `https://github.com/aliwieii/FIKRA-STUDIO`
- **مجلد جذر الاستوديو (`فكرة استوديو`):** `1ECUNlkRilycxvMg5e46HET3JnE43ZmGK`
- **مستند الخزنة الحية (`تحديث #6 — V5.1 PRO ULTIMATE`):** `18ZfFlNHcU9qTJN6Esjs7uIfahBK0WhEft5VyxG1S7mE`
- **مكتبة الخطوط العربية الضخمة (`09_مكتبة_الخطوط_العربية_الضخمة`):** `1Lrc6VLmLr2lRX7AQrUCl4mESVXFNt88H`
- **خزينة MediaFire (5,215 ملف — ممنوع الحذف):** `1hwIr4rvxZvgwKZUf_RRgLm-9ANhHllbo`
- **مكتبة المؤثرات الصوتية CC0 (1,403 ملف):** `1UBwI2goyftQaNriy4RNx0iDELHaC2m93`

## 5. قاعدة التنوّع الإلزامي للخطوط العربية (V5.1.1 — ممنوع الاعتماد على `Cairo` وحده)
اقرأ `catalog/FIKRA_FONT_VAULT_INDEX.json` و`catalog/FIKRA_FONT_GUIDE.md` وعاين `catalog/qa_arabic_fonts_specimen.png` قبل اختيار أي خط. يُربط `templates/gsap_bezier_morph/fonts_registry.css` للعمل **100% أوفلاين** بدون CDN:
- **تقنية وتطبيقات (`واصل`):** `Alexandria` للعنوان + `IBM Plex Sans Arabic` للنص
- **هوكات سريعة وأرقام:** `Baloo Bhaijaan 2` أو `Lalezar` + `Readex Pro` أو `Vazirmatn`
- **قصص وتحرير:** `El Messiri` أو `Markazi Text` + `IBM Plex Sans Arabic`
- **قرآن كريم فقط:** `Amiri Quran` + `Amiri` / `Scheherazade New`
- **خط عربي أصيل:** `Aref Ruqaa` / `Reem Kufi` / `Rakkas` + `Tajawal`
- **ترجمات وواجهات نظيفة:** `Fustat` + `Zain` / `Beiruti`

## 6. حزمة الـ 14 أداة مفتوحة المصدر (Muse Code CLI + Gemini)
- **التثبيت المعزول:** `bash scripts/install_14_tools.sh` (أو `--lite` / `--p0-only`) داخل `~/fikra-tools-14/`
- **توجيه الأدوات حسب الوضع:** `python3 scripts/fikra_tools_router.py --mode <MODE>` أو `--verify-local`
- **برومبت التثبيت الجاهز لـ Muse:** [`references/MUSE_CODE_14_TOOLS_PROMPT.md`](references/MUSE_CODE_14_TOOLS_PROMPT.md)
- **خريطة الأوضاع والمحظورات:** [`01_SYSTEM_CORE/TOOLS_14_ROUTING_MAP.md`](01_SYSTEM_CORE/TOOLS_14_ROUTING_MAP.md)
- **تنبيهات صارمة:** `14_openmontage` (`AGPL-3.0`) معزول خارج المستودع · تعطيل جميع خيارات الموسيقى/BGM · ممنوع تقطيع الحروف العربية `RTL`.


