// Map-art extension: tile improvements (Interstates and major highways, railroads, ports, airports),
// military forts and restricted ground, wonders and protected land, and freight trade routes, each as a static layer
// drawn into the cached map (nothing animates; an idle map draws no frames), with a switch in the "Map" menu.
//
// Data: infrastructure.json, military.json and wonders.json (loaded eagerly by main.js right after the
// first frame; app.loadData returns the same promise). A missing file (null) leaves its layers off and their switches
// harmless. Defaults: roads, rail, ports & airports, military and wonders on (roads, rail and hubs only from the region
// view in: see each layer's minRpx), trade routes off.
import { createModel } from "./model.js";
import { makeLayers } from "./layers.js";
import { tips } from "./tips.js";
import { getLanguage, t, tf } from "../../i18n/ru.js";

export const TOGGLES = [
  { id: "roads", capability: ["roads"], labelKey: "mapRoads", icon: "t-road", def: true, titleKey: "mapRoadsTitle", layers: ["roads"] },
  { id: "rail", capability: ["rail"], labelKey: "mapRail", icon: "t-rail", def: true, titleKey: "mapRailTitle", layers: ["rail"] },
  { id: "power", capability: ["power_grid"], labelKey: "mapPowerGrid", icon: "r-hydro", def: true, titleKey: "mapPowerGridTitle", layers: ["power_grid"] },
  { id: "hubs", capability: ["ports", "airports"], labelKey: "mapHubs", icon: "d-harbor", def: true, titleKey: "mapHubsTitle", layers: ["hubs"] },
  { id: "wonders", capability: ["wonders"], labelKey: "mapWonders", icon: "w-landmark", def: true, titleKey: "mapWondersTitle", layers: ["wonders", "protected", "plates"] },
  { id: "resources", capability: ["resources"], labelKey: "mapResources", icon: "r-mine", def: true, titleKey: "mapResourcesTitle" },
  { id: "trade", capability: ["trade"], labelKey: "mapTrade", icon: "t-trade", def: false, titleKey: "mapTradeTitle", disabled: true },
  { id: "military", capability: ["military"], labelKey: "mapMilitary", icon: "d-fort", def: false, titleKey: "mapMilitaryOsmTitle", layers: ["restricted", "forts", "plates"] },
  { id: "disasters", capability: ["disasters"], labelKey: "mapDisasters", icon: "l-hazards", def: false, titleKey: "mapDisastersTitle", lens: "disasters" },
];

/** Resolve one toggle from the explicit country capability contract. */
export function resolveToggleCapability(toggle, document, evidence = null) {
  const catalog = document?.capabilities;
  const rows = toggle.capability.map((key) => catalog?.[key]).filter(Boolean);
  if (!rows.length) {
    return { status: evidence ? "available" : "unavailable", disabled: !evidence, reason: null, explicit: false };
  }
  const active = rows.filter((row) => row.available !== false && row.status !== "unavailable");
  const status = !active.length ? "unavailable" : active.length < rows.length || active.some((row) => row.status === "partial") ? "partial" : "available";
  const reasons = [...new Set(rows.filter((row) => row.reason).map((row) => row.reason_key ? t(row.reason_key) : row.reason))];
  return { status, disabled: !active.length, reason: reasons.join(" ") || null, explicit: true };
}

function hasLayerData(id, model) {
  if (id === "roads") return model.linkCounts.roads > 0;
  if (id === "rail") return model.linkCounts.rail > 0;
  if (id === "power") return model.powerLines.length > 0 || model.substations.length > 0;
  if (id === "hubs") return model.ports.length > 0 || model.airports.length > 0;
  if (id === "wonders") return model.wonders.length > 0;
  if (id === "resources") return (model.resources?.items?.length || 0) > 0;
  if (id === "trade") return model.routes.length > 0;
  if (id === "military") return model.installations.length > 0 || model.ranges.length > 0;
  if (id === "disasters") return model.data.disasters?.available !== false && !!model.data.disasters;
  return false;
}

export function install(app) {
  const model = createModel(app.w);
  const on = Object.fromEntries(TOGGLES.map((t) => [t.id, t.def]));
  const layers = makeLayers(model, on, { tips, app });
  for (const l of layers) app.registerStaticLayer(l);

  model.setData("resources", app.data.resources);
  let ready = false;
  const availability = new Map();
  let disasterToastShown = false;
  const statusTitle = (toggle, state) => {
    const label = t(state.status === "available" ? "layerAvailable" : state.status === "partial" ? "layerPartial" : "layerUnavailable");
    return [t(toggle.titleKey), label, state.reason].filter(Boolean).join(". ");
  };
  const refreshToggles = () => {
    if (!ready) return;
    for (const toggle of TOGGLES) {
      const state = resolveToggleCapability(toggle, app.data.capabilities, hasLayerData(toggle.id, model));
      const previous = availability.get(toggle.id);
      availability.set(toggle.id, state);
      if (state.disabled) on[toggle.id] = false;
      else if (previous?.disabled && toggle.def) on[toggle.id] = true;
      app.ui.addMapToggle({
        id: toggle.id, label: t(toggle.labelKey), icon: toggle.icon, title: statusTitle(toggle, state), default: toggle.def,
        disabled: state.disabled,
        get: () => on[toggle.id],
        set: (value) => {
          on[toggle.id] = !!value;
          if (toggle.id === "resources") app.setShowResources(on[toggle.id]);
          if (toggle.lens) {
            if (on[toggle.id]) app.setLens(toggle.lens);
            else if (app.state.lens?.id === toggle.lens) app.setLens(null);
          }
          app.requestDraw();
        },
      });
    }
  };

  const apply = (name, data) => {
    // Network link names are optional.  The required labels are the class
    // tables, whose snake_case keys are part of infrastructure.json's public
    // contract; report a malformed payload but still let the model normalise
    // and draw any valid numeric links it contains.
    if (name === "infrastructure" && data) {
      for (const key of ["road_classes", "rail_tiers"]) {
        if (!Array.isArray(data[key])) console.warn(`map layers: infrastructure.${key} is missing`);
      }
    }
    model.setData(name, data);
    if (name === "disasters" && data?.available && !disasterToastShown && data.recent?.length) {
      const event = data.recent[0];
      const type = data.types?.find((row) => row.id === event.type);
      const region = getLanguage() === "en" ? event.region_name_en : event.region_name_ru;
      disasterToastShown = true;
      app.ui.toast(tf("disasterToast", { type: type?.name_key ? t(type.name_key) : event.type, region, date: event.date }));
    }
    if (ready) refreshToggles();
    app.requestDraw();
  };
  const names = ["infrastructure", "wonders", "power_grid", "military", "disasters", "capabilities"];
  if (app.data.capabilities?.capabilities?.trade?.available !== false) names.push("trade");
  const loads = [];
  for (const name of names) {
    if (app.data[name] !== undefined) apply(name, app.data[name]);
    else loads.push(app.loadData(name).then((d) => apply(name, d), (err) => console.warn(`map layers: ${name} failed to load`, err)));
  }
  Promise.all(loads).finally(() => { ready = true; refreshToggles(); app.requestDraw(); });
  app.on?.("data", ({ name, data }) => {
    if (!names.includes(name)) return;
    if (model.data[name] !== data) apply(name, data);
  });

  // For debugging and the gallery: the model and switches.
  app.mapArt = { model, on, layers, availability };
}
