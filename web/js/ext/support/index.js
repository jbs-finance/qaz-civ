import { t } from "../../i18n/ru.js";
import { icon } from "../../ui/icon.js";

const BASE = "https://jbs.finance/support-map/#regions";

export function install(app) {
  const button = document.createElement("a");
  button.id = "btn-support";
  button.className = "btn btn-ext"; button.target = "_blank"; button.rel = "noopener"; button.hidden = true;
  button.href = BASE;
  button.innerHTML = `${icon("resources", "◆", { size: 15 })}<span class="lbl">${t("supportButton")}</span>`;
  button.title = t("supportTitle");
  button.setAttribute("aria-label", t("supportButton"));
  document.querySelector(".tb-buttons")?.prepend(button);
  document.body.classList.add("tb-ext");
  const sync = (selection) => {
    if (selection?.kind !== "state") { button.hidden = true; return; }
    const code = selection.info?.fips;
    if (!code) { button.hidden = true; return; }
    // The public support map has no documented per-region URL parameter.
    // Keep the KATO on the element for a future deep-link contract, but do not
    // manufacture a URL that looks as though it selected a region.
    button.dataset.kato = code;
    button.href = BASE;
    button.hidden = false;
  };
  app.on("select", sync);
  sync(app.state.selectedState != null ? { kind: "state", info: app.w.raw.states[app.state.selectedState] } : null);
  app.supportMap = { url: BASE };
}
