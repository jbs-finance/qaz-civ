// Geographic reference layers: OSM settlement labels and a toggleable 1 degree graticule.
import { makeProjection } from "../../geo.js";
import { getLanguage, t, tf } from "../../i18n/ru.js";

const BBOX = [46, 40.5, 88, 55.5];
const inside = (p, vp, pad = 0) => p[0] >= vp.x0 - pad && p[0] <= vp.x1 + pad && p[1] >= vp.y0 - pad && p[1] <= vp.y1 + pad;

function graticuleLayer(app, on) {
  const projection = app.w.raw.projection && makeProjection(app.w.raw.projection);
  if (!projection) return null;
  const parallels = [], meridians = [];
  for (let lat = Math.ceil(BBOX[1]); lat <= Math.floor(BBOX[3]); lat++) {
    const points = [];
    for (let lon = BBOX[0]; lon <= BBOX[2] + 1e-9; lon += 0.25) points.push(projection(lon, lat));
    parallels.push({ value: lat, points });
  }
  for (let lon = Math.ceil(BBOX[0]); lon <= Math.floor(BBOX[2]); lon++) {
    const points = [];
    for (let lat = BBOX[1]; lat <= BBOX[3] + 1e-9; lat += 0.125) points.push(projection(lon, lat));
    meridians.push({ value: lon, points });
  }
  const trace = (ctx, line) => {
    ctx.beginPath();
    line.points.forEach(([x, y], i) => ctx[i ? "lineTo" : "moveTo"](x, y));
    ctx.stroke();
  };
  return {
    id: "coordinates", z: 52, visible: () => on.coordinates, sig: () => "v1",
    draw(ctx, vp, w, o) {
      ctx.strokeStyle = "rgba(228,239,236,0.34)";
      ctx.lineWidth = 0.8 / vp.s;
      for (const line of [...parallels, ...meridians]) trace(ctx, line);
      const step = vp.s < 0.48 ? 5 : 2;
      o.screen();
      ctx.font = '600 10px "Segoe UI", system-ui, sans-serif';
      ctx.textBaseline = "middle";
      ctx.fillStyle = "rgba(244,247,232,0.9)";
      ctx.strokeStyle = "rgba(10,24,28,0.9)";
      ctx.lineWidth = 3;
      const label = (text, point, align) => {
        const [x, y] = o.toScreen(...point);
        ctx.textAlign = align;
        ctx.strokeText(text, x, y);
        ctx.fillText(text, x, y);
      };
      for (const line of parallels.filter((l) => l.value % step === 0)) {
        const p = line.points.find((q) => inside(q, vp));
        if (p) label(tf("coordinateNorth", { value: line.value }), p, "left");
      }
      for (const line of meridians.filter((l) => l.value % step === 0)) {
        const p = [...line.points].reverse().find((q) => inside(q, vp));
        if (p) label(tf("coordinateEast", { value: line.value }), p, "center");
      }
      o.world();
    },
  };
}

function placesLayer(app, on, model) {
  const major = app.w.cities.map((c) => [c.x, c.y]);
  return {
    id: "places", z: 92, visible: () => on.places && model.rows.length > 0,
    sig: () => `v${model.version}`,
    draw(ctx, vp, w, o) {
      if (vp.s < 0.88) return;
      const village = vp.s >= 2.08;
      const rows = model.rows.filter((p) => (village || !["village", "locality"].includes(p.type)) && inside([p.x, p.y], vp, 20 / vp.s)
        && !major.some(([x, y]) => Math.hypot(x - p.x, y - p.y) < 8));
      o.screen();
      ctx.font = '600 10px "Segoe UI", system-ui, sans-serif';
      ctx.textBaseline = "middle";
      const placed = [];
      for (const p of rows) {
        const [x, y] = o.toScreen(p.x, p.y);
        const radius = p.type === "city" ? 3.2 : p.type === "town" ? 2.6 : 2;
        ctx.beginPath(); ctx.arc(x, y, radius, 0, Math.PI * 2);
        ctx.fillStyle = p.type === "village" ? "#eadba8" : "#fff4c8"; ctx.fill();
        ctx.lineWidth = 1.2; ctx.strokeStyle = "rgba(12,28,30,0.9)"; ctx.stroke();
        const locale = getLanguage() === "en" ? "en-US" : "ru-RU";
        const text = p.population == null ? p.name : `${p.name} · ${p.population.toLocaleString(locale)}`;
        const width = ctx.measureText(text).width;
        const box = [x + radius + 3, y - 7, x + radius + 7 + width, y + 7];
        if (placed.some((b) => box[0] < b[2] && b[0] < box[2] && box[1] < b[3] && b[1] < box[3])) continue;
        placed.push(box);
        ctx.textAlign = "left"; ctx.lineWidth = 3; ctx.strokeStyle = "rgba(9,24,28,0.92)";
        ctx.strokeText(text, box[0] + 2, y); ctx.fillStyle = "#f8efd3"; ctx.fillText(text, box[0] + 2, y);
      }
      o.world();
    },
  };
}

export function install(app) {
  const on = { places: true, coordinates: false };
  const model = { rows: [], version: 0 };
  const grid = graticuleLayer(app, on);
  if (grid) app.registerStaticLayer(grid);
  app.registerStaticLayer(placesLayer(app, on, model));
  for (const [id, label, title, def] of [
    ["places", t("mapPlaces"), t("mapPlacesTitle"), true],
    ["coordinates", t("mapCoordinates"), t("mapCoordinatesTitle"), false],
  ]) app.ui.addMapToggle({ id, label, title, default: def, get: () => on[id], set: (value) => { on[id] = !!value; app.requestDraw(); } });
  app.loadData("places").then((data) => {
    model.rows = data?.places || [];
    model.version++;
    app.invalidate();
  }, (err) => console.warn("places layer failed to load", err));
}
