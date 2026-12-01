// A compact metric scale bar. Camera scale is CSS pixels per map kilometre.
import { tf } from "../i18n/ru.js";

const STEPS = [1, 2, 5];

export function scaleBarMeasure(scale, targetPx = 96) {
  if (!(scale > 0) || !(targetPx > 0)) return { km: 0, px: 0 };
  const ideal = targetPx / scale;
  const power = 10 ** Math.floor(Math.log10(ideal));
  let km = power;
  for (const step of STEPS) {
    const candidate = step * power;
    if (candidate <= ideal) km = candidate;
  }
  if (10 * power <= ideal) km = 10 * power;
  return { km, px: km * scale };
}

export function updateScaleBar(element, scale) {
  if (!element) return;
  const { km, px } = scaleBarMeasure(scale);
  element.hidden = !(km > 0);
  if (!(km > 0)) return;
  element.style.setProperty("--scale-width", `${Math.round(px)}px`);
  element.querySelector("span").textContent = tf("scaleKilometres", { value: km.toLocaleString() });
}
