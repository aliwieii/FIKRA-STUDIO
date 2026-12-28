# FIKRA STUDIO V5.1 PRO ULTIMATE — Assets-First Universal Creative Production System

> **AI Agents Start Here:** Read [`ACTIVATION_PROMPT.md`](ACTIVATION_PROMPT.md), [`AGENTS.md`](AGENTS.md), [`MUSE_V51_DIRECTOR_MANUAL.md`](MUSE_V51_DIRECTOR_MANUAL.md), [`references/V50_ASSETS_AND_SMOOTHNESS_CONSTITUTION.md`](references/V50_ASSETS_AND_SMOOTHNESS_CONSTITUTION.md), and [`SYSTEM_MANIFEST.json`](SYSTEM_MANIFEST.json).


[![Version](https://img.shields.io/badge/version-5.1.0--ULTIMATE-gold.svg)](CHANGELOG.md)
[![Branch](https://img.shields.io/badge/branch-main-emerald.svg)](V3_DEVELOPMENT_PLAN.md)
[![Architecture](https://img.shields.io/badge/architecture-GSAP%2016--Bezier%20%7C%2060fps-blue.svg)](MUSE_V51_DIRECTOR_MANUAL.md)

**FIKRA STUDIO V5.0 PRO** combines the executable **Agent-First Creative Production System** (`fikra_v3`) with an **Assets-First & 60fps Smoothness Pipeline**: Headless Blender 3D studio hero assets, HarfBuzz/Chromium `2x` Arabic RTL overlays, EffectCraft CLI v0.27.0 + 8 WASM plugins, lazy-loaded Google Drive MediaFire vault (5,215 files / 1,403 clean CC0 SFX), and a mandatory 30-frame Visual QA Gate.

## Start Here (For AI Agents & Engineers)
- **Single Source of Truth:** [`AGENTS.md`](AGENTS.md)
- **Thin Platform Routers:** [`GEMINI.md`](GEMINI.md) · [`CLAUDE.md`](CLAUDE.md)
- **60-Second Onboarding:** [`AGENT_ONBOARDING_GUIDE.md`](AGENT_ONBOARDING_GUIDE.md)
- **Machine-Readable Manifest:** [`SYSTEM_MANIFEST.json`](SYSTEM_MANIFEST.json)
- **Architecture & Map:** [`V3_ARCHITECTURE.md`](V3_ARCHITECTURE.md) · [`PROJECT_MAP.md`](PROJECT_MAP.md)

## Quick Start (Zero External Python Dependencies)
```bash
# 1. Load minimal context for any operating mode
python3 -m fikra_v3 context --mode FIKRA_CHANNEL_MODE --style STY-001

# 2. Query the Knowledge Graph (Style Specs + Prompt + Ref Videos + Engine)
python3 -m fikra_v3 graph --style STY-001

# 3. Recommend styles for a topic
python3 -m fikra_v3 recommend --topic "الكون والثقوب السوداء" --mode FIKRA_CHANNEL_MODE

# 4. Scaffold a new project workspace
python3 -m fikra_v3 bootstrap --out /tmp/demo_proj --id DEMO-01 --title "تجربة" --mode UNIVERSAL_VIDEO_MODE

# 5. Run full automated QA, Integrity & Regression checks
python3 -m unittest discover -s tests -v
python3 -m fikra_v3 integrity
python3 -m fikra_v3 regression
node 08_PROJECT_ASSETS/CODE_AND_SCRIPTS/MOTALIM_REMOTION_VIDEO_TEMPLATE/scripts/validate-timeline.mjs
```

## Version Map
| Version | Status | Highlights |
|---|---|---|
| **V1.0** | Immutable Baseline (`archive/baseline_manifests/v1_core_sha256_manifest.json`) | 271 files: Central Mode Router, 32 visual styles, 17 logo animations, 52 reference video cards. |
| **V2.0** | Tagged `v2.0.0-baseline` on `main` (284 files) | RTL Command Hub, Remotion 4 starter, HyperFrames HTML starter, visual storyboard. |
| **V3.0 RC** | Active on `development/v3.0` | Agent-First entrypoints, 15 executable `fikra_v3` modules (A–O), unified JSON/CSV/SQLite Asset Registry + Knowledge Graph, fixed Remotion Arabic pagination & real FFmpeg audio analysis, 0 broken links, automated CI & regression tests. |
| **V5.0 PRO** | Current (`main`) | Assets-First & Smoothness Constitution (`references/V50_ASSETS_AND_SMOOTHNESS_CONSTITUTION.md`), `scripts/smoothness_v5.{py,ts}`, `scripts/render_arabic_harfbuzz.py`, `scripts/blender_hero_asset.py`, `scripts/qa_contact_sheet.py`, and lazy-load Google Drive MediaFire/SFX vault links (`references/DRIVE_ASSET_INDEX_LINKS.json`). |

## Core Governance & Reports
- [`V3_DEVELOPMENT_PLAN.md`](V3_DEVELOPMENT_PLAN.md) · [`SKILLS_AUDIT.md`](SKILLS_AUDIT.md) · [`ISSUES_REGISTER.md`](ISSUES_REGISTER.md)
- [`MIGRATION_MAP.md`](MIGRATION_MAP.md) · [`TEST_STRATEGY.md`](TEST_STRATEGY.md) · [`TEST_RESULTS.md`](TEST_RESULTS.md)
- [`REGRESSION_REPORT.md`](REGRESSION_REPORT.md) · [`V3_READINESS_REPORT.md`](V3_READINESS_REPORT.md) · [`SECURITY.md`](SECURITY.md)
