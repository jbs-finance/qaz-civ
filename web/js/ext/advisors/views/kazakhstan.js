// Subject dashboards for Kazakhstan. Every advisor declares its own published fields.
import { esc, fin } from "../core/util.js";
import { fmtCell, fmtValue, int } from "../core/fmt.js";
import { createTable } from "../core/table.js";
import { section, segmented, tiles, sourcesHtml } from "../core/view.js";
import { rowsHighlight } from "../core/data.js";
import { t, tf } from "../../../i18n/ru.js";

const CONFIG = {
  economy: { level: "states", fields: ["gdp", "gdp_pc", "employed", "y_food", "y_production"], source: ["kz_bns_taldau", "kz_employment"], note: "advisorEconomyNote" },
  people: { levels: ["states", "metros", "counties"], fields: ["population", "population_year", "density", "migration_net", "age_0_14", "age_15_29", "age_65_plus"], source: ["kz_census2021", "kz_bns_settlement_population", "kz_bns_migration", "kz_bns_age"], note: "advisorPeopleNote" },
  prosperity: { level: "states", fields: ["support_coverage", "unemployment", "median_income", "home_value"], source: ["kz_bns_labor", "kz_bns_taldau", "kz_bns_housing", "kz_support_map"], note: "advisorProsperityNote" },
  knowledge: { level: "states", fields: ["higher_education_students", "y_science", "lq_science"], source: ["kz_bns_higher_education", "kz_employment"], note: "advisorKnowledgeNote" },
  land: { levels: ["states", "counties"], fields: ["land_forest", "land_crop", "land_grass", "land_developed", "forest", "crop", "developed", "land_km2", "density"], source: ["kz_worldcover", "kz_boundaries", "kz_census2021"], note: "advisorLandNote" },
};

export async function mount(ctx) {
  const id = ctx.advisor.id;
  if (id === "energy") return mountEnergy(ctx);
  if (id === "commerce") return mountCommerce(ctx);
  if (id === "military") return mountMilitary(ctx);
  return mountMetrics(ctx, CONFIG[id] || CONFIG.economy);
}

function capabilityReason(data, id, fallback = "") {
  const capability = data.capability?.(id);
  if (!capability) return fallback;
  return capability.reason_key ? t(capability.reason_key) : capability.reason || fallback;
}

function mountUnavailable({ el }, reason) {
  el.innerHTML = `<section class="adv-sec adv-explicit-empty"><h3>${esc(t("advisorNoComparableData"))}</h3><p class="adv-empty">${esc(reason)}</p><p class="adv-note">${esc(t("advisorNullPolicy"))}</p></section>`;
  return {};
}

async function mountEnergy(ctx) {
  const { app, data, el } = ctx;
  await Promise.all([app.loadData("infrastructure"), app.loadData("power_grid")]);
  const resources = app.data.resources || {}, infrastructure = app.data.infrastructure || {}, powerGrid = app.data.power_grid || {};
  const resourceCapability = data.capability?.("resources");
  const gridCapability = data.capability?.("power_grid");
  if (resourceCapability?.status === "unavailable" && gridCapability?.status === "unavailable") {
    return mountUnavailable(ctx, capabilityReason(data, "resources", t("phase4NoResources")));
  }
  const items = resources.items || [], roads = infrastructure.roads || [], rail = infrastructure.rail || [];
  const body = section(el, { title: t("advisorEnergyInfrastructure"), note: esc(t("advisorEnergyNote")) });
  body.insertAdjacentHTML("beforeend", tiles([
    { label: t("mapRoads"), value: int(roads.length), sub: t("advisorMapLinks") },
    { label: t("mapRail"), value: int(rail.length), sub: t("advisorMapLinks") },
    { label: t("resourcesButton"), value: items.length ? int(items.length) : t("noDataLower"), sub: items.length ? t("advisorPublishedObjects") : t("phase4NoResources") },
    { label: t("advisorPowerLines"), value: int((powerGrid.lines || []).length), sub: t("advisorPublishedObjects") },
    { label: t("advisorSubstations"), value: int((powerGrid.substations || []).length), sub: t("advisorPublishedObjects") },
  ]));
  if (!items.length) {
    const reasons = Object.values(resources.coverage || {}).filter(Boolean);
    body.insertAdjacentHTML("beforeend", `<div class="adv-explicit-empty"><p class="adv-empty">${esc(reasons[0] || t("phase4NoResources"))}</p><p class="adv-note">${esc(t("advisorEnergyTopologyNote"))}</p></div>`);
  }
  const types = new Map((resources.types || []).map((type) => [type.id, type]));
  if (items.length) {
    const counts = new Map();
    for (const item of items) counts.set(item.type, (counts.get(item.type) || 0) + 1);
    body.insertAdjacentHTML("beforeend", `<div class="adv-kz-breakdown">${[...counts].sort((a, b) => b[1] - a[1]).map(([id, count]) => `<div><span>${esc(types.get(id)?.name || id)}</span><b>${int(count)}</b></div>`).join("")}</div>`);
  }
  el.insertAdjacentHTML("beforeend", sourcesHtml(data, ["kz_osm_places", ...(resources.sources || []), ...(powerGrid.sources || [])], [t("advisorEnergyTopologyNote")]));
  return {};
}

async function mountCommerce({ app, data, el }) {
  await app.loadData("infrastructure");
  const infrastructure = app.data.infrastructure || {};
  const roads = infrastructure.roads || [], rail = infrastructure.rail || [];
  const ports = infrastructure.ports || [], airports = infrastructure.airports || [];
  const tradeReason = capabilityReason(data, "trade", t("advisorCommerceEmpty"));
  const portReason = capabilityReason(data, "ports", infrastructure.rules?.ports || t("phase4NoTraffic"));
  const airportReason = capabilityReason(data, "airports", infrastructure.rules?.airports || t("phase4NoTraffic"));
  const body = section(el, { title: t("advisorCommerceInfrastructure"), note: esc(t("advisorCommerceNote")) });
  body.insertAdjacentHTML("beforeend", tiles([
    { label: t("mapRoads"), value: int(roads.length), sub: t("advisorMapLinks") },
    { label: t("mapRail"), value: int(rail.length), sub: t("advisorMapLinks") },
    { label: t("ports"), value: ports.length ? int(ports.length) : t("noDataLower"), sub: portReason },
    { label: t("airports"), value: airports.length ? int(airports.length) : t("noDataLower"), sub: airportReason },
  ]));
  body.insertAdjacentHTML("beforeend", `<p class="adv-callout">${esc(tradeReason)}</p>`);
  el.insertAdjacentHTML("beforeend", sourcesHtml(data, infrastructure.sources || [], [t("advisorEnergyTopologyNote"), tradeReason]));
  return {};
}

async function mountMilitary({ app, data, el, link }) {
  const capability = data.capability?.("military");
  if (capability?.status === "unavailable") return mountUnavailable({ el }, capabilityReason(data, "military", t("advisorMilitaryEmpty")));
  const military = await app.loadData("military");
  if (!military) return mountUnavailable({ el }, t("advisorMilitaryEmpty"));
  const installations = military.installations || [];
  const totalArea = installations.reduce((sum, item) => sum + (fin(item.area_km2) ? item.area_km2 : 0), 0);
  const named = installations.filter((item) => item.name).length;
  const body = section(el, { title: t("advisorMilitaryPublished"), note: esc(capabilityReason(data, "military", t("osmMilitaryCaveat"))) });
  body.insertAdjacentHTML("beforeend", tiles([
    { label: t("advisorMilitaryObjects"), value: int(installations.length), sub: t("advisorPublishedObjects") },
    { label: t("advisorMilitaryArea"), value: `${int(totalArea)} ${t("squareKilometresUnit")}`, sub: t("advisorMilitaryGeometry") },
    { label: t("advisorMilitaryNamed"), value: int(named), sub: tf("advisorRowsOfTotal", { total: int(installations.length) }) },
  ]));
  const byState = new Map();
  for (const item of installations) {
    const key = item.state || "";
    const row = byState.get(key) || { key, count: 0, area: 0, cells: new Set() };
    row.count += 1; row.area += fin(item.area_km2) ? item.area_km2 : 0;
    for (const cell of item.cells || (Number.isInteger(item.cell) ? [item.cell] : [])) row.cells.add(cell);
    byState.set(key, row);
  }
  const stateNames = new Map((app.data.states || []).map((state) => [state.abbr, state.name_ru || state.name]));
  const rows = [...byState.values()].map((row) => ({ ...row, name: stateNames.get(row.key) || row.key })).sort((a, b) => b.area - a.area);
  const table = createTable(body, {
    caption: t("advisorMilitaryByRegion"), rank: true, rows, maxHeight: 340,
    columns: [
      { key: "name", label: t("region"), align: "l", value: (row) => row.name, text: (row) => row.name },
      { key: "count", label: t("advisorMilitaryObjects"), value: (row) => row.count, text: (row) => int(row.count) },
      { key: "area", label: t("advisorMilitaryArea"), value: (row) => row.area, text: (row) => `${int(row.area)} ${t("squareKilometresUnit")}` },
    ],
    sort: { key: "area", dir: "desc" },
    onHover: (row) => link.hover(row ? { cells: row.cells, dimOthers: true, label: row.name } : null),
    onClick: (row) => link.base({ cells: row.cells, dimOthers: true, label: row.name }, { frame: true }),
  });
  body.insertAdjacentHTML("beforeend", `<p class="adv-note">${esc(military.rule || "")} ${esc(military.rules?.tier || "")}</p>`);
  el.insertAdjacentHTML("beforeend", sourcesHtml(data, military.sources || [], military.caveats || [t("osmMilitaryCaveat")]));
  app.ui?.setMapToggle?.("military", true);
  return { destroy() { table.destroy(); link.clear(); } };
}

function mountMetrics(ctx, config) {
  const { data, el, link } = ctx;
  const levels = (config.levels || [config.level]).filter((key) => data.levels[key]);
  let levelKey = levels[0], table = null;
  const top = section(el, { title: t("advisorAvailable"), note: esc(t(config.note)) });
  const controls = document.createElement("div"); controls.className = "adv-row"; top.appendChild(controls);
  if (levels.length > 1) segmented(controls, {
    label: t("explorerLevel"), value: levelKey,
    options: levels.map((key) => ({ value: key, label: data.levels[key].label })),
    onChange: (key) => { levelKey = key; render(); },
  });
  const summary = document.createElement("div"); top.appendChild(summary);
  const host = document.createElement("div"); top.appendChild(host);
  const footer = document.createElement("div"); el.appendChild(footer);

  const fieldsFor = (level) => config.fields.map((key) => level.field(key)).filter(Boolean);
  const nonempty = (level, field) => level.rows.some((row) => fin(row.v[field.key]));
  function render() {
    const level = data.levels[levelKey];
    const fields = fieldsFor(level).filter((field) => nonempty(level, field));
    table?.destroy(); table = null; host.innerHTML = "";
    if (!fields.length) {
      summary.innerHTML = `<div class="adv-explicit-empty"><p class="adv-empty">${esc(t("advisorEmpty"))}</p><p class="adv-note">${esc(t("advisorNullPolicy"))}</p></div>`;
      link.clear();
      return;
    }
    const lead = fields[0];
    const availableRows = level.rows.filter((row) => fields.some((field) => fin(row.v[field.key])));
    summary.innerHTML = tiles([
      { label: t("advisorRowsWithData"), value: int(availableRows.length), sub: tf("advisorRowsOfTotal", { total: int(level.rows.length) }) },
      { label: lead.label, value: int(availableRows.filter((row) => fin(row.v[lead.key])).length), sub: t("advisorPublishedValues") },
    ]);
    const columns = [
      { key: "name", label: t("name"), align: "l", width: "minmax(110px,1.7fr)", value: (row) => row.name, text: (row) => row.name },
      ...fields.map((field) => ({ key: field.key, label: field.label, title: field.description || field.label, value: (row) => row.v[field.key], text: (row) => fmtCell(field.format, row.v[field.key], field.unit), tip: (row) => fmtValue(field.format, row.v[field.key], field.unit) })),
    ];
    table = createTable(host, {
      caption: tf("advisorTableCaption", { level: level.label }), columns, rows: availableRows,
      sort: levelKey === "metros" ? { key: "name", dir: "asc" } : { key: lead.key, dir: "desc" },
      rank: levelKey !== "metros", maxHeight: 390,
      search: tf("advisorSearchLevel", { level: level.label.toLowerCase() }), empty: t("advisorEmpty"),
      onHover: (row) => link.hover(row ? rowsHighlight(level, [row]) : null), onClick: (row) => level.focus(row),
    });
    const ids = [...new Set(fields.map((field) => field.source).filter(Boolean).concat(config.source || []))];
    footer.innerHTML = sourcesHtml(data, ids, [capabilityReason(data, "advisors", t("advisorNullPolicy")), t("advisorNullPolicy")]);
  }
  render();
  return {
    onMapHover(hit) {
      const level = data.levels[levelKey], row = hit.cell >= 0 ? level.rowAtCell(hit.cell) : null;
      table?.setHot(row?.key ?? null, false);
    },
    destroy() { table?.destroy(); },
  };
}
