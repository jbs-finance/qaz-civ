import { getLanguage, t } from "./i18n/ru.js";

const locale = () => getLanguage() === "en" ? "en-US" : "ru-RU";
const localizedDecimal = (value, maximumFractionDigits = 1) => Number(value).toLocaleString(locale(), {
  minimumFractionDigits: 0,
  maximumFractionDigits,
});

export const MISSING_VALUE = "–";

const COMPACT_SCALES = Object.freeze([
  [1e12, "numberTrillion", "T"],
  [1e9, "numberBillion", "B"],
  [1e6, "numberMillion", "M"],
  [1e3, "numberThousand", "K"],
]);

export function compact(n) {
  if (n == null || Number.isNaN(Number(n))) return MISSING_VALUE;
  n = Number(n);
  const a = Math.abs(n);
  const scale = COMPACT_SCALES.find(([divisor]) => a >= divisor);
  if (!scale) return Math.round(n).toLocaleString(locale());
  const [divisor, suffixKey, englishSuffix] = scale;
  const scaled = n / divisor;
  const digits = divisor === 1e12 ? (a >= 1e13 ? 1 : 2) : (a >= divisor * 100 ? 0 : 1);
  const suffix = getLanguage() === "en" ? englishSuffix : t(suffixKey);
  return `${localizedDecimal(scaled, digits)}${getLanguage() === "en" || /^[A-Z]$/.test(suffix) ? "" : " "}${suffix}`;
}

export const money = (n) => (n == null ? MISSING_VALUE : "$" + compact(n));
export const dollars = (n) => (n == null ? MISSING_VALUE : "$" + Math.round(n).toLocaleString("en-US"));
export const int = (n) => (n == null ? MISSING_VALUE : Math.round(n).toLocaleString(locale()));
export const pct = (x, d = 1) => (x == null ? MISSING_VALUE : (x * 100).toLocaleString(locale(), {
  minimumFractionDigits: d,
  maximumFractionDigits: d,
}) + "%");
export function tenge(n, { full = false, perSquareMeter = false } = {}) {
  if (n == null) return MISSING_VALUE;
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
export const millionKzt = (n) => (n == null ? MISSING_VALUE : tenge(n * 1_000_000));
export const millionKztFull = (n) => (n == null ? MISSING_VALUE : tenge(n * 1_000_000, { full: true }));
export const tengePerSquareMeter = (n) => tenge(n, { perSquareMeter: true });
export const people = (n, { full = false } = {}) => {
  if (n == null) return MISSING_VALUE;
  return `${full ? int(n) : compact(n)} ${t("peopleUnit")}`;
};
export const density = (n, { digits = 1 } = {}) => {
  if (n == null) return MISSING_VALUE;
  return `${localizedDecimal(n, digits)} ${t("peoplePerSquareKilometreUnit")}`;
};
export const squareMetres = (n, { digits = 0 } = {}) => {
  if (n == null) return MISSING_VALUE;
  return `${localizedDecimal(n, digits)} ${t("squareMetresUnit")}`;
};
export const squareMeters = squareMetres;

export function unitValue(unit, value, { full = false } = {}) {
  if (unit === "usd") return full ? dollars(value) : money(value);
  if (unit === "million_kzt") return full ? millionKztFull(value) : millionKzt(value);
  if (unit === "kzt" || unit === "tenge") return tenge(value, { full });
  if (["people", "person", "persons"].includes(unit)) return people(value, { full });
  if (["people_per_km2", "people / km²", "people/km²"].includes(unit)) return density(value);
  if (["m2", "m²", "square_metres", "square_meters"].includes(unit)) return squareMetres(value);
  if (unit === "kzt_per_m2" || unit === "tenge_per_m2") return tengePerSquareMeter(value);
  if (unit === "pct" || unit === "percent") return pct(value);
  return compact(value);
}

export function unitPerPerson(unit, value, population, { full = false } = {}) {
  if (value == null || !population) return MISSING_VALUE;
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
  if (n == null) return MISSING_VALUE;
  const suffix = getLanguage() === "en" ? "M" : ` ${t("numberMillion")}`;
  if (n >= 1e7) return `${Math.round(n / 1e6).toLocaleString(locale())}${suffix}`;
  if (n >= 1e6) return `${localizedDecimal(n / 1e6, 1)}${suffix}`;
  const thousands = getLanguage() === "en" ? "K" : ` ${t("numberThousand")}`;
  return `${Math.round(n / 1e3).toLocaleString(locale())}${thousands}`;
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
