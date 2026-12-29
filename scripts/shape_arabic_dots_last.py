#!/usr/bin/env python3
"""FIKRA STUDIO V6.0 — HarfBuzz Arabic SVG Path & 'Dots Last' Exporter.

Adapted from atmirrr/persian-motion-director shape_persian.py (uharfbuzz + fontTools)
for Arabic (lang='ar', dir='rtl', script='Arab').

Shapes Arabic text ahead of time using HarfBuzz OpenType layout, separating each glyph
into:
  - connected body SVG path (`body`)
  - isolated nuqta dot SVG paths (`dots`)
so browsers/GSAP can animate connected letter strokes sliding right-to-left AND drop
every dot cleanly into place afterwards ('النقط أخيراً / Dots Last') with zero broken joins.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.areaPen import AreaPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.pointInsidePen import PointInsidePen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.roundingPen import RoundingPen
from fontTools.pens.svgPathPen import SVGPathPen

RIGHT_JOINING = set("اآأإٱدذرزوؤةى")
DUAL_JOINING = set("بتثجحخسشصضطظعغفقكلمنهيئـ")
MARKS = set(chr(c) for c in range(0x064B, 0x0660)) | {"ٰ"}


def groups_of(text: str) -> list[int]:
    out, g = [], 0
    for i, ch in enumerate(text):
        out.append(g)
        if ch in MARKS:
            continue
        nxt = next((c for c in text[i + 1 :] if c not in MARKS), "")
        joins = ch in DUAL_JOINING and (nxt in DUAL_JOINING or nxt in RIGHT_JOINING)
        if not joins:
            g += 1
    return out


def contours(rec: RecordingPen):
    out, cur = [], []
    for op, args in rec.value:
        cur.append((op, args))
        if op in ("closePath", "endPath"):
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return out


def replay(ops, pen) -> None:
    for op, args in ops:
        getattr(pen, op)(*args)


def touches(a_ops, b_ops) -> bool:
    for _, args in a_ops:
        if not args:
            continue
        pen = PointInsidePen(None, args[-1], evenOdd=True)
        replay(b_ops, pen)
        if pen.getResult():
            return True
    return False


def shape_arabic(font_path: str, text: str, wght: float = 700, lang: str = "ar") -> dict:
    blob = hb.Blob.from_file_path(font_path)
    face = hb.Face(blob)
    font = hb.Font(face)
    try:
        font.set_variations({"wght": wght})
    except Exception:
        pass
    buf = hb.Buffer()
    buf.add_str(text)
    buf.direction = "rtl"
    buf.script = "Arab"
    buf.language = lang
    hb.shape(font, buf, {"kern": True, "liga": True})

    upem = face.upem
    ext = font.get_font_extents("ltr")
    grp = groups_of(text)
    glyphs, x = [], 0
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        rec = RecordingPen()
        font.draw_glyph_with_pen(info.codepoint, rec)
        parts = []
        for c in contours(rec):
            ap, bp = AreaPen(), BoundsPen(None)
            replay(c, ap)
            replay(c, bp)
            sp = SVGPathPen(None)
            replay(c, RoundingPen(sp))
            if bp.bounds is None:
                continue
            parts.append({"d": sp.getCommands(), "area": ap.value, "b": [round(v) for v in bp.bounds], "ops": c})
        if not parts:
            x += pos.x_advance
            continue
        small = [
            max(p["b"][2] - p["b"][0], p["b"][3] - p["b"][1]) < 0.22 * upem
            and abs(p["area"]) < 0.03 * upem * upem
            for p in parts
        ]
        dots, body = [], []
        for i, p in enumerate(parts):
            isolated = not any(
                not small[j] and (touches(p["ops"], parts[j]["ops"]) or touches(parts[j]["ops"], p["ops"]))
                for j in range(len(parts))
                if j != i
            )
            if small[i] and isolated and not all(small):
                dots.append(p)
            else:
                body.append(p)
        glyphs.append({
            "x": x + pos.x_offset,
            "y": pos.y_offset,
            "adv": pos.x_advance,
            "cluster": info.cluster,
            "body": " ".join(p["d"] for p in body),
            "dots": [p["d"] for p in dots],
            "dotBoxes": [p["b"] for p in dots],
            "group": grp[info.cluster] if info.cluster < len(grp) else -1,
        })
        x += pos.x_advance
    return {
        "text": text,
        "width": x,
        "upem": upem,
        "asc": ext.ascender,
        "desc": ext.descender,
        "glyphs": glyphs,
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Shape Arabic text via HarfBuzz for Dots-Last SVG animation.")
    ap.add_argument("font")
    ap.add_argument("text")
    ap.add_argument("--wght", type=float, default=700)
    ap.add_argument("--out", default=None, help="Output JSON or JS path")
    ap.add_argument("--var", default="ARABIC_GLYPHS", help="JS global variable name when outputting .js")
    args = ap.parse_args(argv)

    data = shape_arabic(args.font, args.text, wght=args.wght)
    if args.out:
        op = Path(args.out)
        op.parent.mkdir(parents=True, exist_ok=True)
        if op.suffix == ".js":
            op.write_text(
                f"/* Generated by scripts/shape_arabic_dots_last.py */\nwindow.{args.var} = "
                + json.dumps(data, ensure_ascii=False, separators=(",", ":"))
                + ";\n",
                encoding="utf-8",
            )
        else:
            op.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"OK -> {op} ({len(data['glyphs'])} glyphs, dots={sum(len(g['dots']) for g in data['glyphs'])})")
    else:
        json.dump(data, sys.stdout, ensure_ascii=False)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
