# دليل خزينة الأصول الذكي الشارح — FIKRA STUDIO V5.1 PRO ULTIMATE

- **إجمالي الملفات المفهرسة:** **6,702** أصل
- **حزمة MediaFire 6300:** `5,215` ملف
- **مكتبة المؤثرات الصوتية V4 (`SFX_MASTER_INDEX_V4`):** `1,462` سجل
- **الكاش المحلي الأوفلاين (`sfx_cache`):** `25` ملف حقيقي مفحوص بـ `ffprobe`
- **آمن لقناة `@fikra.ai0`:** `6,604` | **محفوظ للمشاريع المستقلة فقط:** `98`

> **قاعدة مقدّسة:** ممنوع حذف أي ملف خام من خزينة MediaFire أو Drive. يتم فصل الملفات المقيدة (`تأثيرات دم`, `أشخاص`, أو أصوات غير مناسبة) برمجياً فقط عبر `channel_safety.fikra_ai0_safe`.

## قواعد اختيار الأصول قبل أي رندر (إلزامي لـ Muse و Antigravity)
1. اقرأ بطاقة الملف في `catalog/FIKRA_VAULT_DEEP_INDEX.json` قبل استخدامه — **ممنوع الاختيار بالاسم فقط**.
2. التزم بـ `how_to_use.blend_mode` و `recommended_opacity` و `max_duration_s` (الأوفرلايز `0.3–0.5s` للانتقالات فقط).
3. احترم `forbidden_uses` حرفياً (خصوصاً: **ممنوع وضع أي أوفرلاي فوق وجه الشخصية أو فوق النص العربي**).

## أمثلة حيّة من بطاقات الفهرس
### `local:cc0_foley/book-close` — `book-close.flac`
- **المسار:** `~/.local/fikra-tools/sfx_cache/cc0_foley`
- **النوع:** `audio_sfx_cached` | **آمن لـ `@fikra.ai0`:** `True`
- **الوصف:** صوت Foley/SFX حقيقي مخزن محلياً أوفلاين (cc0_foley): book-close.flac
- **طريقة الاستخدام:** `blend=audio_mix`, `opacity=1.0`, `placement=audio_timeline`, `max_duration_s=0.776`
- **أفضل استخدام:** مزامنة فورية أوفلاين مع ضربات الحركة (button-click، card-flip، page-flip، whoosh، impact).
- **المحظورات:** ممنوع استخدامه فوق تلاوة القرآن (صمت رقمي تام -91 dB).

### `local:cc0_foley/button-click` — `button-click.flac`
- **المسار:** `~/.local/fikra-tools/sfx_cache/cc0_foley`
- **النوع:** `audio_sfx_cached` | **آمن لـ `@fikra.ai0`:** `True`
- **الوصف:** صوت Foley/SFX حقيقي مخزن محلياً أوفلاين (cc0_foley): button-click.flac
- **طريقة الاستخدام:** `blend=audio_mix`, `opacity=1.0`, `placement=audio_timeline`, `max_duration_s=0.159`
- **أفضل استخدام:** مزامنة فورية أوفلاين مع ضربات الحركة (button-click، card-flip، page-flip، whoosh، impact).
- **المحظورات:** ممنوع استخدامه فوق تلاوة القرآن (صمت رقمي تام -91 dB).

### `local:cc0_foley/card-deal` — `card-deal.flac`
- **المسار:** `~/.local/fikra-tools/sfx_cache/cc0_foley`
- **النوع:** `audio_sfx_cached` | **آمن لـ `@fikra.ai0`:** `True`
- **الوصف:** صوت Foley/SFX حقيقي مخزن محلياً أوفلاين (cc0_foley): card-deal.flac
- **طريقة الاستخدام:** `blend=audio_mix`, `opacity=1.0`, `placement=audio_timeline`, `max_duration_s=0.725`
- **أفضل استخدام:** مزامنة فورية أوفلاين مع ضربات الحركة (button-click، card-flip، page-flip، whoosh، impact).
- **المحظورات:** ممنوع استخدامه فوق تلاوة القرآن (صمت رقمي تام -91 dB).

### `mf:01246` — `-Mbl-paracoloringporoceantutorials.png`
- **المسار:** `08_حزمة_6300_ملحق_مونتاج_MediaFire/اضائة`
- **النوع:** `lighting_overlay` | **آمن لـ `@fikra.ai0`:** `True`
- **الوصف:** تأثير إضاءة أو توهج ضوئي (Light Leak / Flare) على خلفية سوداء أو شفافة. (المجلد: اضائة — الملف: -Mbl-paracoloringporoceantutorials.png)
- **طريقة الاستخدام:** `blend=screen`, `opacity=0.28`, `placement=corner_accent`, `max_duration_s=1.2`
- **أفضل استخدام:** إبراز لحظة كشف أو زاوية علوية دافئة أو انتقال ضوئي ناعم.
- **المحظورات:** ممنوع وضعه مباشرة فوق النص العربي أو خفض تباين العناوين.

### `mf:01247` — `1-2.png`
- **المسار:** `08_حزمة_6300_ملحق_مونتاج_MediaFire/اضائة`
- **النوع:** `lighting_overlay` | **آمن لـ `@fikra.ai0`:** `True`
- **الوصف:** تأثير إضاءة أو توهج ضوئي (Light Leak / Flare) على خلفية سوداء أو شفافة. (المجلد: اضائة — الملف: 1-2.png)
- **طريقة الاستخدام:** `blend=screen`, `opacity=0.28`, `placement=corner_accent`, `max_duration_s=1.2`
- **أفضل استخدام:** إبراز لحظة كشف أو زاوية علوية دافئة أو انتقال ضوئي ناعم.
- **المحظورات:** ممنوع وضعه مباشرة فوق النص العربي أو خفض تباين العناوين.

### `mf:01683` — `1647046174572.png`
- **المسار:** `08_حزمة_6300_ملحق_مونتاج_MediaFire/أشخاص`
- **النوع:** `cutout_person_png` | **آمن لـ `@fikra.ai0`:** `False`
- **الوصف:** صورة شخص مفرغة PNG محفوظة للمشاريع المستقلة فقط. (المجلد: أشخاص — الملف: 1647046174572.png)
- **طريقة الاستخدام:** `blend=normal`, `opacity=1.0`, `placement=midground`, `max_duration_s=None`
- **أفضل استخدام:** مشاريع إعلانية أو شرح مستقل لا يتبع هوية قناة فكرة الرسومية.
- **المحظورات:** محظور في وضع FIKRA_CHANNEL_MODE (@fikra.ai0) ومشاهد القرآن والأنبياء والصحابة.

### `mf:01684` — `1647324853634.png`
- **المسار:** `08_حزمة_6300_ملحق_مونتاج_MediaFire/أشخاص`
- **النوع:** `cutout_person_png` | **آمن لـ `@fikra.ai0`:** `False`
- **الوصف:** صورة شخص مفرغة PNG محفوظة للمشاريع المستقلة فقط. (المجلد: أشخاص — الملف: 1647324853634.png)
- **طريقة الاستخدام:** `blend=normal`, `opacity=1.0`, `placement=midground`, `max_duration_s=None`
- **أفضل استخدام:** مشاريع إعلانية أو شرح مستقل لا يتبع هوية قناة فكرة الرسومية.
- **المحظورات:** محظور في وضع FIKRA_CHANNEL_MODE (@fikra.ai0) ومشاهد القرآن والأنبياء والصحابة.
