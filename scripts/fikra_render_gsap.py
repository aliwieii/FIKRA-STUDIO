#!/usr/bin/env python3
"""FIKRA STUDIO V5.1 PRO ULTIMATE — Deterministic Playwright + FFmpeg GSAP Renderer.

Drives `window.masterTL.pause(frame / fps)` deterministically frame-by-frame
via Playwright Chromium and pipes raw RGB frames straight into FFmpeg
(`libx264 -preset fast -crf 17 -pix_fmt yuv420p`) for fast, crisp 60fps output.

Modes:
  --draft : 540x960 @ 30fps preview in seconds
  --final : 1080x1920 @ 60fps production render
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
import time
from pathlib import Path


def render_html_timeline(
    html_path: Path,
    out_mp4: Path,
    fps: int = 60,
    duration_s: float | None = None,
    width: int = 1080,
    height: int = 1920,
    audio_path: Path | None = None,
    draft: bool = False,
) -> dict:
    from playwright.sync_api import sync_playwright

    t0 = time.time()
    scale = 0.5 if draft else 1.0
    if draft:
        fps = min(fps, 30)

    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    url = html_path.resolve().as_uri() + "?export=1"

    with sync_playwright() as p:
        browser = p.chromium.launch(args=["--disable-dev-shm-usage", "--no-sandbox"])
        context = browser.new_context(
            viewport={"width": width, "height": height},
            device_scale_factor=scale,
        )
        page = context.new_page()
        page.goto(url, wait_until="load")
        page.evaluate("() => document.fonts.ready")
        page.wait_for_timeout(150)

        page_dur = page.evaluate("() => window.DURATION || (window.masterTL && window.masterTL.duration && window.masterTL.duration()) || 10")
        dur = float(duration_s if duration_s is not None else page_dur)
        total_frames = int(round(dur * fps))

        # Encode via image2pipe JPEG (fast, minimal RAM, crisp) straight to libx264
        ff_cmd = [
            "ffmpeg", "-y",
            "-f", "image2pipe",
            "-vcodec", "mjpeg",
            "-r", str(fps),
            "-i", "-",
        ]
        if audio_path and audio_path.exists():
            ff_cmd.extend(["-i", str(audio_path)])
        ff_cmd.extend([
            "-c:v", "libx264",
            "-preset", "fast",
            "-crf", "17" if not draft else "22",
            "-pix_fmt", "yuv420p",
            "-movflags", "+faststart",
        ])
        if audio_path and audio_path.exists():
            ff_cmd.extend(["-c:a", "aac", "-b:a", "192k", "-shortest"])
        ff_cmd.append(str(out_mp4))

        proc = subprocess.Popen(ff_cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
        for fi in range(total_frames):
            t_sec = fi / float(fps)
            page.evaluate(f"() => window.masterTL.pause({t_sec:.6f})")
            jpg = page.screenshot(type="jpeg", quality=94, animations="allow")
            proc.stdin.write(jpg)
            if (fi + 1) % max(1, fps * 2) == 0 or fi + 1 == total_frames:
                print(f"  frame {fi + 1}/{total_frames} ({t_sec:.2f}s)")

        proc.stdin.close()
        stderr = proc.stderr.read().decode("utf-8", errors="ignore")
        rc = proc.wait()
        browser.close()
        if rc != 0:
            raise RuntimeError(f"FFmpeg failed ({rc}): {stderr[-800:]}")

    elapsed = round(time.time() - t0, 2)
    return {
        "out_mp4": str(out_mp4),
        "fps": fps,
        "duration_s": dur,
        "total_frames": total_frames,
        "resolution": f"{int(width * scale)}x{int(height * scale)}",
        "render_seconds": elapsed,
        "size_mb": round(os.path.getsize(out_mp4) / (1024 * 1024), 2),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Deterministic Playwright + FFmpeg GSAP renderer.")
    parser.add_argument("html", help="Path to GSAP/HTML template index.html")
    parser.add_argument("--out", required=True, help="Output MP4 path")
    parser.add_argument("--audio", default=None, help="Optional WAV/FLAC/MP3 audio track")
    parser.add_argument("--fps", type=int, default=60)
    parser.add_argument("--duration", type=float, default=None)
    parser.add_argument("--draft", action="store_true", help="Fast 540x960 @ 30fps preview")
    parser.add_argument("--final", action="store_true", help="Production 1080x1920 @ 60fps render")
    args = parser.parse_args(argv)

    import json
    info = render_html_timeline(
        html_path=Path(args.html),
        out_mp4=Path(args.out),
        fps=args.fps,
        duration_s=args.duration,
        audio_path=Path(args.audio) if args.audio else None,
        draft=args.draft and not args.final,
    )
    print(json.dumps(info, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
