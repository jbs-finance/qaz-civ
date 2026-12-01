// Shared building blocks for the city and state panels (both render into #city-panel).
import { compact, esc, int, pct, tenge, tengePerSquareMeter, unitPerPerson, unitValue, yieldValue } from "../format.js";
import { icon, glyph } from "./icon.js";
import { t, tf, localizedYieldName } from "../i18n/ru.js";

// Industry → a "district" glyph: SVG icons i-<key> from icons.js; these emoji are only the fallback.
export const DISTRICT_ICON = {
  agriculture: "🌾", mining: "⛏️", construction: "🏗️", manufacturing: "🏭", wholesale: "📦", retail: "🛍️",
  transportation: "🚢", utilities: "⚡", information: "📡", finance: "🏦", real_estate: "🏘️", professional: "🔬",
  management: "🏢", admin: "🗂️", education: "🎓", health: "🏥", arts: "🎭", accommodation: "🍽️", other: "🔧",
  public_admin: "🏛️",
  A: "🌾", "B-F": "🏭", "M,P": "🎓", R: "🎭",
};

const INDUSTRY_LABEL = Object.freeze({
  agriculture: "industryAgriculture", mining: "industryMining", construction: "industryConstruction",
  manufacturing: "industryManufacturing", wholesale: "industryWholesale", retail: "industryRetail",
  transportation: "industryTransportation", utilities: "industryUtilities", information: "industryInformation",
  finance: "industryFinance", real_estate: "industryRealEstate", professional: "industryProfessional",
  management: "industryManagement", admin: "industryAdmin", education: "industryEducation",
  health: "industryHealth", arts: "industryArts", accommodation: "industryAccommodation",
  public_admin: "industryPublicAdmin", other: "industryOther",
  A: "industryGroupA", "B-F": "industryGroupBF", "M,P": "industryGroupMP", R: "industryGroupR",
});

const panelEl = () => document.getElementById("city-panel");

const SOURCE_LABELS = Object.freeze({
  population: "population", employed: "employed", unemployment: "unemployment",
  salary: "averageSalary", housing: "housingPriceSqm", support: "stateSupport",
  migration: "migrationNet", higher_education_students: "higherEducationStudents",
  age: "cityViewLifecycle",
});

const sourceRef = (value) => {
  if (!Array.isArray(value)) return null;
  const [source, period] = value;
  if (!source && !period) return null;
  return { source: source || null, period: period || null };
};

// Normalised provenance rows used by both panels. The builder deliberately keeps
// the source id and the period beside each metric, so the UI must not collapse
// them into one broad nation vintage.
export function metricSources(o) {
  return Object.entries(o?.source_refs || {})
    .map(([key, value]) => ({ key, label: t(SOURCE_LABELS[key] || key), ...sourceRef(value) }))
    .filter((row) => row.source || row.period);
}

export function sourcesHtml(o, extra = []) {
  const rows = [...metricSources(o), ...extra.filter(Boolean)];
  if (!rows.length) return `<p class="muted">${t("panelUnavailable")}</p>`;
  return `<div class="source-list">${rows.map((row) => `<div class="stat-row"><span class="sl">${esc(row.label)}</span><span><b>${esc(row.source || t("noDataLower"))}</b>${
    row.period ? `<span class="cmp">${esc(row.period)}</span>` : ""}</span></div>`).join("")}</div>`;
}

export function ranksHtml(o, nation, count = 0) {
  const defs = new Map((nation?.yields || []).map((row) => [row.key, localizedYieldName(row.key, row.label)]));
  defs.set("population", t("population"));
  defs.set("gdp", t("regionalProductShort"));
  defs.set("gdp_per_capita", t("regionalProductPerPerson"));
  defs.set("growth", t("populationChange"));
  const scope = o?.population_rank_scope;
  const rows = Object.entries(o?.ranks || {})
    .filter(([, rank]) => Number.isInteger(rank) && rank > 0)
    .map(([key, rank]) => {
      const total = key === "population" && Number.isInteger(scope?.count) ? scope.count : count;
      const period = key === "population" && scope?.year != null ? String(scope.year) : "";
      return `<div class="stat-row"><span class="sl">${esc(defs.get(key) || key)}${period ? ` (${esc(period)})` : ""}</span><span><b>#${rank}</b>${
        total ? `<span class="cmp">/ ${total}</span>` : ""}</span></div>`;
    });
  return rows.length ? rows.join("") : `<p class="muted">${t("panelUnavailable")}</p>`;
}

// Yield tiles; `ranks` (optional) adds "#3 of 49" under each.
export function yieldGrid(nation, yields, ranks = null, rankOf = 0) {
  return nation.yields
    .map((y) => {
      const v = yields?.[y.key];
      const r = ranks?.[y.key];
      const label = y.key === "production" ? t("yieldProductionShort") : localizedYieldName(y.key, y.label);
      const detail = v == null ? t("noDataLower") : y.description || "";
      return `<div class="yield-tile" title="${esc(localizedYieldName(y.key, y.label))}${y.key === "gold" ? ` (${t("regionalProductShort")})` : ""}: ${esc(detail)}">
        <div class="ico" style="color:${esc(y.color)}">${glyph(y, 20)}</div>
        <div class="val" style="color:${esc(y.color)}">${yieldValue(y, v)}</div>
        <div class="lbl">${esc(label)}</div>
        ${r ? `<div class="rank" title="${esc(tf("rankAmongRegions", { count: rankOf, rank: r }))}">#${r} / ${rankOf}</div>` : ""}</div>`;
    })
    .join("");
}

// One "value ▲ РК value" row. higherIsGood: true / false / null (neutral).
export function statRow(ic, fallback, label, v, nv, fmt, higherIsGood) {
  let cmp = "";
  if (v != null && nv != null && nv !== 0) {
    const ratio = v / nv;
    const cls = Math.abs(ratio - 1) < 0.03 || higherIsGood == null ? "" : (higherIsGood ? ratio >= 1 : ratio <= 1) ? "good" : "bad";
    // Within 3% of the national value reads as level: no arrow, no colour.
    const arrow = Math.abs(ratio - 1) < 0.03 ? "≈" : ratio > 1 ? "▲" : "▼";
    cmp = `<span class="cmp ${cls}">${arrow} ${t("countryShort")} ${fmt(nv)}</span>`;
  }
  return `<div class="stat-row"><span class="sl">${icon(ic, fallback, { size: 14 })}${esc(label)}</span><span><b>${fmt(v)}</b>${cmp}</span></div>`;
}

const firstValue = (o, keys) => keys.map((key) => o?.[key]).find((value) => value != null) ?? null;
const kzt = (value) => value == null || !Number.isFinite(value) ? t("noDataLower") : tenge(value);
const kztSquareMeter = (value) => value == null || !Number.isFinite(value) ? t("noDataLower") : tengePerSquareMeter(value);

// Kazakhstan regional indicators. City cards pass their owning region when an
// official BNS value is published only for the first level administrative unit.
export function amenities(o, n = {}) {
  const unemployment = firstValue(o, ["unemployment"]);
  const salary = firstValue(o, ["average_salary", "salary", "avg_salary", "median_income"]);
  const housing = firstValue(o, ["housing_resale_m2", "housing_new_m2", "housing_price_sqm", "housing_price", "home_price_sqm", "home_value"]);
  const rent = firstValue(o, ["rent_price_sqm", "average_rent", "rent", "median_rent"]);
  return `
    ${statRow("unemployment", "😐", t("unemployment"), unemployment, firstValue(n, ["unemployment"]), (x) => x == null ? t("noDataLower") : pct(x), false)}
    ${statRow("l-income", "💵", t("averageSalary"), salary, firstValue(n, ["average_salary", "salary", "avg_salary", "median_income"]), kzt, true)}
    ${statRow("l-home", "🏠", t("housingPriceSqm"), housing, firstValue(n, ["housing_price_sqm", "housing_price", "home_price_sqm", "home_value"]), kztSquareMeter, false)}
    ${statRow("l-homeownership", "🔑", t("rent"), rent, firstValue(n, ["rent_price_sqm", "average_rent", "rent", "median_rent"]), kzt, false)}`;
}

// Workforce by industry with location quotients vs. the nation ("specialisation"). limit = max rows (0 = all).
export function industries(o, nation, limit = 0) {
  const n = nation.nation;
  const total = o.employed || 1;
  const nTotal = n.employed || 1;
  let rows = Object.entries(o.jobs || {})
    .filter(([, v]) => v > 0)
    .sort((a, b) => b[1] - a[1]);
  if (limit) rows = rows.slice(0, limit);
  if (!rows.length) return `<p class="muted">${t("noIndustryData")}</p>`;
  const maxShare = rows[0][1] / total;
  return rows
    .map(([k, v]) => {
      const share = v / total;
      const nShare = (n.jobs?.[k] || 0) / nTotal;
      const lq = nShare > 0 ? share / nShare : 1;
      const tip = tf("industryLqHint", { value: lq.toFixed(1) });
      const badgeClass = lq >= 1.3 ? "hi" : lq <= 0.6 ? "lo" : "mid";
      const badge = `<span class="lq ${badgeClass}" title="${esc(tip)}">×${lq.toFixed(1)}</span>`;
      const label = INDUSTRY_LABEL[k] ? t(INDUSTRY_LABEL[k]) : nation.industries?.[k] || k;
      return `<div class="ind"><span aria-hidden="true">${icon(`i-${k}`, DISTRICT_ICON[k] || "🏢")}</span>
        <span>${esc(label)}${badge}</span><span class="n">${compact(v)} · ${pct(share, 0)}</span>
        <div class="bar"><i style="width:${(share / maxShare) * 100}%;background:${lq >= 1.3 ? "#9fd76a" : "#c9a45c"}"></i></div></div>`;
    })
    .join("");
}

export const gdpRow = (o, nation) => {
  const unit = nation?.yields?.find((y) => y.key === "gold")?.unit || "usd";
  return o.gdp != null
    ? `<div class="stat-row"><span class="sl">${icon("y-gold", "💰", { size: 14 })}${t("regionalProductShort")}${o.gdp_year ? ` (${o.gdp_year})` : ""}</span><span><b>${unitValue(unit, o.gdp)}</b>${
        o.population ? `<span class="cmp">${unitPerPerson(unit, o.gdp, o.population)} ${t("perPerson")}</span>` : ""}</span></div>`
    : "";
};

// " · ▲ 3.4% since 2021" from growth / growth_years (cities and states), compared with the U.S. in the tooltip.
// Empty when growth is missing (null means "not measured", never zero).
export function growthSpan(o, n = null) {
  if (!Number.isFinite(o?.growth)) return "";
  const yrs = Array.isArray(o.growth_years) && o.growth_years.length === 2 ? o.growth_years : null;
  const p = (g) => `${g >= 0 ? "+" : "−"}${pct(Math.abs(g))}`;
  const period = yrs ? `${yrs[0]}–${yrs[1]}` : t("lastFewYears");
  const us = Number.isFinite(n?.growth) ? tf("countryGrowthComparison", { value: p(n.growth) }) : "";
  const tip = tf("populationChangeTooltip", { period, source: t("populationEstimateSource"), value: p(o.growth), country: us });
  const cls = o.growth >= 0 ? "good" : "bad";
  return ` · <span class="growth ${cls}" title="${esc(tip)}">${o.growth >= 0 ? "▲" : "▼"} ${pct(Math.abs(o.growth))}${
    yrs ? ` <span class="since">${tf("sinceYearLabel", { year: yrs[0] })}</span>` : ""}</span>`;
}

export const popLine = (o, extra = "") =>
  `<div class="cp-pop">${icon("pop", "👥", { size: 16 })} <b>${o.population == null ? t("noDataLower") : int(o.population)}</b> ${t("population").toLowerCase()}${
    o.population_year ? ` (${esc(o.population_year)})` : ""} · ${o.employed == null ? t("noDataLower") : int(o.employed)} ${t("employed").toLowerCase()}${extra}</div>`;

/**
 * Fill and show the panel.
 * spec: {kind: "city"|"state", stripe, title, sub, headExtra, sections: [{title, html}], foot, onClose, onPedia, wire(panel)}
 */
export function showPanel(spec) {
  const panel = panelEl();
  panel.dataset.kind = spec.kind;
  panel.setAttribute("aria-label", `${spec.kind === "state" ? t("state") : t("city")}: ${spec.title}`);
  panel.innerHTML = `
    <div class="sheet-grip" aria-hidden="true"></div>
    <div class="cp-head">
      <div class="stripe" style="background:${spec.stripe}"></div>
      <button class="icon-btn cp-close" aria-label="${t("closePanel")}" title="${t("closePanel")}">${icon("close", "✕", { size: 13 })}</button>
      <div class="cp-kind">${spec.kind === "state" ? t("state") : t("city")}</div>
      <h2 class="cp-name">${spec.titleHtml ?? esc(spec.title)}</h2>
      ${spec.sub ? `<div class="cp-full">${spec.sub}</div>` : ""}
      ${spec.headExtra || ""}
    </div>
    ${spec.sections.filter(Boolean).map((s) => `<section class="cp-section"><h3>${s.title}</h3>${s.html}</section>`).join("")}
    <div class="cp-foot">${spec.foot || ""} <a href="#" data-pedia>${t("almanacLink")}</a></div>`;
  panel.hidden = false;
  panel.scrollTop = 0;
  panel.classList.remove("dragging-sheet");
  panel.style.transform = "";
  document.body.classList.add("panel-open");
  panel.querySelector(".cp-close").onclick = spec.onClose;
  panel.querySelector("[data-pedia]").onclick = (e) => {
    e.preventDefault();
    spec.onPedia?.();
  };
  spec.wire?.(panel);
}

export function hidePanel() {
  const panel = panelEl();
  panel.hidden = true;
  panel.innerHTML = "";
  delete panel.dataset.kind;
  document.body.classList.remove("panel-open");
}

// Bottom-sheet swipe-down to close (mobile). Installed once.
export function installSheetSwipe(onClose) {
  const panel = panelEl();
  let start = null;
  panel.addEventListener("pointerdown", (e) => {
    if (e.pointerType === "mouse" || !matchMedia("(max-width: 700px)").matches) return;
    // Only from the grip/head, or anywhere while the sheet is scrolled to the top.
    const fromHead = e.target.closest(".sheet-grip, .cp-head");
    if (!fromHead && panel.scrollTop > 0) return;
    if (e.target.closest("button, a, input")) return;
    start = { y: e.clientY, id: e.pointerId, dy: 0, head: !!fromHead };
  });
  panel.addEventListener("pointermove", (e) => {
    if (!start || e.pointerId !== start.id) return;
    start.dy = Math.max(0, e.clientY - start.y);
    if (start.dy > 6 && (start.head || panel.scrollTop <= 0)) {
      panel.classList.add("dragging-sheet");
      panel.style.transform = `translateY(${start.dy}px)`;
    }
  });
  const end = (e) => {
    if (!start || e.pointerId !== start.id) return;
    const dy = start.dy;
    start = null;
    panel.classList.remove("dragging-sheet");
    panel.style.transform = "";
    if (dy > 80) onClose();
  };
  panel.addEventListener("pointerup", end);
  panel.addEventListener("pointercancel", end);
}
