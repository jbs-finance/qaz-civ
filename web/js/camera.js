// 2D camera over the map (km). Screen = (world − centre) × scale + viewport/2.
// Smooth motion: zoomBy() eases toward a target scale around an anchor, flyTo() animates centre + scale along
// a van Wijk & Nuij "optimal" path (zoom out, travel, zoom in) and `pan` (px/s, set from held keys) moves the
// view; step(dt) advances all of it. `fitScale` is the scale of the last fit() (the home view), handy for
// encoding the zoom in a URL as a multiple of it.

const easeInOut = (t) => (t < 0.5 ? 4 * t * t * t : 1 - (-2 * t + 2) ** 3 / 2);

const SQRT3_2 = Math.sqrt(3) / 2;

// Find the maximum scale and a matching centre that keep every land hex inside `frame`, out of the rectangular UI
// obstacles, and keep the viewport over world.json. Translation is sampled at each scale and the scale itself is
// found by binary search. This runs only when the legend changes shape, not while drawing the map.
export function fitHexesAroundObstacles({
  hexes, radius, worldW, worldH, viewportW, viewportH, frame, obstacles = [], pad = 16,
  ordinaryScale, minRatio = 0.85, preferredX = worldW / 2, preferredY = worldH / 2,
}) {
  if (!hexes?.length || !(radius > 0) || !(viewportW > 0) || !(viewportH > 0)) return null;
  const hx = radius * SQRT3_2, hy = radius;
  let minX = Infinity, minY = Infinity, maxX = -Infinity, maxY = -Infinity;
  const bucketSize = radius * 4;
  const buckets = new Map();
  for (const p of hexes) {
    minX = Math.min(minX, p[0] - hx); maxX = Math.max(maxX, p[0] + hx);
    minY = Math.min(minY, p[1] - hy); maxY = Math.max(maxY, p[1] + hy);
    const bx = Math.floor(p[0] / bucketSize), by = Math.floor(p[1] / bucketSize);
    const key = `${bx},${by}`;
    if (!buckets.has(key)) buckets.set(key, []);
    buckets.get(key).push(p);
  }
  const safe = { x0: frame.x0 + pad, y0: frame.y0 + pad, x1: frame.x1 - pad, y1: frame.y1 - pad };
  const cleanObstacles = obstacles
    .map((r) => ({
      x0: Math.max(0, r.x0), y0: Math.max(0, r.y0),
      x1: Math.min(viewportW, r.x1), y1: Math.min(viewportH, r.y1),
    }))
    .filter((r) => r.x1 > r.x0 && r.y1 > r.y0);
  const coverScale = Math.max(viewportW / worldW, viewportH / worldH);
  const maxScale = Math.min((safe.x1 - safe.x0) / (maxX - minX), (safe.y1 - safe.y0) / (maxY - minY));
  const minScale = Math.max(ordinaryScale * minRatio, coverScale);
  if (!(maxScale >= minScale) || !Number.isFinite(maxScale)) return null;

  const hexHitsRect = (x, y, s, tx, ty, r) => {
    const cx = x * s + tx, cy = y * s + ty;
    const rx = (r.x1 - r.x0) / 2, ry = (r.y1 - r.y0) / 2;
    const dx = cx - (r.x0 + r.x1) / 2, dy = cy - (r.y0 + r.y1) / 2;
    const apothem = hx * s;
    if (Math.abs(dx) > apothem + rx || Math.abs(dy) > hy * s + ry) return false;
    // Rectangle axes plus the two non-horizontal edge normals of a pointy-top regular hexagon.
    if (Math.abs(0.5 * dx + SQRT3_2 * dy) > apothem + 0.5 * rx + SQRT3_2 * ry) return false;
    if (Math.abs(0.5 * dx - SQRT3_2 * dy) > apothem + 0.5 * rx + SQRT3_2 * ry) return false;
    return true;
  };

  const collides = (s, tx, ty) => {
    for (const r of cleanObstacles) {
      const wx0 = (r.x0 - tx) / s - hx, wx1 = (r.x1 - tx) / s + hx;
      const wy0 = (r.y0 - ty) / s - hy, wy1 = (r.y1 - ty) / s + hy;
      const bx0 = Math.floor(wx0 / bucketSize), bx1 = Math.floor(wx1 / bucketSize);
      const by0 = Math.floor(wy0 / bucketSize), by1 = Math.floor(wy1 / bucketSize);
      for (let by = by0; by <= by1; by++) for (let bx = bx0; bx <= bx1; bx++) {
        for (const p of buckets.get(`${bx},${by}`) || []) {
          if (hexHitsRect(p[0], p[1], s, tx, ty, r)) return true;
        }
      }
    }
    return false;
  };

  const axisSamples = (lo, hi, preferred) => {
    if (hi < lo) return [];
    const out = [lo, hi, Math.min(hi, Math.max(lo, preferred)), (lo + hi) / 2];
    const step = Math.max(0.75, (hi - lo) / 32);
    for (let v = lo; v <= hi; v += step) out.push(v);
    return out;
  };
  const atScale = (s) => {
    // screen = world * scale + translation. The first pair of limits contains the country; the second makes the
    // projected world rectangle cover the complete viewport, preventing a dark strip beyond the texture.
    const tx0 = Math.max(safe.x0 - minX * s, viewportW - worldW * s);
    const tx1 = Math.min(safe.x1 - maxX * s, 0);
    const ty0 = Math.max(safe.y0 - minY * s, viewportH - worldH * s);
    const ty1 = Math.min(safe.y1 - maxY * s, 0);
    if (tx1 < tx0 || ty1 < ty0) return null;
    const ptx = viewportW / 2 - preferredX * s, pty = viewportH / 2 - preferredY * s;
    const xs = axisSamples(tx0, tx1, ptx), ys = axisSamples(ty0, ty1, pty);
    const candidates = [];
    for (const tx of xs) for (const ty of ys) candidates.push([tx, ty, (tx - ptx) ** 2 + (ty - pty) ** 2]);
    candidates.sort((a, b) => a[2] - b[2]);
    for (const [tx, ty] of candidates) {
      if (!collides(s, tx, ty)) return { x: (viewportW / 2 - tx) / s, y: (viewportH / 2 - ty) / s, scale: s };
    }
    return null;
  };

  let best = atScale(minScale);
  if (!best) return null;
  const top = atScale(maxScale);
  if (top) return top;
  let lo = minScale, hi = maxScale;
  for (let i = 0; i < 18; i++) {
    const mid = (lo + hi) / 2;
    const candidate = atScale(mid);
    if (candidate) { lo = mid; best = candidate; } else hi = mid;
  }
  return best;
}

export class Camera {
  constructor(worldW, worldH) {
    this.worldW = worldW;
    this.worldH = worldH;
    this.x = worldW / 2;
    this.y = worldH / 2;
    this.scale = 1; // screen px per km
    this.fitScale = 1; // scale of the home view (last successful fit())
    this.w = 1;
    this.h = 1;
    this.minScale = 0.05;
    this.maxScale = 6;
    this.zoomTarget = null; // {scale, sx, sy}: eased wheel/keyboard zoom around a screen anchor
    this.flight = null; // {path, x1, y1, s1, t, ms}
    this.pan = { x: 0, y: 0 }; // keyboard panning, screen px per second
  }

  resize(w, h) {
    this.w = w;
    this.h = h;
  }

  // Frames the rectangle. Returns false (and changes nothing) while the viewport is too small to be real,
  // e.g. a hidden tab or an iframe that is still being laid out.
  fit(x0, y0, x1, y1, pad = 40) {
    if (!(this.w > 2 * pad + 20 && this.h > 2 * pad + 20)) return false;
    const s = Math.min((this.w - 2 * pad) / (x1 - x0), (this.h - 2 * pad) / (y1 - y0));
    if (!(s > 0) || !Number.isFinite(s)) return false;
    this.scale = s;
    this.fitScale = s;
    this.minScale = s; // zoom-out stops at the whole country in view (owner, 30.11.2026)
    this.x = (x0 + x1) / 2;
    this.y = (y0 + y1) / 2;
    this.stop();
    return true;
  }

  toScreen(x, y) {
    return [(x - this.x) * this.scale + this.w / 2, (y - this.y) * this.scale + this.h / 2];
  }

  toWorld(sx, sy) {
    return [(sx - this.w / 2) / this.scale + this.x, (sy - this.h / 2) / this.scale + this.y];
  }

  clampScale(s) {
    return Math.min(this.maxScale, Math.max(this.minScale, Math.max(1e-4, s)));
  }

  // Immediate zoom keeping the world point under (sx, sy) fixed.
  zoomAt(sx, sy, factor) {
    const [wx, wy] = this.toWorld(sx, sy);
    this.scale = this.clampScale(this.scale * factor);
    const [nx, ny] = this.toWorld(sx, sy);
    this.x += wx - nx;
    this.y += wy - ny;
    this.clamp();
  }

  // Eased zoom: factors accumulate into a target that step() approaches.
  zoomBy(sx, sy, factor) {
    this.flight = null;
    const base = this.zoomTarget ? this.zoomTarget.scale : this.scale;
    this.zoomTarget = { scale: this.clampScale(base * factor), sx, sy };
  }

  panBy(dx, dy) {
    this.flight = null;
    this.x -= dx / this.scale;
    this.y -= dy / this.scale;
    this.clamp();
  }

  centerOn(x, y) {
    this.flight = null;
    this.x = x;
    this.y = y;
    this.clamp();
  }

  // Animate to centre (x, y) at `scale`. `ms` is the minimum duration: long trips that need to zoom out get
  // more time (up to ~2.4 s) so the motion keeps a steady perceived speed.
  flyTo(x, y, scale = this.scale, ms = 700) {
    this.zoomTarget = null;
    const s1 = this.clampScale(scale);
    if (ms <= 0) {
      this.x = x;
      this.y = y;
      this.scale = s1;
      this.flight = null;
      this.clamp();
      return;
    }
    const path = zoomPath(this.x, this.y, this.w / this.scale, x, y, this.w / s1);
    const dur = Math.min(Math.max(ms, 2400), Math.max(ms, path.S * 520));
    this.flight = { path, x1: x, y1: y, s1, t: 0, ms: Math.max(1, dur) };
  }

  stop() {
    this.zoomTarget = null;
    this.flight = null;
  }

  get moving() {
    return !!(this.zoomTarget || this.flight || this.pan.x || this.pan.y);
  }

  // Advance animations by dt seconds. Returns true while anything is still moving.
  step(dt) {
    dt = Math.min(1, Math.max(0, dt)); // animations keep wall-clock time even on slow frames
    if (this.pan.x || this.pan.y) {
      const pdt = Math.min(0.1, dt); // ...but a stalled frame must not fling the view
      this.x += (this.pan.x * pdt) / this.scale;
      this.y += (this.pan.y * pdt) / this.scale;
      this.clamp();
    }
    if (this.flight) {
      const f = this.flight;
      f.t = Math.min(1, f.t + (dt * 1000) / f.ms);
      if (f.t >= 1) {
        this.x = f.x1;
        this.y = f.y1;
        this.scale = f.s1;
        this.flight = null;
      } else {
        const [px, py, pw] = f.path(easeInOut(f.t));
        this.x = px;
        this.y = py;
        this.scale = Math.max(this.minScale * 0.85, this.w / pw);
      }
      this.clamp();
    }
    if (this.zoomTarget) {
      const z = this.zoomTarget;
      const k = 1 - Math.exp(-dt * 14); // ~90% of the way in 160 ms
      const ratio = z.scale / this.scale;
      if (Math.abs(Math.log(ratio)) < 0.002) {
        this.zoomAt(z.sx, z.sy, ratio);
        this.zoomTarget = null;
      } else this.zoomAt(z.sx, z.sy, ratio ** k);
    }
    return this.moving;
  }

  clamp() {
    const halfW = this.w / (2 * this.scale), halfH = this.h / (2 * this.scale);
    this.x = halfW * 2 <= this.worldW
      ? Math.min(this.worldW - halfW, Math.max(halfW, this.x)) : this.worldW / 2;
    this.y = halfH * 2 <= this.worldH
      ? Math.min(this.worldH - halfH, Math.max(halfH, this.y)) : this.worldH / 2;
  }

  view() {
    const [x0, y0] = this.toWorld(0, 0);
    const [x1, y1] = this.toWorld(this.w, this.h);
    return { x0, y0, x1, y1 };
  }
}

// van Wijk & Nuij, "Smooth and efficient zooming and panning" (2003): the path through (centre, view width)
// space that feels like constant speed. Returns p(t) → [x, y, viewWidth] for t in 0..1, with p.S its length.
const RHO = 1.3; // < √2 zooms out a little less than the "optimal" path, which suits a map this size
function zoomPath(x0, y0, w0, x1, y1, w1) {
  const dx = x1 - x0, dy = y1 - y0, d2 = dx * dx + dy * dy;
  const r2 = RHO * RHO, r4 = r2 * r2;
  let p;
  if (d2 < 1e-6 * w0 * w0) {
    const S = Math.log(w1 / w0) / RHO;
    p = (t) => [x0 + t * dx, y0 + t * dy, w0 * Math.exp(RHO * t * S)];
    p.S = Math.abs(S);
    return p;
  }
  const d1 = Math.sqrt(d2);
  const b0 = (w1 * w1 - w0 * w0 + r4 * d2) / (2 * w0 * r2 * d1);
  const b1 = (w1 * w1 - w0 * w0 - r4 * d2) / (2 * w1 * r2 * d1);
  const q0 = Math.log(Math.sqrt(b0 * b0 + 1) - b0);
  const q1 = Math.log(Math.sqrt(b1 * b1 + 1) - b1);
  const S = (q1 - q0) / RHO;
  const ch = Math.cosh(q0), sh = Math.sinh(q0);
  p = (t) => {
    const s = t * S;
    const u = (w0 / (r2 * d1)) * (ch * Math.tanh(RHO * s + q0) - sh);
    return [x0 + u * dx, y0 + u * dy, (w0 * ch) / Math.cosh(RHO * s + q0)];
  };
  p.S = Math.abs(S);
  return p;
}
