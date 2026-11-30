// The Almanac: what every number means and exactly where it comes from.
import { resolveTables } from "../terrain.js";
import { esc, safeHttpUrl } from "../format.js";
import { parseHex, luminance } from "../color.js";
import { icon, glyph } from "./icon.js";
import { getStrings } from "../i18n/ru.js";

const COVER_ICON = {
  forest_deciduous: "l-forest", forest_evergreen: "l-forest", forest_mixed: "l-forest",
  cropland: "l-farmland", pasture: "l-farmland", urban: "l-developed",
};

const inkOn = (hex) => {
  try {
    return /^#[0-9a-f]{6}$/i.test(hex || "") && luminance(parseHex(hex)) > 0.4 ? "#1c1710" : "#f8f0d8";
  } catch {
    return "#f8f0d8";
  }
};

export function initPedia(data) {
  const S = getStrings();
  const modal = document.getElementById("pedia");
  if (!modal) return { open() {}, close() {}, get isOpen() { return false; } };
  const card = modal.querySelector(".modal-card");
  const nav = document.getElementById("pedia-nav");
  const body = document.getElementById("pedia-body");
  let restoreFocus = null;

  card.setAttribute("aria-labelledby", "pedia-page-title");
  nav.setAttribute("role", "tablist");
  nav.setAttribute("aria-label", S.pediaTitle);
  body.setAttribute("role", "tabpanel");
  body.setAttribute("tabindex", "0");

  const h2 = (ic, fallback, text) => `<h2 id="pedia-page-title">${icon(ic, fallback, { size: 24 })}<span>${esc(text)}</span></h2>`;
  const sourceById = new Map((data.sources || []).map((source) => [source.id, source]));
  const sourceName = (id) => sourceById.get(id)?.title || id || S.noData;
  const byteSize = (value) => {
    if (value == null) return S.noData;
    if (value < 1024) return `${value} B`;
    if (value < 1048576) return `${(value / 1024).toFixed(1)} KB`;
    return `${(value / 1048576).toFixed(1)} MB`;
  };
  const link = (url, label) => {
    const safe = safeHttpUrl(url);
    return safe ? `<a href="${esc(safe)}" target="_blank" rel="noopener">${label}</a>` : label;
  };
  const table = (rows, headings = null, className = "") => {
    const head = headings ? `<thead><tr>${headings.map((value) => `<th>${esc(value)}</th>`).join("")}</tr></thead>` : "";
    return `<table${className ? ` class="${esc(className)}"` : ""}>${head}<tbody>${rows.join("")}</tbody></table>`;
  };
  const metadataRow = (label, value) => `<tr><th>${esc(label)}</th><td>${value == null || value === "" ? esc(S.noData) : value}</td></tr>`;

  const unavailableTable = () => table([
    `<tr><td><b>${esc(S.pediaTrade)}</b></td><td>${esc(S.pediaTradeReason)}</td></tr>`,
    ...(!sourceById.has("kz_osm_landuse") ? [`<tr><td><b>${esc(S.pediaMilitary)}</b></td><td>${esc(S.pediaMilitaryReason)}</td></tr>`] : []),
    ...(!sourceById.has("kz_disasters") ? [`<tr><td><b>${esc(S.pediaDisasters)}</b></td><td>${esc(S.pediaDisastersReason)}</td></tr>`] : []),
    ...(!(data.resources?.items || []).length ? [`<tr><td><b>${esc(S.pediaResources)}</b></td><td>${esc(data.resources?.reason || S.pediaResourcesReason)}</td></tr>`] : []),
  ]);

  const terrainPage = () => {
    const tables = data.w?.tables || resolveTables(data.world?.tables || {});
    const terrainRow = (item) => `<tr><td class="nm">${item.color ? `<span class="swatch" style="background:${esc(item.color)}"></span>` : ""}${
      COVER_ICON[item.key] ? `${icon(COVER_ICON[item.key], "", { size: 15 })} ` : ""}<b>${esc(item.name)}</b></td><td>${esc(item.rule || S.noData)}</td></tr>`;
    const hasCover = Array.isArray(data.world?.cover);
    return `${h2("terrain", "🗺️", S.pediaTerrainTab)}
      <p>${esc(S.pediaTerrainText)}</p>
      <h4>${icon("l-forest", "🌲", { size: 16 })}${esc(S.pediaCover)}</h4>
      ${hasCover ? table((tables.cover || []).filter((item) => item.id > 0).map(terrainRow)) : `<p class="muted">${esc(S.legendNoData)}</p>`}
      <h4>${esc(S.pediaRelief)}</h4>
      ${table((tables.relief || []).map(terrainRow))}
      <h4>${icon("r-hydro", "💧", { size: 16 })}${esc(S.pediaWater)}</h4>
      ${table((tables.water || []).filter((item) => item.id > 0).map(terrainRow))}`;
  };

  const lensPage = () => {
    const groups = data.lenses?.groups?.length ? data.lenses.groups : [{ id: null, name: "" }];
    const entries = groups.map((group) => {
      const lenses = (data.lenses?.lenses || []).filter((lens) => !group.id || lens.group === group.id);
      if (!lenses.length) return "";
      const heading = group.name ? `<h3 class="grp">${icon(`g-${group.id}`, "", { size: 16 })}${esc(group.name)}</h3>` : "";
      return heading + lenses.map((lens) => {
        const domain = Array.isArray(lens.domain) ? lens.domain.map((value) => Number(value).toLocaleString()).join(" … ") : S.noData;
        const categories = Array.isArray(lens.categories) ? table(lens.categories.map((category) => `<tr><td><span class="swatch" style="background:${esc(category.color || "transparent")}"></span>${esc(category.name)}</td><td>${esc(category.description || "")}</td></tr>`)) : "";
        return `<div class="lens-entry"><div class="le-ic">${glyph(lens, 26)}</div><div>
          <h4>${esc(lens.name)}</h4><p>${esc(lens.description || S.noData)}</p>
          <i class="le-ramp" style="background:linear-gradient(90deg, ${(lens.ramp || []).map(esc).join(",")})"></i>
          ${table([
            metadataRow(S.pediaCoverage, `<code>${esc(lens.scale || "linear")}</code> · <code>${esc(domain)}</code> ${esc(lens.unit || "")}`),
            metadataRow(S.legendSource, esc(sourceName(lens.source))),
            metadataRow(S.legendHigher, `<code>${esc(lens.higher_is || "neutral")}</code>`),
            ...(lens.note ? [metadataRow(S.legendCaveat, esc(lens.note))] : []),
          ])}${categories}</div></div>`;
      }).join("");
    }).join("");
    return `${h2("layers", "▤", S.pediaLensesTab)}<p>${esc(S.pediaKzLenses)}</p>${entries || `<p class="muted">${esc(S.panelUnavailable)}</p>`}`;
  };

  const resourcePage = () => {
    const resources = data.resources || {};
    const counts = new Map();
    for (const item of resources.items || []) counts.set(item.type, (counts.get(item.type) || 0) + 1);
    const types = resources.types || [];
    const rows = types.map((type) => `<tr>
      <td class="ic"><span class="res-ic" style="background:${esc(type.color || "#24384f")};color:${inkOn(type.color)}">${glyph(type, 20)}</span></td>
      <td class="nm"><b>${esc(type.name)}</b>${type.unit ? `<br><span class="muted">${esc(type.unit)}</span>` : ""}</td>
      <td>${esc(type.description || S.noData)}<br><span class="muted">${esc(S.source)}: ${esc(sourceName(type.source))}</span></td>
      <td class="num">${counts.get(type.id) || 0}</td></tr>`);
    const coverage = resources.coverage && typeof resources.coverage === "object"
      ? table(Object.entries(resources.coverage).map(([key, value]) => metadataRow(key, esc(typeof value === "string" ? value : JSON.stringify(value)))))
      : "";
    return `${h2("resources", "⛏️", S.pediaResourcesTab)}<p>${esc(S.pediaResCoverage)}</p>
      ${types.length ? `<h3 class="grp">${esc(S.pediaSelectionRules)}</h3>${table(rows, ["", S.pediaResources, S.pediaSelectionRules, S.pediaCoverage], "res-table")}` : `<p class="muted">${esc(resources.reason || S.pediaResourcesReason)}</p>`}
      ${resources.summary?.note ? `<p class="muted">${esc(resources.summary.note)}</p>` : ""}
      ${coverage ? `<h3 class="grp">${esc(S.pediaCoverage)}</h3>${coverage}` : ""}<h3 class="grp">${esc(S.pediaUnavailable)}</h3>${unavailableTable()}`;
  };

  const sourceSummary = (source) => {
    const homepage = safeHttpUrl(source.homepage);
    const usedFor = Array.isArray(source.used_for) && source.used_for.length ? `<ul>${source.used_for.map((value) => `<li>${esc(value)}</li>`).join("")}</ul>` : "";
    return `<section class="source-entry"><h4>${esc(source.title || source.id)}</h4><p>${esc(source.description || S.noData)}</p>${table([
      metadataRow(S.pediaPublisher, esc(source.publisher || S.noData)),
      metadataRow(S.pediaLicense, esc(source.license || S.noData)),
      metadataRow(S.pediaVintage, esc(source.vintage || S.noData)),
      metadataRow(S.pediaHomepage, homepage ? link(homepage, esc(S.pediaHomepage)) : esc(S.noData)),
    ])}${usedFor}</section>`;
  };

  const fileTable = (source) => {
    if (!source.files?.length) return `<p class="muted">${esc(S.pediaNoFiles)}</p>`;
    return table(source.files.map((f) => {
      const fileUrl = safeHttpUrl(f.url);
      const label = `<code>${esc(f.file || f.url || S.noData)}</code>`;
      return `<tr><td>${fileUrl ? link(fileUrl, label) : label}</td><td>${esc(f.retrieved || S.noData)}</td><td><code>${esc(f.sha256 || S.noData)}</code></td><td class="num">${esc(byteSize(f.bytes))}</td></tr>`;
    }), [S.pediaFileUrl, S.pediaRetrieved, S.pediaSha256, S.pediaSize]);
  };

  const pages = [
    [S.pediaAboutTab, () => `${h2("pedia", "📖", S.pediaAboutTitle)}<p>${esc(S.pediaKzAbout)}</p><p>${esc(S.pediaKzCities)}</p><p>${esc(S.pediaKzMetrics)}</p><p>${esc(S.pediaGrid.replace("{cols}", data.world?.grid?.cols).replace("{rows}", data.world?.grid?.rows).replace("{radius}", data.world?.grid?.radius))}</p><p>${esc(S.pediaCredit)}</p>`],
    [S.pediaYields, () => `${h2("y-production", "⚙️", S.pediaYields)}<p>${esc(S.pediaKzMetrics)}</p>${table((data.nation?.yields || []).map((value) => `<tr><td class="ic" style="color:${esc(value.color || "inherit")}">${glyph(value, 26)}</td><td><b>${esc(value.label)}</b><br>${esc(value.description || S.noData)}</td></tr>`))}`],
    [S.pediaStates, () => `${h2("terrain", "🗺️", S.pediaStates)}<p>${esc(S.stateRanks.replace("{count}", String(data.states?.length || 0)))}</p><p>${esc(S.pediaKzMetrics)}</p>`],
    [S.pediaTerrainTab, terrainPage],
    [S.pediaLensesTab, lensPage],
    [S.pediaResourcesTab, resourcePage],
    [S.pediaSourcesTab, () => `${h2("pedia", "📖", S.pediaSourcesTab)}<p>${esc(S.pediaSourcesIntro)}</p>${(data.sources || []).map(sourceSummary).join("") || `<p class="muted">${esc(S.panelUnavailable)}</p>`}<h3 class="grp">${esc(S.pediaUnavailable)}</h3>${unavailableTable()}`],
    [S.pediaDataFilesTab, () => `${h2("pedia", "📖", S.pediaDataFilesTab)}<p>${esc(S.pediaSourcesIntro)}</p>${(data.sources || []).map((source) => `<section class="source-files"><h4>${esc(source.title || source.id)}</h4>${fileTable(source)}</section>`).join("") || `<p class="muted">${esc(S.panelUnavailable)}</p>`}`],
  ];
  const pageByName = new Map(pages);

  const show = (name) => {
    if (!pageByName.has(name)) name = S.pediaAboutTab;
    body.innerHTML = pageByName.get(name)();
    body.scrollTop = 0;
    for (const button of nav.querySelectorAll("button[data-page]")) {
      const active = button.dataset.page === name;
      button.classList.toggle("active", active);
      button.setAttribute("aria-selected", String(active));
      button.setAttribute("aria-current", active ? "page" : "false");
      button.tabIndex = active ? 0 : -1;
      if (active) body.setAttribute("aria-labelledby", button.id);
    }
  };

  nav.innerHTML = `<div class="hd">${esc(S.pediaTitle)}</div>` + pages.map(([name], index) => `<button id="pedia-tab-${index}" type="button" role="tab" aria-controls="pedia-body" data-page="${esc(name)}">${esc(name)}</button>`).join("");
  nav.addEventListener("click", (event) => {
    const button = event.target.closest("button[data-page]");
    if (button) show(button.dataset.page);
  });
  nav.addEventListener("keydown", (event) => {
    const buttons = [...nav.querySelectorAll("button[data-page]")];
    const current = buttons.indexOf(document.activeElement);
    const step = { ArrowDown: 1, ArrowRight: 1, ArrowUp: -1, ArrowLeft: -1 }[event.key];
    if (!step || current < 0) return;
    event.preventDefault();
    const next = buttons[(current + step + buttons.length) % buttons.length];
    show(next.dataset.page);
    next.focus();
  });

  const close = () => {
    if (modal.hidden) return;
    modal.hidden = true;
    if (restoreFocus && document.contains(restoreFocus)) restoreFocus.focus();
    restoreFocus = null;
  };
  modal.addEventListener("click", (event) => {
    if (event.target === modal || event.target.closest("[data-close]")) close();
  });
  modal.addEventListener("keydown", (event) => {
    if (event.key !== "Tab") return;
    const focusable = [...card.querySelectorAll("button:not([disabled]), a[href], [tabindex]:not([tabindex='-1'])")].filter((node) => node.offsetParent !== null);
    if (!focusable.length) return;
    const first = focusable[0], last = focusable[focusable.length - 1];
    if (event.shiftKey && document.activeElement === first) { event.preventDefault(); last.focus(); }
    else if (!event.shiftKey && document.activeElement === last) { event.preventDefault(); first.focus(); }
  });

  return {
    open(page = S.pediaAboutTab) {
      if (modal.hidden) restoreFocus = document.activeElement;
      modal.hidden = false;
      show(page);
      (nav.querySelector("button.active") || card.querySelector("[data-close]"))?.focus();
    },
    close,
    get isOpen() { return !modal.hidden; },
  };
}
