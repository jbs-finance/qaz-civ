import { t } from "../../i18n/ru.js";

export async function install(app) {
  // A FinRadar map layer is only lawful when a public export identifies a
  // region. The current MacroRadar publication has country-level aggregates.
  const data = await app.loadData("finradar");
  if (data?.regions && Object.keys(data.regions).length) app.finradar = data;
  else app.finradar = { unavailable: t("finradarUnavailable") };
}
