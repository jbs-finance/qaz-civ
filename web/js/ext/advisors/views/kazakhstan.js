// Единый честный вид для разделов советников Казахстана.
import { esc, fin } from "../core/util.js";
import { fmtValue } from "../core/fmt.js";
import { t } from "../../../i18n/ru.js";

export async function mount(ctx) {
  const { data, el, advisor } = ctx;
  const states = data.levels?.states?.rows || [], cities = data.levels?.metros?.rows || [];
  const isExplorer = advisor.id === "explorer";
  const numeric = ["population", "employed", "median_income", "unemployment"];
  const rows = isExplorer ? [...states, ...cities] : (advisor.id === "people" ? cities : states);
  const options = numeric.filter((k) => rows.some((r) => fin(r.v?.[k])));
  const render = (key = options[0]) => {
    const visible = key ? rows.filter((r) => fin(r.v?.[key])).sort((a, b) => b.v[key] - a.v[key]) : [];
    el.innerHTML = `<section class="adv-sec"><h3>${esc(isExplorer ? t("explorerTitle") : t("advisorAvailable"))}</h3><p class="adv-note">${esc(isExplorer ? t("explorerText") : t("advisorPopulationNote"))}</p>${key ? `<table class="adv-table"><thead><tr><th>${esc(t("region"))}</th><th>${esc(key === "population" ? t("population") : key === "employed" ? t("advisorRolePeople") : key === "unemployment" ? t("unemployment") : t("advisorRoleProsperity"))}</th></tr></thead><tbody>${visible.map((r) => `<tr><td>${esc(r.name)}</td><td>${esc(fmtValue(key === "unemployment" ? "pct" : "int", r.v[key]))}</td></tr>`).join("")}</tbody></table>` : `<p class="adv-empty">${esc(t("advisorEmpty"))}</p>`}</section>`;
    if (isExplorer && options.length) {
      const select = document.createElement("select"); select.className = "adv-mini"; select.setAttribute("aria-label", t("explorerValue"));
      select.innerHTML = options.map((x) => `<option value="${x}"${x === key ? " selected" : ""}>${esc(x === "population" ? t("population") : x)}</option>`).join("");
      select.onchange = () => render(select.value); el.querySelector(".adv-sec")?.prepend(select);
    }
  };
  render();
  return {};
}
