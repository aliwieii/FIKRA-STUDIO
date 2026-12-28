#!/usr/bin/env python3
"""FIKRA STUDIO V6.0 — 60Hz Audio Physics Extractor (Pre-Baked Spring).

Uses librosa with exact hop_length = SR // FPS (48000 / 60 = 800 samples/frame)
to extract normalized RMS energy, onset strength, onset spike frames, and a
pre-baked damped harmonic spring curve so parallel headless Chromium workers
remain 100% deterministic.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import librosa
import numpy as np


def extract_physics(
    audio_path: Path,
    fps: int = 60,
    sr: int = 48000,
    stiffness: float = 180.0,
    damping: float = 18.0,
) -> dict:
    hop = sr // fps  # exact 800 samples @ 48kHz / 60fps
    y, _ = librosa.load(str(audio_path), sr=sr, mono=True)
    duration_s = float(len(y) / sr)
    total_frames = int(round(duration_s * fps))

    rms = librosa.feature.rms(y=y, frame_length=2048, hop_length=hop, center=True)[0]
    onset = librosa.onset.onset_strength(y=y, sr=sr, hop_length=hop, center=True)

    p5, p99 = float(np.percentile(rms, 5)), float(np.percentile(rms, 99))
    rms_n = np.clip((rms - p5) / (p99 - p5 + 1e-8), 0.0, 1.0)
    o99 = float(np.percentile(onset, 99))
    onset_n = np.clip(onset / (o99 + 1e-8), 0.0, 1.0)

    # Trim / pad to exact total_frames
    if len(rms_n) < total_frames:
        rms_n = np.pad(rms_n, (0, total_frames - len(rms_n)))
        onset_n = np.pad(onset_n, (0, total_frames - len(onset_n)))
    rms_n = rms_n[:total_frames]
    onset_n = onset_n[:total_frames]

    # Pre-baked damped harmonic spring driven by onset transients (4x sub-stepping)
    x, v, dt = 0.0, 0.0, 1.0 / fps
    spring_curve = []
    for u in onset_n:
        for _ in range(4):
            a = stiffness * (float(u) - x) - damping * v
            v += a * (dt / 4.0)
            x += v * (dt / 4.0)
        spring_curve.append(round(float(max(0.0, min(1.5, x))), 4))

    onset_frames = librosa.onset.onset_detect(onset_envelope=onset[:total_frames], sr=sr, hop_length=hop).tolist()
    return {
        "fps": fps,
        "sample_rate": sr,
        "hop_length": hop,
        "duration_s": round(duration_s, 4),
        "total_frames": total_frames,
        "stiffness": stiffness,
        "damping": damping,
        "rms": [round(float(r), 4) for r in rms_n],
        "onset": [round(float(o), 4) for o in onset_n],
        "spring": spring_curve,
        "onset_frames": [int(f) for f in onset_frames if int(f) < total_frames],
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Extract 60Hz deterministic audio physics JSON from voiceover/mix.")
    ap.add_argument("audio", help="Input WAV/MP3/M4A file")
    ap.add_argument("--out", default="audio_60fps.json")
    ap.add_argument("--fps", type=int, default=60)
    ap.add_argument("--stiffness", type=float, default=180.0)
    ap.add_argument("--damping", type=float, default=18.0)
    args = ap.parse_args(argv)

    data = extract_physics(Path(args.audio).resolve(), fps=args.fps, stiffness=args.stiffness, damping=args.damping)
    out = Path(args.out).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, separators=(",", ":")), encoding="utf-8")
    print(f"OK -> {out} ({data['total_frames']} frames @ {data['fps']}fps, {len(data['onset_frames'])} onsets)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
