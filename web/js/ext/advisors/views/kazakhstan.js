// Subject dashboards for Kazakhstan. Every advisor declares its own published fields.
import { esc, fin } from "../core/util.js";
import { fmtCell, fmtValue, int } from "../core/fmt.js";
import { createTable } from "../core/table.js";
import { section, segmented, tiles, sourcesHtml } from "../core/view.js";
import { rowsHighlight } from "../core/data.js";
import { t, tf } from "../../../i18n/ru.js";

const CONFIG = {
  economy: { level: "states", fields: ["gdp", "gdp_pc", "employed", "y_food", "y_production"], source: ["kz_employment"], note: "advisorEconomyNote" },
  people: { levels: ["states", "metros", "counties"], fields: ["population", "population_year", "density"], source: ["kz_census2021", "kz_wikidata_cities"], note: "advisorPeopleNote" },
  prosperity: { level: "states", fields: ["support_coverage", "unemployment", "median_income", "home_value"], source: ["kz_support_map", "kz_macroradar"], note: "advisorProsperityNote" },
  knowledge: { level: "states", fields: ["y_science", "lq_science"], source: ["kz_employment"], note: "advisorKnowledgeNote" },
  land: { levels: ["states", "counties"], fields: ["land_forest", "land_crop", "land_grass", "land_developed", "forest", "crop", "developed", "land_km2", "density"], source: ["kz_worldcover", "kz_boundaries", "kz_census2021"], note: "advisorLandNote" },
};

export async function mount(ctx) {
  const id = ctx.advisor.id;
  if (id === "energy") return mountEnergy(ctx);
  if (id === "commerce") return mountUnavailable(ctx, t("advisorCommerceEmpty"));
  if (id === "military") return mountUnavailable(ctx, t("advisorMilitaryEmpty"));
  return mountMetrics(ctx, CONFIG[id] || CONFIG.economy);
}

function mountUnavailable({ el }, reason) {
  el.innerHTML = `<section class="adv-sec adv-explicit-empty"><h3>${esc(t("advisorNoComparableData"))}</h3><p class="adv-empty">${esc(reason)}</p><p class="adv-note">${esc(t("advisorNullPolicy"))}</p></section>`;
  return {};
}

function mountEnergy(ctx) {
  const { app, data, el } = ctx;
  const resources = app.data.resources || {}, infrastructure = app.data.infrastructure || {};
  const items = resources.items || [], roads = infrastructure.roads || [], rail = infrastructure.rail || [];
  const body = section(el, { title: t("advisorEnergyInfrastructure"), note: esc(t("advisorEnergyNote")) });
  body.insertAdjacentHTML("beforeend", tiles([
    { label: t("mapRoads"), value: int(roads.length), sub: t("advisorMapLinks") },
    { label: t("mapRail"), value: int(rail.length), sub: t("advisorMapLinks") },
    { label: t("resourcesButton"), value: items.length ? int(items.length) : t("noDataLower"), sub: items.length ? t("advisorPublishedObjects") : t("phase4NoResources") },
  ]));
  if (!items.length) {
    const reasons = Object.values(resources.coverage || {}).filter(Boolean);
    body.insertAdjacentHTML("beforeend", `<div class="adv-explicit-empty"><p class="adv-empty">${esc(reasons[0] || t("phase4NoResources"))}</p><p class="adv-note">${esc(t("advisorEnergyTopologyNote"))}</p></div>`);
  }
  el.insertAdjacentHTML("beforeend", sourcesHtml(data, ["kz_osm_places", ...(resources.sources || [])], [t("advisorEnergyTopologyNote")]));
  return {};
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
    footer.innerHTML = sourcesHtml(data, ids, [t("advisorNullPolicy")]);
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
