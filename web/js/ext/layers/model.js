// The map-art model: turns the optional map-layer files (infrastructure, military, wonders, trade) into what the layers
// draw, once per data arrival, and decides where each site stands inside its hex so sites never sit on a city tile
// or on each other.
//
//   createModel(w) → model; model.setData(name, data) (re-runs the placement); model.version (bumps on change)
//   model fields: net, ports, airports, installations, ranges (cell sets), parks (cell sets), wonders, routes, data
//   each site item: {kind, data, cell, x, y (km, where it is drawn), size(Rpx) → css px, minRpx, prio}
//   visibleSites(model, layerId, Rpx) → items drawn at this zoom (decluttered, cached per zoom bucket)
//   wonderMotif(wonder) → the sprite motif for a wonders.json row (WONDER_MOTIF_BY_ID, else a generic one by kind)
//
// Sites whose true hex is a city tile (or a big metro's spill tile, or the hexes its banner covers) are drawn on the
// nearest free hex one ring out, leaning toward their true point; item.cell stays the true hex and item.drawCell is
// where the glyph stands (item.nudged = true). Tooltips always describe the true site.
import { prepareNetwork, prepareRoutes, portTier, airportTier } from "../../render/art/improvements.js";
import { prepareCellSet, fortKind, isAirfieldName } from "../../render/art/sites.js";
import { metroSpill } from "../../render/art/city.js";

const clamp = (v, a, b) => Math.max(a, Math.min(b, v));

// Infrastructure links used to be [a, b, class, name].  Kazakhstan deliberately
// omits the per-link name and publishes [a, b, class]; names live on the class
// tables instead.  Normalise both forms here, at the data boundary, so neither
// drawing nor callers can accidentally make the fourth field mandatory.
export function normalizeInfrastructure(data, grid) {
  if (!data || typeof data !== "object") return null;
  const normalizeLinks = (key, classKey) => {
    const classes = Array.isArray(data[classKey]) ? data[classKey] : [];
    const byId = new Map(classes.map((c, i) => [c?.id, i]));
    const out = [];
    for (const row of Array.isArray(data[key]) ? data[key] : []) {
      if (!Array.isArray(row) || row.length < 3) continue;
      let [a, b, cls] = row;
      if (typeof cls === "string") cls = byId.get(cls);
      if (!Number.isInteger(a) || !Number.isInteger(b) || !Number.isInteger(cls)) continue;
      if (grid && (a < 0 || b < 0 || a >= grid.size || b >= grid.size)) continue;
      if (grid && !Array.from({ length: 6 }, (_, d) => grid.neighbour(a, d)).includes(b)) continue;
      if (classes.length && (cls < 0 || cls >= classes.length)) continue;
      // Preserve an old optional name for compatibility, but never require it.
      out.push(row.length > 3 && row[3] != null ? [a, b, cls, row[3]] : [a, b, cls]);
    }
    return out;
  };
  return {
    ...data,
    roads: normalizeLinks("roads", "road_classes"),
    rail: normalizeLinks("rail", "rail_tiers"),
  };
}

/** Validate the optional power-grid file at the browser data boundary. */
export function normalizePowerGrid(data, grid) {
  if (!data || typeof data !== "object" || data.available === false) return null;
  const lines = [];
  for (const row of Array.isArray(data.lines) ? data.lines : []) {
    const pts = row?.pts;
    if (!Number.isFinite(row?.voltage_kv) || row.voltage_kv <= 0) continue;
    if (!Array.isArray(pts) || pts.length < 4 || pts.length % 2 || !pts.every(Number.isFinite)) continue;
    let length2 = 0;
    for (let k = 2; k < pts.length; k += 2) length2 += (pts[k] - pts[k - 2]) ** 2 + (pts[k + 1] - pts[k - 1]) ** 2;
    if (!(length2 > 0)) continue;
    const xs = [], ys = [];
    for (let k = 0; k < pts.length; k += 2) { xs.push(pts[k]); ys.push(pts[k + 1]); }
    lines.push({ ...row, pts: [...pts], _bbox: [Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys)] });
  }
  const substations = (Array.isArray(data.substations) ? data.substations : []).filter((row) =>
    okCell(grid)(row) && Number.isFinite(row.x) && Number.isFinite(row.y) &&
    Number.isFinite(row.voltage_kv) && row.voltage_kv > 0
  );
  return { ...data, lines, substations };
}

/** Keep only resource types and items that the common renderer can display truthfully. */
export function normalizeResources(data, grid) {
  if (!data || typeof data !== "object" || data.available === false) return null;
  const types = [];
  const ids = new Set();
  for (const row of Array.isArray(data.types) ? data.types : []) {
    if (!row || typeof row.id !== "string" || !row.id || ids.has(row.id)) continue;
    ids.add(row.id);
    types.push(row);
  }
  const items = (Array.isArray(data.items) ? data.items : []).filter((row) =>
    row && ids.has(row.type) && okCell(grid)(row) &&
    (row.value == null || Number.isFinite(row.value))
  );
  return { ...data, types, items };
}

/**
 * What each wonder looks like, by wonders.json id: the motif names a sprite in render/art/sites.js WONDER_MOTIFS.
 * Picked by hand from what the site is (a canyon, a forest, a statue, …); ids not listed get a generic motif for
 * their kind (see sites.js drawWonder).
 */
export const WONDER_MOTIF_BY_ID = {
  // national parks and park units
  "nps-GRCA": "canyon", "nps-ZION": "canyon",
  "nps-ROMO": "peak", "nps-GLAC": "peak", "nps-GRTE": "peak", "nps-YOSE": "peak",
  "nps-GRSM": "forest", "nps-OLYM": "forest", "nps-ACAD": "forest", "nps-CUVA": "forest", "nps-INDU": "forest",
  "nps-JOTR": "desert",
  "nps-YELL": "geyser", "nps-HOSP": "geyser",
  "nps-JEFF": "arch", "nps-MALL": "obelisk",
  "nps-GOGA": "bridge", "nps-GATE": "coast", "nps-GUIS": "coast",
  "nps-LAKE": "dam",
  // landmarks
  "nps-STLI": "statue", "nhl-66000808": "mission", "nhl-84003872": "gantry", "nhl-66000899": "mound",
  "nhl-66000496": "adobe", "nhl-87002652": "ballpark", "nps-INDE": "brickhall", "nhl-66000826": "rotunda",
  "nps-MORU": "carved", "nhl-66000377": "quarter", "nps-WRBR": "flight", "nps-GOSP": "spike",
};
const UNI_MOTIFS = ["hall", "redhall", "spire"];

export function wonderMotif(x) {
  const m = WONDER_MOTIF_BY_ID[x?.id];
  if (m) return m;
  if (x?.kind === "university") return UNI_MOTIFS[hashStr(x.id) % 3];
  return null; // drawWonder falls back to a generic motif by kind and variant
}

// Slots inside a hex, in hex radii from the centre: the centre (only when the hex has no city and no resource), then
// a ring, preferring the lower half (city banners stand above the city tile).
// In a city hex the ring sits further out (0.64 R) so sites flank the city tile rather than cover it.
const ring = (r) => [90, 30, 150, 330, 210, 270].map((deg) => [r * Math.cos((deg * Math.PI) / 180), r * Math.sin((deg * Math.PI) / 180), deg]);
const RING = ring(0.52), CITY_RING = ring(0.64);

// Zoom rules (hex radius in css px) and sizes (css px), per site kind. Exported for the gallery and the docs.
export const SITE_RULES = {
  port: {
    minRpx: (p) => (p.rank <= 12 ? 10 : p.rank <= 50 ? 22 : 40),
    size: (tier, Rpx) => clamp(Rpx * [1.0, 0.86, 0.72][tier], 13, [66, 58, 50][tier]),
  },
  airport: {
    minRpx: (tier) => [10, 15, 22, 36, 36][tier],
    size: (tier, Rpx) => clamp(Rpx * [1.0, 0.86, 0.72, 0.62, 0.62][tier], 12, [62, 54, 46, 40, 40][tier]),
  },
  fort: {
    minRpx: (f) => (f.tier === "major" ? 8 : f.tier === "base" ? 22 : 40),
    size: (tier, Rpx) => clamp(Rpx * (tier === "major" ? 1.0 : tier === "base" ? 0.8 : 0.62), 12, tier === "major" ? 66 : 52),
  },
  wonder: {
    minRpx: () => 2.4,
    size: (rank, Rpx) => clamp(Rpx * 1.3, rank <= 5 ? 15 : 13, 88),
  },
};

export function createModel(w) {
  const m = {
    w, version: 0, data: {},
    net: null, ports: [], airports: [], installations: [], ranges: [], parks: [], wonders: [], routes: [],
    powerLines: [], substations: [], resources: null, linkCounts: { roads: 0, rail: 0 },
    rangeById: new Map(),
    _vis: new Map(),
  };
  m.setData = (name, data) => {
    m.data[name] = data || null;
    if (name === "infrastructure") {
      const infra = normalizeInfrastructure(data, w.grid);
      m.data[name] = infra;
      m.net = infra ? prepareNetwork(w, infra) : null;
      m.linkCounts = { roads: infra?.roads?.length || 0, rail: infra?.rail?.length || 0 };
      m.ports = (infra?.ports || []).filter(okCell(w)).map((p) => ({
        kind: "port", data: p, cell: p.cell, tier: portTier(p), prio: 300 + (p.rank || 999),
        minRpx: SITE_RULES.port.minRpx(p), pref: waterAngle(w, p),
      }));
      m.airports = (infra?.airports || []).filter(okCell(w)).map((a, k) => {
        const tier = airportTier(a);
        return { kind: "airport", data: a, cell: a.cell, tier, prio: 400 + tier * 1000 + k, minRpx: SITE_RULES.airport.minRpx(tier), pref: towards(w, a, 30) };
      });
    } else if (name === "power_grid") {
      const power = normalizePowerGrid(data, w.grid);
      m.data[name] = power;
      m.powerLines = power?.lines || [];
      m.substations = power?.substations || [];
    } else if (name === "resources") {
      m.resources = normalizeResources(data, w.grid);
      m.data[name] = m.resources;
    } else if (name === "military") {
      m.installations = (data?.installations || []).filter(okCell(w)).map((f, k) => ({
        kind: "fort", data: f, cell: f.cell, tier: f.tier, fort: fortKind(f.component), prio: 200 + k,
        minRpx: SITE_RULES.fort.minRpx(f), pref: 150, muted: f.status && f.status !== "act", coastal: nearWater(w, f.cell), airfield: isAirfieldName(f.name),
      }));
      m.ranges = (data?.ranges || []).filter((r) => Array.isArray(r.cells) && r.cells.some((cell) => Number.isInteger(cell) && cell >= 0 && cell < w.grid.size))
        .map((r) => ({ range: r, ...prepareCellSet(w, r.cells.filter((cell) => Number.isInteger(cell) && cell >= 0 && cell < w.grid.size)) }));
      m.rangeById = new Map(m.ranges.map((r) => [r.range.id, r]));
    } else if (name === "wonders") {
      m.wonders = (data?.wonders || []).filter(okCell(w)).map((x, k) => ({
        kind: "wonder", data: x, cell: x.cell, wkind: x.kind, prio: (x.rank || 99) * 4 + k * 0.01, minRpx: SITE_RULES.wonder.minRpx(),
        pref: 90, variant: hashStr(x.id) % 3, motif: wonderMotif(x),
      }));
      m.parks = (data?.wonders || []).filter((x) => x.kind === "natural" && Array.isArray(x.cells) && x.cells.length > 1)
        .map((x) => ({ wonder: x, ...prepareCellSet(w, x.cells) }));
    } else if (name === "trade") {
      m.routes = data ? prepareRoutes(w, data) : [];
    }
    place(m);
    m._vis.clear();
    m.version++;
  };
  return m;
}

const okCell = (worldOrGrid) => (x) => {
  const grid = worldOrGrid?.grid || worldOrGrid;
  return x && grid && Number.isInteger(x.cell) && x.cell >= 0 && x.cell < grid.size;
};

const segmentDistance2 = (x, y, ax, ay, bx, by) => {
  const dx = bx - ax, dy = by - ay;
  const den = dx * dx + dy * dy;
  const u = den ? Math.max(0, Math.min(1, ((x - ax) * dx + (y - ay) * dy) / den)) : 0;
  const qx = ax + u * dx, qy = ay + u * dy;
  return (x - qx) ** 2 + (y - qy) ** 2;
};

/** Return the topmost validated substation or line under a map point. */
export function hitPowerGrid(m, x, y, Rpx) {
  const kmPerPx = m.w.grid.R / Math.max(1, Rpx);
  const subRadius2 = (8 * kmPerPx) ** 2;
  for (let k = m.substations.length - 1; k >= 0; k--) {
    const row = m.substations[k];
    if ((row.x - x) ** 2 + (row.y - y) ** 2 <= subRadius2) return { kind: "substation", data: row };
  }
  const lineRadius2 = (6 * kmPerPx) ** 2;
  const pad = Math.sqrt(lineRadius2);
  for (let k = m.powerLines.length - 1; k >= 0; k--) {
    const row = m.powerLines[k], pts = row.pts;
    const [x0, y0, x1, y1] = row._bbox;
    if (x < x0 - pad || x > x1 + pad || y < y0 - pad || y > y1 + pad) continue;
    for (let j = 2; j < pts.length; j += 2) {
      if (segmentDistance2(x, y, pts[j - 2], pts[j - 1], pts[j], pts[j + 1]) <= lineRadius2) {
        return { kind: "power_line", data: row };
      }
    }
  }
  return null;
}

function hashStr(s) {
  let h = 2166136261;
  for (const ch of String(s)) h = Math.imul(h ^ ch.charCodeAt(0), 16777619);
  return h >>> 0;
}

// Preferred direction (deg, y down) toward the site's true position, or `def` when it sits at the centre.
function towards(w, it, def) {
  const { grid } = w;
  if (!Number.isFinite(it.x) || !Number.isFinite(it.y)) return def;
  const dx = it.x - grid.cx(it.cell), dy = it.y - grid.cy(it.cell);
  if (Math.hypot(dx, dy) < 0.2 * grid.R) return def;
  return (Math.atan2(dy, dx) * 180) / Math.PI;
}

// A port leans toward open water: its true point if it is off the centre, else the first water neighbour.
function waterAngle(w, p) {
  const a = towards(w, p, null);
  if (a != null) return a;
  for (let d = 0; d < 6; d++) {
    const j = w.grid.neighbour(p.cell, d);
    if (j >= 0 && w.water?.[j]) return d * 60;
  }
  return 90;
}

function nearWater(w, cell) {
  if (w.water?.[cell]) return true;
  for (let d = 0; d < 6; d++) {
    const j = w.grid.neighbour(cell, d);
    if (j >= 0 && w.water?.[j]) return true;
  }
  return false;
}

const angDist = (a, b) => {
  const d = Math.abs((((a - b) % 360) + 360) % 360);
  return Math.min(d, 360 - d);
};

// Hexes a site should not stand on: city tiles, big metros' spill tiles, and the two hexes above a sizeable city where
// its banner plate sits (banners are drawn over the map every frame, so a site there would be hidden).
const BANNER_POP = 2.5e5;
function blockedCells(w) {
  const out = new Set(w.cityByCell.keys());
  try { for (const c of metroSpill(w).keys()) out.add(c); } catch { /* no spill art: city tiles only */ }
  for (const [cell, city] of w.cityByCell) {
    if (!(city.population >= BANNER_POP)) continue;
    for (const d of [4, 5]) {
      const j = w.grid.neighbour(cell, d);
      if (j >= 0) out.add(j);
    }
  }
  return out;
}

/**
 * The hex to draw a site on: its own, or for a blocked hex the best free one: its own footprint nearby or one ring out,
 * and only when that ring is all taken (a dense metro on a coast) two rings out. Null-safe for sites without x/y.
 */
const WATER_OK = new Set(["coast", "bridge", "dam"]);
function chooseCell(m, it, blocked, load) {
  const { grid } = m.w;
  if (!blocked.has(it.cell)) return it.cell;
  const tx = Number.isFinite(it.data.x) ? it.data.x : grid.cx(it.cell);
  const ty = Number.isFinite(it.data.y) ? it.data.y : grid.cy(it.cell);
  const own = new Set(Array.isArray(it.data.cells) ? it.data.cells : []);
  const waterOk = it.kind === "port" || WATER_OK.has(it.motif); // a harbour, a bridge or a lighthouse may stand on water
  const ring1 = new Set();
  for (let d = 0; d < 6; d++) ring1.add(grid.neighbour(it.cell, d));
  // a fort or park that spans several hexes may stand anywhere on its own ground nearby
  for (const c of own) if (Math.hypot(grid.cx(c) - tx, grid.cy(c) - ty) < 2.6 * grid.R) ring1.add(c);
  const pick = (cand, extra) => {
    let best = -1, bestS = Infinity;
    for (const c of cand) {
      if (!(c >= 0) || c === it.cell || blocked.has(c)) continue;
      if (m.w.water?.[c] && !waterOk) continue;
      const sc = Math.hypot(grid.cx(c) - tx, grid.cy(c) - ty) / grid.R + extra + (load.get(c) || 0) * 0.7 - (own.has(c) ? 0.4 : 0) +
        (m.w.resources?.byCell?.get(c)?.length ? 0.3 : 0);
      if (sc < bestS) { bestS = sc; best = c; }
    }
    return best;
  };
  let best = pick(ring1, 0);
  if (best < 0) {
    const ring2 = new Set();
    for (const c of ring1) if (c >= 0) for (let d = 0; d < 6; d++) ring2.add(grid.neighbour(c, d));
    best = pick(ring2, 0.5);
  }
  return best >= 0 ? best : it.cell;
}

/** Assign each site a hex (off city tiles) and a slot in it (highest priority first). */
function place(m) {
  const { grid } = m.w;
  const R = grid.R;
  const all = [...m.wonders, ...m.installations, ...m.ports, ...m.airports].sort((a, b) => a.prio - b.prio);
  const res = m.w.resources?.byCell;
  const blocked = blockedCells(m.w);
  const load = new Map(); // drawCell → sites so far
  for (const it of all) {
    it.drawCell = chooseCell(m, it, blocked, load);
    it.nudged = it.drawCell !== it.cell;
    load.set(it.drawCell, (load.get(it.drawCell) || 0) + 1);
  }
  const taken = new Map(); // drawCell → Set(slot index; -1 = centre)
  for (const it of all) {
    const cell = it.drawCell;
    // sites sharing a hex are drawn smaller so each keeps its own slot
    const n = load.get(cell);
    const isCity = m.w.cityByCell.has(cell);
    it.k = Math.min(isCity ? 0.72 : 1, n >= 3 ? 0.6 : n === 2 ? 0.74 : 1);
    let t = taken.get(cell);
    if (!t) taken.set(cell, (t = new Set()));
    const centreFree = !isCity && !(res && res.get(cell)?.length) && !t.has(-1);
    let slot = -1;
    if (!centreFree) {
      // lean toward the true point (for a moved site: toward the city it belongs to)
      const pref = it.nudged ? (Math.atan2(grid.cy(it.cell) - grid.cy(cell), grid.cx(it.cell) - grid.cx(cell)) * 180) / Math.PI : it.pref ?? 90;
      let best = -1, bestD = Infinity;
      RING.forEach(([, , deg], k) => {
        if (t.has(k)) return;
        const d = angDist(deg, pref) + k * 0.01;
        if (d < bestD) { bestD = d; best = k; }
      });
      slot = best >= 0 ? best : t.size % 6;
    }
    t.add(slot);
    const [ox, oy] = slot < 0 ? [0, 0] : (isCity ? CITY_RING : RING)[slot];
    it.x = grid.cx(cell) + ox * R;
    it.y = grid.cy(cell) + oy * R;
    it.slot = slot;
  }
}

/** Glyph size (css px) of a site at a zoom. */
export function siteSize(it, Rpx) {
  const k = Rpx >= 16 ? it.k ?? 1 : 1; // zoomed out only one site per hex shows anyway
  if (it.kind === "port") return k * SITE_RULES.port.size(it.tier, Rpx);
  if (it.kind === "airport") return k * SITE_RULES.airport.size(it.tier, Rpx);
  if (it.kind === "fort") return k * SITE_RULES.fort.size(it.tier, Rpx);
  return k * SITE_RULES.wonder.size(it.data.rank || 99, Rpx);
}

/**
 * The items of a layer drawn at this zoom: passing their zoom rule, then decluttered greedily by priority (a site is
 * skipped when it would cover more than ~40% of one already kept). Depends only on the zoom (not the viewport), so
 * hit tests agree with what was drawn; cached per 0.25 px bucket.
 */
export function visibleSites(m, layerId, items, Rpx) {
  const b = Math.round(Rpx * 4) / 4;
  const key = `${layerId}|${b}`;
  let out = m._vis.get(key);
  if (out) return out;
  const s = b / m.w.grid.R; // css px per km
  const cand = items.filter((it) => b >= it.minRpx).sort((p, q) => p.prio - q.prio);
  out = [];
  const kept = [];
  for (const it of cand) {
    const r = siteSize(it, b) / 2;
    const x = it.x * s, y = it.y * s;
    let ok = true;
    for (const [kx, ky, kr] of kept) {
      if ((kx - x) ** 2 + (ky - y) ** 2 < ((kr + r) * 0.62) ** 2) { ok = false; break; }
    }
    if (!ok) continue;
    kept.push([x, y, r]);
    out.push(it);
  }
  if (m._vis.size > 400) m._vis.clear();
  m._vis.set(key, out);
  return out;
}

/** The topmost item of `list` under (x, y) km at this zoom, or null. */
export function hitSites(list, x, y, Rpx, grid) {
  const s = Rpx / grid.R;
  for (let k = list.length - 1; k >= 0; k--) {
    const it = list[k];
    const r = (siteSize(it, Rpx) / 2) * 0.85 / s;
    if ((it.x - x) ** 2 + (it.y - y) ** 2 <= r * r) return it;
  }
  return null;
}
