# SKILLS AUDIT — FIKRA STUDIO V3.0

> **Audit Policy:** Every candidate skill from `skills.sh` and GitHub was audited for publisher reputation, install adoption, license, script risk, and compatibility with Gemini, Antigravity, Claude, and ChatGPT.
> **Environment Note:** Because the engineering sandbox runs offline (no outbound internet access to npm/GitHub from shell), `npx skills add` was NOT executed in-VM; exact verified installation commands are documented below for local/CI execution.

## Selected Core Skills (High Value, Verified Publishers)

| # | Skill Name | Publisher / Source | Adoption & Activity | License / Risk | Gemini & Antigravity Compatibility | Reason for Selection | Install Command |
|---|---|---|---|---|---|---|---|
| 1 | `find-skills` | `vercel-labs/skills` ([GitHub](https://github.com/vercel-labs/skills)) | 4.0M–4.5M installs on [skills.sh](https://www.skills.sh/) | Open-source / Low risk (discovery CLI) | **Compatible** (standard `SKILL.md` format; already present in user skills) | Official discovery entry point for the open agent skills ecosystem. | `npx skills add https://github.com/vercel-labs/skills --skill find-skills` |
| 2 | `remotion-best-practices` | `remotion-dev/skills` ([GitHub](https://github.com/remotion-dev/skills)) | 875.8K installs ([skills.sh](https://www.skills.sh/)), active Nov 2026 | Official vendor skill (Remotion license applies to renderer) / Low risk | **Compatible** (Agent Skills standard; works across Gemini/Claude/Cursor) | Authoritative rules for frame-driven animations, timing, audio sync, and rendering in `MOTALIM_REMOTION_VIDEO_TEMPLATE`. | `npx skills add remotion-dev/skills --skill remotion-best-practices` |
| 3 | `hyperframes-cli` | `heygen-com/hyperframes` ([GitHub](https://github.com/heygen-com/hyperframes)) | 1.6M installs, ~86k repo stars, updated Nov 2026 | Official vendor skill / Low-Medium (runs local CLI) | **Compatible** (standard `SKILL.md`) | Directly powers `HYPERFRAMES_HTML_VIDEO_TEMPLATE` deterministic HTML-to-video pipeline. | `npx skills add https://github.com/heygen-com/hyperframes --skill hyperframes-cli` |
| 4 | `systematic-debugging` | `obra/superpowers` ([GitHub](https://github.com/obra/superpowers)) | 306.5K installs, MIT License | MIT / Low risk (methodology-only) | **Compatible** (pure workflow instructions; Antigravity fork also exists) | Enforces 4-phase root-cause investigation (`DISCOVER → REPRODUCE → ROOT CAUSE → FIX`) matching Section 13. | `npx skills add obra/superpowers --skill systematic-debugging` |
| 5 | `test-driven-development` | `obra/superpowers` ([GitHub](https://github.com/obra/superpowers)) | Core tier of `obra/superpowers` pack | MIT / Low risk (methodology-only) | **Compatible** | Enforces failing-test-first regression discipline for Arabic QA, approval locking, and integrity checks. | `npx skills add obra/superpowers --skill test-driven-development` |
| 6 | `requesting-code-review` | `obra/superpowers` ([GitHub](https://github.com/obra/superpowers)) | 262.4K installs | MIT / Low risk | **Compatible** | Structured independent review checklist before marking any milestone or PR ready. | `npx skills add obra/superpowers --skill requesting-code-review` |
| 7 | `improve-codebase-architecture` | `mattpocock/skills` ([GitHub](https://github.com/mattpocock/skills)) | 1.2M installs, active Nov 2026 | Open-source / Low-Medium (advisory; note GitHub issue #923 warns to always re-verify UI after refactors) | **Compatible** | Guides deep module boundaries and reduces shallow/duplicated glue files across FIKRA STUDIO. | `npx skills add https://github.com/mattpocock/skills --skill improve-codebase-architecture` |
| 8 | `open-sourcing` & `audit-context-building` | `trailofbits/skills` ([GitHub](https://github.com/trailofbits/skills)) | Official security firm (Trail of Bits), active Oct–Nov 2026 | Open-source / Low risk (audit workflows) | **Compatible** (multi-agent audit patterns) | Secret-scanning checklist before GitHub publication (`SECURITY.md`, zero leaked credentials in logs/CI). | `npx skills add trailofbits/skills` |
| 9 | `frontend-design` | `anthropics/skills` ([GitHub](https://github.com/anthropics/skills)) | 1.0M+ installs | Official vendor skill / Low risk | **Compatible** | Supports RTL Command Hub and Storyboard HTML design standards. | `npx skills add anthropics/skills --skill frontend-design` |

## Rejected / Excluded Skills
- **Unverified community forks & <100-install skills** (e.g., third-party mirrors or unmaintained forks): Rejected per Security Audit policy.
- **Overlapping duplicate skills** (e.g., installing both `obra/superpowers` debugging and `mattpocock/skills` diagnosing-bugs): Rejected to avoid trigger collision across agents.
- **Community HyperFrames skills** (`heygen-com/hyperframes-community-skills`): Excluded from default set because upstream explicitly notes they are uncurated and can execute arbitrary shell/network actions.

## 2026-12-29 Live GitHub Audit — 14-Tool Content Pack (`~/fikra-tools-14/`)
All 14 repositories referenced in the Ikhtiar Dhaki reel (`https://www.facebook.com/reel/2235782253714567`) were live-verified via GitHub API, shallow-cloned outside git history (`3.7 GB`), and audited for `SKILL.md`, `LICENSE`, env keys, and FIKRA safety rules:
- **Machine-Readable Registry & Deep Inventory:** [`catalog/REEL_14_TOOLS_REGISTRY.json`](catalog/REEL_14_TOOLS_REGISTRY.json) & [`catalog/REEL_14_TOOLS_DEEP_INVENTORY.json`](catalog/REEL_14_TOOLS_DEEP_INVENTORY.json)
- **Mode Routing & Hard Exclusions:** [`01_SYSTEM_CORE/TOOLS_14_ROUTING_MAP.md`](01_SYSTEM_CORE/TOOLS_14_ROUTING_MAP.md)
- **CLI Router & Safe Installer:** `python3 scripts/fikra_tools_router.py --summary` · `bash scripts/install_14_tools.sh --p0-only`
- **Hard Safety Exclusions:** `14_openmontage` (`AGPL-3.0`) kept strictly external; all BGM/music skills/flags excluded (`--music`, `ai-music-album`, `venice-audio-music`, `music-sourcing-and-license.md`, `acestep`, `lyria`, `music`, `music-to-video`); paywall-bypass notes in `04_anything-to-notebooklm` strictly forbidden.

