// Off-screen rendering of a full map frame (for share images, OG cards, downloads).
// It never touches main.js's on-screen cache: the static layer is drawn fresh, straight into the target canvas,
// through a temporary camera sized to that canvas.
import { Camera } from "../camera.js";
import { drawStatic, drawOverlay } from "./map.js";
import { drawBanners } from "./banners.js";
import { drawHighlight, drawOverlays } from "./overlays.js";

/**
 * Render the map as seen by `cam` into `target` (a canvas, OffscreenCanvas or its 2D context).
 *
 * opts:
 *   banners = true    city banners on top
 *   overlay = true    selection / hover highlights (hover is left out)
 *   dpr = 1           device pixels per css px in the target; the frame is laid out at width/dpr × height/dpr
 *   fit = "contain"   how the target relates to the live view: "contain" shows at least everything `cam` shows,
 *                     "cover" fills the target with the middle of the view, "same" keeps cam.scale as is
 *   scale, x, y       explicit camera (km per css px scale and centre), overriding `fit`
 *   overlays = []     registered overlays (app.registerOverlay) to include, e.g. those marked {snapshot: true}
 *   staticLayers = [] registered static layers (app.registerStaticLayer) to draw inside the static map, e.g.
 *                     app.staticLayers().filter((l) => l.snapshot !== false); they see o.snapshot = true
 *   app               passed to the overlays' draw(ctx, cam, app) and the layers' o.app; its data also feeds the
 *                     highlight rings
 * Returns the temporary camera and the banner hit boxes (in target css px).
 */
export function renderToCanvas(target, cam, w, state, nation, opts = {}) {
  const { banners = true, overlay = true, dpr = 1, fit = "contain" } = opts;
  const ctx = typeof target.getContext === "function" ? target.getContext("2d") : target;
  const canvas = ctx.canvas;
  const cssW = canvas.width / dpr, cssH = canvas.height / dpr;

  const tmp = new Camera(cam.worldW, cam.worldH);
  tmp.resize(cssW, cssH);
  tmp.minScale = 1e-4;
  tmp.maxScale = Infinity;
  tmp.fitScale = cam.fitScale;
  const kx = cssW / Math.max(1, cam.w), ky = cssH / Math.max(1, cam.h);
  const k = fit === "same" ? 1 : fit === "cover" ? Math.max(kx, ky) : Math.min(kx, ky);
  tmp.scale = opts.scale ?? cam.scale * k;
  tmp.x = opts.x ?? cam.x;
  tmp.y = opts.y ?? cam.y;

  const v = tmp.view();
  const vp = { ...v, s: tmp.scale, dpr, cssW, cssH };
  ctx.save();
  const hitsOut = {};
  const app = opts.app ?? null;
  drawStatic(ctx, vp, w, {
    lens: state.lens, showResources: state.showResources, resourceFilter: state.resourceFilter, selectedCity: state.selectedCity, hits: hitsOut,
    layers: opts.staticLayers || [], app, snapshot: true,
  });

  const s = tmp.scale;
  if (overlay) {
    ctx.setTransform(dpr * s, 0, 0, dpr * s, dpr * (cssW / 2 - tmp.x * s), dpr * (cssH / 2 - tmp.y * s));
    drawOverlay(ctx, tmp, w, { ...state, hoverCell: -1 }, 0);
    if (state.highlight) {
      drawHighlight(ctx, tmp, w, state, {
        resourceHits: hitsOut.resources, items: app?.data?.resources?.items, cityById: app?.cityById,
      });
    }
  }
  const overlays = opts.overlays || [];
  if (overlays.length) drawOverlays(ctx, tmp, overlays, app, { dpr, zMax: 100 });
  let hits = [];
  if (banners) {
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    hits = drawBanners(ctx, tmp, w, state, nation?.yields ?? [], nation ?? state.nation);
  }
  if (overlays.length) drawOverlays(ctx, tmp, overlays, app, { dpr, zMin: 100 });
  ctx.restore();
  return { cam: tmp, hits };
}

/**
 * A deterministic 1600×900 map image for a regional card.  The caller owns
 * translated caption text; this renderer owns only the map pixels, so it can
 * also be used by a server-side canvas implementation later.
 */
export function renderShareCard(target, cam, w, state, nation, opts = {}) {
  const ctx = typeof target.getContext === "function" ? target.getContext("2d") : target;
  const canvas = ctx.canvas;
  if (canvas.width !== 1600 || canvas.height !== 900) {
    canvas.width = 1600;
    canvas.height = 900;
  }
  ctx.save();
  ctx.fillStyle = "#0b3638";
  ctx.fillRect(0, 0, 1600, 900);
  const result = renderToCanvas(target, cam, w, state, nation, {
    ...opts, dpr: 1, fit: opts.fit || "contain", banners: opts.banners !== false,
  });
  drawShareEmblem(ctx, 28, 28, 64);
  ctx.restore();
  return result;
}

// An original, compact sun and soaring-eagle mark for the share card. It echoes
// the palette of the interface without reproducing a flag or coat of arms.
function drawShareEmblem(ctx, x, y, size) {
  const k = size / 64;
  ctx.save();
  ctx.translate(x, y);
  ctx.scale(k, k);

  ctx.fillStyle = "#29aaa3";
  ctx.beginPath();
  ctx.moveTo(13, 1);
  ctx.lineTo(51, 1);
  ctx.quadraticCurveTo(63, 1, 63, 13);
  ctx.lineTo(63, 51);
  ctx.quadraticCurveTo(63, 63, 51, 63);
  ctx.lineTo(13, 63);
  ctx.quadraticCurveTo(1, 63, 1, 51);
  ctx.lineTo(1, 13);
  ctx.quadraticCurveTo(1, 1, 13, 1);
  ctx.closePath();
  ctx.fill();
  ctx.strokeStyle = "#d6a83f";
  ctx.lineWidth = 2;
  ctx.stroke();

  ctx.strokeStyle = "#f2cd6b";
  ctx.lineWidth = 2.25;
  ctx.lineCap = "round";
  for (let i = 0; i < 12; i++) {
    const a = (Math.PI * 2 * i) / 12 - Math.PI / 2;
    ctx.beginPath();
    ctx.moveTo(32 + Math.cos(a) * 11, 22 + Math.sin(a) * 11);
    ctx.lineTo(32 + Math.cos(a) * 15, 22 + Math.sin(a) * 15);
    ctx.stroke();
  }
  ctx.fillStyle = "#f2cd6b";
  ctx.beginPath();
  ctx.arc(32, 22, 7.5, 0, Math.PI * 2);
  ctx.fill();

  ctx.beginPath();
  ctx.moveTo(10, 42);
  ctx.quadraticCurveTo(18, 36, 27, 40);
  ctx.quadraticCurveTo(31, 42, 32, 45);
  ctx.quadraticCurveTo(33, 42, 37, 40);
  ctx.quadraticCurveTo(46, 36, 54, 42);
  ctx.quadraticCurveTo(45, 43, 39, 47);
  ctx.quadraticCurveTo(35, 50, 32, 55);
  ctx.quadraticCurveTo(29, 50, 25, 47);
  ctx.quadraticCurveTo(19, 43, 10, 42);
  ctx.fill();
  ctx.restore();
}
