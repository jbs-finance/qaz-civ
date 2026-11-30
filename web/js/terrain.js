// Terrain tables. world.json v2 ships its own `tables` (water / relief / cover); these are the fallbacks used
// when a field is missing, and the v1 `terrain` codes, which are translated into the v2 arrays.
import { parseHex } from "./color.js";

// v1 terrain codes (pipeline/build/world.py before v2). Only used to derive water/relief from old files.
export const V1_TERRAIN = [
  { id: 0, name: "Ocean", water: 1 }, { id: 1, name: "Coast", water: 2 }, { id: 2, name: "Lake", water: 3 },
  { id: 3, name: "Lowlands" }, { id: 4, name: "Plains" }, { id: 5, name: "High plains" }, { id: 6, name: "Plateau" },
  { id: 7, name: "Hills", relief: 1 }, { id: 8, name: "Mountains", relief: 2 }, { id: 9, name: "Alpine", relief: 3 },
];

export const DEFAULT_TABLES = {
  water: [
    { id: 0, name: "Land" },
    { id: 1, name: "Ocean", color: "#07505b", rule: "Water deeper than ~200 m, away from land." },
    { id: 2, name: "Coast", color: "#087d83", rule: "Water next to land or shallower than 200 m." },
    { id: 3, name: "Lake", color: "#15969a", rule: "Hex centre inside a Natural Earth lake." },
  ],
  relief: [
    { id: 0, name: "Flat", rule: "Gentle terrain." },
    { id: 1, name: "Hills", rule: "Rough terrain inside the hex." },
    { id: 2, name: "Mountains", rule: "Very rough or high terrain." },
    { id: 3, name: "Peaks", rule: "Alpine heights." },
  ],
  cover: [
    { id: 0, key: "none", name: "Unknown" },
    { id: 1, key: "forest_deciduous", name: "Deciduous forest", color: "#527349" },
    { id: 2, key: "forest_evergreen", name: "Evergreen forest", color: "#315b49" },
    { id: 3, key: "forest_mixed", name: "Mixed forest", color: "#42684d" },
    { id: 4, key: "scrub", name: "Scrub & desert", color: "#b59255" },
    { id: 5, key: "grassland", name: "Grassland", color: "#a8a45c" },
    { id: 6, key: "pasture", name: "Pasture & hay", color: "#91a25d" },
    { id: 7, key: "cropland", name: "Cropland", color: "#c1a956" },
    { id: 8, key: "wetland", name: "Wetland", color: "#4f8071" },
    { id: 9, key: "urban", name: "Urban", color: "#8d7770" },
    { id: 10, key: "barren", name: "Barren", color: "#c49a62" },
    { id: 11, key: "ice", name: "Ice & snow", color: "#dbe8e7" },
  ],
};

// Cover ids (fixed by the data contract).
export const COVER = {
  NONE: 0, DECIDUOUS: 1, EVERGREEN: 2, MIXED: 3, SCRUB: 4, GRASS: 5, PASTURE: 6, CROP: 7, WETLAND: 8, URBAN: 9,
  BARREN: 10, ICE: 11,
};

// Merge the file's tables over the defaults (by id), so a missing colour or name never breaks rendering.
export function resolveTables(tables) {
  const out = {};
  for (const key of ["water", "relief", "cover"]) {
    const byId = new Map(DEFAULT_TABLES[key].map((t) => [t.id, { ...t }]));
    for (const t of tables?.[key] || []) byId.set(t.id, { ...(byId.get(t.id) || {}), ...t });
    // Colours are presentation, not source data. Keep publisher names and rules, but make every country file use
    // qaz-civ's visual language instead of inheriting usaciv's palette from world.json.
    for (const t of DEFAULT_TABLES[key]) {
      if (t.color && byId.has(t.id)) byId.get(t.id).color = t.color;
    }
    out[key] = [...byId.values()].sort((a, b) => a.id - b.id);
  }
  return out;
}

// Elevation colour ramp for land without land-cover data (Canada, Mexico, v1 files).
const ELEV_STOPS = [
  [-100, "#6f8a4b"], [250, "#9c9a50"], [700, "#b39759"], [1400, "#a77e58"], [2200, "#876f65"], [3000, "#6d6b76"],
  [3800, "#d8e4e4"],
].map(([e, c]) => [e, parseHex(c)]);

export function elevColor(elev) {
  if (elev <= ELEV_STOPS[0][0]) return ELEV_STOPS[0][1];
  for (let k = 1; k < ELEV_STOPS.length; k++) {
    const [e1, c1] = ELEV_STOPS[k];
    if (elev <= e1) {
      const [e0, c0] = ELEV_STOPS[k - 1];
      const t = (elev - e0) / (e1 - e0);
      return [c0[0] + (c1[0] - c0[0]) * t, c0[1] + (c1[1] - c0[1]) * t, c0[2] + (c1[2] - c0[2]) * t];
    }
  }
  return ELEV_STOPS[ELEV_STOPS.length - 1][1];
}

export const OCEAN_DEEP = parseHex("#063b49");
export const OCEAN_DEEP_CSS = "#063b49";
