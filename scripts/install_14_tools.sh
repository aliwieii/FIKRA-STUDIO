#!/usr/bin/env bash
# Safe, idempotent shallow-clone installer for the 14 open-source tools
# from Ikhtiar Dhaki's reel (https://www.facebook.com/reel/2235782253714567).
# Keeps all external repos isolated outside FIKRA-STUDIO git history
# (especially AGPL-3.0 OpenMontage).
#
# Usage:
#   bash scripts/install_14_tools.sh           # clone all 14 repos (~3.7 GB)
#   bash scripts/install_14_tools.sh --lite    # skip heavy repos (08, 09, 12)
#   bash scripts/install_14_tools.sh --p0-only # clone only zero-key P0 repos

set -euo pipefail

DEST_ROOT="${FIKRA_TOOLS_DIR:-$HOME/fikra-tools-14}"
MODE="all"
for arg in "$@"; do
  case "$arg" in
    --lite) MODE="lite" ;;
    --p0-only) MODE="p0" ;;
    -h|--help)
      sed -n '2,12p' "$0"
      exit 0
      ;;
  esac
done

mkdir -p "$DEST_ROOT"
echo "Installing tools (mode=$MODE) -> $DEST_ROOT"

# Format: dir|url|tier|heavy
REPOS=(
  "01_claude-video|https://github.com/bradautomates/claude-video.git|p0|0"
  "02_apify-mcp-server|https://github.com/apify/apify-mcp-server.git|p2|0"
  "03_youtube-mcp-server|https://github.com/ZubeidHendricks/youtube-mcp-server.git|p2|0"
  "04_anything-to-notebooklm|https://github.com/joeseesun/qiaomu-anything-to-notebooklm.git|p3|0"
  "05_youtube-agent-skill|https://github.com/Jakeschincariol/youtube-agent-skill.git|p0|0"
  "06_instagram-agent-skill|https://github.com/Jakeschincariol/instagram-agent-skill.git|p0|0"
  "07_video-shotcraft|https://github.com/Vincentwei1021/video-shotcraft.git|p0|0"
  "08_openmotion|https://github.com/nexu-io/openmotion.git|p1|1"
  "09_stickman-video-director|https://github.com/doorlessai/stickman-video-director.git|p1|1"
  "10_remotion-skills|https://github.com/remotion-dev/skills.git|p0|0"
  "11_ffmpeg-skill|https://github.com/kajisho5/ffmpeg-skill.git|p0|0"
  "12_herk-edit-kit|https://github.com/nateherkai/herk-edit-kit.git|p0|1"
  "13_claude-shorts|https://github.com/AgriciDaniel/claude-shorts.git|p1|0"
  "14_openmontage|https://github.com/OpenMontageInc/OpenMontage.git|p1|0"
)

for entry in "${REPOS[@]}"; do
  IFS='|' read -r dir url tier heavy <<< "$entry"
  if [[ "$MODE" == "p0" && "$tier" != "p0" ]]; then
    echo "SKIP ($MODE): $dir"
    continue
  fi
  if [[ "$MODE" == "lite" && "$heavy" == "1" ]]; then
    echo "SKIP (heavy in --lite): $dir"
    continue
  fi
  target="$DEST_ROOT/$dir"
  if [[ -d "$target/.git" ]]; then
    echo "EXISTS: $dir ($(du -sh "$target" | cut -f1))"
  else
    git clone --depth 1 --quiet "$url" "$target"
    echo "CLONED: $dir ($(du -sh "$target" | cut -f1))"
  fi
done

cat <<'EOF'

Done! Security & FIKRA-STUDIO reminders:
- 14_openmontage is AGPL-3.0: keep it strictly isolated outside FIKRA-STUDIO.
- 04_anything-to-notebooklm docs mention paywall bypass: do not use bypass features.
- Disable BGM / music templates in 07_video-shotcraft, 08_openmotion, and 11_ffmpeg-skill.
- Never commit APIFY_TOKEN, YOUTUBE_API_KEY, or other secrets.
EOF
