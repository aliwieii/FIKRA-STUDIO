#!/usr/bin/env python3
"""FIKRA STUDIO V5.1 PRO ULTIMATE — Strict Visual & Motion QA Inspector.

Analyzes any rendered MP4 frame-by-frame using OpenCV Farneback Optical Flow,
frame diffs, contrast/occlusion checks, and TikTok 9:16 safe-zone audits.

Produces:
  - qa_timeline_grid.png  (frames every 0.5s with timestamps + safe zones)
  - qa_detail_crops.png   (enlarged crops of hero, text, edges & peak motion)
  - qa_visual_report.json (scored /10 + exact frame/second flags + auto-fix notes)

Exits with code 1 (`REJECTED`) in `--strict` mode when critical gates fail.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont


def compute_metrics(video_path: Path, sample_fps: float = 10.0) -> Tuple[Dict[str, Any], List[Tuple[float, np.ndarray]], np.ndarray | None]:
    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        raise RuntimeError(f"Cannot open video: {video_path}")

    fps = float(cap.get(cv2.CAP_PROP_FPS) or 60.0)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH) or 0)
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT) or 0)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    duration = total_frames / fps if fps > 0 else 0.0

    # Sample every 0.5s for timeline grid
    grid_step = max(1, int(round(fps * 0.5)))
    # Sample at sample_fps for optical flow & motion analysis
    flow_step = max(1, int(round(fps / sample_fps)))

    grid_frames: List[Tuple[float, np.ndarray]] = []
    prev_small_gray = None
    flow_mags: List[float] = []
    diff_pcts: List[float] = []
    brightnesses: List[float] = []
    center_contrasts: List[float] = []
    stutter_events: List[Dict[str, Any]] = []
    occlusion_events: List[Dict[str, Any]] = []
    dead_pairs = 0
    peak_motion_frame: np.ndarray | None = None
    peak_motion_val = -1.0
    frame0_stats: Dict[str, Any] = {}

    idx = 0
    prev_diff = None
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        t_s = idx / fps if fps > 0 else 0.0

        if idx == 0:
            gray0 = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            edges0 = cv2.Canny(gray0, 60, 140)
            frame0_stats = {
                "mean_luma": round(float(np.mean(gray0)), 2),
                "std_luma": round(float(np.std(gray0)), 2),
                "edge_density_pct": round(float(np.mean(edges0 > 0)) * 100.0, 2),
                "is_empty": bool(float(np.std(gray0)) < 14.0 and float(np.mean(edges0 > 0)) * 100.0 < 0.8),
            }

        if idx % grid_step == 0:
            grid_frames.append((t_s, frame.copy()))

        if idx % flow_step == 0:
            sw, sh = 180, 320 if height >= width else 180
            small = cv2.resize(frame, (sw, sh))
            gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
            luma = float(np.mean(gray))
            brightnesses.append(luma)

            # Center band contrast check (occlusion / washout detection)
            cy0, cy1 = int(sh * 0.25), int(sh * 0.65)
            cx0, cx1 = int(sw * 0.15), int(sw * 0.85)
            c_std = float(np.std(gray[cy0:cy1, cx0:cx1]))
            center_contrasts.append(c_std)
            if c_std < 15.0 and idx > 0:
                occlusion_events.append({"frame": idx, "time_s": round(t_s, 2), "center_std": round(c_std, 2)})

            if prev_small_gray is not None:
                diff = cv2.absdiff(gray, prev_small_gray)
                chg_pct = float(np.mean(diff > 6)) * 100.0
                diff_pcts.append(chg_pct)
                if chg_pct < 0.25:
                    dead_pairs += 1

                # Farneback optical flow magnitude
                flow = cv2.calcOpticalFlowFarneback(
                    prev_small_gray, gray, None, 0.5, 2, 11, 2, 5, 1.1, 0
                )
                mag, _ = cv2.cartToPolar(flow[..., 0], flow[..., 1])
                mean_mag = float(np.mean(mag))
                flow_mags.append(mean_mag)

                if mean_mag > peak_motion_val:
                    peak_motion_val = mean_mag
                    peak_motion_frame = frame.copy()

                # Sudden spike/jitter detection relative to previous diff
                if prev_diff is not None and abs(chg_pct - prev_diff) > 38.0:
                    stutter_events.append({
                        "frame": idx,
                        "time_s": round(t_s, 2),
                        "delta_motion_pct": round(abs(chg_pct - prev_diff), 2),
                    })
                prev_diff = chg_pct

            prev_small_gray = gray
        idx += 1

    cap.release()
    dt = flow_step / fps if fps > 0 else 0.1
    avg_motion = float(np.mean(diff_pcts)) if diff_pcts else 0.0
    avg_flow = float(np.mean(flow_mags)) if flow_mags else 0.0
    dead_seconds = round(dead_pairs * dt, 2)

    # Ensure last frame is represented in grid
    if grid_frames and (duration - grid_frames[-1][0]) > 0.35:
        cap2 = cv2.VideoCapture(str(video_path))
        cap2.set(cv2.CAP_PROP_POS_FRAMES, max(0, total_frames - 2))
        ok, lf = cap2.read()
        if ok:
            grid_frames.append((round(duration, 2), lf))
        cap2.release()

    # Scoring out of 10
    score = 10.0
    issues: List[Dict[str, str]] = []
    if frame0_stats.get("is_empty"):
        score -= 2.0
        issues.append({"severity": "high", "code": "FRAME0_EMPTY", "fix": "ابدأ الإطار الأول (0.0s) بكادر ممتلئ بصرياً بدون تلاشي من الصفر."})
    if dead_seconds > 1.0:
        score -= min(2.5, dead_seconds * 0.6)
        issues.append({"severity": "high", "code": "DEAD_HOLD", "fix": f"وُجد {dead_seconds}s من الجمود الميت — أضف حركة تنفّس 1.00→1.02 أو parallax مستمر."})
    if avg_motion < 4.0:
        score -= 2.0
        issues.append({"severity": "high", "code": "LOW_MOTION", "fix": f"متوسط الحركة {avg_motion:.2f}% أقل من 4.0% — ارفع ديناميكية الكاميرا والانتقالات الهندسية."})
    if len(stutter_events) > 3:
        score -= 1.5
        issues.append({"severity": "medium", "code": "STUTTER_JITTER", "fix": "قلّل القفزات الفجائية واستخدم منحنيات expo.out أو 16-segment Bézier."})
    if len(occlusion_events) > 3:
        score -= 1.5
        issues.append({"severity": "high", "code": "CENTER_OCCLUSION_OR_WASHOUT", "fix": "تم رصد ضعف تباين في المركز (أوفرلاي فوق النص/الوجه) — استخدم screen بعتامة <= 0.35 وللانتقالات فقط."})
    if fps < 59.0:
        score -= 1.0
        issues.append({"severity": "medium", "code": "BELOW_60FPS", "fix": f"المعدل الحالي {fps:.1f}fps — صدّر الفيديو على 60fps حقيقية."})

    score = max(0.0, round(score, 2))
    metrics = {
        "video": str(video_path),
        "resolution": f"{width}x{height}",
        "width": width,
        "height": height,
        "fps": round(fps, 3),
        "duration_s": round(duration, 3),
        "total_frames": total_frames,
        "frame0": frame0_stats,
        "avg_motion_pct": round(avg_motion, 2),
        "avg_optical_flow_mag": round(avg_flow, 3),
        "peak_optical_flow_mag": round(max(0.0, peak_motion_val), 3),
        "dead_seconds": dead_seconds,
        "avg_center_contrast_std": round(float(np.mean(center_contrasts)) if center_contrasts else 0.0, 2),
        "stutter_events_count": len(stutter_events),
        "stutter_events": stutter_events[:12],
        "occlusion_events_count": len(occlusion_events),
        "occlusion_events": occlusion_events[:12],
        "visual_score_out_of_10": score,
        "issues": issues,
    }
    return metrics, grid_frames, peak_motion_frame


def save_timeline_grid(grid_frames: List[Tuple[float, np.ndarray]], out_path: Path, title: str) -> None:
    if not grid_frames:
        return
    cols = 6
    rows = math.ceil(len(grid_frames) / cols)
    tw = 240
    h0, w0 = grid_frames[0][1].shape[:2]
    th = int(round(tw * (h0 / max(1, w0))))
    pad = 8
    header = 54
    canvas = Image.new("RGB", (cols * tw + (cols + 1) * pad, header + rows * th + (rows + 1) * pad), (9, 13, 22))
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.load_default()
    draw.text((pad, 18), title, fill=(245, 208, 118), font=font)

    for i, (ts, bgr) in enumerate(grid_frames):
        rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
        im = Image.fromarray(rgb).resize((tw, th), Image.Resampling.LANCZOS)
        r, c = i // cols, i % cols
        x, y = pad + c * (tw + pad), header + pad + r * (th + pad)
        canvas.paste(im, (x, y))
        if h0 > w0:
            sx, sy = tw / 1080.0, th / 1920.0
            box = [x + int(120 * sx), y + int(288 * sy), x + tw - int(192 * sx), y + th - int(672 * sy)]
            draw.rectangle(box, outline=(255, 208, 88), width=1)
        draw.rectangle([x + 3, y + 3, x + 76, y + 19], fill=(0, 0, 0))
        draw.text((x + 7, y + 5), f"{ts:.2f}s", fill=(255, 255, 255), font=font)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_path)


def save_detail_crops(
    grid_frames: List[Tuple[float, np.ndarray]],
    peak_frame: np.ndarray | None,
    out_path: Path,
) -> None:
    if not grid_frames:
        return
    sample_mid = grid_frames[len(grid_frames) // 2][1]
    sample_f0 = grid_frames[0][1]
    sample_peak = peak_frame if peak_frame is not None else sample_mid

    def crop_box(bgr: np.ndarray, y0r: float, y1r: float, x0r: float, x1r: float) -> Image.Image:
        h, w = bgr.shape[:2]
        sub = bgr[int(h * y0r) : int(h * y1r), int(w * x0r) : int(w * x1r)]
        rgb = cv2.cvtColor(sub, cv2.COLOR_BGR2RGB)
        return Image.fromarray(rgb).resize((480, 340), Image.Resampling.LANCZOS)

    crops = [
        ("Frame 0.0s (Opening Visual Density)", crop_box(sample_f0, 0.14, 0.72, 0.08, 0.92)),
        ("Midpoint Hero / Text Center", crop_box(sample_mid, 0.20, 0.62, 0.10, 0.90)),
        ("Peak Motion Frame (Optical Flow Max)", crop_box(sample_peak, 0.16, 0.68, 0.08, 0.92)),
        ("Lower Safe-Zone Boundary (TikTok Guard)", crop_box(sample_mid, 0.56, 0.88, 0.08, 0.92)),
    ]
    canvas = Image.new("RGB", (2 * 480 + 3 * 16, 60 + 2 * 380 + 16), (9, 13, 22))
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.load_default()
    draw.text((16, 20), "FIKRA STUDIO V5.1 PRO ULTIMATE — High-Res Detail & Safe-Zone Audit Crops", fill=(245, 208, 118), font=font)
    for idx, (lbl, im) in enumerate(crops):
        r, c = idx // 2, idx % 2
        x, y = 16 + c * (480 + 16), 60 + r * (380 + 16)
        canvas.paste(im, (x, y + 24))
        draw.text((x, y + 4), lbl, fill=(226, 232, 240), font=font)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_path)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="FIKRA V5.1 Strict Visual & Motion QA Inspector.")
    parser.add_argument("video", help="Input MP4 file path")
    parser.add_argument("--out-dir", default=".", help="Output directory for grid, crops, and JSON report")
    parser.add_argument("--strict", action="store_true", help="Exit 1 (`REJECTED`) if score < 7.0 or critical issue")
    parser.add_argument("--min-score", type=float, default=7.0)
    args = parser.parse_args(argv)

    video_path = Path(args.video).resolve()
    out_dir = Path(args.out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    metrics, grid_frames, peak_frame = compute_metrics(video_path)
    grid_path = out_dir / "qa_timeline_grid.png"
    crops_path = out_dir / "qa_detail_crops.png"
    report_path = out_dir / "qa_visual_report.json"

    save_timeline_grid(
        grid_frames,
        grid_path,
        f"FIKRA V5.1 QA Timeline (0.5s steps) | {video_path.name} | Score: {metrics['visual_score_out_of_10']}/10",
    )
    save_detail_crops(grid_frames, peak_frame, crops_path)

    rejected = metrics["visual_score_out_of_10"] < args.min_score or any(
        i["severity"] == "high" for i in metrics["issues"]
    )
    metrics["verdict"] = "REJECTED" if rejected else "APPROVED"
    metrics["artifacts"] = {
        "timeline_grid": str(grid_path),
        "detail_crops": str(crops_path),
        "report_json": str(report_path),
    }
    report_path.write_text(json.dumps(metrics, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(metrics, ensure_ascii=False, indent=2))
    if args.strict and rejected:
        print("VERDICT: REJECTED", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
