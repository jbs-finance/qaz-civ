import { css } from "../color.js";
import { esc, safeHttpUrl } from "../format.js";
import { isCapital } from "../world.js";
import { yieldGrid, amenities, industries, gdpRow, popLine, growthSpan, ranksHtml, sourcesHtml, showPanel, hidePanel } from "./infoPanel.js";
import { t, localizedName } from "../i18n/ru.js";

/**
 * ctx: {w, nation, onClose, onPedia, onState(stateIndex)}
 */
export function openCityPanel(city, ctx) {
  const { w, nation } = ctx;
  const n = nation.nation;
  const owner = city.cell != null ? w.raw.owner[city.cell] : -1;
  const col = css(w.stateColor[owner] || [190, 190, 190]);
  const region = owner >= 0 ? ctx.states?.[owner] || w.raw.states[owner] : null;
  const cityName = localizedName(city, city.name);

  // The city's states as links to their state panels.
  const states = (city.states || [])
    .map((abbr) => ({ abbr, i: w.raw.states.findIndex((s) => s.abbr === abbr) }))
    .map(({ abbr, i }) => (i >= 0 && ctx.onState
      ? `<button class="chip" data-state="${i}" title="${esc(localizedName(ctx.states?.[i] || w.raw.states[i], w.raw.states[i].name))}">${esc(abbr)}</button>`
      : `<span class="chip">${esc(abbr)}</span>`))
    .join("");

  const growth = growthSpan(city, n);
  const sourceUrl = safeHttpUrl(city.source?.url);
  const source = sourceUrl
    ? `<a href="${esc(sourceUrl)}" target="_blank" rel="noopener noreferrer">${t("cityPopulationSourceLink")}</a>`
    : t("cityPopulationSourceMissing");
  const citySources = sourcesHtml(city, [{
    label: t("population"),
    source: city.source?.id || null,
    period: city.population_year ?? city.year ?? city.source?.as_of ?? null,
  }]);
  const cityEconomy = `<div class="yield-grid">${yieldGrid(nation, city.yields)}</div>${gdpRow(city, nation)}`;
  const regionalHousingNote = region?.housing_level ? `<p class="muted">${t("housingMajorCityLevel")}</p>` : "";
  const regionalSources = region ? sourcesHtml(region, region.gdp != null ? [{
    label: t("regionalProductShort"), source: nation.gdp_vintage || null, period: region.gdp_year || null,
  }] : []) : "";
  const regionalEconomy = region
    ? `<p class="muted">${t("cityRegionalContextNote")}</p>${amenities(region, n)}${regionalHousingNote}${gdpRow(region, nation)}${industries(region, nation, 8)}<h4>${t("panelSources")}</h4>${regionalSources}`
    : `<p class="muted">${t("panelUnavailable")}</p>`;

  showPanel({
    kind: "city",
    stripe: col,
    title: cityName,
    titleHtml: `${isCapital(city) ? `<span class="cap" title="${t("cityCapital")}">★</span> ` : ""}${esc(cityName)}`,
    sub: `${esc(city.full || "")}${states ? `<div class="chips">${states}</div>` : ""}`,
    headExtra: popLine(city, growth),
    sections: [
      { title: t("panelEconomy"), html: cityEconomy },
      { title: t("panelHousing"), html: amenities(city, n) },
      { title: t("panelIndustries"), html: industries(city, nation) },
      { title: t("panelRanking"), html: ranksHtml(city, nation, ctx.cities?.length || 0) },
      { title: t("panelRegionalValues"), html: regionalEconomy },
      { title: t("panelSources"), html: citySources },
    ],
    foot: `${t("stateSource")}: ${source}.`,
    onClose: ctx.onClose,
    onPedia: ctx.onPedia,
    wire(panel) {
      panel.querySelectorAll("[data-state]").forEach((b) => (b.onclick = () => ctx.onState(+b.dataset.state)));
    },
  });
}

export const closeCityPanel = hidePanel;
