// Small, deterministic screen-space label declutterer shared by map labels and
// city banners. Callers decide priority by insertion order; this module owns
// the common geometry and the atomic "test then reserve" operation.

export function rect(x, y, w, h, padX = 0, padY = padX) {
  return { x: x - padX, y: y - padY, w: w + padX * 2, h: h + padY * 2 };
}

/** Axis-aligned screen envelope of a rectangle rotated around its centre. */
export function rotatedRect(cx, cy, w, h, angle = 0, pad = 0) {
  const c = Math.abs(Math.cos(angle)), s = Math.abs(Math.sin(angle));
  const rw = w * c + h * s, rh = w * s + h * c;
  return rect(cx - rw / 2, cy - rh / 2, rw, rh, pad);
}

export function overlaps(a, b) {
  // Touching envelopes count as a collision. This makes results independent
  // of sub-pixel rounding and keeps labels from visually sharing an edge.
  return a.x <= b.x + b.w && b.x <= a.x + a.w && a.y <= b.y + b.h && b.y <= a.y + a.h;
}

export class LabelDeclutter {
  constructor(seed = []) { this.boxes = seed.map((box) => ({ ...box })); }

  blocked(box) { return this.boxes.some((other) => overlaps(box, other)); }

  place(box) {
    if (this.blocked(box)) return false;
    this.boxes.push({ ...box });
    return true;
  }

  /** Reserve a mandatory label even when every candidate collides. */
  reserve(box) {
    this.boxes.push({ ...box });
    return box;
  }

  /** Reserve the first free candidate and return it, or null when none fits. */
  placeFirst(candidates) {
    for (const candidate of candidates) if (this.place(candidate)) return candidate;
    return null;
  }
}
