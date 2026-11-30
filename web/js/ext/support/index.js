import { t } from "../../i18n/ru.js";

const BASE = "https://jbs.finance/support-map/#regions";

export function install(app) {
  const button = document.createElement("a");
  button.className = "f6-btn"; button.target = "_blank"; button.rel = "noopener"; button.hidden = true;
  button.textContent = t("supportButton"); button.title = t("supportTitle");
  document.querySelector(".tb-buttons")?.prepend(button);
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
