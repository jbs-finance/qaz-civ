import { t } from "../../i18n/ru.js";

export async function install(app) {
  const data = await app.loadData("bizlens");
  if (!data) return;
  const button = document.createElement("button");
  button.className = "f6-btn";
  button.textContent = t("bizlensButton");
  button.title = t("bizlensTitle");
  document.querySelector(".tb-buttons")?.prepend(button);
  const panel = document.createElement("section"); panel.className = "panel f6-panel"; panel.hidden = true; document.body.append(panel);
  const render = () => {
    panel.replaceChildren();
    const h = document.createElement("h2"); h.textContent = t("bizlensTitle");
    const formula = document.createElement("p"); formula.textContent = data.formula;
    const note = document.createElement("p"); note.textContent = data.disclaimer;
    const missing = Object.values(data.regions).filter((r) => r.score == null).length;
    const status = document.createElement("p"); status.textContent = missing ? t("bizlensEmpty") : t("bizlensReady");
    panel.append(h, formula, note, status);
  };
  button.onclick = () => { panel.hidden = !panel.hidden; if (!panel.hidden) render(); };
  app.bizlens = { data, panel };
}
