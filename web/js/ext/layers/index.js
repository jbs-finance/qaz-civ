// Map-art extension: tile improvements (Interstates and major highways, railroads, ports, airports),
// military forts and restricted ground, wonders and protected land, and freight trade routes, each as a static layer
// drawn into the cached map (nothing animates; an idle map draws no frames), with a switch in the "Map" menu.
//
// Data: infrastructure.json, military.json, wonders.json and trade.json (loaded eagerly by main.js right after the
// first frame; app.loadData returns the same promise). A missing file (null) leaves its layers off and their switches
// harmless. Defaults: roads, rail, ports & airports, military and wonders on (roads, rail and hubs only from the region
// view in: see each layer's minRpx), trade routes off.
import { createModel } from "./model.js";
import { makeLayers } from "./layers.js";
import { tips } from "./tips.js";
import { t } from "../../i18n/ru.js";

const TOGGLES = [
  { id: "roads", label: t("mapRoads"), icon: "t-road", def: true, title: t("mapRoadsTitle"), layers: ["roads"] },
  { id: "rail", label: t("mapRail"), icon: "t-rail", def: true, title: t("mapRailTitle"), layers: ["rail"] },
  { id: "hubs", label: t("mapHubs"), icon: "d-harbor", def: true, title: t("mapHubsTitle"), layers: ["hubs"] },
  { id: "wonders", label: t("mapWonders"), icon: "w-landmark", def: true, title: t("mapWondersTitle"), layers: ["wonders", "protected", "plates"] },
  // These subjects remain visible so their absence is explicit. They have no publishable
  // Kazakhstan dataset and therefore cannot be enabled or written into the URL state.
  { id: "resources", label: t("mapResources"), icon: "r-mine", def: false, title: t("phase4NoResources"), disabled: true },
  { id: "trade", label: t("mapTrade"), icon: "t-trade", def: false, title: t("mapTradeTitle"), disabled: true },
  { id: "military", label: t("mapMilitary"), icon: "d-fort", def: false, title: t("mapMilitaryTitle"), disabled: true },
  { id: "disasters", label: t("mapDisasters"), icon: "l-hazards", def: false, title: t("mapDisastersTitle"), disabled: true },
];

export function install(app) {
  const model = createModel(app.w);
  const on = Object.fromEntries(TOGGLES.map((t) => [t.id, t.def]));
  const layers = makeLayers(model, on, { tips, app });
  for (const l of layers) app.registerStaticLayer(l);

  for (const t of TOGGLES) {
    app.ui.addMapToggle({
      id: t.id, label: t.label, icon: t.icon, title: t.title, default: t.def,
      disabled: t.disabled,
      get: () => on[t.id],
      set: (v) => {
        on[t.id] = !!v;
        app.requestDraw();
      },
    });
  }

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
    app.requestDraw();
  };
  // military and trade are not carried over to Kazakhstan (DECISIONS.md).
  for (const name of ["infrastructure", "wonders"]) {
    if (app.data[name] !== undefined) apply(name, app.data[name]);
    else app.loadData(name).then((d) => apply(name, d), (err) => console.warn(`map layers: ${name} failed to load`, err));
  }

  // For debugging and the gallery: the model and switches.
  app.mapArt = { model, on, layers };
}
