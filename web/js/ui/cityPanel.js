import { css } from "../color.js";
import { esc, safeHttpUrl } from "../format.js";
import { isCapital } from "../world.js";
import { yieldGrid, amenities, industries, gdpRow, popLine, growthSpan, showPanel, hidePanel } from "./infoPanel.js";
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

  showPanel({
    kind: "city",
    stripe: col,
    title: cityName,
    titleHtml: `${isCapital(city) ? `<span class="cap" title="${t("cityCapital")}">★</span> ` : ""}${esc(cityName)}`,
    sub: `${esc(city.full || "")}${states ? `<div class="chips">${states}</div>` : ""}`,
    headExtra: popLine(city, growth),
    sections: [
      { title: t("cityYields"), html: `<div class="yield-grid">${yieldGrid(nation, city.yields)}</div>` },
      region && { title: t("cityRegionalContext"), html: `<p class="muted">${t("cityRegionalContextNote")}</p>${amenities(region, n)}${gdpRow(region, nation)}` },
      { title: t("cityIndustries"), html: industries(city, nation) },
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
