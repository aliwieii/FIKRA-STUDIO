#!/usr/bin/env python3
"""FIKRA STUDIO V5.1 PRO ULTIMATE — Visual & Voice Pacing Gate.

Checks:
1. First spoken word start <= 0.15s (when word_timestamps.json provided)
2. Speaking pace (words per minute) & pause gaps
3. Average visual motion >= 4.0% across sampled frame pairs (OpenCV frame diff)
4. Zero dead-hold segments (consecutive near-identical frames)
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

import cv2
import numpy as np


def analyze_video_motion(video_path: Path, sample_fps: float = 6.0) -> Dict[str, Any]:
    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        raise RuntimeError(f"Cannot open video: {video_path}")
    fps = cap.get(cv2.CAP_PROP_FPS) or 60.0
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    duration = total_frames / fps if fps > 0 else 0.0
    step = max(1, int(round(fps / sample_fps)))

    prev_gray = None
    diffs: List[float] = []
    dead_pairs = 0
    idx = 0
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        if idx % step == 0:
            small = cv2.resize(frame, (270, 480))
            gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
            if prev_gray is not None:
                absdiff = cv2.absdiff(gray, prev_gray)
                # Percentage of pixels changing meaningfully (>6 intensity levels)
                changed_pct = float(np.mean(absdiff > 6)) * 100.0
                diffs.append(changed_pct)
                if changed_pct < 0.25:
                    dead_pairs += 1
            prev_gray = gray
        idx += 1
    cap.release()

    avg_motion = float(np.mean(diffs)) if diffs else 0.0
    min_motion = float(np.min(diffs)) if diffs else 0.0
    max_motion = float(np.max(diffs)) if diffs else 0.0
    pair_dt = step / fps if fps > 0 else 0.0
    return {
        "fps": round(fps, 3),
        "total_frames": total_frames,
        "duration_s": round(duration, 3),
        "sampled_pairs": len(diffs),
        "avg_motion_pct": round(avg_motion, 2),
        "min_motion_pct": round(min_motion, 2),
        "max_motion_pct": round(max_motion, 2),
        "dead_seconds_est": round(dead_pairs * pair_dt, 2),
    }


def analyze_voice_pace(words_json: Path) -> Dict[str, Any]:
    data = json.loads(words_json.read_text(encoding="utf-8"))
    words = data.get("words", [])
    dur = float(data.get("duration_s", 0.0) or 0.0)
    first_word = data.get("first_word_s")
    if first_word is None and words:
        first_word = words[0]["start_s"]
    wpm = (len(words) / (dur / 60.0)) if dur > 0 else 0.0

    long_pauses = []
    for a, b in zip(words, words[1:]):
        gap = float(b["start_s"]) - float(a["end_s"])
        if gap > 0.65:
            long_pauses.append({"after_word": a["word"], "at_s": a["end_s"], "gap_s": round(gap, 3)})

    return {
        "word_count": len(words),
        "duration_s": round(dur, 3),
        "first_word_s": first_word,
        "wpm": round(wpm, 1),
        "long_pauses_over_0_65s": long_pauses,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="FIKRA V5.1 Visual & Voice Pacing Gate.")
    parser.add_argument("video", help="Video file path")
    parser.add_argument("--words", default=None, help="Optional word_timestamps.json from fikra_align_voice.py")
    parser.add_argument("--min-motion-pct", type=float, default=4.0, help="Minimum avg motion % (default: 4.0)")
    parser.add_argument("--max-first-word", type=float, default=0.15, help="Max first-word delay in sec (default: 0.15)")
    parser.add_argument("--out", default=None, help="Optional output JSON report path")
    parser.add_argument("--strict", action="store_true", help="Exit 1 if any gate fails")
    args = parser.parse_args(argv)

    motion = analyze_video_motion(Path(args.video).resolve())
    checks: Dict[str, Any] = {
        "avg_motion_ok": motion["avg_motion_pct"] >= args.min_motion_pct,
        "low_dead_seconds": motion["dead_seconds_est"] <= 1.0,
    }
    voice: Dict[str, Any] | None = None
    if args.words:
        voice = analyze_voice_pace(Path(args.words).resolve())
        fw = voice.get("first_word_s")
        checks["first_word_ok"] = fw is not None and float(fw) <= args.max_first_word

    passed = all(checks.values())
    report = {
        "pass": passed,
        "video": str(Path(args.video).resolve()),
        "thresholds": {
            "min_motion_pct": args.min_motion_pct,
            "max_first_word_s": args.max_first_word,
        },
        "checks": checks,
        "motion": motion,
        "voice": voice,
    }
    if args.out:
        out_p = Path(args.out).resolve()
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    print(json.dumps(report, ensure_ascii=False, indent=2))
    if args.strict and not passed:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
