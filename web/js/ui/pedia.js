// Альманах Казахстана: все пользовательские строки берутся из активной таблицы i18n.
import { resolveTables } from "../terrain.js";
import { esc } from "../format.js";
import { icon } from "./icon.js";
import { getStrings } from "../i18n/ru.js";

export function initPedia(data) {
  const S = getStrings();
  const modal = document.getElementById("pedia"), card = modal.querySelector(".modal-card");
  const nav = document.getElementById("pedia-nav"), body = document.getElementById("pedia-body");
  let restoreFocus = null;
  const h = (text) => `<h2>${icon("pedia", "📖", { size: 24 })}<span>${esc(text)}</span></h2>`;
  const source = (s) => `<h4>${esc(s.title)}</h4><p>${esc(s.description)}<br><span class="muted">${esc(s.publisher)} · ${esc(s.license)}${s.vintage ? ` · ${esc(s.vintage)}` : ""} · <a href="${esc(s.homepage)}" target="_blank" rel="noopener">${esc(S.pediaHomepage)}</a></span></p>`;
  const terrain = () => {
    const x = data.w?.tables || resolveTables(data.world.tables), row = (v) => `<tr><td><b>${esc(v.name)}</b></td><td>${esc(v.rule || "")}</td></tr>`;
    return `${h(S.pediaTerrainTab)}<p>${esc(S.pediaTerrainText)}</p><h4>${esc(S.pediaCover)}</h4><table>${x.cover.filter((v) => v.id).map(row).join("")}</table><h4>${esc(S.pediaWater)}</h4><table>${x.water.filter((v) => v.id).map(row).join("")}</table>`;
  };
  const pages = {
    [S.pediaMap]: () => `${h(S.pediaMap)}<p>${esc(S.pediaKzAbout)}</p><p>${esc(S.pediaKzCities)}</p><p>${esc(S.pediaKzMetrics)}</p><p>${esc(S.pediaCredit)}</p>`,
    [S.pediaYields]: () => `${h(S.pediaYields)}<p>${esc(S.pediaKzMetrics)}</p><table>${(data.nation?.yields || []).map((y) => `<tr><td><b>${esc(y.label)}</b></td><td>${esc(y.description || S.noData)}</td></tr>`).join("")}</table>`,
    [S.pediaStates]: () => `${h(S.pediaStates)}<p>${esc(S.stateRanks.replace("{count}", String(data.states?.length || 0)))}</p><p>${esc(S.pediaKzMetrics)}</p>`,
    [S.pediaTerrainTab]: terrain,
    [S.pediaLenses]: () => `${h(S.pediaLenses)}<p>${esc(S.pediaKzLenses)}</p>${(data.lenses?.lenses || []).map((l) => `<h4>${esc(l.name)}</h4><p>${esc(l.description || "")}<br><span class="muted">${esc(l.unit || "")} · ${esc(l.source || "")}</span></p>`).join("") || `<p class="muted">${esc(S.noData)}</p>`}`,
    [S.pediaResources]: () => `${h(S.pediaResources)}<p>${esc(S.pediaKzResources)}</p>`,
    [S.pediaSourcesTab]: () => `${h(S.pediaSourcesTab)}${(data.sources || []).map(source).join("")}`,
  };
  const show = (name) => { if (!pages[name]) name = S.pediaMap; body.innerHTML = pages[name](); body.scrollTop = 0; nav.querySelectorAll("button").forEach((b) => b.classList.toggle("active", b.dataset.page === name)); };
  nav.innerHTML = `<div class="hd">${esc(S.pediaTitle)}</div>` + Object.keys(pages).map((p) => `<button data-page="${esc(p)}">${esc(p)}</button>`).join("");
  nav.onclick = (e) => { const b = e.target.closest("button[data-page]"); if (b) show(b.dataset.page); };
  const close = () => { modal.hidden = true; if (restoreFocus && document.contains(restoreFocus)) restoreFocus.focus(); restoreFocus = null; };
  modal.onclick = (e) => { if (e.target === modal || e.target.closest("[data-close]")) close(); };
  return { open(page = S.pediaMap) { if (modal.hidden) restoreFocus = document.activeElement; show(page); modal.hidden = false; nav.querySelector("button.active")?.focus(); }, close, get isOpen() { return !modal.hidden; } };
}
