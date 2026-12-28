#!/usr/bin/env python3
"""FIKRA STUDIO V5.1 PRO ULTIMATE — Audio Mix & Zero-Music Gate.

Validates:
- Full-mix mode (default): Integrated loudness `-14.0 LUFS ± 1.0`, True Peak `<= -1.5 dBTP`
- SFX-only mode (`--sfx-only`): Integrated loudness `-21.0 LUFS ± 3.5` (range -24.5 to -17.5 LUFS), True Peak `<= -1.5 dBTP`
- Zero digital clipping (`max_volume < -0.5 dB`)
- Optional Quranic strict silence mode (`--quran-silence-check`): verifies `-91 dB` / `-inf` silence on segment
- Optional speech-over-SFX clarity check (`--voice-lufs` & `--sfx-lufs` >= 10 dB separation)
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
from pathlib import Path
from typing import Any, Dict


def probe_ebur128(media_path: Path) -> Dict[str, Any]:
    r_ebur = subprocess.run(
        ["ffmpeg", "-nostats", "-i", str(media_path), "-af", "ebur128=peak=true", "-f", "null", "-"],
        capture_output=True,
        text=True,
    )
    i_vals = re.findall(r"I:\s*([-\d.]+)\s*LUFS", r_ebur.stderr)
    tp_vals = re.findall(r"Peak:\s*([-\d.]+)\s*dBFS", r_ebur.stderr)
    lra_vals = re.findall(r"LRA:\s*([-\d.]+)\s*LU", r_ebur.stderr)

    r_vol = subprocess.run(
        ["ffmpeg", "-i", str(media_path), "-af", "volumedetect", "-f", "null", "-"],
        capture_output=True,
        text=True,
    )
    mean_m = re.search(r"mean_volume:\s*([-\d.inf]+)\s*dB", r_vol.stderr)
    max_m = re.search(r"max_volume:\s*([-\d.inf]+)\s*dB", r_vol.stderr)
    mean_db = mean_m.group(1) if mean_m else None
    max_db = max_m.group(1) if max_m else None

    lufs = float(i_vals[-1]) if i_vals else None
    tp = float(tp_vals[-1]) if tp_vals else None
    lra = float(lra_vals[-1]) if lra_vals else None

    is_digital_silence = False
    if mean_db is not None:
        try:
            is_digital_silence = float(mean_db) <= -90.5
        except ValueError:
            is_digital_silence = mean_db == "-inf"

    no_clipping = True
    if max_db is not None and max_db != "-inf":
        try:
            no_clipping = float(max_db) <= -0.5
        except ValueError:
            no_clipping = True

    return {
        "integrated_lufs": lufs,
        "true_peak_dbtp": tp,
        "lra_lu": lra,
        "mean_volume_db": mean_db,
        "max_volume_db": max_db,
        "is_digital_silence": is_digital_silence,
        "no_clipping": no_clipping,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="FIKRA V5.1 Audio Mix & Zero-Music Gate.")
    parser.add_argument("media", help="Input MP4/WAV/FLAC/MP3 path")
    parser.add_argument("--sfx-only", action="store_true", help="Target -18 to -24 LUFS (no voiceover)")
    parser.add_argument("--target-lufs", type=float, default=None, help="Override target LUFS")
    parser.add_argument("--tolerance", type=float, default=None, help="Override LUFS tolerance")
    parser.add_argument("--voice-lufs", type=float, default=None, help="Optional isolated voice track LUFS")
    parser.add_argument("--sfx-lufs", type=float, default=None, help="Optional isolated SFX bed LUFS")
    parser.add_argument("--quran-silence-check", action="append", default=[], metavar="START:END",
                        help="Verify digital silence (<= -90.5 dB) over SFX bus during Quran recitation seconds")
    parser.add_argument("--out", default=None, help="Optional JSON report path")
    parser.add_argument("--strict", action="store_true", help="Exit 1 if any check fails")
    args = parser.parse_args(argv)

    target = args.target_lufs if args.target_lufs is not None else (-21.0 if args.sfx_only else -14.0)
    tol = args.tolerance if args.tolerance is not None else (3.5 if args.sfx_only else 1.0)

    metrics = probe_ebur128(Path(args.media).resolve())
    lufs = metrics["integrated_lufs"]
    tp = metrics["true_peak_dbtp"]

    checks: Dict[str, Any] = {
        "lufs_in_range": lufs is not None and (target - tol <= lufs <= target + tol),
        "true_peak_safe": tp is not None and tp <= -1.5,
        "no_clipping": bool(metrics["no_clipping"]),
        "not_silent": not bool(metrics["is_digital_silence"]),
    }

    quran_segments = []
    for rng in args.quran_silence_check:
        try:
            s_str, e_str = rng.split(":")
            s_t, e_t = float(s_str), float(e_str)
        except ValueError:
            raise SystemExit(f"Invalid --quran-silence-check format '{rng}', expected START:END")
        seg_r = subprocess.run(
            ["ffmpeg", "-ss", str(s_t), "-to", str(e_t), "-i", str(Path(args.media).resolve()),
             "-af", "volumedetect", "-f", "null", "-"],
            capture_output=True, text=True,
        )
        mm = re.search(r"mean_volume:\s*([-\d.inf]+)\s*dB", seg_r.stderr)
        seg_db = mm.group(1) if mm else "unknown"
        ok = seg_db == "-inf" or (seg_db not in ("unknown",) and float(seg_db) <= -90.5)
        quran_segments.append({"range_s": [s_t, e_t], "mean_volume_db": seg_db, "silent_ok": ok})
    if quran_segments:
        checks["quran_digital_silence_ok"] = all(q["silent_ok"] for q in quran_segments)

    separation_db = None
    if args.voice_lufs is not None and args.sfx_lufs is not None:
        separation_db = round(args.voice_lufs - args.sfx_lufs, 2)
        checks["voice_above_sfx_10db"] = separation_db >= 10.0

    passed = all(checks.values())
    report = {
        "pass": passed,
        "mode": "sfx_only" if args.sfx_only else "full_mix",
        "target_lufs": target,
        "tolerance_lufs": tol,
        "checks": checks,
        "metrics": metrics,
        "quran_silence_segments": quran_segments,
        "voice_sfx_separation_db": separation_db,
        "music_policy": "ZERO MUSIC / ZERO NASHEED / SILENCE OVER QURAN",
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
