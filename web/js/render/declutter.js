// Small, deterministic screen-space label declutterer shared by map labels.
// Callers keep their own drawing style and priority, but all use the same
// inclusive rectangle collision rule and a little breathing room.

export function rect(x, y, w, h, pad = 0) {
  return { x: x - pad, y: y - pad, w: w + pad * 2, h: h + pad * 2 };
}

export function overlaps(a, b) {
  return a.x < b.x + b.w && b.x < a.x + a.w && a.y < b.y + b.h && b.y < a.y + a.h;
}

export class LabelDeclutter {
  constructor(seed = []) { this.boxes = [...seed]; }

  blocked(box) { return this.boxes.some((other) => overlaps(box, other)); }

  place(box) {
    if (this.blocked(box)) return false;
    this.boxes.push(box);
    return true;
  }
}
