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


def _render_slice(args_t: tuple) -> str:
    s_idx, e_idx, part_mp4, url, width, height, scale, fps, draft, audio_physics_str = args_t
    from playwright.sync_api import sync_playwright
    import json as _j

    with sync_playwright() as p:
        browser = p.chromium.launch(args=["--disable-dev-shm-usage", "--no-sandbox", "--allow-file-access-from-files"])
        context = browser.new_context(viewport={"width": width, "height": height}, device_scale_factor=scale)
        page = context.new_page()
        page.goto(url, wait_until="load")
        page.evaluate("() => document.fonts.ready")
        if audio_physics_str:
            p_path = Path(audio_physics_str)
            if p_path.exists():
                phys = _j.loads(p_path.read_text(encoding="utf-8"))
                page.evaluate("(d) => { window.__AUDIO_PHYSICS__ = d; }", phys)
        page.evaluate("() => Promise.all(Array.from(document.images).map(i => i.decode().catch(()=>{})))")

        ff_cmd = [
            "ffmpeg", "-y", "-v", "error",
            "-f", "image2pipe", "-vcodec", "mjpeg", "-framerate", str(fps), "-i", "-",
            "-c:v", "libx264", "-preset", "fast",
            "-crf", "17" if not draft else "22",
            "-pix_fmt", "yuv420p",
            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
            "-color_range", "tv",
            "-movflags", "+faststart",
            str(part_mp4),
        ]
        proc = subprocess.Popen(ff_cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
        for fi in range(s_idx, e_idx):
            t_sec = fi / float(fps)
            page.evaluate(f"() => {{ if (window.seekFrame) window.seekFrame({fi}, {fps}); else window.masterTL.pause({t_sec:.6f}); }}")
            jpg = page.screenshot(type="jpeg", quality=93, animations="allow")
            proc.stdin.write(jpg)
            proc.stdin.flush()
            if (fi - s_idx + 1) % 100 == 0 or fi + 1 == e_idx:
                print(f"  [slice {s_idx}-{e_idx}] {fi - s_idx + 1}/{e_idx - s_idx}", flush=True)
        proc.stdin.close()
        err = proc.stderr.read().decode("utf-8", errors="ignore")
        rc = proc.wait()
        browser.close()
        if rc != 0:
            raise RuntimeError(f"FFmpeg slice {s_idx}-{e_idx} failed ({rc}): {err[-600:]}")
    return str(part_mp4)


def render_html_timeline(
    html_path: Path,
    out_mp4: Path,
    fps: int = 60,
    duration_s: float | None = None,
    width: int = 1080,
    height: int = 1920,
    audio_path: Path | None = None,
    draft: bool = False,
    workers: int = 1,
    audio_physics_path: Path | None = None,
) -> dict:
    from concurrent.futures import ProcessPoolExecutor
    from playwright.sync_api import sync_playwright

    t0 = time.time()
    scale = 0.5 if draft else 1.0
    if draft:
        fps = min(fps, 30)

    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    url = html_path.resolve().as_uri() + "?export=1"

    with sync_playwright() as p:
        b = p.chromium.launch(args=["--disable-dev-shm-usage", "--no-sandbox", "--allow-file-access-from-files"])
        pg = b.new_page(viewport={"width": width, "height": height})
        pg.goto(url, wait_until="load")
        pg.evaluate("() => document.fonts.ready")
        page_dur = pg.evaluate("() => window.DURATION || (window.masterTL && window.masterTL.duration && window.masterTL.duration()) || 10")
        b.close()

    dur = float(duration_s if duration_s is not None else page_dur)
    total_frames = int(round(dur * fps))
    phys_str = str(audio_physics_path.resolve()) if audio_physics_path else None

    eff_workers = max(1, min(workers, 4))
    if eff_workers == 1:
        raw_video = out_mp4 if not (audio_path and audio_path.exists()) else out_mp4.with_suffix(".video.mp4")
        _render_slice((0, total_frames, raw_video, url, width, height, scale, fps, draft, phys_str))
    else:
        chunk = (total_frames + eff_workers - 1) // eff_workers
        tasks = []
        for w in range(eff_workers):
            s_i = w * chunk
            e_i = min(total_frames, s_i + chunk)
            if s_i < e_i:
                tasks.append((s_i, e_i, out_mp4.parent / f".part_{w}_{s_i}_{e_i}.mp4", url, width, height, scale, fps, draft, phys_str))
        with ProcessPoolExecutor(max_workers=len(tasks)) as ex:
            parts = list(ex.map(_render_slice, tasks))
        concat_txt = out_mp4.parent / ".concat_v6.txt"
        concat_txt.write_text("\n".join(f"file '{Path(p).resolve()}'" for p in parts), encoding="utf-8")
        raw_video = out_mp4 if not (audio_path and audio_path.exists()) else out_mp4.with_suffix(".video.mp4")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c", "copy", str(raw_video)], check=True)
        for p in parts:
            Path(p).unlink(missing_ok=True)
        concat_txt.unlink(missing_ok=True)

    if audio_path and audio_path.exists():
        subprocess.run([
            "ffmpeg", "-y", "-v", "error",
            "-i", str(raw_video), "-i", str(audio_path),
            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
            "-shortest", "-movflags", "+faststart", str(out_mp4),
        ], check=True)
        raw_video.unlink(missing_ok=True)

    elapsed = round(time.time() - t0, 2)
    return {
        "out_mp4": str(out_mp4),
        "fps": fps,
        "duration_s": dur,
        "total_frames": total_frames,
        "resolution": f"{int(width * scale)}x{int(height * scale)}",
        "color_space": "bt709 (tv)",
        "workers": eff_workers,
        "render_seconds": elapsed,
        "size_mb": round(os.path.getsize(out_mp4) / (1024 * 1024), 2),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Deterministic Playwright + FFmpeg GSAP renderer (V6.0).")
    parser.add_argument("html", help="Path to GSAP/HTML template index.html")
    parser.add_argument("--out", required=True, help="Output MP4 path")
    parser.add_argument("--audio", default=None, help="Optional WAV/FLAC/MP3 audio track")
    parser.add_argument("--audio-physics", default=None, help="Optional audio_60fps.json from fikra_audio_physics.py")
    parser.add_argument("--fps", type=int, default=60)
    parser.add_argument("--duration", type=float, default=None)
    parser.add_argument("--workers", type=int, default=1, help="Parallel Chromium workers (1-4)")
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
        workers=args.workers,
        audio_physics_path=Path(args.audio_physics) if args.audio_physics else None,
    )
    print(json.dumps(info, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
