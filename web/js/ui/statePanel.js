import { css } from "../color.js";
import { esc, popShort } from "../format.js";
import { isCapital } from "../world.js";
import { yieldGrid, amenities, industries, gdpRow, popLine, growthSpan, ranksHtml, sourcesHtml, showPanel } from "./infoPanel.js";
import { t, tf, localizedName } from "../i18n/ru.js";

/**
 * Opens the panel for state `idx` (index into world.json states / states.json).
 * ctx: {w, nation, states (states.json or null), cities, onClose, onPedia, onCity(city)}
 */
export function openStatePanel(idx, ctx) {
  const { w, nation } = ctx;
  const n = nation.nation;
  const geo = w.raw.states[idx] || {};
  // states.json is in the same order as world.json states; fall back to matching by fips.
  let st = ctx.states?.[idx];
  if (st && geo.fips && st.fips && st.fips !== geo.fips) st = ctx.states.find((s) => s.fips === geo.fips);
  st = st || { ...geo };
  const name = localizedName(st, localizedName(geo, t("stateFallback")));
  const abbr = st.abbr || geo.abbr || "";
  const count = ctx.states?.length || w.raw.states.length;

  const cities = (ctx.cities || []).filter((c) => (c.states || []).includes(abbr)).slice(0, 8);
  const cityRows = cities.length
    ? `<div class="city-list">${cities
        .map((c) => {
          const multi = (c.states || []).length > 1 ? `<span class="muted"> · ${esc(c.states.join(", "))}</span>` : "";
          return `<button class="city-row" data-city="${esc(c.id)}" title="${esc(c.full || c.name)}">
            <span class="cr-name">${isCapital(c) ? "★ " : ""}${esc(localizedName(c, c.name))}${multi}</span>
            <span class="cr-pop">${popShort(c.population)}</span><span class="cr-go" aria-hidden="true">›</span></button>`;
        })
        .join("")}</div>`
    : `<p class="muted">${t("stateCitiesEmpty")}</p>`;

  const hasEcon = st.population != null || st.yields;
  showPanel({
    kind: "state",
    stripe: css(w.stateColor[idx] || [190, 190, 190]),
    title: name,
    sub: `${esc(abbr)}${geo.fips ? ` · ${t("kato")} ${esc(geo.fips)}` : ""}`,
    headExtra: hasEcon ? popLine(st, growthSpan(st, n)) : "",
    sections: [
      st.yields && { title: t("panelEconomy"), html: `<div class="yield-grid">${yieldGrid(nation, st.yields, st.ranks, count)}</div>${gdpRow(st, nation)}` },
      hasEcon && { title: t("panelHousing"), html: `${amenities(st, n)}${st.housing_level ? `<p class="muted">${t("housingMajorCityLevel")}</p>` : ""}` },
      st.support_coverage != null && { title: t("stateSupport"), html: `<p>${tf("stateSupportValue", { value: st.support_coverage })}</p>` },
      st.jobs && { title: t("panelIndustries"), html: industries(st, nation, 8) },
      { title: t("panelRanking"), html: ranksHtml(st, nation, count) },
      { title: t("stateCities"), html: cityRows },
      { title: t("panelSources"), html: sourcesHtml(st, st.gdp != null ? [{
        label: t("regionalProductShort"), source: nation.gdp_vintage || null, period: st.gdp_year || null,
      }] : []) },
      !hasEcon && { title: t("stateData"), html: `<p class="muted">${t("stateMissing")}</p>` },
    ],
    foot: `${t("stateSource")}: ${esc(nation.vintage)}. ${tf("stateRanks", { count })}`,
    onClose: ctx.onClose,
    onPedia: ctx.onPedia,
    wire(panel) {
      panel.querySelectorAll("[data-city]").forEach((b) => {
        b.onclick = () => {
          const c = ctx.cities.find((x) => x.id === b.dataset.city);
          if (c) ctx.onCity(c);
        };
      });
    },
  });
}
