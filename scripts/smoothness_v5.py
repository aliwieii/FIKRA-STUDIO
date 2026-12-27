"""FIKRA STUDIO V5.0 PRO — Smoothness Physics & Deterministic Motion Library (Python).

Enforces the V5.0 Smoothness Constitution:
- Zero `linear` easing on hero motion
- Zero `Math.random()` / unseeded randomness (deterministic hash PRNG only)
- EXPO_OUT, SILK_IN_OUT, SPRING_V5, TACTILE_PRESS
- Stagger offsets (+0/+2/+4/+5 frames at 30fps, scaled automatically for 60fps)
- Transition overlap (65%–75%) — One Shape, Never Cut
- Camera-Mouse Coupling (±22px)
- Zero Dead Hold breathing drift (1.00 -> 1.02)
"""

from __future__ import annotations

import hashlib
import math
from dataclasses import dataclass
from typing import Tuple

# Canonical Cubic-Bezier definitions
EXPO_OUT: Tuple[float, float, float, float] = (0.16, 1.0, 0.3, 1.0)
SILK_IN_OUT: Tuple[float, float, float, float] = (0.65, 0.0, 0.35, 1.0)


@dataclass(frozen=True)
class SpringConfig:
    stiffness: float = 220.0
    damping: float = 24.0
    mass: float = 1.0


SPRING_V5 = SpringConfig(stiffness=220.0, damping=24.0, mass=1.0)

# Base stagger offsets defined at 30fps; automatically doubled on 60fps
BASE_STAGGER_30FPS: Tuple[int, ...] = (0, 2, 4, 5)
DEFAULT_OVERLAP_RATIO: float = 0.70  # 65%–75% target range
CAMERA_MOUSE_MAX_PX: float = 22.0


def clamp01(t: float) -> float:
    return 0.0 if t <= 0.0 else (1.0 if t >= 1.0 else t)


def cubic_bezier(t: float, p1x: float, p1y: float, p2x: float, p2y: float) -> float:
    """Evaluate a CSS cubic-bezier(p1x, p1y, p2x, p2y) curve at normalized time t in [0, 1]."""
    x = clamp01(t)
    if x == 0.0 or x == 1.0:
        return x

    # Newton-Raphson solve for parameter u such that B_x(u) = x
    u = x
    for _ in range(8):
        cx = 3.0 * p1x
        bx = 3.0 * (p2x - p1x) - cx
        ax = 1.0 - cx - bx
        cur_x = ((ax * u + bx) * u + cx) * u
        dx = (3.0 * ax * u + 2.0 * bx) * u + cx
        if abs(dx) < 1e-6:
            break
        u -= (cur_x - x) / dx
        u = clamp01(u)

    cy = 3.0 * p1y
    by = 3.0 * (p2y - p1y) - cy
    ay = 1.0 - cy - by
    return ((ay * u + by) * u + cy) * u


def expo_out(t: float) -> float:
    return cubic_bezier(t, *EXPO_OUT)


def silk_in_out(t: float) -> float:
    return cubic_bezier(t, *SILK_IN_OUT)


def spring_v5(t_sec: float, config: SpringConfig = SPRING_V5) -> float:
    """Analytical damped harmonic oscillator step response (0 -> 1)."""
    if t_sec <= 0.0:
        return 0.0
    k, c, m = config.stiffness, config.damping, config.mass
    omega0 = math.sqrt(k / m)
    zeta = c / (2.0 * math.sqrt(k * m))
    if zeta < 1.0:
        omega_d = omega0 * math.sqrt(1.0 - zeta * zeta)
        env = math.exp(-zeta * omega0 * t_sec)
        return 1.0 - env * (
            math.cos(omega_d * t_sec)
            + (zeta * omega0 / omega_d) * math.sin(omega_d * t_sec)
        )
    if abs(zeta - 1.0) < 1e-6:
        return 1.0 - math.exp(-omega0 * t_sec) * (1.0 + omega0 * t_sec)
    s = math.sqrt(zeta * zeta - 1.0)
    r1 = -omega0 * (zeta - s)
    r2 = -omega0 * (zeta + s)
    a = r2 / (r2 - r1)
    b = -r1 / (r2 - r1)
    return 1.0 - (a * math.exp(r1 * t_sec) + b * math.exp(r2 * t_sec))


def tactile_press(t: float) -> float:
    """Tactile button/card press scale curve: 1.0 -> 0.93 -> 1.01 -> 1.0."""
    x = clamp01(t)
    if x < 0.28:
        return 1.0 - 0.07 * expo_out(x / 0.28)
    if x < 0.68:
        return 0.93 + 0.08 * silk_in_out((x - 0.28) / 0.40)
    return 1.01 - 0.01 * silk_in_out((x - 0.68) / 0.32)


def stagger_offset(index: int, fps: int = 60) -> int:
    """Return secondary motion stagger offset in frames (+0/+2/+4/+5 @ 30fps, doubled @ 60fps)."""
    scale = fps / 30.0
    if index < len(BASE_STAGGER_30FPS):
        base = BASE_STAGGER_30FPS[index]
    else:
        base = BASE_STAGGER_30FPS[-1] + (index - len(BASE_STAGGER_30FPS) + 1) * 2
    return int(round(base * scale))


def overlap_frames(scene_duration_frames: int, ratio: float = DEFAULT_OVERLAP_RATIO) -> int:
    """Compute transition overlap frames clamped strictly inside 65%–75%."""
    clamped_ratio = max(0.65, min(0.75, ratio))
    return max(1, int(round(scene_duration_frames * clamped_ratio)))


def camera_mouse_coupling(
    t_sec: float,
    depth: float = 1.0,
    max_px: float = CAMERA_MOUSE_MAX_PX,
    freq_x: float = 0.23,
    freq_y: float = 0.17,
) -> Tuple[float, float]:
    """Smooth virtual pointer-coupled parallax offset (±22px max at depth=1.0)."""
    dx = math.sin(2.0 * math.pi * freq_x * t_sec + 0.4) * max_px * depth
    dy = math.cos(2.0 * math.pi * freq_y * t_sec + 1.1) * (max_px * 0.65) * depth
    return (dx, dy)


def breathing_scale(t_sec: float, period_sec: float = 4.2, amplitude: float = 0.02) -> float:
    """Zero Dead Hold continuous breathing drift: 1.00 -> 1.02."""
    phase = 0.5 * (1.0 - math.cos(2.0 * math.pi * (t_sec / period_sec)))
    return 1.0 + amplitude * phase


def deterministic_unit(seed: str, index: int = 0) -> float:
    """Deterministic [0, 1) pseudo-random value replacing Math.random()."""
    digest = hashlib.sha256(f"{seed}:{index}".encode("utf-8")).digest()
    return int.from_bytes(digest[:8], "big") / float(1 << 64)
