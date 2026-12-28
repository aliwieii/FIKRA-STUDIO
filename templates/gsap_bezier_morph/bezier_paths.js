/**
 * FIKRA STUDIO V5.1 PRO ULTIMATE — 16-Segment Cubic Bézier SVG Path Generators.
 *
 * Every generator outputs EXACTLY 16 cubic Bézier (`C`) segments starting from
 * the top center (-PI/2) moving clockwise, enabling silky, topology-matched
 * 60fps shape morphing (`One Shape, Never Cut`) with zero hard cuts.
 */
(function (root) {
  "use strict";

  const SEGMENTS = 16;

  function fmt(n) {
    return Number(n).toFixed(2);
  }

  /** Build a closed 16-segment cubic Bézier path from 16 sample points + tangent handles. */
  function buildFromPoints(pts, tension) {
    const k = tension == null ? 0.36 : tension;
    const n = pts.length;
    const segs = [];
    for (let i = 0; i < n; i++) {
      const p0 = pts[(i - 1 + n) % n];
      const p1 = pts[i];
      const p2 = pts[(i + 1) % n];
      const p3 = pts[(i + 2) % n];
      const cp1x = p1[0] + (p2[0] - p0[0]) * (k / 2);
      const cp1y = p1[1] + (p2[1] - p0[1]) * (k / 2);
      const cp2x = p2[0] - (p3[0] - p1[0]) * (k / 2);
      const cp2y = p2[1] - (p3[1] - p1[1]) * (k / 2);
      segs.push([cp1x, cp1y, cp2x, cp2y, p2[0], p2[1]]);
    }
    return { start: pts[0].slice(), segs };
  }

  function toPathD(shape) {
    let d = `M ${fmt(shape.start[0])} ${fmt(shape.start[1])}`;
    for (let i = 0; i < shape.segs.length; i++) {
      const s = shape.segs[i];
      d += ` C ${fmt(s[0])} ${fmt(s[1])}, ${fmt(s[2])} ${fmt(s[3])}, ${fmt(s[4])} ${fmt(s[5])}`;
    }
    return d + " Z";
  }

  function morphShapes(a, b, t) {
    const u = Math.max(0, Math.min(1, t));
    const lerp = (x, y) => x + (y - x) * u;
    const start = [lerp(a.start[0], b.start[0]), lerp(a.start[1], b.start[1])];
    const segs = [];
    for (let i = 0; i < SEGMENTS; i++) {
      const sa = a.segs[i];
      const sb = b.segs[i];
      segs.push([
        lerp(sa[0], sb[0]),
        lerp(sa[1], sb[1]),
        lerp(sa[2], sb[2]),
        lerp(sa[3], sb[3]),
        lerp(sa[4], sb[4]),
        lerp(sa[5], sb[5]),
      ]);
    }
    return { start, segs };
  }

  function sampleSuperellipse(cx, cy, rx, ry, power) {
    const pts = [];
    for (let i = 0; i < SEGMENTS; i++) {
      const a = -Math.PI / 2 + (i * 2 * Math.PI) / SEGMENTS;
      const ca = Math.cos(a);
      const sa = Math.sin(a);
      const x = cx + Math.sign(ca) * Math.pow(Math.abs(ca), power) * rx;
      const y = cy + Math.sign(sa) * Math.pow(Math.abs(sa), power) * ry;
      pts.push([x, y]);
    }
    return pts;
  }

  function makeCirclePath(cx, cy, r) {
    return buildFromPoints(sampleSuperellipse(cx, cy, r, r, 1.0), 0.395);
  }

  function makeRoundedRectPath(cx, cy, w, h) {
    return buildFromPoints(sampleSuperellipse(cx, cy, w / 2, h / 2, 0.36), 0.33);
  }

  function makeCapsulePath(cx, cy, w, h) {
    return buildFromPoints(sampleSuperellipse(cx, cy, w / 2, h / 2, 0.58), 0.37);
  }

  function makePhonePath(cx, cy, w, h) {
    return buildFromPoints(sampleSuperellipse(cx, cy, w / 2, h / 2, 0.28), 0.31);
  }

  function makeStarburstPath(cx, cy, rOuter, rInner) {
    const pts = [];
    for (let i = 0; i < SEGMENTS; i++) {
      const a = -Math.PI / 2 + (i * 2 * Math.PI) / SEGMENTS;
      const r = i % 2 === 0 ? rOuter : rInner;
      pts.push([cx + Math.cos(a) * r, cy + Math.sin(a) * r]);
    }
    return buildFromPoints(pts, 0.24);
  }

  const api = {
    SEGMENTS,
    makeCirclePath,
    makeRoundedRectPath,
    makeCapsulePath,
    makePhonePath,
    makeStarburstPath,
    morphShapes,
    toPathD,
  };

  if (typeof module !== "undefined" && module.exports) {
    module.exports = api;
  } else {
    root.FikraBezier = api;
  }
})(typeof window !== "undefined" ? window : globalThis);
