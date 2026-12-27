#!/usr/bin/env python3
"""FIKRA STUDIO V5.0 PRO — Arabic RTL 2x Transparent PNG/SVG Renderer.

Workaround for EffectCraft Arabic RTL shaping limitations
(storytold/craft-libs#198, #3667): renders Arabic copy outside EffectCraft
using Playwright Chromium (HarfBuzz-backed shaping, full CSS glow/weight/RTL)
or Pango/Cairo fallback (`pango-view`), outputting crisp 2x RGBA PNG or SVG.
"""

from __future__ import annotations

import argparse
import html
import os
import shutil
import subprocess
import sys
from pathlib import Path


def render_with_playwright(
    text: str,
    out_path: Path,
    font_family: str = "Cairo",
    font_size: int = 120,
    font_weight: int = 800,
    color: str = "#F5D076",
    glow_color: str = "rgba(245, 208, 118, 0.45)",
    glow_px: int = 24,
    padding: int = 64,
    scale: int = 2,
    subtitle: str | None = None,
    subtitle_color: str = "#E2E8F0",
    subtitle_size: int = 44,
    max_width: int = 900,
) -> Path:
    from playwright.sync_api import sync_playwright

    safe_text = html.escape(text)
    subtitle_html = ""
    if subtitle:
        subtitle_html = (
            f'<div class="sub">{html.escape(subtitle)}</div>'
        )

    doc = f"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    background: transparent;
    display: inline-block;
  }}
  .wrap {{
    display: inline-flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    text-align: center;
    padding: {padding}px;
    max-width: {max_width + padding * 2}px;
    direction: rtl;
    unicode-bidi: isolate;
  }}
  .title {{
    font-family: "{font_family}", "Cairo", "IBM Plex Sans Arabic", "Tajawal", "Amiri", sans-serif;
    font-size: {font_size}px;
    font-weight: {font_weight};
    line-height: 1.25;
    color: {color};
    text-shadow: 0 0 {glow_px}px {glow_color}, 0 6px 24px rgba(0, 0, 0, 0.55);
    white-space: pre-wrap;
    letter-spacing: 0;
  }}
  .sub {{
    margin-top: 14px;
    font-family: "IBM Plex Sans Arabic", "Tajawal", "{font_family}", sans-serif;
    font-size: {subtitle_size}px;
    font-weight: 500;
    line-height: 1.4;
    color: {subtitle_color};
    text-shadow: 0 2px 14px rgba(0, 0, 0, 0.65);
    direction: rtl;
  }}
</style>
</head>
<body>
  <div class="wrap" id="target">
    <div class="title">{safe_text}</div>
    {subtitle_html}
  </div>
</body>
</html>"""

    out_path.parent.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        context = browser.new_context(
            device_scale_factor=scale,
            viewport={"width": max_width + padding * 4, "height": 1200},
        )
        page = context.new_page()
        page.set_content(doc, wait_until="load")
        page.evaluate("() => document.fonts.ready")
        page.locator("#target").screenshot(path=str(out_path), omit_background=True)
        browser.close()
    return out_path


def render_with_pango(
    text: str,
    out_path: Path,
    font_family: str = "Cairo",
    font_size: int = 120,
    color: str = "#F5D076",
    scale: int = 2,
) -> Path:
    if not shutil.which("pango-view"):
        raise RuntimeError("pango-view is not installed.")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "pango-view",
        "--no-display",
        "--rtl",
        f"--font={font_family} Bold {font_size}",
        "--background=transparent",
        f"--foreground={color}",
        f"--dpi={96 * scale}",
        "--margin=32",
        f"--output={out_path}",
        f"--text={text}",
    ]
    subprocess.run(cmd, check=True)
    return out_path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Render crisp 2x Arabic RTL transparent PNG/SVG assets."
    )
    parser.add_argument("--text", required=True, help="Arabic text to render")
    parser.add_argument("--subtitle", default=None, help="Optional RTL subtitle")
    parser.add_argument("--out", required=True, help="Output PNG or SVG path")
    parser.add_argument("--font", default="Cairo", help="Font family (Cairo, Amiri, Tajawal, IBM Plex Sans Arabic)")
    parser.add_argument("--size", type=int, default=120, help="Font size in CSS px")
    parser.add_argument("--weight", type=int, default=800, help="Font weight")
    parser.add_argument("--color", default="#F5D076", help="Text hex color")
    parser.add_argument("--glow", default="rgba(245, 208, 118, 0.45)", help="Glow CSS color")
    parser.add_argument("--glow-px", type=int, default=24, help="Glow blur radius")
    parser.add_argument("--scale", type=int, default=2, help="Device scale factor (default: 2x)")
    parser.add_argument("--max-width", type=int, default=900, help="Max text wrap width in px")
    parser.add_argument("--engine", choices=["auto", "playwright", "pango"], default="auto")
    args = parser.parse_args(argv)

    out_path = Path(args.out).resolve()
    engine = args.engine
    if engine == "auto":
        try:
            import playwright  # noqa: F401
            engine = "playwright"
        except Exception:
            engine = "pango"

    if engine == "playwright":
        render_with_playwright(
            text=args.text,
            out_path=out_path,
            font_family=args.font,
            font_size=args.size,
            font_weight=args.weight,
            color=args.color,
            glow_color=args.glow,
            glow_px=args.glow_px,
            scale=args.scale,
            subtitle=args.subtitle,
            max_width=args.max_width,
        )
    else:
        render_with_pango(
            text=args.text,
            out_path=out_path,
            font_family=args.font,
            font_size=args.size,
            color=args.color,
            scale=args.scale,
        )

    size_bytes = os.path.getsize(out_path)
    print(f"OK [{engine}] -> {out_path} ({size_bytes} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
