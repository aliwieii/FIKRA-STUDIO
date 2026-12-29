# تدقيق الـ 14 أداة مجانية من ريل «اختيار ذكي» (فريق محتوى متكامل)

> **المصدر:** [https://www.facebook.com/share/r/1AkamqJ1kD/](https://www.facebook.com/share/r/1AkamqJ1kD/) ← [`reel/2235782253714567`](https://www.facebook.com/reel/2235782253714567)  
> **القناة:** اختيار ذكي (`ikhtiardhaki.com`) · **المدة:** `79` ثانية (`1:19`) · **العنوان الحرفي:** *"14 أداة مجانية تخلي Claude فريق محتوى كامل 🎬"*  
> **تاريخ التدقيق والاستنساخ المحلي:** `2026-12-29`  
> **مسار الاستنساخ المعزول خارج تاريخ Git:** `/home/antigravity/fikra-tools-14/`

> [!NOTE]
> **شفافية الفحص البصري:** عرض المتصفح الريل بنجاح واستخرج الوصف الكامل والإطار الافتتاحي (الذي يعرض جميع الأدوات الـ **14** — وليس 12 — مع نجوم GitHub) والأداة 1 (`claude-video`) والأداة 3 (`YouTube MCP`) قبل أن يفرض فيسبوك نافذة تسجيل دخول غير قابلة للإغلاق. بعد ذلك تحقّقنا من موقع `ikhtiardhaki.com` وطابقنا **كل مستودع من الـ 14** حيّاً عبر `gh api`، واستنسخنا جميع المستودعات الـ 14 (`--depth 1`) وقرأنا ملفات `SKILL.md` و`LICENSE` الفعلية لكل منها.

---

## 1. ما هو «Mizo AI» الذي ذكرته؟
الاسم الفعلي لأداة شركة ميتا هو **Meta Muse AI** وأداة البرمجة الطرفية الخاصة بها **`Muse Code CLI`** (الأمر `muse`):
- التثبيت الرسمي (Linux/macOS): `curl -fsSL https://dev.meta.ai/install.sh | bash` · (Windows PowerShell): `irm https://dev.meta.ai/install.ps1 | iex`
- النماذج المدمجة: **`Muse Spark`** / **`Muse Wonder`** / **`Muse Ember`** + توليد صور (**`Muse Image 2`**) وفيديو (**`Muse Video 2`** حتى 30 ثانية) وأصول 3D (`.glb/.fbx/.usdz` على الخطط المدعومة).
- **أوامر تثبيت المهارات وMCP مباشرةً في Muse Code CLI:**
  - `muse skills install <path> --scope user` أو `muse skills import --from claude`
  - `muse mcp add <name> -- <command>`

---

## 2. الجدول الشامل للـ 14 أداة (بعد الفحص الفعلي للمستودعات)

| # | الفئة | الأداة (نجوم الريل) | المستودع الرسمي | نجوم اليوم | الرخصة الفعلية | الحجم | المهارات | مفاتيح API؟ | الأولوية |
|---|---|---|---|---|---|---|---|---|---|
| 01 | يحلل | `claude-video` (`23.5K`) | [bradautomates/claude-video](https://github.com/bradautomates/claude-video) | `24,640` | MIT | `1.1M` | `1` (`watch`) | اختياري (`GEMINI_API_KEY`) | **P0** |
| 02 | يحلل | `Apify MCP` (`20.6K`) | [apify/apify-mcp-server](https://github.com/apify/apify-mcp-server) | `23,040` | MIT | `9.4M` | `3` (تطوير) | **مطلوب** `APIFY_TOKEN` | P2 |
| 03 | يحلل | `YouTube MCP` (`621`) | [ZubeidHendricks/youtube-mcp-server](https://github.com/ZubeidHendricks/youtube-mcp-server) | `638` | MIT | `748K` | MCP Server | **مطلوب** `YOUTUBE_API_KEY` | P2 |
| 04 | يحلل | `Anything→NotebookLM` (`6.7K`) | [joeseesun/qiaomu-anything-to-notebooklm](https://github.com/joeseesun/qiaomu-anything-to-notebooklm) | `6,737` | MIT | `484K` | `1` | دخول Google | P3 |
| 05 | يكتب | `YouTube Agent Skill` (`9.8K`) | [Jakeschincariol/youtube-agent-skill](https://github.com/Jakeschincariol/youtube-agent-skill) | `12,396` | MIT | `400K` | **`11`** | **لا** | **P0** |
| 06 | يكتب | `Instagram Agent Skill` (`13.1K`) | [Jakeschincariol/instagram-agent-skill](https://github.com/Jakeschincariol/instagram-agent-skill) | `14,792` | MIT | `576K` | **`13`** | **لا** | **P0** |
| 07 | يصنع | `Video Shotcraft` (`26.8K`) | [Vincentwei1021/video-shotcraft](https://github.com/Vincentwei1021/video-shotcraft) | `29,780` | Apache-2.0 | `96M` | `1` (124 بطاقة) | **لا** | **P0** |
| 08 | يصنع | `OpenMotion` (`19.8K`) | [nexu-io/openmotion](https://github.com/nexu-io/openmotion) | `21,371` | Apache-2.0 | `415M` | **`432`** | **لا** (اختياري) | P1 |
| 09 | يصنع | `Stickman Director` (`11.5K`) | [doorlessai/stickman-video-director](https://github.com/doorlessai/stickman-video-director) | `15,372` | MIT | `2.2G` | `1` (20 ستايل) | **لا** (محرك B) | P1 |
| 10 | يصنع | `Remotion Skills` (`9.2K`) | [remotion-dev/skills](https://github.com/remotion-dev/skills) | `10,552` | بدون ملف رخصة* | `2.5M` | **`14`** | **لا** | **P0** |
| 11 | يمنتج | `FFmpeg Skill` (`16.3K`) | [kajisho5/ffmpeg-skill](https://github.com/kajisho5/ffmpeg-skill) | `19,079` | MIT (مُتحقق) | `33M` | `1` | **لا** | **P0** |
| 12 | يمنتج | `Herk Edit Kit` (`3.6K`) | [nateherkai/herk-edit-kit](https://github.com/nateherkai/herk-edit-kit) | `3,886` | MIT (مُتحقق) | `790M` | **`15`** (×2) | **لا** | **P0** |
| 13 | يمنتج | `Claude Shorts` (`812`) | [AgriciDaniel/claude-shorts](https://github.com/AgriciDaniel/claude-shorts) | `1,035` | MIT | `2.8M` | `1` | **لا** | P1 |
| 14 | الأكبر | `OpenMontage` (`87.3K`) | [OpenMontageInc/OpenMontage](https://github.com/OpenMontageInc/OpenMontage) | `91,809` | **AGPL-3.0** | `165M` | **`141`** | اختياري | P1 |

*\*ملاحظة رخص `10_remotion-skills`: المستودع لا يحتوي ملف `LICENSE` منفصلاً، وتنطبق رخصة Remotion نفسها (مجاني للأفراد والفرق ≤ 3، ومدفوع فوق ذلك).*

---

## 3. توزيع العمل الذكي: Gemini/Antigravity مقابل Meta Muse Code CLI مقابل FIKRA-STUDIO

| الدور | Gemini / Antigravity (هذه البيئة) | Meta Muse Code CLI (`muse`) | ما لدينا مسبقاً في `FIKRA-STUDIO` |
|---|---|---|---|
| **تحليل المراجع** | `01_claude-video` محلياً (`yt-dlp` + `ffmpeg`) أو عبر Gemini agentic مع `GEMINI_API_KEY` | `01_claude-video` + `02_apify-mcp-server` + `03_youtube-mcp-server` | `fikra_v3.media_intelligence` + `REFERENCE_AUDIT_MODE` |
| **كتابة الهوك والسكربت** | `05_youtube-agent-skill` (11 مهارة) + `06_instagram-agent-skill` (13 مهارة) مع تكييف عربي | نفس الـ 24 مهارة بصفر مفاتيح API | `fikra_director_prompt_builder.py` |
| **صناعة الموشن والفيديو** | `07_video-shotcraft` (124 بطاقة لقطة، مع `README_AR.md`!) + `10_remotion-skills` + `12_herk-edit-kit` (406 بطاقة + HyperFrames + GSAP) | **يتفوق في `09_stickman-video-director` (Engine A)** و**`14_openmontage`** بفضل **`Muse Image 2` و`Muse Video 2` و3D assets** المدمجة! | `fikra_render_gsap.py` + `shape_arabic_dots_last.py` + `MOTALIM_REMOTION_VIDEO_TEMPLATE` + `HYPERFRAMES_HTML_VIDEO_TEMPLATE` + `KHATT_W_NOOR_STICKMAN_ENGINE` |
| **المونتاج والفحص** | `11_ffmpeg-skill` + `13_claude-shorts` | `11_ffmpeg-skill` + `12_herk-edit-kit` (`cut-silences`, `cut-mistakes`) | `fikra_check_mix.py` + `fikra_check_pace.py` + `fikra_visual_qa_inspector.py` + `lint_arabic.py` |

---

## 4. تحذيرات الأمان والرخص وقواعد FIKRA المقدّسة
1. **رخصة `AGPL-3.0` في `14_openmontage`:** يُحفظ معزولاً خارج `FIKRA-STUDIO` دائماً — ممنوع نسخ ملفاته البرمجية إلى قلب الاستوديو.
2. **صفر موسيقى وصفر أناشيد:** أدوات مثل `07_video-shotcraft` (خيارات BGM)، `08_openmotion` (تضم مهارة `ai-music-album`)، و`11_ffmpeg-skill` (`--music`) تحتوي خيارات موسيقى — **يجب تعطيلها دائماً** داخل `FIKRA-STUDIO` والالتزام بمكتبة Foley CC0 + صمت رقمي تام (`-91 dB`) فوق القرآن الكريم.
3. **سلامة الحروف العربية (`RTL`):** `13_claude-shorts` و`10_remotion-skills` و`12_herk-edit-kit` تعتمد قوالب إنجليزية في الأصل — **ممنوع استخدام `split("")` أو `SplitText chars`** على النص العربي، وتُفحص كل المخرجات بـ `scripts/lint_arabic.py`.
4. **تنبيه `04_anything-to-notebooklm`:** ملف `README.md` الصيني يتضمن قسم *"付费墙绕过"* (تجاوز الجدران المدفوعة) كما يعتمد تسجيل دخول المتصفح إلى Google NotebookLM. **ممنوع استخدام أي ميزة لتجاوز القيود**، والبديل الإنجليزي النظيف للتشغيل المحلي هو [`PleasePrompto/notebooklm-skill`](https://github.com/PleasePrompto/notebooklm-skill) (`7,809 ★`, MIT).
5. **أخطاء تثبيت `13_claude-shorts`:** يُستحسن التحقق من `setup.sh` قبل الاعتماد عليه محلياً؛ والبديل الاحتياطي الخفيف `Ansub/long-to-shorts` (`MIT/NOASSERTION`).
