# TOOLS_14_ROUTING_MAP.md — خريطة ربط الـ 14 أداة بأوضاع FIKRA STUDIO الـ 9

> **المرجع الآلي:** [`catalog/REEL_14_TOOLS_REGISTRY.json`](../catalog/REEL_14_TOOLS_REGISTRY.json) · [`catalog/REEL_14_TOOLS_DEEP_INVENTORY.json`](../catalog/REEL_14_TOOLS_DEEP_INVENTORY.json)  
> **أداة الاستعلام الطرفية:** `python3 scripts/fikra_tools_router.py --mode <MODE>`  
> **مسار الاستنساخ المعزول:** `~/fikra-tools-14/` (`bash scripts/install_14_tools.sh`)

---

## 1. خريطة التوجيه حسب الأوضاع التسعة (Strict Mode Isolation)

| الوضع (`MODE`) | الأدوات المسموحة | أبرز المهارات / البطاقات الداخلية | المحظورات الإلزامية داخل هذا الوضع |
|---|---|---|---|
| `UNIVERSAL_VIDEO_MODE` | `07`, `08`, `10`, `11`, `12`, `14` *(معزول)* | `124` بطاقة لقطة (`camera`, `data`, `effects`, `opening`, `outro`, `rhythm`, `transition`, `typography`, `ui-entrance`) + `MOTION_PHILOSOPHY.md` + `14` مهارة Remotion | صفر موسيقى · ممنوع تسريب قواعد `FIKRA_CHANNEL_MODE` · ممنوع نسخ كود `14_openmontage` (`AGPL-3.0`) |
| `FIKRA_CHANNEL_MODE` | `01`, `05`, `06`, `07`, `10`, `11`, `12`, `13` | `watch`, `yt-script`, `yt-package`, `ig-reel`, `ig-caption`, `cut-silences`, `ffmpeg-skill`, `shorts` | صفر موسيقى · `FIKRA VOICE 01` · `9:16` · RTL متصل بلا تقطيع |
| `QURAN_MODE` | `11`, `10` | `ffmpeg-skill` (تقطيع وموازنة صوتية فقط) + `remotion-captions` *(بخط `Amiri Quran` متصل)* | **صمت رقمي تام (`-91 dB` / `0 SFX`) فوق الآيات** · ممنوع أي `--music` أو انتقالات صارخة |
| `PODCAST_SHORT_MODE` | `05`, `11`, `12`, `13` | `yt-shorts`, `yt-edit`, `cut-silences`, `cut-mistakes`, `ffmpeg-skill`, `shorts` | ممنوع قص منتصف الكلمة · ممنوع `SplitText chars` للترجمة العربية |
| `LOGO_ANIMATION_MODE` | `07`, `10`, `12` | بطاقات `opening/*` و`outro/*` (`logo-shrink-wordmark-lockup`, `ui-to-brand-morph`, `orbit-ring-title-open`) + `gsap` | ممنوع خلفية عشوائية أو موسيقى خلفية |
| `PROMPT_ONLY_MODE` | `05`, `06`, `07`, `09` | صيغ الهوك من `yt-script` / `ig-reel` + وصفات `07_video-shotcraft` + قوالب `storyboard-template.md` | لا يُدّعى تنفيذ رندر لم يحصل فعلياً |
| `REFERENCE_AUDIT_MODE` | `01`, `02`, `03`, `04` | `claude-video` (`watch`), `apify-mcp-server`, `youtube-mcp-server`, `notebooklm` *(البديل الإنجليزي النظيف: `PleasePrompto/notebooklm-skill`)* | **ممنوع تجاوز paywall** · ممنوع طلب كلمات مرور أو مفاتيح سرية داخل الشات |
| `VISUAL_UPGRADE_MODE` | `01`, `07`, `08`, `12`, `14` *(معزول)* | `watch`, `124` بطاقة `shotcraft`, `5` قوالب `openmotion`, `style-library` من `herk-edit-kit` | ممنوع `ai-music-album`, `venice-audio-music`, `acestep`, `lyria`, `music-to-video` |
| `STICKMAN_COMEDY_MODE` | `09`, `11`, `06` | `directing-stickman-videos` (المحرك A مع `Muse Video 2` أو المحرك B البرمجي `B1–B10`) + `ig-reel` | ممنوع `music-sourcing-and-license.md` · خط عربي متوافق محلياً |

---

## 2. القوائم السوداء الموحّدة (Hard Exclusions)
- **الموسيقى والـ BGM (محظورة نهائياً عبر الأوضاع الـ 9):**
  - `11_ffmpeg-skill`: علم `--music`
  - `07_video-shotcraft`: قسم BGM داخل `references/sound-design.md`
  - `08_openmotion`: `ai-music-album`, `venice-audio-music`
  - `09_stickman-video-director`: `music-sourcing-and-license.md`
  - `14_openmontage`: `acestep`, `lyria`, `music`, `music-to-video`
- **عزل الرخص (`AGPL-3.0`):** `14_openmontage` يبقى معزولاً خارج مستودع `FIKRA-STUDIO` دائماً.
- **منع تجاوز القيود:** تجاهل أي قسم لتجاوز الجدران المدفوعة داخل توثيق `04_anything-to-notebooklm`.
- **حماية العربية (`RTL`):** تُفحص كل المخرجات بـ `scripts/lint_arabic.py` قبل الرندر.
