#!/usr/bin/env python3
"""Query and verify the 14 verified open-source tools integrated into FIKRA STUDIO.

Examples:
  python3 scripts/fikra_tools_router.py --summary
  python3 scripts/fikra_tools_router.py --mode STICKMAN_COMEDY_MODE
  python3 scripts/fikra_tools_router.py --search transition
  python3 scripts/fikra_tools_router.py --verify-local
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REGISTRY_PATH = ROOT / "catalog" / "REEL_14_TOOLS_REGISTRY.json"
INVENTORY_PATH = ROOT / "catalog" / "REEL_14_TOOLS_DEEP_INVENTORY.json"
DEFAULT_TOOLS_DIR = Path(os.environ.get("FIKRA_TOOLS_DIR", str(Path.home() / "fikra-tools-14")))


def load_data() -> tuple[dict, dict]:
    reg = json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))
    inv = json.loads(INVENTORY_PATH.read_text(encoding="utf-8"))
    return reg, inv


def _tool_version(cmd: list[str]) -> str:
    if shutil.which(cmd[0]) is None:
        return "MISSING"
    try:
        out = subprocess.check_output(cmd, stderr=subprocess.STDOUT, text=True, timeout=5)
        return out.splitlines()[0].strip()[:80]
    except Exception:
        return "ERROR"


def cmd_summary(reg: dict, inv: dict) -> dict:
    sc = inv["deep_contents"]["07_video-shotcraft"]
    om = inv["deep_contents"]["08_openmotion"]
    opm = inv["deep_contents"]["14_openmontage"]
    return {
        "total_tools": reg["total_tools"],
        "modes_covered": len(inv["mode_routing"]),
        "shotcraft_cards": sc["total_shot_cards"],
        "shotcraft_categories": sc["categories_count"],
        "openmotion_safe_skills": om["safe_skills_count"],
        "openmotion_music_excluded": om["music_excluded_skills"],
        "openmontage_safe_skills": len(opm["safe_skills"]),
        "openmontage_music_excluded": opm["music_excluded_skills"],
        "global_guardrails": inv["fikra_global_guardrails"],
    }


def cmd_mode(reg: dict, inv: dict, mode: str) -> dict:
    routing = inv["mode_routing"]
    if mode not in routing:
        raise SystemExit(f"Unknown mode '{mode}'. Valid modes: {', '.join(sorted(routing))}")
    allowed_dirs = set(routing[mode])
    tools = [t for t in reg["tools"] if t["local_dir"] in allowed_dirs]
    details = {d: inv["deep_contents"].get(d, {}) for d in routing[mode]}
    return {
        "mode": mode,
        "recommended_tools": [
            {
                "index": t["index"],
                "local_dir": t["local_dir"],
                "name": t["name_in_reel"],
                "repo": t["repo"],
                "license": t["license"],
                "priority": t["priority"],
                "requires_paid_api": t["requires_paid_api"],
                "notes": t["fikra_notes"],
            }
            for t in tools
        ],
        "deep_details": details,
        "guardrails": inv["fikra_global_guardrails"],
    }


def cmd_search(reg: dict, inv: dict, query: str) -> dict:
    q = query.lower()
    matches = []
    # Search tool summaries
    for t in reg["tools"]:
        blob = json.dumps(t, ensure_ascii=False).lower()
        if q in blob:
            matches.append({"type": "tool", "local_dir": t["local_dir"], "name": t["name_in_reel"], "url": t["url"]})
    # Search shotcraft cards
    for cat, cards in inv["deep_contents"]["07_video-shotcraft"]["shot_categories"].items():
        for c in cards:
            if q in cat.lower() or q in c.lower():
                matches.append({"type": "shot_card", "local_dir": "07_video-shotcraft", "category": cat, "card": c})
    # Search skill lists
    for k in ("05_youtube-agent-skill", "06_instagram-agent-skill", "10_remotion-skills", "12_herk-edit-kit"):
        for sk in inv["deep_contents"][k].get("skills", []):
            if q in sk.lower():
                matches.append({"type": "skill", "local_dir": k, "skill": sk})
    return {"query": query, "count": len(matches), "matches": matches[:50]}


def cmd_verify_local(reg: dict, tools_dir: Path) -> dict:
    installed = []
    missing = []
    for t in reg["tools"]:
        target = tools_dir / t["local_dir"]
        if (target / ".git").exists():
            installed.append(t["local_dir"])
        else:
            missing.append(t["local_dir"])
    env_status = {
        "GEMINI_API_KEY": "SET" if os.environ.get("GEMINI_API_KEY") else "UNSET",
        "YOUTUBE_API_KEY": "SET" if os.environ.get("YOUTUBE_API_KEY") else "UNSET",
        "APIFY_TOKEN": "SET" if os.environ.get("APIFY_TOKEN") else "UNSET",
    }
    return {
        "tools_dir": str(tools_dir),
        "installed_count": len(installed),
        "missing_count": len(missing),
        "installed": installed,
        "missing": missing,
        "runtime": {
            "python3": _tool_version(["python3", "--version"]),
            "node": _tool_version(["node", "--version"]),
            "ffmpeg": _tool_version(["ffmpeg", "-version"]),
            "muse": _tool_version(["muse", "--version"]),
        },
        "optional_env_keys": env_status,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="FIKRA STUDIO 14-Tools Router & Verifier")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--summary", action="store_true", help="Print high-level counts and guardrails")
    g.add_argument("--mode", help="Return tools and deep details for a FIKRA mode")
    g.add_argument("--search", help="Search across tools, skills, and Shotcraft cards")
    g.add_argument("--verify-local", action="store_true", help="Verify local clone presence and runtime tools")
    ap.add_argument("--tools-dir", default=str(DEFAULT_TOOLS_DIR), help="Path to cloned 14 tools directory")
    args = ap.parse_args()

    reg, inv = load_data()
    if args.summary:
        res = cmd_summary(reg, inv)
    elif args.mode:
        res = cmd_mode(reg, inv, args.mode)
    elif args.search:
        res = cmd_search(reg, inv, args.search)
    else:
        res = cmd_verify_local(reg, Path(args.tools_dir))

    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
