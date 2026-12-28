# Changelog — FIKRA STUDIO

All notable changes to this project are documented here.

## [5.1.1] — 2026-12-28 (Branch: `main`)
### Added (Arabic Fonts Mega Vault & Official GitHub Release)
- **Arabic Fonts Mega Vault (`64` verified commercial-safe families / `84` files):** Curated OFL/Apache/Open Archive fonts across 6 categories (`01_Modern_Geometric_Display`..`06_Clean_UI_Subtitles`) validated via `fontTools` (`28/28` Arabic core letters, hamzas, digits & `5/5` tashkeel; `10` incomplete fonts rejected, `0` Trial/Personal mixed into commercial folders).
- **Catalog & Offline Specimen:** Added `catalog/FIKRA_FONT_VAULT_INDEX.json`, `catalog/FIKRA_FONT_GUIDE.md`, `catalog/qa_arabic_fonts_specimen.png` (Playwright/Chromium visual comparison sheet), and `templates/gsap_bezier_morph/fonts_registry.css` (`58` offline `@font-face` rules).
- **Mandatory Font Diversity Policy:** Updated `templates/gsap_bezier_morph/index.html` and `MUSE_V51_DIRECTOR_MANUAL.md` to enforce role-based title/body pairings instead of defaulting solely to `Cairo`.

## [5.1.0] — 2026-12-28 (Branch: `main`)
### Added & Upgraded (Deep Vault Index, GSAP 16-Segment Bézier, Audio/Pace/Visual QA Gates & Muse Manual)
- **Smart Descriptive Vault Deep Index (`catalog/FIKRA_VAULT_DEEP_INDEX.json` + `catalog/FIKRA_VAULT_GUIDE.md`):** Indexed **6,702 assets** (5,215 MediaFire 6300 + 1,462 `SFX_MASTER_INDEX_V4` + 25 local offline CC0 SFX) with explicit `visual_description_ar`, `how_to_use`, `best_use_cases`, `forbidden_uses`, and `channel_safety.fikra_ai0_safe` (6,604 safe / 98 independent-only; zero deletions from Drive).
- **Audio, Sync & Pacing Gates (`scripts/`):** `fikra_align_voice.py` (`faster-whisper` with FFmpeg PCM decode), `fikra_check_pace.py` (OpenCV motion >= 4.0%, first-word <= 0.15s), `fikra_check_mix.py` (`-14 LUFS ± 1` / `-18 to -24 LUFS` SFX-only, True Peak <= `-1.5 dBTP`).
- **Strict Visual & Motion QA Inspector (`scripts/fikra_visual_qa_inspector.py`):** OpenCV Farneback Optical Flow, Frame 0 density, dead holds, stutter/jitter, center occlusion/washout check, `qa_timeline_grid.png` (0.5s steps), `qa_detail_crops.png`, and `qa_visual_report.json` with `--strict` `EXIT CODE 1` rejection.
- **GSAP 16-Segment Bézier Morph Engine (`templates/gsap_bezier_morph/` + `scripts/fikra_render_gsap.py`):** Topology-matched 16-segment Cubic Bézier SVG morphs (`One Shape, Never Cut`), `clipPath` RTL mask reveals, deterministic `?export=1` Playwright+FFmpeg renderer (`--draft` & `--final` 60fps).
- **Muse Director System:** Added `MUSE_V51_DIRECTOR_MANUAL.md`, `specs/FIKRA_SCENE_BLUEPRINT_SCHEMA.json`, and `scripts/fikra_director_prompt_builder.py` (generates 500–600+ line frame-by-frame production prompts).

## [5.0.0] — 2026-12-27 (Branch: `main`)
### Added & Upgraded (Assets-First & 60fps Smoothness Constitution)
- **Constitution & Live Vault References:** Added `references/V50_ASSETS_AND_SMOOTHNESS_CONSTITUTION.md` (Assets First, `One Shape, Never Cut`, `Zero Dead Hold`, `65%–75%` overlap, `EXPO_OUT`/`SILK_IN_OUT`/`SPRING_V5`/`TACTILE_PRESS`, `Camera-Mouse Coupling ±22px`, 10-point Visual QA Gate) and `references/DRIVE_ASSET_INDEX_LINKS.json` (lazy-load links to MediaFire 5,215 files / 17.31 GB & `SFX_MASTER_INDEX_V4.json` 1,403 clean CC0 SFX; preserves `تأثيرات دم`, `أشخاص`, and melodic audio in Drive with mode-only code filtering).
- **Core V5.0 Production Scripts (`scripts/`):**
  - `scripts/smoothness_v5.py` & `scripts/smoothness_v5.ts` — Deterministic easing, spring, tactile press, stagger (`+0/+2/+4/+5f` @ 30fps, doubled @ 60fps), overlap (`65–75%`), camera-mouse coupling (`±22px`), and breathing drift (`1.00 → 1.02`).
  - `scripts/render_arabic_harfbuzz.py` — `2x` transparent Arabic RTL PNG/SVG generator via Playwright Chromium / Pango fallback (workaround for EffectCraft RTL issues `storytold/craft-libs#198`, `#3667`).
  - `scripts/blender_hero_asset.py` — Headless Blender 4.0.2 Cycles CPU studio hero emblem renderer with transparent `RGBA` output (safe `use_denoising = False` for Linux headless builds without OIDN).
  - `scripts/qa_contact_sheet.py` — 30-frame contact sheet generator (`qa_contact_sheet_30frames.png`) with TikTok 9:16 safe-zone overlays (`288/672/120/192px`), `ffprobe`, EBU R128 `LUFS`, and `-91 dB` digital silence check.
- **Updated Governance Docs:** Upgraded `SKILL.md`, `README.md`, `AGENTS.md`, and `SYSTEM_MANIFEST.json` to `V5.0.0 PRO`.

## [3.6.0] — 2026-11-28 (Branch: `feature/v3.6-quality-evolution`)
### Added & Fixed (Maximum Quality Evolution)
- **Conflict Resolutions:** Unified NO-MUSIC policy in `02_WORKFLOWS/UNIVERSAL_VIDEO_WORKFLOW.md`, added optional `aspect_ratio` (`9:16`, `16:9`, `1:1`) to `quickstart_blueprint()`, widened `.github/workflows/ci.yml` branch triggers (`feature/**`, `fix/**`, `development/**`), and removed duplicate `<ArabicCaptionOverlay />` inside `SampleFikraHook.tsx`.
- **Visual Quality Engine (`fikra_v3/visual_quality.py`):** Objective FFmpeg/FFprobe/Pillow checks (`blackdetect`, `freezedetect`, sharpness, contrast, exposure, flicker, resolution) cleanly separated from heuristic and human reviews.
- **Data-Driven Scene Schema & Style/Consistency Engines (`scene_schema.py`, `style_execution.py`, `consistency_engine.py`):** Multi-scene timeline validation, 15-field executable style specs with honest readiness status, and SHA-256 asset identity records.
- **Audio Mastering & Arabic Render QA:** `analyze_audio_mastering()` (EBU R128 LUFS/True Peak) and `render_arabic_caption_fixture()` (real PNG safe-zone & overflow verification).
- **Evidence-Based Quality Scorer (`fikra_v3/quality_scorer.py`):** 7-domain 100-point scoring requiring real render/FFprobe evidence.

## [3.5.0] — 2026-11-28 (Branch: `feature/v3.5-khatt-w-noor-and-tiktok-retention`)
### Added & Upgraded
- **Upgraded Khatt-w-Noor Stickman & Zero-Music SFX Engine (`08_PROJECT_ASSETS/CODE_AND_SCRIPTS/KHATT_W_NOOR_STICKMAN_ENGINE/`):** Integrated procedural 18-pose SVG stickman (`engine.js`), Playwright frame renderer (`render.js`), Arabic word/pause voice sync (`sync.py`), 13-SFX procedural synthesizer (`sfx.py`), and offline system-font fallback in `scene_template.html` (supporting Fusha & any dialect).
- **Zero-Dependency SFX Synthesizer (`fikra_v3/sfx_synthesizer.py`):** Generates real stereo `.wav` sound effects (`whoosh`, `swell`, `pop`, `tick`, `click`, `chime`, `ding`, `thud`, `step`, `sparkle`, `riser`, `heartbeat`, `soft`) with zero background music.
- **TikTok Retention & Simplification Engine (`fikra_v3/tiktok_retention.py` + `02_WORKFLOWS/TIKTOK_RETENTION_AND_VIEWS_PLAYBOOK.md`):** Enforces 3-second hold hooks, 2.0–3.5s pattern interrupts, seamless loops, safe zones, 3–5 niche hashtags, and one-shot `quickstart` blueprints (`python3 -m fikra_v3 quickstart`, `tiktok-audit`, `sfx`).
- **52 Reference Videos Included Directly in GitHub Repository (`07_REFERENCE_MEDIA/VIDEOS/`):** Updated `.gitignore` so all 52 reference videos are shipped directly in the repo for one-click GitHub download.

## [3.4.0] — 2026-11-23 (Branch: `feature/v3.4-motion-craft-and-presets`)
### Added & Upgraded (Researched via `find-skills` / `skills.sh` & Open-Source Motion Repos)
- **Motion Craft & Anti-Slide Engine (`fikra_v3/motion_craft.py` + `03_STYLE_LIBRARY/MOTION_CRAFT_AND_REEL_PRESETS_V34.json`):**
  - Enforces 6 Motion Craft rules (`MC-01`..`MC-06`): *Video, Not Slides* continuous world, deterministic `useCurrentFrame()`/`spring()` clock (banning `Math.random()` and CSS transitions in Remotion), `>=30px` mobile readability floor at `1080px`, living backgrounds, Render-Extract-Inspect-Fix loop, and strict **NO BACKGROUND MUSIC** across all 9 modes.
- **8 Narrative Archetypes & 12 Zero-Music Reel Effects:** Added `VOX_SCRAPBOOK_COLLAGE`, `ARTICLE_TO_CHAPTER_EXPLAINER`, `HAND_DRAWN_INK_STEP`, `SHOTCRAFT_APP_PRODUCT_DEMO`, `CONTINUOUS_ACTION_EXPLAINER`, `VISUAL_JOURNALISM_DARK`, `WATERCOLOR_POETIC_ESSAY`, and `STAGE_2D_IN_3D_DEPTH` (`STY-014` Fake 3D), plus 12 music-free Reel Effects (`split-headline`, `checklist`, `timeline`, `tier-list`, `pause-trimming`, etc.).
- **V3.4 Prompt Compiler & CLI (`compile_v34_production_prompt`, `presets`, `craft-check`):** Embeds Motion Craft rules, selected archetype, and Reel Effects into production prompts with strict `assert_no_music_leak()` gating.

## [3.3.0] — 2026-11-22 (Merged to `main`, Release `v3.3.0`)
### Added & Improved
- **32-Style Arabic UX Catalog (`03_STYLE_LIBRARY/STYLE_UX_CATALOG_V33.json`):** Plain-Arabic creative names, multi-category tags, and honest `STY-014` Fake 3D labeling.
- **External Open-License Visual Gallery (`03_STYLE_LIBRARY/STYLE_EXTERNAL_GALLERY.json` & `FIKRA_STYLE_GALLERY_V33.html`):** Verified external Wikimedia Commons image links with zero heavy binary bloat in Git.
- **Creative Experience Engine (`fikra_v3/creative_experience.py`):** 12-section `build_style_bible()`, `recommend_styles_v33()`, strict `assert_no_music_leak()` across all 9 modes, and `compile_v33_production_prompt()`.
- **Zero-Dependency CI Contact Sheet Fallback:** `extract_contact_sheet()` falls back cleanly to native FFmpeg `tile` when `Pillow` is absent (50/50 tests green on GitHub Actions `ubuntu-latest`).
- **Full V3.3 Documentation Sync:** Unified `GEMINI.md`, `CLAUDE.md`, `PROJECT_MAP.md`, `ARCHITECTURE.md`, `V3_ARCHITECTURE.md`, `AGENT_ONBOARDING_GUIDE.md`, `CHANGELOG.md`, and `fikra_v3/__init__.py` to V3.3.

## [3.2.0] — 2026-11-22
### Added
- **Visual Intelligence Layer (`fikra_v3/visual_intelligence.py`):** 5-level `VISUAL_REVIEW_STATUS`, truthful reference access verification, real FFmpeg contact sheet extraction, 7-dimension analysis card, 6-criteria weighted style comparison, 15-point prompt QA scorer, and adaptive interview questions (`tests/test_v32_visual_intelligence.py`).

## [3.1.1] — 2026-11-21
### Fixed
- Resolved `FIK-004`..`FIK-019` production-readiness issues: locked decision overwrite guard, strict state machine transitions, FFmpeg `blackdetect` + SHA-256 bound readiness QA, logo regex & registry sync, `music.py` quarantine guard, and Remotion TypeScript `^5.7.2` alignment.

## [3.1.0] — 2026-11-21 (Branch: `development/v3.0` / `main`)
### Added
- **Interactive One-Question-at-a-Time Interview & Visual Hook Narrative Arc** (`Problem -> Escalation -> Resolution`) in `ACTIVATION_PROMPT.md` and `fikra_v3/prompt_compiler.py`.
- **Mandatory Stage Closure Footer** (`format_stage_footer()`) in `fikra_v3/project_state.py` enforcing explicit user approval after every stage.
- **Real FFmpeg Black-Frame QC (`detect_black_frames()`)** in `fikra_v3/media_intelligence.py` catching unintended black frames/flashes programmatically.
- **Focused Publishing Pack Generator (`generate_publishing_pack()`)** enforcing 5–8 hashtags, cover text, short Arabic description, and comment hook.
- **Strict NO-MUSIC Default & 2D/Motion Non-Photorealistic Human Identity Guardrail** across all prompts and workflows.
- **New Automated Test Suite (`tests/test_v31_upgrades.py`)** verifying all V3.1.0 features including live FFmpeg black-frame detection.

## [3.0.0-rc.1] — 2026-11-21 (Branch: `development/v3.0`)
### Added
- **Agent-First Entry Layer:** `AGENTS.md` (Single Source of Truth), `GEMINI.md`, `CLAUDE.md`, `README.md`, `AGENT_ONBOARDING_GUIDE.md`, `PROJECT_MAP.md`, `SYSTEM_MANIFEST.json`, `V3_ARCHITECTURE.md`, `ARCHITECTURE.md`, `CONTRIBUTING.md`, `SECURITY.md`, `.gitignore`.
- **Executable `fikra_v3` Package (All 15 Features A–O + CLI):** AI Context Loader, Knowledge Graph (`KNOWLEDGE_GRAPH.json`), Asset Intelligence (`ASSET_REGISTRY.{{json,csv,sqlite}}`), Prompt Compiler, Project State Engine, SHA-256 Approval Protection, Style Recommender, real FFmpeg Media Intelligence, Arabic QA Engine, 4-Persona Multi-Agent Review, Evidence-Gated Production Readiness Scorer, Regression Guard, Model Adapter Layer, Automatic Integrity Validator, Project Bootstrap Generator.
- **Immutable Baseline Preservation:** `archive/baseline_manifests/` storing exact SHA-256 manifests for V1.0 (271 files) and V2.0 (284 files) without modifying `main`.
- **Automated Testing & CI:** Comprehensive `tests/` suite (unit, real FFmpeg media, Arabic RTL, Node timeline, integrity, regression) and `.github/workflows/ci.yml`.
- **Remotion Additions:** `SceneTransition.tsx`, `scripts/validate-timeline.mjs`, and populated 13-word Arabic `src/data/words.json`.

### Fixed
- **ISS-001 (CRITICAL):** Replaced stale V1.0-identical `TEST_RESULTS.md` with freshly executed V3.0 test reports.
- **ISS-002 (CRITICAL):** Eliminated silent Arabic word truncation in `ArabicCaptionOverlay.tsx` via rolling `paginateWords()` and fixed scene-offset sync via `sceneOffsetSec`.
- **ISS-003 (HIGH):** Upgraded `AudioSpectrumBar.tsx` to consume real FFmpeg RMS envelopes (`mode="real_audio"`) instead of misrepresenting synthetic sine waves.
- **ISS-004 (HIGH):** Populated Remotion `src/Video.tsx` `SCENES` registry with `SampleFikraHook` and `FikraChannelOutro`.
- **ISS-005 (HIGH):** Repaired all 28 broken local links in `04_LOGO_ANIMATION_LIBRARY/`.
- **ISS-006 (HIGH):** Built unified 100%-coverage `ASSET_REGISTRY.{{json,csv,sqlite}}` + `KNOWLEDGE_GRAPH.json`.
- **ISS-008 (MEDIUM):** Fixed invalid `typescript: 7.0.2` pin in Remotion `package.json` to `^5.7.2`.
- **ISS-009 (MEDIUM):** Upgraded `fikra_media_qa_pipeline.py` with real FFmpeg `volumedetect`, `silencedetect`, RMS envelope, and Arabic SRT QA.

## [2.0.0] — 2026-11-20 (Tag: `v2.0.0-baseline` on `main`)
- Added `FIKRA_STUDIO_V2_HUB.html`, HyperFrames HTML5 starter, Remotion V2 components, and printable Storyboard template.

## [1.0.0] — 2026-11-20
- Initial archive: Central Mode Router, 32 visual styles, 17 logo animations, 52 reference videos, and `fikra-studio` skill.
