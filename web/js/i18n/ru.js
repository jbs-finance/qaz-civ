// Единственный словарь строк оболочки. Казахский и английский добавляются файлами с теми же ключами.
export const RU = Object.freeze({
  appTitle: "qaz-civ: Казахстан как стратегическая карта",
  appDescription: "Казахстан на гексагональной карте с настоящим рельефом, водой и покровом земли. Все данные из открытых источников.",
  country: "Казахстан",
  nationalYields: "Показатели страны",
  searchPlaceholder: "Поиск регионов",
  searchLabel: "Поиск регионов (/ или Ctrl K)",
  share: "Поделиться видом",
  shareTitle: "Поделиться: скопировать ссылку или скачать изображение",
  help: "Справка по управлению",
  almanac: "Открыть Альманах",
  almanacTitle: "Значения показателей и источники",
  mapLabel: "Гексагональная карта Казахстана",
  details: "Подробности",
  lenses: "Линзы карты",
  chooseLens: "Выбрать линзу",
  legend: "Легенда линзы",
  resources: "Ресурсы на клетках (R)",
  minimap: "Миникарта: нажмите для перехода",
  showMinimap: "Показать миникарту",
  searchResults: "Результаты поиска",
  nationalReport: "Отчёт по стране",
  closeAlmanac: "Закрыть Альманах",
  loading: "Изучаем территорию…",
  loadError: "Не удалось загрузить данные карты",
  region: "Регион",
  terrainShareName: "kazakhstan-terrain",
  terrain: "Рельеф",
  lensesButton: "Линзы",
  allLenses: "Все линзы (L: переключить)",
  turn: "Год",
  noData: "Нет данных",
  pediaTitle: "Альманах",
  pediaAboutTab: "О карте",
  pediaTerrainTab: "Рельеф и покров",
  pediaSourcesTab: "Источники",
  pediaAboutTitle: "О карте",
  pediaAboutText: "Это Казахстан на карте в стиле пошаговой стратегии. В фазе 1 показаны настоящий рельеф, вода, покров земли и административные границы. Все значения происходят из открытых источников.",
  pediaGrid: "Карта использует равновеликую проекцию Albers и сетку {cols}×{rows}. Радиус гекса: {radius} км.",
  pediaMissing: "Города, социально-экономические показатели, линзы и ресурсы добавляются в следующих фазах. Неизвестные значения остаются null.",
  pediaCredit: "Основано на usaciv Андрея Карпатого (karpathy.ai/usaciv), лицензия MIT.",
  pediaTerrainText: "Высота и глубина получены из ETOPO1. Покров земли получен из ESA WorldCover 2021. Каспий считается морем, крупные внутренние водоёмы считаются озёрами.",
  pediaCover: "Покров земли",
  pediaRelief: "Рельеф",
  pediaWater: "Вода",
  pediaHomepage: "страница источника",
  stateFallback: "Регион",
  stateCitiesEmpty: "В данных этого региона нет городов.",
  stateYields: "Показатели: ранг среди регионов",
  stateLiving: "Доходы и жильё",
  stateIndustries: "Ведущие отрасли: где работают люди",
  stateCities: "Крупнейшие города",
  stateData: "Данные",
  stateMissing: "В этой сборке нет статистики региона.",
  stateSource: "Источник",
  stateRanks: "Ранги считаются среди {count} регионов: 1 означает наибольшее значение.",
  cityYields: "Показатели",
  cityLiving: "Доходы и жильё",
  cityIndustries: "Отрасли: где работают люди",
  cityCapital: "Столица страны",
  stateSupport: "Меры поддержки",
  stateSupportValue: "Мер в публичной карте: {value}",
});

export const t = (key) => RU[key] ?? key;
export const tf = (key, values = {}) => t(key).replace(/\{(\w+)\}/g, (_, name) => values[name] ?? `{${name}}`);

export const HELP_RU = Object.freeze({
  title: "Управление", close: "Закрыть справку",
  groups: [
    ["Карта", [["Перетаскивание, стрелки, WASD", "Перемещение"], ["Колесо, +, -", "Масштаб"], ["Двойной щелчок", "Приблизить точку"], ["Миникарта", "Перейти к месту"]]],
    ["Работа", [["Щелчок по суше", "Открыть регион"], ["/ или Ctrl K", "Поиск регионов"], ["L", "Переключить линзу"], ["?", "Открыть эту справку"], ["Esc", "Закрыть окно"]]],
  ],
  foot: "Каждое значение связано с открытым источником. Полный список находится в Альманахе. Адресная строка хранит текущий вид карты.",
});

export function applyDocumentStrings(doc = document) {
  doc.documentElement.lang = "ru";
  doc.title = RU.appTitle;
  const meta = doc.querySelector('meta[name="description"]');
  if (meta) meta.content = RU.appDescription;
  const set = (selector, prop, key) => { const el = doc.querySelector(selector); if (el) el[prop] = RU[key]; };
  set(".brand", "title", "country"); set(".brand-text", "textContent", "country");
  set("#yields", "ariaLabel", "nationalYields"); set("#search-input", "placeholder", "searchPlaceholder");
  set("#search-input", "ariaLabel", "searchLabel"); set("#btn-share", "ariaLabel", "share");
  set("#btn-share", "title", "shareTitle"); set("#btn-help", "ariaLabel", "help"); set("#btn-help", "title", "help");
  set("#btn-pedia", "ariaLabel", "almanac"); set("#btn-pedia", "title", "almanacTitle"); set("#map", "ariaLabel", "mapLabel");
  set("#city-panel", "ariaLabel", "details"); set("#lens-picker", "ariaLabel", "chooseLens"); set("#legend", "ariaLabel", "legend");
  set("#lens-dock", "ariaLabel", "lenses"); set("#btn-res", "ariaLabel", "resources"); set("#btn-res", "title", "resources");
  set("#minimap", "ariaLabel", "minimap"); set("#btn-minimap", "ariaLabel", "showMinimap");
  set("#search-results", "ariaLabel", "searchResults"); set("#yield-report", "ariaLabel", "nationalReport");
  set("#loading", "textContent", "loading");
  doc.querySelectorAll('[aria-label="Almanac"]').forEach((el) => { el.ariaLabel = RU.almanac; });
  doc.querySelectorAll('[aria-label="Close the Almanac"]').forEach((el) => { el.ariaLabel = RU.closeAlmanac; });
}
