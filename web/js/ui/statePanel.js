import { css } from "../color.js";
import { esc, popShort } from "../format.js";
import { isCapital } from "../world.js";
import { yieldGrid, amenities, industries, gdpRow, popLine, growthSpan, ranksHtml, sourcesHtml, showPanel } from "./infoPanel.js";
import { t, tf, localizedName, getLanguage } from "../i18n/ru.js";

const RELIGION_LABELS = Object.freeze({
  islam: "religionGroupIslam", christian: "religionGroupChristian", judaism: "religionGroupJudaism",
  buddhism: "religionGroupBuddhism", other: "religionGroupOther", refused: "religionGroupRefused",
  nonbeliever: "religionGroupNonbeliever",
});
const ETHNICITY_LABELS = Object.freeze({
  kazakh: "ethnicityGroupKazakh", russian: "ethnicityGroupRussian", uzbek: "ethnicityGroupUzbek",
  ukrainian: "ethnicityGroupUkrainian", uyghur: "ethnicityGroupUyghur", german: "ethnicityGroupGerman",
  tatar: "ethnicityGroupTatar", azerbaijani: "ethnicityGroupAzerbaijani", korean: "ethnicityGroupKorean",
  turk: "ethnicityGroupTurk", dungan: "ethnicityGroupDungan", belarusian: "ethnicityGroupBelarusian",
  tajik: "ethnicityGroupTajik", kurd: "ethnicityGroupKurd", polish: "ethnicityGroupPolish",
  kyrgyz: "ethnicityGroupKyrgyz", chechen: "ethnicityGroupChechen", other_or_unspecified: "ethnicityGroupOther",
});

function profileRows(profile, labels) {
  if (!profile?.groups) return `<p class="muted">${t("census2021BoundaryUnavailable")}</p>`;
  const rows = Object.entries(profile.groups).sort((a, b) => b[1].persons - a[1].persons);
  const number = new Intl.NumberFormat(getLanguage() === "en" ? "en" : "ru");
  const percent = new Intl.NumberFormat(getLanguage() === "en" ? "en" : "ru", { style: "percent", maximumFractionDigits: 1 });
  return `<div class="census-profile">${rows.map(([key, value]) => `<div class="census-row">
    <div class="census-row-head"><span>${esc(t(labels[key]))}</span><span>${esc(tf("censusPeopleShare", {
      persons: number.format(value.persons), share: percent.format(value.share),
    }))}</span></div><div class="census-bar"><i style="width:${Math.max(0, Math.min(100, value.share * 100))}%"></i></div>
  </div>`).join("")}</div>`;
}

function censusProfiles(state) {
  return `<p class="muted census-kicker">${t("census2021Kicker")}</p>
    <h4 class="census-subhead">${t("censusReligion")}</h4>${profileRows(state.religion, RELIGION_LABELS)}
    <h4 class="census-subhead">${t("censusEthnicity")}</h4>${profileRows(state.culture, ETHNICITY_LABELS)}
    <p class="muted">${t("census2021BoundaryNote")}</p>`;
}

function livestockRows(state) {
  const data = state?.livestock;
  if (!data) return "";
  const locale = getLanguage() === "en" ? "en-US" : "ru-RU";
  const rows = [
    ["livestockCattle", data.cattle], ["livestockSheepGoats", data.sheep_goats],
    ["livestockHorses", data.horses], ["livestockCamels", data.camels],
  ];
  return `<div class="stat-row"><span class="sl">${esc(t("livestock"))}</span><span>${rows.map(([key, value]) =>
    `${esc(t(key))}: <b>${value == null ? esc(t("noDataLower")) : value.toLocaleString(locale)}</b>`).join(" · ")}</span></div>`;
}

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
      st.yields && { title: t("panelEconomy"), html: `<div class="yield-grid">${yieldGrid(nation, st.yields, st.ranks, count)}</div>${gdpRow(st, nation)}${livestockRows(st)}` },
      hasEcon && { title: t("panelHousing"), html: `${amenities(st, n)}${st.housing_level ? `<p class="muted">${t("housingMajorCityLevel")}</p>` : ""}` },
      st.support_coverage != null && { title: t("stateSupport"), html: `<p>${tf("stateSupportValue", { value: st.support_coverage })}</p>` },
      st.jobs && { title: t("panelIndustries"), html: industries(st, nation, 8) },
      { title: t("panelReligionCulture"), html: censusProfiles(st) },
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
