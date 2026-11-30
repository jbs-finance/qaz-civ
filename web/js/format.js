import { getLanguage, t } from "./i18n/ru.js";

const locale = () => getLanguage() === "en" ? "en-US" : "ru-RU";
const localizedDecimal = (value, maximumFractionDigits = 1) => Number(value).toLocaleString(locale(), {
  minimumFractionDigits: 0,
  maximumFractionDigits,
});

export function compact(n) {
  if (n == null || Number.isNaN(n)) return "–";
  const a = Math.abs(n);
  if (a >= 1e12) return (n / 1e12).toFixed(a >= 1e13 ? 1 : 2) + "T";
  if (a >= 1e9) return (n / 1e9).toFixed(a >= 1e11 ? 0 : 1) + "B";
  if (a >= 1e6) return (n / 1e6).toFixed(a >= 1e8 ? 0 : 1) + "M";
  if (a >= 1e3) return (n / 1e3).toFixed(a >= 1e5 ? 0 : 1).replace(/\.0$/, "") + "K";
  return String(Math.round(n));
}

export const money = (n) => (n == null ? "–" : "$" + compact(n));
export const dollars = (n) => (n == null ? "–" : "$" + Math.round(n).toLocaleString("en-US"));
export const int = (n) => (n == null ? "–" : Math.round(n).toLocaleString(locale()));
export const pct = (x, d = 1) => (x == null ? "–" : (x * 100).toLocaleString(locale(), {
  minimumFractionDigits: d,
  maximumFractionDigits: d,
}) + "%");
export function tenge(n, { full = false, perSquareMeter = false } = {}) {
  if (n == null) return "–";
  const suffix = perSquareMeter ? t("currencyPerSquareMeter") : "";
  if (full) return `₸${Math.round(n).toLocaleString(locale())}${suffix}`;
  const a = Math.abs(n);
  const en = getLanguage() === "en";
  const scaled = (divisor, suffixKey) => {
    const scaledValue = n / divisor;
    const digits = Math.abs(scaledValue) >= 100 ? 0 : 1;
    return `₸${localizedDecimal(scaledValue, digits)}${en ? "" : " "}${t(suffixKey)}${suffix}`;
  };
  if (a >= 1e12) return scaled(1e12, "currencyTrillion");
  if (a >= 1e9) return scaled(1e9, "currencyBillion");
  if (a >= 1e6) return scaled(1e6, "currencyMillion");
  if (a >= 1e3) return scaled(1e3, "currencyThousand");
  return `₸${Math.round(n).toLocaleString(locale())}${suffix}`;
}
export const millionKzt = (n) => (n == null ? "–" : tenge(n * 1_000_000));
export const millionKztFull = (n) => (n == null ? "–" : tenge(n * 1_000_000, { full: true }));
export const tengePerSquareMeter = (n) => tenge(n, { perSquareMeter: true });

export function unitValue(unit, value, { full = false } = {}) {
  if (unit === "usd") return full ? dollars(value) : money(value);
  if (unit === "million_kzt") return full ? millionKztFull(value) : millionKzt(value);
  return compact(value);
}

export function unitPerPerson(unit, value, population, { full = false } = {}) {
  if (value == null || !population) return "–";
  if (unit === "million_kzt") {
    const perPerson = value * 1_000_000 / population;
    return tenge(perPerson, { full });
  }
  return unitValue(unit, value / population, { full });
}

export function yieldValue(y, v) {
  return unitValue(y.unit, v);
}

export function popShort(n) {
  if (n >= 1e7) return Math.round(n / 1e6) + "M";
  if (n >= 1e6) return (n / 1e6).toFixed(1) + "M";
  return Math.round(n / 1e3) + "K";
}

export const esc = (s) =>
  String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);

export function safeHttpUrl(value) {
  if (typeof value !== "string" || !value.trim()) return null;
  try {
    const url = new URL(value);
    return url.protocol === "http:" || url.protocol === "https:" ? url.href : null;
  } catch {
    return null;
  }
}
