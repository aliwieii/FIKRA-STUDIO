#!/usr/bin/env python3
"""FIKRA STUDIO V5.0 PRO — 30-Frame QA Contact Sheet & Media Auditor.

Extracts 30 evenly spaced frames from any rendered MP4 into a labeled grid
(`qa_contact_sheet_30frames.png`) with optional TikTok 9:16 safe-zone guides
(top 288px, bottom 672px, left 120px, right 192px), inspects video/audio via
`ffprobe` (resolution, FPS, codec, duration, frame count), measures integrated
EBU R128 loudness (`LUFS`) and checks digital silence (`-91 dB`).
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import tempfile
from pathlib import Path
from typing import Any, Dict, List

from PIL import Image, ImageDraw, ImageFont


def run_ffprobe(video_path: Path) -> Dict[str, Any]:
    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-print_format",
        "json",
        "-show_format",
        "-show_streams",
        str(video_path),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    raw = json.loads(res.stdout)
    v_stream = next((s for s in raw.get("streams", []) if s.get("codec_type") == "video"), None)
    a_stream = next((s for s in raw.get("streams", []) if s.get("codec_type") == "audio"), None)
    duration = float(raw.get("format", {}).get("duration", 0.0) or 0.0)

    fps = 0.0
    if v_stream and v_stream.get("r_frame_rate"):
        num, den = v_stream["r_frame_rate"].split("/")
        fps = float(num) / float(den) if float(den) else 0.0

    return {
        "duration_sec": round(duration, 3),
        "width": int(v_stream.get("width", 0)) if v_stream else 0,
        "height": int(v_stream.get("height", 0)) if v_stream else 0,
        "fps": round(fps, 3),
        "video_codec": v_stream.get("codec_name") if v_stream else None,
        "nb_frames": int(v_stream.get("nb_frames", 0)) if (v_stream and v_stream.get("nb_frames")) else None,
        "has_audio": a_stream is not None,
        "audio_codec": a_stream.get("codec_name") if a_stream else None,
        "audio_sample_rate": int(a_stream.get("sample_rate", 0)) if a_stream else 0,
    }


def measure_audio_stats(video_path: Path) -> Dict[str, Any]:
    cmd_vol = [
        "ffmpeg",
        "-i",
        str(video_path),
        "-af",
        "volumedetect",
        "-f",
        "null",
        "-",
    ]
    res_vol = subprocess.run(cmd_vol, capture_output=True, text=True)
    mean_m = re.search(r"mean_volume:\s*([-\d.inf]+)\s*dB", res_vol.stderr)
    max_m = re.search(r"max_volume:\s*([-\d.inf]+)\s*dB", res_vol.stderr)
    mean_db = mean_m.group(1) if mean_m else None
    max_db = max_m.group(1) if max_m else None

    cmd_ebur = [
        "ffmpeg",
        "-nostats",
        "-i",
        str(video_path),
        "-af",
        "ebur128=peak=true",
        "-f",
        "null",
        "-",
    ]
    res_ebur = subprocess.run(cmd_ebur, capture_output=True, text=True)
    i_m = re.findall(r"I:\s*([-\d.]+)\s*LUFS", res_ebur.stderr)
    tp_m = re.findall(r"Peak:\s*([-\d.]+)\s*dBFS", res_ebur.stderr)
    lufs = float(i_m[-1]) if i_m else None
    true_peak = float(tp_m[-1]) if tp_m else None

    is_silent = False
    if mean_db is not None:
        try:
            is_silent = float(mean_db) <= -90.5
        except ValueError:
            is_silent = mean_db == "-inf"

    return {
        "integrated_lufs": lufs,
        "true_peak_dbfs": true_peak,
        "mean_volume_db": mean_db,
        "max_volume_db": max_db,
        "is_digital_silence": is_silent,
    }


def extract_30_frame_sheet(
    video_path: Path,
    out_image: Path,
    duration_sec: float,
    cols: int = 6,
    rows: int = 5,
    thumb_w: int = 270,
    safe_zone_guides: bool = True,
) -> Path:
    total = cols * rows
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        frames: List[tuple[float, Image.Image]] = []
        for idx in range(total):
            # Sample strictly inside [0.02, duration - 0.05] to capture opener & closer
            if total == 1:
                ts = 0.0
            else:
                ts = 0.02 + (max(0.1, duration_sec - 0.08) * idx / (total - 1))
            frame_file = tmp / f"f_{idx:02d}.png"
            subprocess.run(
                [
                    "ffmpeg",
                    "-y",
                    "-ss",
                    f"{ts:.3f}",
                    "-i",
                    str(video_path),
                    "-frames:v",
                    "1",
                    "-q:v",
                    "2",
                    str(frame_file),
                ],
                capture_output=True,
                check=True,
            )
            img = Image.open(frame_file).convert("RGB")
            ratio = img.height / max(1, img.width)
            thumb_h = int(round(thumb_w * ratio))
            img = img.resize((thumb_w, thumb_h), Image.Resampling.LANCZOS)
            frames.append((ts, img))

        thumb_h = frames[0][1].height
        pad = 10
        header_h = 64
        canvas_w = cols * thumb_w + (cols + 1) * pad
        canvas_h = header_h + rows * thumb_h + (rows + 1) * pad
        sheet = Image.new("RGB", (canvas_w, canvas_h), (10, 14, 24))
        draw = ImageDraw.Draw(sheet)
        font = ImageFont.load_default()

        title = f"FIKRA STUDIO V5.0 PRO — 30-Frame QA Contact Sheet | {video_path.name} ({duration_sec:.2f}s)"
        draw.text((pad, 20), title, fill=(245, 208, 118), font=font)

        for idx, (ts, img) in enumerate(frames):
            r = idx // cols
            c = idx % cols
            x = pad + c * (thumb_w + pad)
            y = header_h + pad + r * (thumb_h + pad)
            sheet.paste(img, (x, y))

            if safe_zone_guides and img.height > img.width:
                # TikTok 1080x1920 safe zones: top 288, bottom 672, left 120, right 192
                sx = thumb_w / 1080.0
                sy = thumb_h / 1920.0
                box = [
                    x + int(120 * sx),
                    y + int(288 * sy),
                    x + thumb_w - int(192 * sx),
                    y + thumb_h - int(672 * sy),
                ]
                draw.rectangle(box, outline=(255, 200, 80), width=1)

            badge = f"#{idx + 1:02d} {ts:.2f}s"
            draw.rectangle([x + 4, y + 4, x + 98, y + 22], fill=(0, 0, 0))
            draw.text((x + 8, y + 7), badge, fill=(255, 255, 255), font=font)

        out_image.parent.mkdir(parents=True, exist_ok=True)
        sheet.save(out_image)
    return out_image


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate 30-frame QA contact sheet and ffprobe audit.")
    parser.add_argument("video", help="Input video file path")
    parser.add_argument("--out", default="qa_contact_sheet_30frames.png", help="Output PNG path")
    parser.add_argument("--report", default=None, help="Optional JSON report path")
    parser.add_argument("--no-safe-zones", action="store_true", help="Disable TikTok safe-zone box overlays")
    args = parser.parse_args(argv)

    video_path = Path(args.video).resolve()
    out_image = Path(args.out).resolve()
    probe = run_ffprobe(video_path)
    audio = measure_audio_stats(video_path) if probe["has_audio"] else {"has_audio": False}
    extract_30_frame_sheet(
        video_path=video_path,
        out_image=out_image,
        duration_sec=probe["duration_sec"],
        safe_zone_guides=not args.no_safe_zones,
    )

    report = {
        "video": str(video_path),
        "contact_sheet": str(out_image),
        "ffprobe": probe,
        "audio": audio,
    }
    if args.report:
        rp = Path(args.report).resolve()
        rp.parent.mkdir(parents=True, exist_ok=True)
        rp.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
