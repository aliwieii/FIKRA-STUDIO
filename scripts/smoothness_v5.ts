/**
 * FIKRA STUDIO V5.0 PRO — Smoothness Physics & Deterministic Motion Library (TypeScript / Remotion).
 *
 * Enforces:
 * - Zero `linear` easing on hero motion
 * - Zero `Math.random()` (deterministic SHA/hash PRNG only)
 * - EXPO_OUT, SILK_IN_OUT, SPRING_V5, TACTILE_PRESS
 * - Stagger offsets (+0/+2/+4/+5 frames @ 30fps, doubled @ 60fps)
 * - Transition overlap 65%–75% (One Shape, Never Cut)
 * - Camera-Mouse Coupling (±22px)
 * - Zero Dead Hold breathing drift (1.00 -> 1.02)
 */

export const EXPO_OUT = [0.16, 1.0, 0.3, 1.0] as const;
export const SILK_IN_OUT = [0.65, 0.0, 0.35, 1.0] as const;

export const SPRING_V5 = {
  stiffness: 220,
  damping: 24,
  mass: 1,
} as const;

export const BASE_STAGGER_30FPS = [0, 2, 4, 5] as const;
export const DEFAULT_OVERLAP_RATIO = 0.7;
export const CAMERA_MOUSE_MAX_PX = 22;

const clamp01 = (t: number): number => (t <= 0 ? 0 : t >= 1 ? 1 : t);

export function cubicBezier(t: number, p1x: number, p1y: number, p2x: number, p2y: number): number {
  const x = clamp01(t);
  if (x === 0 || x === 1) return x;
  let u = x;
  for (let i = 0; i < 8; i++) {
    const cx = 3 * p1x;
    const bx = 3 * (p2x - p1x) - cx;
    const ax = 1 - cx - bx;
    const curX = ((ax * u + bx) * u + cx) * u;
    const dx = (3 * ax * u + 2 * bx) * u + cx;
    if (Math.abs(dx) < 1e-6) break;
    u = clamp01(u - (curX - x) / dx);
  }
  const cy = 3 * p1y;
  const by = 3 * (p2y - p1y) - cy;
  const ay = 1 - cy - by;
  return ((ay * u + by) * u + cy) * u;
}

export const expoOut = (t: number): number => cubicBezier(t, ...EXPO_OUT);
export const silkInOut = (t: number): number => cubicBezier(t, ...SILK_IN_OUT);

/** Tactile press scale curve: 1.0 -> 0.93 -> 1.01 -> 1.0 */
export function tactilePress(t: number): number {
  const x = clamp01(t);
  if (x < 0.28) return 1.0 - 0.07 * expoOut(x / 0.28);
  if (x < 0.68) return 0.93 + 0.08 * silkInOut((x - 0.28) / 0.4);
  return 1.01 - 0.01 * silkInOut((x - 0.68) / 0.32);
}

/** Stagger offset in frames (+0/+2/+4/+5 @ 30fps, doubled @ 60fps). */
export function staggerOffset(index: number, fps = 60): number {
  const scale = fps / 30;
  const base =
    index < BASE_STAGGER_30FPS.length
      ? BASE_STAGGER_30FPS[index]
      : BASE_STAGGER_30FPS[BASE_STAGGER_30FPS.length - 1] + (index - BASE_STAGGER_30FPS.length + 1) * 2;
  return Math.round(base * scale);
}

/** Transition overlap frames clamped to 65%–75%. */
export function overlapFrames(sceneDurationFrames: number, ratio = DEFAULT_OVERLAP_RATIO): number {
  const clamped = Math.max(0.65, Math.min(0.75, ratio));
  return Math.max(1, Math.round(sceneDurationFrames * clamped));
}

/** Smooth camera-mouse parallax coupling (±22px at depth=1.0). */
export function cameraMouseCoupling(
  tSec: number,
  depth = 1.0,
  maxPx = CAMERA_MOUSE_MAX_PX,
  freqX = 0.23,
  freqY = 0.17
): { x: number; y: number } {
  return {
    x: Math.sin(2 * Math.PI * freqX * tSec + 0.4) * maxPx * depth,
    y: Math.cos(2 * Math.PI * freqY * tSec + 1.1) * (maxPx * 0.65) * depth,
  };
}

/** Zero Dead Hold continuous breathing drift: 1.00 -> 1.02. */
export function breathingScale(tSec: number, periodSec = 4.2, amplitude = 0.02): number {
  const phase = 0.5 * (1 - Math.cos(2 * Math.PI * (tSec / periodSec)));
  return 1 + amplitude * phase;
}

/** Deterministic PRNG replacement for Math.random() (FNV-1a 32-bit hash). */
export function deterministicUnit(seed: string, index = 0): number {
  const input = `${seed}:${index}`;
  let h = 2166136261;
  for (let i = 0; i < input.length; i++) {
    h ^= input.charCodeAt(i);
    h = Math.imul(h, 16777619);
  }
  return ((h >>> 0) % 1_000_000) / 1_000_000;
}
