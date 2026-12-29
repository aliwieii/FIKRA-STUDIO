#!/usr/bin/env python3
"""FIKRA STUDIO V6.0 — Cinema Post-Processing & 3D Film LUT Pipeline.

Transforms crisp flat browser renders into organic filmic footage:
  1. Optional 180-deg shutter motion blur via tmix (120fps -> 60fps)
  2. Warm red-amber Halation bloom on highlights (>75%)
  3. Subtle ±1px RGB Chromatic Aberration (edge=smear)
  4. Generated 33x33x33 editorial Rec.709 3D LUT (.cube)
  5. Organic fine 35mm monochrome grain + gentle lens vignette
  6. Broadcast H.264 High L4.2, yuv420p, BT.709, tv range, +faststart
"""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path

import numpy as np


def generate_editorial_lut(out_cube: Path, size: int = 33, warm: float = 0.035) -> Path:
    """Create a subtle cinematic S-curve + cool shadows / warm highlights 3D LUT."""
    out_cube.parent.mkdir(parents=True, exist_ok=True)
    lin = np.linspace(0.0, 1.0, size)
    lines = [
        "TITLE \"FIKRA V6 Editorial Cinema Rec709\"",
        f"LUT_3D_SIZE {size}",
        "DOMAIN_MIN 0.0 0.0 0.0",
        "DOMAIN_MAX 1.0 1.0 1.0",
    ]
    for b in lin:
        for g in lin:
            for r in lin:
                # Soft filmic S-curve (gentle lift in blacks, controlled contrast roll-off)
                def scurve(x: float) -> float:
                    s = x * x * (3.0 - 2.0 * x)
                    return float(np.clip(0.012 + 0.976 * (0.68 * x + 0.32 * s), 0.0, 1.0))
                rr, gg, bb = scurve(float(r)), scurve(float(g)), scurve(float(b))
                luma = 0.2126 * rr + 0.7152 * gg + 0.0722 * bb
                # Cool teal shadow push, subtle warm amber highlight roll
                sh = max(0.0, 1.0 - luma * 2.2)
                hi = max(0.0, (luma - 0.55) / 0.45)
                rr = np.clip(rr - sh * 0.014 + hi * warm, 0.0, 1.0)
                gg = np.clip(gg + sh * 0.004 + hi * (warm * 0.35), 0.0, 1.0)
                bb = np.clip(bb + sh * 0.022 - hi * (warm * 0.55), 0.0, 1.0)
                lines.append(f"{rr:.5f} {gg:.5f} {bb:.5f}")
    out_cube.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out_cube


def apply_cinema_grade(
    in_video: Path,
    out_video: Path,
    lut_cube: Path | None = None,
    audio_path: Path | None = None,
    tmix_120_to_60: bool = False,
    halation_opacity: float = 0.16,
    grain_strength: int = 4,
    crf: int = 16,
) -> None:
    if lut_cube is None or not lut_cube.exists():
        lut_cube = generate_editorial_lut(out_video.parent / "editorial_cinema_rec709.cube")

    lut_esc = str(lut_cube.resolve()).replace("\\", "/").replace(":", "\\:")
    chain_prefix = "[0:v]tmix=frames=2:weights='1 1',fps=60," if tmix_120_to_60 else "[0:v]"
    fc = (
        f"{chain_prefix}format=rgb24,split=2[base][hi];"
        f"[hi]curves=r='0/0 0.74/0 1/1':g='0/0 0.84/0 1/0.42':b='0/0 0.90/0 1/0.18',gblur=sigma=12[halo];"
        f"[base][halo]blend=all_mode=screen:all_opacity={halation_opacity:.2f},"
        f"rgbashift=rh=-1:bh=1:edge=smear,"
        f"lut3d=file='{lut_esc}':interp=tetrahedral,"
        f"noise=alls={grain_strength}:allf=t+u,"
        f"vignette=angle=PI/7:eval=init,"
        f"format=yuv420p[vout]"
    )

    cmd = ["ffmpeg", "-y", "-v", "error", "-i", str(in_video)]
    if audio_path and audio_path.exists():
        cmd += ["-i", str(audio_path)]
    cmd += [
        "-filter_complex", fc,
        "-map", "[vout]",
    ]
    if audio_path and audio_path.exists():
        cmd += ["-map", "1:a", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest"]
    else:
        cmd += ["-map", "0:a?", "-c:a", "copy"]

    cmd += [
        "-c:v", "libx264", "-preset", "medium", "-crf", str(crf),
        "-profile:v", "high", "-level", "4.2",
        "-pix_fmt", "yuv420p",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-color_range", "tv",
        "-movflags", "+faststart",
        str(out_video),
    ]
    subprocess.run(cmd, check=True)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="FIKRA V6.0 FFmpeg Cinema Grade (Halation + RGB shift + 3D LUT + Grain + BT.709).")
    ap.add_argument("input", nargs="?", help="Input video path")
    ap.add_argument("--out", help="Output graded MP4 path")
    ap.add_argument("--lut", default=None, help="Optional .cube 3D LUT path")
    ap.add_argument("--audio", default=None, help="Optional master audio WAV/M4A override")
    ap.add_argument("--make-lut", default=None, help="Only generate editorial 3D LUT to this path and exit")
    ap.add_argument("--tmix", action="store_true", help="Apply 120fps->60fps 180-deg shutter blur")
    ap.add_argument("--halation", type=float, default=0.16)
    ap.add_argument("--grain", type=int, default=4)
    ap.add_argument("--crf", type=int, default=16)
    args = ap.parse_args(argv)

    if args.make_lut:
        p = generate_editorial_lut(Path(args.make_lut))
        print(f"OK LUT -> {p}")
        return 0
    if not args.input or not args.out:
        ap.error("Provide input and --out (or --make-lut).")
    apply_cinema_grade(
        in_video=Path(args.input).resolve(),
        out_video=Path(args.out).resolve(),
        lut_cube=Path(args.lut).resolve() if args.lut else None,
        audio_path=Path(args.audio).resolve() if args.audio else None,
        tmix_120_to_60=args.tmix,
        halation_opacity=args.halation,
        grain_strength=args.grain,
        crf=args.crf,
    )
    print(f"OK GRADED -> {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
