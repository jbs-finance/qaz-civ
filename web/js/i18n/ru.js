import { EN, HELP_EN } from "./en.js";

// Русский словарь является исходным списком ключей для всех языков.
export const RU = Object.freeze({
  appTitle: "qaz-civ: Казахстан как стратегическая карта",
  appDescription: "Казахстан на гексагональной карте с настоящим рельефом, водой и покровом земли. Все данные из открытых источников.",
  country: "Казахстан",
  countryRussia: "Россия",
  countryChina: "Китай",
  countryKyrgyzstan: "Кыргызстан",
  countryUzbekistan: "Узбекистан",
  countryTurkmenistan: "Туркменистан",
  countryAzerbaijan: "Азербайджан",
  countryIran: "Иран",
  nationalYields: "Показатели страны",
  searchPlaceholder: "Поиск регионов",
  searchLabel: "Поиск регионов (/ или Ctrl K)",
  share: "Поделиться видом",
  shareButton: "Поделиться",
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
  closeReport: "Закрыть отчёт (Esc)",
  source: "Источник",
  leaderboards: "Рейтинги",
  areas: "Территории",
  ranking: "Рейтинг",
  openAdvisor: "Открыть советника: {name}",
  closeAlmanac: "Закрыть Альманах",
  loading: "Изучаем территорию…",
  loadError: "Не удалось загрузить данные карты",
  region: "Регион",
  kato: "КАТО",
  terrainShareName: "kazakhstan-terrain",
  terrain: "Рельеф",
  lensesButton: "Линзы",
  allLenses: "Все линзы (L: переключить)",
  turn: "Год",
  noData: "Нет данных",
  noDataLower: "нет данных",
  noIndustryData: "Нет данных по отраслям.",
  openReport: "Открыть отчёт",
  reportHint: "Нажмите, чтобы открыть отчёт.",
  population: "Население",
  populationDescription: "Численность жителей.",
  unemployment: "Безработица",
  unemploymentRate: "Уровень безработицы",
  unemploymentDescription: "Доля безработных в рабочей силе.",
  averageSalary: "Средняя зарплата",
  housingPriceSqm: "Цена жилья за м²",
  rent: "Аренда",
  tenge: "₸",
  perMonth: "в месяц",
  rankAmongRegions: "Место среди {count} регионов: {rank}",
  perPerson: "на человека",
  employed: "Занятые",
  advisors: "Советники",
  advisorsTitle: "Советники: анализ данных карты",
  searchShort: "Поиск",
  searchNone: "Ничего не найдено по запросу «{query}»",
  state: "Регион",
  city: "Город",
  resourcesButton: "Ресурсы",
  hideMinimap: "Скрыть миникарту",
  searchShortcut: "Нажмите / или Ctrl K для поиска",
  mapLayers: "Слои карты",
  mapLayersTitle: "Дороги, железные дороги и другие слои карты",
  mapLayersStatus: "Слои карты: включено {on} из {total}",
  chooseLensTitle: "Выберите линзу",
  closeLensPicker: "Закрыть выбор линзы",
  baseMap: "Основная карта",
  other: "Другое",
  lensSuffix: "линза",
  noLens: "без линзы",
  copyLink: "Скопировать ссылку",
  downloadImage: "Скачать изображение",
  linkToView: "Ссылка на этот вид",
  linkCopied: "Ссылка скопирована",
  linkCopiedFull: "Ссылка скопирована в буфер обмена",
  copyThisLink: "Скопируйте эту ссылку:",
  drawingMap: "Рисуем карту…",
  savedFile: "Файл сохранён: {file}",
  imageError: "Не удалось создать изображение в этом браузере.",
  closePanel: "Закрыть панель (Esc)",
  almanacLink: "Альманах ›",
  mapRoads: "Дороги",
  mapRoadsTitle: "Основные дороги OpenStreetMap из выгрузки Geofabrik, лицензия ODbL",
  mapRail: "Железные дороги",
  mapRailTitle: "Железные дороги OpenStreetMap из выгрузки Geofabrik, лицензия ODbL",
  mapHubs: "Порты и аэропорты",
  mapHubsTitle: "Объекты с опубликованным пассажиропотоком или грузооборотом",
  mapMilitary: "Военные объекты",
  mapMilitaryTitle: "Слой недоступен для публикации",
  mapWonders: "Чудеса",
  mapWondersTitle: "Объекты, выбранные по опубликованным правилам",
  mapPlaces: "Населённые пункты",
  mapPlacesTitle: "Точки OSM place: города, посёлки и сёла при приближении",
  mapCoordinates: "Координатная сетка",
  mapCoordinatesTitle: "Параллели и меридианы через один градус",
  coordinateNorth: "{value}° с.ш.",
  coordinateEast: "{value}° в.д.",
  mapTrade: "Торговые маршруты",
  mapTradeTitle: "Нет открытых данных о межрегиональных потоках",
  phase4NoTraffic: "Нет открытых данных о пассажиропотоке или грузообороте",
  phase4NoResources: "Нет данных из подтверждённой лицензированной выгрузки",
  wonderBaikonur: "Байконур",
  wonderLandmark: "Достопримечательность",
  residentsCount: "{value} жителей",
  depthMeters: "глубина {value} м",
  water: "Вода",
  land: "Суша",
  meters: "{value} м",
  outsideMap: "За границей карты",
  moreCount: "ещё {value}",
  openCityHint: "Нажмите, чтобы открыть город",
  openRegionHint: "Нажмите, чтобы открыть регион: {name}",
  regionalProductShort: "ВРП",
  regionalProductPerPerson: "ВРП на человека",
  regionalProductByIndustry: "ВРП по отраслям",
  largestRegionalProduct: "Наибольший ВРП",
  reportStates: "Регионы",
  reportStatesAndCapital: "Регионы и столица",
  reportMapStates: "Регионы на карте",
  reportMapStatesAndCapital: "Регионы и столица на карте",
  reportScopeResidents: "{value} жителей",
  reportScopeMap: "В рейтинге {count} регионов на карте{capital}",
  reportScopeNote: "{map}; {outside} входят в итог по стране, но не в рейтинг.",
  reportCapitalSuffix: " и столица",
  reportAnd: " и ",
  populationSince: " с {year} года",
  populationEstimateSource: "оценка численности населения",
  employedResidentsContext: "{employed} занятых, {share} жителей",
  fastestGrowingAreas: "Самый быстрый рост: {areas}",
  shrinkingAreas: "Сокращение населения: {areas}",
  slowestGrowingAreas: "Самый медленный рост: {areas}",
  regionsLower: "регионы",
  citiesMinimum: "города ({value}+)",
  populationChange: "Изменение населения",
  populationChangeYears: "Изменение населения {from}-{to}",
  largest: "Наибольшие",
  perPersonLabel: "На человека",
  fastestGrowing: "Самый быстрый рост",
  populationChangeHint: "Изменение населения{since}; города от {value} жителей.",
  unemploymentContext: "Примерно 1 из {value} участников рабочей силы не имеет работы",
  rangeFromTo: "{areas}: от {from} до {to}",
  highest: "Наибольшее",
  median: "Медиана",
  lowest: "Наименьшее",
  largeCities: "Крупные города ({value}+)",
  spread: "Разброс",
  citiesOfPeople: "Города от {value} жителей.",
  yearCurrentPrices: "{year} год, текущие цены",
  employedShare: "{share} от {value} занятых",
  perThousandResidents: "{value} на 1000 жителей",
  jobsShare: "{share} всех рабочих мест",
  workersByIndustry: "Занятые по отраслям",
  employedWhereLive: "Занятые жители по месту проживания.",
  mostWorkers: "Больше всего занятых",
  specialisation: "Специализация",
  jobsShareShort: "{share} рабочих мест",
  specialisationHint: "Доля занятых в отрасли «{industry}» относительно доли по стране ({share}); города от {value} жителей.",
  showFewer: "Показать меньше",
  showAllCount: "Показать все: {count}",
  openNamed: "Открыть: {name}",
  relatedMeasure: "Связанный показатель, не этот итог: {measure}{vintage}.",
  relatedMap: "Связанная карта: линза «{name}»",
  lastFewYears: "последние несколько лет",
  countryGrowthComparison: " (Казахстан: {value})",
  populationChangeTooltip: "Изменение населения {period}, {source}: {value}{country}",
  cityGrowthTooltip: "Изменение населения {period}, {source}. По стране: {value}",
  sinceYearLabel: "с {year} года",
  openInCityView: "Открыть {name} в обзоре города",
  advisorPopulationChangeNote: "Изменение населения {years} по одной версии оценок численности, в современных границах. Города от {value} жителей.",
  largestSelection: "Крупнейшие: {names}",
  largestRegionalProductLong: "Наибольший ВРП",
  regionalProductPerPersonLong: "ВРП на человека",
  largestTradition: "Крупнейшая традиция",
  populationChangeStateLens: "Изменение населения {years} по регионам ({source}).",
  populationChangeCityLens: "Изменение населения {years} по городам ({source}). Серые гексы находятся за их пределами.",
  populationChangeDataDescription: "Изменение населения {years} ({source}, одинаковые границы в оба года).",
  largestFreightRoutes: "Крупнейшие грузовые маршруты",
  byMode: "По виду транспорта:",
  largestCommodity: "Главный товар:",
  largestCommodityNote: "среди пяти главных товаров каждой пары зон",
  largestPluralityNote: "«Крупнейшая» группа может быть относительным большинством при небольшой доле жителей. Нажмите, чтобы окрасить карту по традиции.",
  largestMilitaryRanges: "Крупнейшие военные полигоны",
  openLand: "Открытая местность",
  government: "Государственное управление",
  advisorEconomyFarming: "Экономика (сельское хозяйство)",
  advisorEconomyManufacturing: "Экономика (промышленность)",
  advisorEconomyArts: "Экономика (искусство)",
  ports: "Порты",
  airports: "Аэропорты",
  routesOnly: "Только маршруты",
  wonderCounts: "{parks} парков · {universities} университетов · {landmarks} достопримечательностей",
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
  // Фаза 5: City View, советники, Explorer и Альманах Казахстана.
  cityViewOpen: "Открыть обзор города",
  cityViewTitle: "Обзор города: {name}",
  cityViewClose: "Вернуться к карте",
  cityViewPopulation: "Население",
  cityViewAsOf: "Оценка: {year}",
  cityViewRegionLabel: "Регион",
  cityViewRegion: "Регион: {name}",
  cityViewSource: "Источник населения: Wikidata с указанной ссылкой на первоисточник.",
  cityViewCensusEmpty: "Детальный состав жителей по переписи 2021 пока не показан: нет принятой машиночитаемой выгрузки БНС для городов.",
  cityViewSpecializationEmpty: "Отраслевые специализации пока не показаны: нет принятой машиночитаемой выгрузки занятости по отраслям.",
  cityViewMetricsEmpty: "Занятость, ВРП, доходы и жильё для этого города не опубликованы в сопоставимом открытом наборе.",
  advisorLoading: "Загружаем показатели…",
  advisorLoadError: "Не удалось открыть раздел: {error}",
  advisorCouncil: "Совет",
  advisorClose: "Закрыть советников",
  advisorRoleEconomy: "Экономика", advisorRolePeople: "Люди", advisorRoleProsperity: "Благосостояние и жильё",
  advisorRoleKnowledge: "Знания", advisorRoleLand: "Земля", advisorRoleEnergy: "Энергия и ресурсы", advisorRoleExplorer: "Исследователь",
  advisorBlurbEconomy: "Региональные показатели MacroRadar и покрытие данных.", advisorBlurbPeople: "Население регионов и городов с датой наблюдения.",
  advisorBlurbProsperity: "Зарплата, безработица и жильё только при наличии ряда.", advisorBlurbKnowledge: "Образование и научные показатели из подтверждённых публикаций.",
  advisorBlurbLand: "Покров территории и административные единицы.", advisorBlurbEnergy: "Ресурсы и инфраструктура с опубликованными источниками.",
  advisorBlurbExplorer: "Таблица регионов, районов и городов с доступными значениями.",
  advisorCouncilText: "Каждый раздел использует только опубликованные данные проекта. Неизвестные показатели не заменяются нулями.",
  advisorEmpty: "Нет опубликованных данных для этого раздела.",
  advisorAvailable: "Доступные показатели", advisorCities: "Города", advisorRegions: "Регионы", advisorDistricts: "Районы",
  advisorPopulationNote: "Население городов: датированные утверждения Wikidata со ссылкой на первоисточник. Региональные показатели: MacroRadar.",
  explorerTitle: "Исследователь данных", explorerText: "Выберите уровень и просмотрите только показатели с опубликованными значениями.",
  explorerLevel: "Уровень", explorerValue: "Показатель", explorerNoNumeric: "Для выбранного уровня нет числовых показателей.",
  explorerNoRows: "Нет строк с опубликованным значением.", explorerTable: "Таблица", explorerChart: "Диаграмма рассеяния",
  pediaMap: "О карте", pediaYields: "Показатели", pediaStates: "Регионы", pediaLenses: "Линзы", pediaResources: "Ресурсы",
  pediaKzAbout: "Казахстан на гексагональной карте в стиле пошаговой стратегии. Все показанные значения имеют открытый источник, дату загрузки и контрольную сумму в разделе «Источники».",
  pediaKzCities: "Города от 10 000 жителей берутся только из датированных утверждений Wikidata с координатой и ссылкой на первоисточник. Это данные населённого пункта, не агломерации.",
  pediaKzMetrics: "ВРП городов, отраслевые специализации, переписной состав жителей и другие непроверенные показатели остаются null до появления пригодной открытой выгрузки.",
  pediaKzLenses: "Линзы окрашивают гексы последним доступным региональным наблюдением MacroRadar. Они не являются рекомендацией.",
  pediaKzResources: "Ресурсы, порты и аэропорты показываются только при наличии подтверждённой открытой статистики. Дороги и железные дороги взяты из OpenStreetMap через выгрузку Geofabrik и доступны по лицензии ODbL.",
  // Альманах: происхождение файлов и явно недоступные темы.
  mapResources: "Ресурсы",
  mapDisasters: "Бедствия",
  mapDisastersTitle: "Нет открытого сопоставимого набора бедствий по районам",
  pediaSourcesIntro: "У каждого использованного файла указаны URL, дата загрузки, SHA 256 и размер. Правила отбора и оговорки приведены ниже.",
  pediaFileUrl: "Файл и URL", pediaRetrieved: "Загружен", pediaSha256: "SHA 256", pediaSize: "Размер",
  pediaRules: "Правила и оговорки", pediaUnavailable: "Нет данных",
  pediaTrade: "Торговые маршруты", pediaMilitary: "Военные объекты", pediaDisasters: "Бедствия",
  pediaTradeReason: "Нет открытых данных о межрегиональных потоках, которые можно публиковать без предположений.",
  pediaMilitaryReason: "Военные объекты исключены из публичной карты по решению проекта.",
  pediaDisastersReason: "Нет открытого сопоставимого набора бедствий по районам Казахстана.",
  pediaResourcesReason: "Нет прямой лицензированной выгрузки объектов с подтверждёнными значениями. Нули не подставляются.",
  // Фаза 6: временные ряды, линза бизнеса и переход к карте поддержки.
  timelineButton: "Время",
  timelineTitle: "Динамика показателей",
  timelineEmpty: "Для сопоставления регионов пока нет полного опубликованного ряда с 2020 года.",
  bizlensButton: "Бизнес",
  bizlensTitle: "Где открывать бизнес",
  bizlensEmpty: "Расчёт не показан: полный набор открытых региональных показателей пока не опубликован.",
  bizlensReady: "Показатели доступны.",
  supportButton: "Меры поддержки",
  supportTitle: "Открыть раздел мер поддержки",
  language: "Язык",
  switchLanguage: "Переключить язык",
  selected: "выбран",
  selectionClosed: "Выбор закрыт.",
  yieldFood: "Еда",
  yieldProduction: "Производство",
  yieldGold: "ВРП",
  yieldScience: "Наука",
  yieldCulture: "Культура",
  shareAtlasSubtitle: "Стратегическая карта реальной экономики",
  shareCredit: "Данные: открытые источники из Альманаха",
  shareTerrain: "Покров земли, рельеф, реки и ресурсы",
  // P0 fidelity: городские значения и региональный контекст.
  cityRegionalContext: "Региональный контекст",
  cityRegionalContextNote: "Показатели ниже относятся ко всему региону, а не к городу.",
  cityPopulationSourceLink: "ссылка на источник населения",
  cityPopulationSourceMissing: "ссылка на источник населения отсутствует",
});

const STORAGE_KEY = "qaz-civ.lang";
const hashLanguage = () => {
  if (typeof location === "undefined") return null;
  const lang = new URLSearchParams(location.hash.replace(/^#/, "")).get("lang");
  return lang === "en" || lang === "ru" ? lang : null;
};
const storedLanguage = () => {
  try { const lang = localStorage.getItem(STORAGE_KEY); return lang === "en" || lang === "ru" ? lang : null; } catch { return null; }
};
let activeLanguage = hashLanguage() || storedLanguage() || "ru";
try { localStorage.setItem(STORAGE_KEY, activeLanguage); } catch { /* storage can be unavailable */ }

export const getLanguage = () => activeLanguage;
export const getStrings = () => activeLanguage === "en" ? EN : RU;
export const t = (key) => getStrings()[key] ?? key;
export const tf = (key, values = {}) => t(key).replace(/\{(\w+)\}/g, (_, name) => values[name] ?? `{${name}}`);

export function setLanguage(lang, { reload = false } = {}) {
  lang = lang === "en" ? "en" : "ru";
  activeLanguage = lang;
  try { localStorage.setItem(STORAGE_KEY, lang); } catch { /* storage can be unavailable */ }
  if (typeof location !== "undefined") {
    const params = new URLSearchParams(location.hash.replace(/^#/, ""));
    if (lang === "en") params.set("lang", "en"); else params.delete("lang");
    const hash = params.toString();
    try { history.replaceState(null, "", location.pathname + location.search + (hash ? `#${hash}` : "")); } catch { /* history can be unavailable */ }
    if (reload) location.reload();
  }
  return lang;
}

export const localizedName = (row, fallback = "") => {
  if (!row) return fallback;
  if (activeLanguage === "en") return row.en || row.name_en || row.names?.en || row.name || fallback;
  return row.ru || row.name || row.name_ru || row.names?.ru || fallback; // name is the display label (Kazakh short region names, owner 30.11.2026)
};

const YIELD_KEYS = Object.freeze({ food: "yieldFood", production: "yieldProduction", gold: "yieldGold", science: "yieldScience", culture: "yieldCulture" });
export const localizedYieldName = (key, fallback = "") => YIELD_KEYS[key] ? t(YIELD_KEYS[key]) : fallback;

export const HELP_RU = Object.freeze({
  title: "Управление", close: "Закрыть справку",
  groups: [
    ["Движение", [["Перетаскивание, стрелки, WASD", "Перемещение по карте"], ["Колесо, +, -", "Приблизить и отдалить"], ["Двойной щелчок", "Приблизить точку"], ["Миникарта", "Щелчок или перетаскивание для перехода"]]],
    ["Исследование", [["Щелчок по городу", "Открыть экран города"], ["Щелчок по суше", "Открыть регион"], ["/ или Ctrl K", "Поиск городов и регионов"], ["L, Shift L", "Следующая и предыдущая линза"], ["Легенда", "Наведите или протяните шкалу, чтобы показать только этот диапазон"], ["R", "Показать или скрыть ресурсы"]]],
    ["Панели", [["?", "Эта справка"], ["Esc", "Закрыть справку, поиск, Альманах, затем панель"]]],
  ],
  foot: "Каждое число связано с открытыми данными: источники в Альманахе. Ссылка в адресной строке открывает этот же вид. Основано на usaciv Андрея Карпатого (karpathy.ai/usaciv), лицензия MIT.",
});

export const getHelpStrings = () => activeLanguage === "en" ? HELP_EN : HELP_RU;

export function applyDocumentStrings(doc = document) {
  const strings = getStrings();
  doc.documentElement.lang = activeLanguage;
  doc.title = strings.appTitle;
  const meta = doc.querySelector('meta[name="description"]');
  if (meta) meta.content = strings.appDescription;
  const set = (selector, prop, key) => { const el = doc.querySelector(selector); if (el) el[prop] = strings[key]; };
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
  doc.querySelectorAll('[aria-label="Almanac"]').forEach((el) => { el.ariaLabel = strings.almanac; });
  doc.querySelectorAll('[aria-label="Close the Almanac"]').forEach((el) => { el.ariaLabel = strings.closeAlmanac; });
}
