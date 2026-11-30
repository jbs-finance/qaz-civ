import { t } from "../../i18n/ru.js";

export async function install(app) {
  const data = await app.loadData("timeline");
  if (!data) return;
  const button = document.createElement("button");
  button.className = "f6-btn";
  button.textContent = t("timelineButton");
  button.title = t("timelineTitle");
  document.querySelector(".tb-buttons")?.prepend(button);
  const panel = document.createElement("section");
  panel.className = "panel f6-panel";
  panel.hidden = true;
  document.body.append(panel);
  const render = () => {
    const available = data.metrics.filter((m) => !m.reason);
    panel.replaceChildren();
    const h = document.createElement("h2"); h.textContent = t("timelineTitle"); panel.append(h);
    if (!available.length) {
      const p = document.createElement("p"); p.textContent = t("timelineEmpty"); panel.append(p);
      for (const metric of data.metrics) { const q = document.createElement("p"); q.textContent = `${metric.name}: ${metric.reason}`; panel.append(q); }
      return;
    }
    for (const metric of available) {
      const label = document.createElement("label"); label.textContent = `${metric.name}, ${metric.unit}`;
      const dates = [...new Set(Object.values(metric.regions).flatMap((r) => r.values.map((v) => v.period)))].sort();
      const range = document.createElement("input"); range.type = "range"; range.min = "0"; range.max = String(Math.max(0, dates.length - 1)); range.value = range.max;
      const out = document.createElement("output"); out.textContent = dates.at(-1) || t("noData");
      range.oninput = () => { out.textContent = dates[Number(range.value)] || t("noData"); app.hash.update(); };
      panel.append(label, range, out);
    }
  };
  button.onclick = () => { panel.hidden = !panel.hidden; if (!panel.hidden) render(); };
  app.hash.register("time", { get: () => null, set: () => {} });
  app.timeline = { data, panel };
}
