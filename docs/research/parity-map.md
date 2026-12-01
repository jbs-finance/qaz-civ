# Карта соответствия файлов эталону usaciv (30.11.2026, Codex read-only)

Проведён статический аудит только чтением. Ничего не изменено. В рабочем дереве до аудита уже были изменения в `pipeline/build/kz_scaffold.py`, `web/js/i18n/ru.js` и `docs/screenshots/w4/`.

Обозначения:

- «один в один» : логика эталона сохранена; локализация, валюты и параметры страны не считаются расхождением.
- «адаптирован» : тот же пользовательский сценарий построен на данных Казахстана.
- `D<n>` : намеренное расхождение со ссылкой на строку решения.
- Действие «нет» означает, что поведение эталона уже сохранено для применимого контракта.

## Pipeline: запуск, core и build

| Эталон | Наш файл / KZ-аналог | Статус | Отличие поведения | Что сделать для возврата поведения эталона на данных КЗ |
|---|---|---|---|---|
| `pipeline/__init__.py` | `pipeline/__init__.py` | один в один | Нет | Нет |
| `pipeline/__main__.py` | `pipeline/__main__.py` | адаптирован | Добавлен `--country`; KZ получает отдельные списки источников и builders | Вынести реестр стран из CLI, сохранив тот же порядок fetch/process/build/check |
| `pipeline/build/__init__.py` | тот же | один в один | Реестр builders расширен, базовая логика прежняя | Нет |
| `pipeline/build/catalog.py` | тот же | адаптирован | Каталог фильтрует источники по `QAZ_CIV_COUNTRY` | Передавать country явно, не через process environment |
| `pipeline/build/cities.py` | тот же; KZ: `kz_scaffold.py`, `kz_places.py` | адаптирован | Ранжирование и привязка к земле переиспользованы; вместо CBSA : населённые пункты | Для полного паритета добавить городские footprint, рост, ВРП, занятость и housing на городской гранулярности |
| `pipeline/build/citizens.py` | тот же; KZ: `kz_citizens.py` | отличается по решению [D56](</Users/bagdatzhaxy/Desktop/Claude/projects/qaz-civ/.worktrees/w4/DECISIONS.md:56>) | KZ validator делегирован; возраст есть по регионам, городские группы оставлены `null` | Нужна лицензированная городская возрастная/образовательная выгрузка БНС и заполнение полного контракта |
| `pipeline/build/counties.py` | тот же; KZ: `kz_scaffold.py` | адаптирован | Counties заменены районами/городскими администрациями, идентификаторы OSM/ArcGIS | Перейти на единый опубликованный КАТО второго уровня и сохранить агрегационные поля эталона |
| `pipeline/build/disasters.py` | тот же; KZ: `kz_disasters.py` | отличается по решению [D7](</Users/bagdatzhaxy/Desktop/Claude/projects/qaz-civ/.worktrees/w4/DECISIONS.md:7>), [D61](</Users/bagdatzhaxy/Desktop/Claude/projects/qaz-civ/.worktrees/w4/DECISIONS.md:61>) | Вместо FEMA/NOAA публикуется явный `available:false` | Получить открытый ряд МЧС по районам, реализовать типы, события и региональные агрегаты |
| `pipeline/build/districts.py` | тот же; KZ: `kz_districts.py`, `kz_specialization.py` | отличается по решению [D32](</Users/bagdatzhaxy/Desktop/Claude/projects/qaz-civ/.worktrees/w4/DECISIONS.md:32>) | Специализация есть по 20 регионам; городские districts оставлены `null` | Нужна занятость по видам деятельности на уровне городов/районов |
| `pipeline/build/growth.py` | тот же; KZ: частично `kz_scaffold.py` | отличается по решению [D28](</Users/bagdatzhaxy/Desktop/Claude/projects/qaz-civ/.worktrees/w4/DECISIONS.md:28>) | Национальный US builder сохранён, но KZ growth не строится | Добавить сопоставимый региональный ряд населения на неизменных границах |
| `pipeline/build/infrastructure.py` | тот же; KZ: `kz_infrastructure.py` | адаптирован | OSM roads/rail, без hubs; добавлена проверка семи железнодорожных коридоров | Добавить лицензированные пассажиропоток аэропортов и грузооборот портов; сохранить классы и graph checks |
| `pipeline/build/lenses.py` | тот же; KZ: `kz_scaffold.py` | адаптирован | Геометрия линз сохранена, показатели и единицы заменены на KZ | Добавить отсутствующие эквиваленты ACS и хранить формулы/веса в том же контракте |
| `pipeline/build/military.py` | тот же; KZ: `kz_territorial.py` | отличается по решению [D6](</Users/bagdatzhaxy/Desktop/Claude/projects/qaz-civ/.worktrees/w4/DECISIONS.md:6>), [D58](</Users/bagdatzhaxy/Desktop/Claude/projects/qaz-civ/.worktrees/w4/DECISIONS.md:58>) | Только публичные OSM-контуры ≥1 км²; нет статуса, tier, персонала, роли | Полный паритет невозможен без отмены решения; технически нужен открытый реестр объектов с типами и статусами |
| `pipeline/build/resources.py` | тот же; KZ: `kz_resources.py` | отличается по решению [D59](</Users/bagdatzhaxy/Desktop/Claude/projects/qaz-civ/.worktrees/w4/DECISIONS.md:59>), [D60](</Users/bagdatzhaxy/Desktop/Claude/projects/qaz-civ/.worktrees/w4/DECISIONS.md:60>) | OSM-мощности, линии, quarry/mine; нет запасов и добычи | Подключить открытые отраслевые наборы мощностей, запасов и добычи с единицами эталона |
| `pipeline/build/states.py` | тот же; KZ: `kz_scaffold.py` | адаптирован | States заменены 20 регионами КАТО; land shares и label anchors переиспользованы | Нет для регионального уровня; отдельно добавить историческую сопоставимость границ |
| `pipeline/build/trade.py` | тот же, но KZ builder отсутствует | отличается по решению [D5](</Users/bagdatzhaxy/Desktop/Claude/projects/qaz-civ/.worktrees/w4/DECISIONS.md:5>) | В KZ trade routes не публикуются | Нужна открытая матрица межрегиональных грузопотоков; затем KZ builder с тем же route/rank контрактом |
| `pipeline/build/wonders.py` | тот же; KZ: `kz_phase4.py` | отличается по решению [D26](</Users/bagdatzhaxy/Desktop/Claude/projects/qaz-civ/.worktrees/w4/DECISIONS.md:26>), [D29](</Users/bagdatzhaxy/Desktop/Claude/projects/qaz-civ/.worktrees/w4/DECISIONS.md:29>) | UNESCO + Байконур; нет посещаемости парков и research-university ранга | Подключить открытые visits и сопоставимый показатель вузов; не переносить внешние координаты |
| `pipeline/build/world.py` | тот же; KZ: `kz_world.py` | отличается по решению [D47](</Users/bagdatzhaxy/Desktop/Claude/projects/qaz-civ/.worktrees/w4/DECISIONS.md:47>), [D49](</Users/bagdatzhaxy/Desktop/Claude/projects/qaz-civ/.worktrees/w4/DECISIONS.md:49>), [D52](</Users/bagdatzhaxy/Desktop/Claude/projects/qaz-civ/.worktrees/w4/DECISIONS.md:52>) | Albers KZ, 12,5 км, векторные озёра, поле соседей 450 км | Ничего: это необходимые параметры страны; возвращать следует только контракт массивов, уже в основном сохранённый |
| `pipeline/build/yields.py` | тот же; KZ: `kz_scaffold.py`, `kz_employment.py` | адаптирован | Workers сохранены; GDP : `million_kzt`, группы по ОКЭД | Добавить документированное соответствие каждой группы эталонной семантике и тест сумм |
| `pipeline/check.py` | тот же | адаптирован | Разрешены Q-id, OSM/ArcGIS geoid, `million_kzt`, ranks по году | Разделить country-specific schema checks, сохранив общую строгость эталона |
| `pipeline/core/__init__.py` | тот же | один в один | Нет | Нет |
| `pipeline/core/fetch.py` | тот же | один в один | Добавлен `reuse_cached`; исходные fetch/cache/manifest semantics не изменены | Нет; добавить тест атомарности hard-link fallback |
| `pipeline/core/geo.py` | тот же | отличается по решению [D14](</Users/bagdatzhaxy/Desktop/Claude/projects/qaz-civ/.worktrees/w4/DECISIONS.md:14>), [D40](</Users/bagdatzhaxy/Desktop/Claude/projects/qaz-civ/.worktrees/w4/DECISIONS.md:40>) | Albers параметризован и параметры публикуются в `world.json` | Нет; это корректный перенос эталонной проекции на КЗ |
| `pipeline/core/hexgrid.py` | тот же | один в один | Нет | Нет |
| `pipeline/core/paths.py` | тот же | один в один | Нет | Нет |
| `pipeline/core/source.py` | тот же | один в один | Добавлен метод повторного использования cache; lifecycle Source прежний | Нет |
| `pipeline/core/store.py` | тот же | один в один | Нет | Нет |
| `pipeline/package.py` | тот же | один в один | Нет | Нет |

## Pipeline: источники

В колонке «наш файл» одноимённый файл означает сохранённый US-режим; после `KZ:` указан фактический источник казахстанской сборки.

| Эталон | Наш файл / KZ-аналог | Статус | Отличие поведения | Что нужно |
|---|---|---|---|---|
| `pipeline/sources/__init__.py` | тот же | один в один | Реестр расширен `kz_*` | Нет |
| `_resource_util.py` | тот же | один в один | Нет | Нет |
| `acs.py` | тот же; KZ: `kz_census2021.py`, `kz_bns_age.py`, `kz_bns_labor.py`, `kz_bns_wages.py`, `kz_bns_housing.py` | отличается по решению [D32](</Users/bagdatzhaxy/Desktop/Claude/projects/qaz-civ/.worktrees/w4/DECISIONS.md:32>), [D56](</Users/bagdatzhaxy/Desktop/Claude/projects/qaz-civ/.worktrees/w4/DECISIONS.md:56>) | ACS breadth заменена несколькими региональными таблицами; городская детализация неполна | Добавить недостающие городские демографию, жильё, образование и занятость |
| `bea_gdp.py` | тот же; KZ: `kz_employment.py` | адаптирован | ВРП БНС вместо BEA GDP; млн ₸ вместо USD | Нет для регионального ВРП; добавить городской разрез |
| `bls_qcew.py` | тот же; KZ: `kz_employment.py` | адаптирован | ОКЭД и региональная занятость вместо county QCEW | Нужен районный/городской ОКЭД для districts |
| `cbsa_delineation.py` | тот же; KZ: `kz_wikidata_cities.py`, `kz_osm_places.py` | отличается по решению [D38](</Users/bagdatzhaxy/Desktop/Claude/projects/qaz-civ/.worktrees/w4/DECISIONS.md:38>) | Населённые пункты : точки OSM/Wikidata, не официальные агломерации | Нужен официальный открытый реестр агломераций и их состав |
| `cdc_places.py` | тот же; KZ: нет | потерян | Нет слоя общественного здоровья и health-показателей | Найти открытый сопоставимый набор Минздрава по регионам/городам |
| `census_boundaries.py` | тот же; KZ: `kz_boundaries.py` | адаптирован | OSM/ArcGIS границы вместо TIGER/Line | Перейти на официальный открытый КАТО geometry, когда доступен |
| `census_gazetteer.py` | тот же; KZ: `kz_osm_places.py` | адаптирован | OSM settlements вместо Census Gazetteer | Добавить официальный справочник координат и населения |
| `dmdc.py` | тот же; KZ: `kz_osm_landuse.py` | отличается по решению [D6](</Users/bagdatzhaxy/Desktop/Claude/projects/qaz-civ/.worktrees/w4/DECISIONS.md:6>) | Нет персонала и типов объектов | Нужен допустимый открытый агрегированный источник либо отмена решения |
| `eia_860m.py` | тот же; KZ: `kz_osm_power.py` | отличается по решению [D59](</Users/bagdatzhaxy/Desktop/Claude/projects/qaz-civ/.worktrees/w4/DECISIONS.md:59>) | Только OSM-объекты с опубликованной мощностью ≥100 МВт | Подключить официальный реестр электростанций с типом топлива и мощностью |
| `eia_coal.py` | тот же; KZ: `kz_osm_landuse.py` | отличается по решению [D60](</Users/bagdatzhaxy/Desktop/Claude/projects/qaz-civ/.worktrees/w4/DECISIONS.md:60>) | Контуры шахт/карьеров без добычи | Нужны лицензированные объёмы добычи |
| `eia_shale_plays.py` | тот же; KZ: нет точного аналога | потерян | Нет геологии shale/oil-gas plays | Подключить открытые геологические полигоны с доказанной лицензией |
| `etopo.py` | тот же; KZ: `kz_etopo.py` | адаптирован | Другая bbox и более плотное семплирование | Нет |
| `faf5.py` | тот же; KZ: нет | отличается по решению [D5](</Users/bagdatzhaxy/Desktop/Claude/projects/qaz-civ/.worktrees/w4/DECISIONS.md:5>) | Freight flows отсутствуют | Нужна межрегиональная OD-матрица |
| `ipeds.py` | тот же; KZ: `kz_bns_higher_education.py` | адаптирован | Число студентов по регионам вместо каталога учреждений | Добавить открытый реестр вузов, координаты и enrollment |
| `mirta.py` | тот же; KZ: `kz_osm_landuse.py` | отличается по решению [D58](</Users/bagdatzhaxy/Desktop/Claude/projects/qaz-civ/.worktrees/w4/DECISIONS.md:58>) | Только публичный landuse | Полный аналог требует иной политики данных |
| `msha_mines.py` | тот же; KZ: `kz_osm_landuse.py` | отличается по решению [D60](</Users/bagdatzhaxy/Desktop/Claude/projects/qaz-civ/.worktrees/w4/DECISIONS.md:60>) | Картографический реестр вместо производственного | Добавить официальный реестр добывающих предприятий |
| `natural_earth.py` | тот же; KZ: `kz_natural_earth.py` | адаптирован | Bbox КЗ, соседи, транспортная графика | Нет |
| `nlcd.py` | тот же; KZ: `kz_worldcover.py` | адаптирован | ESA WorldCover вместо NLCD | Сохранить явную таблицу соответствия классов и тест долей |
| `noaa_billion.py` | тот же; KZ: `kz_emergency.py` | отличается по решению [D7](</Users/bagdatzhaxy/Desktop/Claude/projects/qaz-civ/.worktrees/w4/DECISIONS.md:7>) | Нет рядов ущерба/событий | Нужен открытый событийный набор МЧС |
| `nps.py` | тот же; KZ: `kz_unesco.py` | отличается по решению [D26](</Users/bagdatzhaxy/Desktop/Claude/projects/qaz-civ/.worktrees/w4/DECISIONS.md:26>) | UNESCO заменяет parks catalog | Добавить открытый каталог ООПТ с координатами |
| `nps_visits.py` | тот же; KZ: нет | отличается по решению [D26](</Users/bagdatzhaxy/Desktop/Claude/projects/qaz-civ/.worktrees/w4/DECISIONS.md:26>) | Посещаемость отсутствует | Найти официальный сопоставимый годовой ряд |
| `nrhp_nhl.py` | тот же; KZ: `kz_unesco.py` | адаптирован | Только UNESCO, уже иного охвата | Добавить открытый национальный реестр памятников |
| `nsf_herd.py` | тот же; KZ: `kz_bns_higher_education.py` | отличается по решению [D57](</Users/bagdatzhaxy/Desktop/Claude/projects/qaz-civ/.worktrees/w4/DECISIONS.md:57>) | Студенты не равны R&D expenditure; код это не маскирует | Нужен региональный открытый ряд расходов на исследования |
| `oldcc.py` | тот же; KZ: нет | отличается по решению [D6](</Users/bagdatzhaxy/Desktop/Claude/projects/qaz-civ/.worktrees/w4/DECISIONS.md:6>) | Нет defense-community economics | Политическое решение и открытый агрегат зависимости регионов |
| `openfema.py` | тот же; KZ: `kz_emergency.py` | отличается по решению [D61](</Users/bagdatzhaxy/Desktop/Claude/projects/qaz-civ/.worktrees/w4/DECISIONS.md:61>) | Источник фиксирует 403 и не обходит авторизацию | Получить публичный API/file без ключа или разрешённый ключ |
| `pep.py` | тот же; KZ: `kz_census2021.py` | адаптирован | БНС population вместо PEP | Для growth добавить несколько сопоставимых лет |
| `transport_hubs.py` | тот же; KZ: нет метрик | отличается по решению [D25](</Users/bagdatzhaxy/Desktop/Claude/projects/qaz-civ/.worktrees/w4/DECISIONS.md:25>) | Координаты без трафика не публикуются как hubs | Подключить пассажиропоток и грузооборот |
| `usrc_2020.py` | тот же; KZ: `kz_osm_power.py`, `kz_osm_landuse.py` | адаптирован | Типы ресурсов выводятся из OSM, не из USRC | Вынести стабильный KZ resource catalog и закрепить IDs тестом |

## Web: app, UI и базовые модули

| Эталон | Наш файл | Статус | Отличие поведения | Что нужно |
|---|---|---|---|---|
| `web/js/app/api.js` | тот же | адаптирован | URL/API знают `lang`; toggles могут быть disabled | Нет; disabled нужен для честных пустых слоёв |
| `app/help.js` | тот же | один в один | Текст вынесен в i18n; клавиши и открытие те же | Нет |
| `app/search.js` | тот же | адаптирован | Unicode, казахские/русские/английские aliases, `ё→е` | Добавить keyboard/highlight regression tests эталона |
| `app/share.js` | тот же | отличается по решению [D9](</Users/bagdatzhaxy/Desktop/Claude/projects/qaz-civ/.worktrees/w4/DECISIONS.md:9>), [D23](</Users/bagdatzhaxy/Desktop/Claude/projects/qaz-civ/.worktrees/w4/DECISIONS.md:23>) | Другой URL, подписи, credit и визуальная тема | Нет, кроме проверки полного набора source credits |
| `app/urlstate.js` | тот же | один в один | Добавлен `lang`; отрицательный zoom отклоняется | Нет |
| `camera.js` | тот же | отличается по решению [D36](</Users/bagdatzhaxy/Desktop/Claude/projects/qaz-civ/.worktrees/w4/DECISIONS.md:36>) | Нельзя отдалиться дальше вида всей страны | Отменить решение либо оставить как корректный KZ UX |
| `color.js` | тот же | отличается по решению [D23](</Users/bagdatzhaxy/Desktop/Claude/projects/qaz-civ/.worktrees/w4/DECISIONS.md:23>) | Своя палитра регионов | Нет |
| `format.js` | тот же | адаптирован | Locale RU/EN, тенге, `million_kzt`, безопасные URL | Добавить полное parity-тестирование USD и KZT форматов |
| `hex.js` | тот же | один в один | Нет | Нет |
| `icons.js` | тот же | один в один | Нет | Нет |
| `main.js` | тот же | отличается по решению [D36](</Users/bagdatzhaxy/Desktop/Claude/projects/qaz-civ/.worktrees/w4/DECISIONS.md:36>) | i18n, KZ eager data, новые extensions, другой min zoom и координаты городов | Разнести country wiring в конфигурацию; сохранить event/order эталона |
| `terrain.js` | тот же | отличается по решению [D23](</Users/bagdatzhaxy/Desktop/Claude/projects/qaz-civ/.worktrees/w4/DECISIONS.md:23>) | Другая степная/каспийская палитра | Нет |
| `world.js` | тот же | адаптирован | `cityXY` использует истинные `x,y`, projection contract расширен | Нет; это исправляет точечную географию |

### UI

| Эталон | Наш файл | Статус | Отличие поведения | Что нужно |
|---|---|---|---|---|
| `ui/cityPanel.js` | тот же | адаптирован | Городская карточка показывает источник населения и региональные, а не выдуманные городские показатели | После появления городских данных вернуть отдельные housing/jobs/GDP секции эталона |
| `ui/icon.js` | тот же | один в один | Нет | Нет |
| `ui/infoPanel.js` | тот же | адаптирован | ₸, ОКЭД, regional comparisons; убран rent burden | Добавить отсутствующие метрики только при наличии данных; сохранить neutral/missing semantics |
| `ui/lenses.js` | тот же | один в один | i18n и `million_kzt`; picker/legend logic прежняя | Добавить locale-aware `pct`, сейчас формат линзы частично использует `toFixed` |
| `ui/minimap.js` | тот же | один в один | Батчинг заливки по цвету, визуальный результат тот же | Нет |
| `ui/pedia.js` | тот же | переписан | Альманах сокращён: потеряны подробные terrain/relief/resource glyphs, формулы линз, scale/higher-is, полный focus trap и часть ARIA-состояний | Восстановить структуру эталона и заменить только тексты/источники/метрики; сохранить SHA/file provenance и unavailable-раздел |
| `ui/statePanel.js` | тот же | адаптирован | Region/КАТО, меры поддержки, KZ показатели | Добавить tabular source/vintage per metric; вернуть полный ranking context |
| `ui/tooltip.js` | тот же | один в один | i18n и описание линзы; hit behavior прежний | Нет |
| `ui/topbar.js` | тот же | один в один | i18n и честное `нет данных` | Нет |
| `ui/yieldReport.js` | тот же | адаптирован | ВРП в ₸, регионы/города, KZ тексты и advisor labels | Проверить все формулы per-person и убрать оставшиеся US-only fallbacks |
| `web/js/world.js` | тот же | адаптирован | См. выше: истинные координаты городов | Нет |

## Web: render

| Эталон | Наш файл | Статус | Отличие поведения | Что нужно |
|---|---|---|---|---|
| `render/art/city.js` | тот же | отличается по решению [D49](</Users/bagdatzhaxy/Desktop/Claude/projects/qaz-civ/.worktrees/w4/DECISIONS.md:49>) | City visibility зависит от px/km, а не пиксельного радиуса гекса | Нет; это сохраняет географический LOD при сетке 12,5 км |
| `render/art/improvements.js` | тот же | отличается по решению [D49](</Users/bagdatzhaxy/Desktop/Claude/projects/qaz-civ/.worktrees/w4/DECISIONS.md:49>) | Network LOD масштабируется по физическому радиусу | Нет |
| `render/art/lod.js` | тот же | один в один | Нет | Нет |
| `render/art/people.js` | тот же | один в один | Нет | Нет |
| `render/art/sites.js` | тот же | один в один | Нет | Нет |
| `render/art/sprites.js` | тот же | один в один | Нет | Нет |
| `render/art/terrain.js` | тот же | отличается по решению [D49](</Users/bagdatzhaxy/Desktop/Claude/projects/qaz-civ/.worktrees/w4/DECISIONS.md:49>), [D64](</Users/bagdatzhaxy/Desktop/Claude/projects/qaz-civ/.worktrees/w4/DECISIONS.md:64>) | Более ранний glyph LOD; поля занимают долю гекса по `pct.crop` | Нет; добавить visual regression частичных полей |
| `render/art/water.js` | тот же | отличается по решению [D23](</Users/bagdatzhaxy/Desktop/Claude/projects/qaz-civ/.worktrees/w4/DECISIONS.md:23>), [D47](</Users/bagdatzhaxy/Desktop/Claude/projects/qaz-civ/.worktrees/w4/DECISIONS.md:47>) | Каспийская палитра, точные векторные озёра, lake hex edges не сглаживаются | Нет; проверить even-odd holes и clipping |
| `render/banners.js` | тот же | отличается по решению [D37](</Users/bagdatzhaxy/Desktop/Claude/projects/qaz-civ/.worktrees/w4/DECISIONS.md:37>), [D65](</Users/bagdatzhaxy/Desktop/Claude/projects/qaz-civ/.worktrees/w4/DECISIONS.md:65>) | Истинная точка города, callout ≤1,5R, compact/hidden для близких городов | Нет; добавить parity для pinned/focused banner |
| `render/map.js` | тот же | отличается по решению [D37](</Users/bagdatzhaxy/Desktop/Claude/projects/qaz-civ/.worktrees/w4/DECISIONS.md:37>), [D52](</Users/bagdatzhaxy/Desktop/Claude/projects/qaz-civ/.worktrees/w4/DECISIONS.md:52>), [D63](</Users/bagdatzhaxy/Desktop/Claude/projects/qaz-civ/.worktrees/w4/DECISIONS.md:63>) | Батчинг tiles, истинные city XY, соседи и их подписи, общий declutter | Нет; вынести labels в отдельный модуль и покрыть коллизии |
| `render/overlays.js` | тот же | один в один | Нет | Нет |
| `render/snapshot.js` | тот же | отличается по решению [D23](</Users/bagdatzhaxy/Desktop/Claude/projects/qaz-civ/.worktrees/w4/DECISIONS.md:23>) | Добавлена KZ share-card композиция и эмблема | Нет |

## Web: advisors, City View и layers

### Advisors

| Эталон | Наш файл | Статус | Отличие поведения | Что нужно |
|---|---|---|---|---|
| `ext/advisors/core/charts.js` | тот же | один в один | Нет | Нет |
| `core/data.js` | тот же | адаптирован | Отдельная KZ-модель regions/cities/districts; неполные расширения не выдаются за US данные | Декомпозировать US/KZ builders; добавить parity-тест level/highlight/focus |
| `core/emblems.js` | тот же | один в один | Нет | Нет |
| `core/fmt.js` | тот же | один в один | Добавлены KZT/i18n форматы | Нет |
| `core/frame.js` | тот же | один в один | Нет | Нет |
| `core/lenses.js` | тот же | один в один | Локализованные fallback labels | Нет |
| `core/link.js` | тот же | один в один | Нет | Нет |
| `core/scatter.js` | тот же | один в один | Незначительная локализация | Нет |
| `core/table.js` | тот же | один в один | Тексты локализованы, сортировка/таблица прежние | Нет |
| `core/util.js` | тот же | один в один | Нет | Нет |
| `core/view.js` | тот же | один в один | i18n, layout прежний | Нет |
| `ext/advisors/index.js` | тот же | адаптирован | Подключает KZ dashboards и локализованные роли | Добавить capability registry вместо country inference по unit |
| `views/commerce.js` | тот же | один в один | i18n | Нет |
| `views/culture.js` | тот же | один в один | i18n | Нет |
| `views/economy.js` | тот же | один в один | i18n/ВРП | Нет |
| `views/energy.js` | тот же | один в один | Нет | Нет |
| `views/explorer.js` | тот же | адаптирован | Работает с KZ fields/levels и честными отсутствующими значениями | Добавить сохранение table/filter state как в эталоне для всех KZ полей |
| `views/knowledge.js` | тот же | один в один | i18n | Нет |
| `views/land.js` | тот же | один в один | i18n | Нет |
| `views/military.js` | тот же | один в один для US | KZ использует отдельный dashboard; US view сохранён | Не включать US tiers для OSM-полигонов |
| `views/people.js` | тот же | один в один | i18n | Нет |
| `views/prosperity.js` | тот же | один в один | i18n | Нет |

### City View

| Эталон | Наш файл | Статус | Отличие поведения | Что нужно |
|---|---|---|---|---|
| `cityView/bannerFocus.js` | тот же | один в один | Нет | Нет |
| `cityView/charts.js` | тот же | один в один | Нет | Нет |
| `cityView/citizens.js` | тот же | один в один для US | KZ screen использует региональный age branch | После городских данных подключить те же pyramids/lifecycle charts |
| `cityView/districts.js` | тот же | один в один для US | KZ специализация региональная | Нужны city-level districts |
| `cityView/figures.js` | тот же | один в один | Нет | Нет |
| `cityView/fmt.js` | тот же | один в один | Locale-aware formatting | Нет |
| `cityView/index.js` | тот же | адаптирован | Определяет KZ contract, загружает другие данные и тексты | Заменить эвристику явным `country/capabilities` |
| `cityView/mapLayer.js` | тот же | один в один | Нет | Нет |
| `cityView/model.js` | тот же | адаптирован | Добавлен KZ regional context | Разделить city facts и inherited region facts в модели |
| `cityView/screen.js` | тот же | адаптирован | Отдельный KZ экран: региональная экономика, явные пустые education/agents, KZ tabs | По мере появления данных подключить эталонные citizens/district/workforce charts, не удаляя empty states |

### Layers

| Эталон | Наш файл | Статус | Отличие поведения | Что нужно |
|---|---|---|---|---|
| `ext/index.js` | тот же | адаптирован | Добавлен geo extension | Нет |
| `layers/index.js` | тот же | отличается по решению [D5](</Users/bagdatzhaxy/Desktop/Claude/projects/qaz-civ/.worktrees/w4/DECISIONS.md:5>), [D7](</Users/bagdatzhaxy/Desktop/Claude/projects/qaz-civ/.worktrees/w4/DECISIONS.md:7>) | Trade/disasters disabled; power/resources добавлены; hubs пусты | Capability-driven toggles; автоматически включать после появления валидных данных |
| `layers/layers.js` | тот же | адаптирован | Добавлен power-grid renderer и общий label declutter | Вынести power art в отдельный файл; добавить hit/tip для grid objects |
| `layers/model.js` | тот же | адаптирован | Нормализует 3- и 4-польные links, power lines/substations | Валидировать voltage/cell/geometry на границе модели |
| `layers/tips.js` | тот же | отличается по решению [D58](</Users/bagdatzhaxy/Desktop/Claude/projects/qaz-civ/.worktrees/w4/DECISIONS.md:58>) | Military tooltip показывает только площадь и caveat OSM | Нет |

## Web dev и trailer

| Эталон | Наш файл | Статус | Отличие | Что нужно |
|---|---|---|---|---|
| `web/dev/gallery.js` | тот же | один в один | Несколько KZ путей/подписей | Нет |
| `web/dev/trailer/main.js` | тот же | один в один | Нет | Нет |
| `trailer/mp4.js` | тот же | один в один | Нет | Нет |
| `trailer/mp4.test.js` | тот же | один в один | Нет | Нет |
| `trailer/overlays.js` | тот же | один в один | Нет | Нет |
| `trailer/score.js` | тот же | один в один | Нет | Нет |
| `trailer/stage.js` | тот же | один в один | Нет | Нет |
| `trailer/storyboard.js` | тот же | один в один | Нет | Нет |

## Тесты эталона

| Эталон | Наш файл | Статус | Отличие | Что нужно |
|---|---|---|---|---|
| `tests/make_hex_fixture.py` | тот же | один в один | Нет | Нет |
| `test_builder_checks.py` | тот же | один в один | Нет | Нет |
| `test_builders.py` | тот же | один в один | Нет | Нет |
| `test_check.py` | тот же | один в один | Нет | Нет |
| `test_citizens.py` | тот же | один в один | US contract сохранён | Добавить зеркальный KZ contract test |
| `test_city_view.py` | тот же | адаптирован | Добавлена проверка KZ land shares | Добавить DOM/interaction tests KZ screen |
| `test_county_lenses.py` | тот же | один в один | Нет | Добавить районный KZ эквивалент |
| `test_districts.py` | тот же | один в один | US contract сохранён | Добавить tests честных city null |
| `test_fetch.py` | тот же | один в один | Добавлен `reuse_cached` test | Добавить fallback при невозможности hard-link |
| `test_gdp_fill.py` | тот же | один в один | Нет | Добавить GRP scale/regression |
| `test_growth.py` | тот же | один в один | US behavior сохранён | KZ test после появления ряда |
| `test_hexgrid.py` | тот же | один в один | Нет | Нет |
| `test_infrastructure.py` | тот же | адаптирован | Добавлен обязательный KZ rail validation | Добавить отрицательные corridor fixtures |
| `test_military.py` | тот же | один в один для US | KZ покрыт отдельными tests | Нет |
| `test_store.py` | тот же | один в один | Нет | Нет |
| `test_trade.py` | тот же | один в один для US | KZ trade отсутствует | Добавить KZ tests после источника |
| `test_wonders.py` | тот же | один в один для US | KZ UNESCO проверяется отдельно | Добавить transboundary coordinate regression |

## Наши файлы без прямого аналога в эталоне

| Новый файл | Оправдан? | Причина / замечание |
|---|---:|---|
| `pipeline/build/bizlens.py` | да, условно | Новый продукт; честно выдаёт `null`. Оправдан [D46](</Users/bagdatzhaxy/Desktop/Claude/projects/qaz-civ/.worktrees/w4/DECISIONS.md:46>), но не должен входить в обязательный reference parity |
| `pipeline/build/kz_citizens.py` | да | Country adapter для `citizens.json`; нужен из-за иной гранулярности |
| `pipeline/build/kz_disasters.py` | да | Явный unavailable-вариант лучше отсутствующего файла |
| `pipeline/build/kz_districts.py` | да | Защищает от выдачи региональных данных за городские |
| `pipeline/build/kz_infrastructure.py` | да | Существенно иной OSM ingestion и corridor validation |
| `pipeline/build/kz_phase4.py` | нет как долгосрочная граница | Смешивает infrastructure/wonders/resources phase orchestration; после стабилизации разнести по профильным builders |
| `pipeline/build/kz_places.py` | да | Отдельный optional settlement-label contract |
| `pipeline/build/kz_resources.py` | да | OSM power/mining требует собственного parser и правил |
| `pipeline/build/kz_scaffold.py` | нет как долгосрочная граница | Слишком крупный агрегатор states/cities/lenses/counties/nation; следует разрезать |
| `pipeline/build/kz_specialization.py` | да | Отдельный доказуемый контракт ОКЭД/LQ |
| `pipeline/build/kz_territorial.py` | да | Узкий публичный military-landuse контракт |
| `pipeline/build/kz_world.py` | да | Проекция, вода, рельеф и WorldCover страны существенно отличаются |
| `pipeline/build/timeline.py` | да, условно | Новый продукт; оправдан только как явный empty/capability state по [D34](</Users/bagdatzhaxy/Desktop/Claude/projects/qaz-civ/.worktrees/w4/DECISIONS.md:34>) |
| `pipeline/core/country.py` | да | Централизует параметры страны |
| `pipeline/core/geo_validation.py` | да | Нужны KZ географические regression checks |
| `pipeline/core/kz_regions.py` | да | КАТО и legacy aliases : отдельный предметный справочник |
| `pipeline/core/xlsx.py` | да | Dependency-free parser используется несколькими официальными источниками |
| `pipeline/sources/_kz_bns_common.py` | да | Устраняет дублирование BNS fetch/XLSX mechanics |
| `pipeline/sources/kz_bns_age.py` | да | Самостоятельный источник и vintage |
| `kz_bns_higher_education.py` | да | Самостоятельная метрика/период |
| `kz_bns_housing.py` | да | Городская гранулярность и отдельный период |
| `kz_bns_labor.py` | да | Региональный рынок труда |
| `kz_bns_migration.py` | да | Отдельная формула и caveat |
| `kz_bns_wages.py` | да | Отдельный квартал и единица |
| `kz_boundaries.py` | да | KZ geometry adapter |
| `kz_census2021.py` | да | Население регионов/районов и provenance |
| `kz_emergency.py` | да | Фиксирует недоступность без обхода авторизации |
| `kz_employment.py` | да | ВРП/занятость/ОКЭД |
| `kz_etopo.py` | да | Bbox и Caspian bathymetry |
| `kz_macroradar.py` | да | Каталог региональных временных рядов |
| `kz_natural_earth.py` | да | Соседи и физическая география КЗ |
| `kz_osm_landuse.py` | да | Quarry/mine/military extraction |
| `kz_osm_places.py` | да | Shapefile/PBF settlement ingestion |
| `kz_osm_power.py` | да | PBF parser для power objects |
| `kz_support_map.py` | да | Provenance внешней карты поддержки |
| `kz_unesco.py` | да | UNESCO API adapter |
| `kz_wikidata_cities.py` | да | Coordinates and multilingual names only; population comes from BNS |
| `kz_worldcover.py` | да | ESA RGB/WMS decoder |
| `web/js/ext/advisors/views/kazakhstan.js` | да | KZ dashboards не следует смешивать с US views |
| `web/js/ext/bizlens/index.js` | да, условно | Новый продукт; должен оставаться disabled/empty без score |
| `web/js/ext/geo/index.js` | да | Graticule и settlement labels : отдельный extension |
| `web/js/ext/support/index.js` | да | Внешняя карта поддержки и её ограниченный deep-link contract |
| `web/js/ext/timeline/index.js` | да, условно | Оправдан только с честным empty state |
| `web/js/geo.js` | да | Браузерная реализация опубликованного projection contract |
| `web/js/i18n/en.js` | да | Требуется двуязычие [D36](</Users/bagdatzhaxy/Desktop/Claude/projects/qaz-civ/.worktrees/w4/DECISIONS.md:36>) |
| `web/js/i18n/ru.js` | да | Единый словарь интерфейса |
| `web/js/render/declutter.js` | да | Общая детерминированная коллизия labels/banners/plates |
| `tests/test_geo_validation.py` | да | Географические регрессии |
| `tests/test_kazakhstan.py` | да | Базовые KZ contracts |
| `tests/test_kz_bns_mechanics.py` | да | XLSX/единицы/контрольные суммы |
| `tests/test_kz_cities.py` | да | Источники, aliases и city placement |
| `tests/test_kz_infrastructure.py` | да | OSM network/corridors |
| `tests/test_kz_osm_places.py` | да | Собственный SHP/PBF parser |
| `tests/test_kz_phase4.py` | да, временно | Соответствует временной фазовой сборке; позже разнести |
| `tests/test_kz_phase5.py` | да, временно | Лучше переименовать по контрактам, не по фазе |
| `tests/test_kz_regions.py` | да | КАТО/aliases |
| `tests/test_kz_resources.py` | да | Power/mining thresholds |
| `tests/test_labels.py` | да | Declutter и локализованные подписи |
| `tests/test_layer_infrastructure.py` | да | Frontend normalization/render model |
| `tests/test_phase6.py` | да, временно | После стабилизации разделить на timeline/bizlens/support |
| `tests/test_ui_acceptance.py` | да | Сквозная проверка UI contracts |

## Главные разрывы

1. `web/js/ui/pedia.js` : единственный крупный UI-модуль, который именно переписан с потерей функций эталона.
2. Городской уровень данных слабее эталона: demographics, districts, employment, GDP и housing часто являются региональным контекстом или `null`.
3. Полностью отсутствуют KZ-эквиваленты health, freight flows, disaster events/damage, park visits, R&D expenditure и геологических plays.
4. Слои корректно показывают отсутствие trade/disasters/hubs, но capability logic распределена между `main.js`, API и extension.
5. `kz_scaffold.py` и `kz_phase4.py` слишком широки и затрудняют независимое восстановление reference builders.
6. Render в основном не потерял поведение: отличия обусловлены решениями по теме, сетке, истинным координатам, озёрам и соседям.

## План переноса пакетами

Пакеты не пересекаются по файлам. Файлы i18n собраны в одном раннем пакете, чтобы параллельные UI-пакеты не редактировали словари.

| Пакет | Файлы, 3-6 | Результат | Зависимости |
|---|---|---|---|
| P1 : контракты и строки | `web/js/i18n/ru.js`, `web/js/i18n/en.js`, `web/js/format.js`, `pipeline/core/country.py` | Полный словарь для восстановленных функций, единицы и явные capabilities страны | Нет |
| P2 : Альманах | `web/js/ui/pedia.js`, `web/js/app/help.js`, `web/js/app/api.js`, `tests/test_ui_acceptance.py` | Восстановить страницы terrain/lenses/resources/sources, focus trap, ARIA и provenance эталона | P1 |
| P3 : панели региона/города | `web/js/ui/cityPanel.js`, `web/js/ui/statePanel.js`, `web/js/ui/infoPanel.js`, `web/js/ui/yieldReport.js` | Вернуть полные секции и ranking/source context, не подменяя город региональным | P1; данные из P8-P10 |
| P4 : City View | `web/js/ext/cityView/screen.js`, `citizens.js`, `districts.js`, `model.js`, `index.js` | Подключить эталонные charts/tabs к доступным KZ данным и единообразным empty states | P1, P8, P9 |
| P5 : advisors | `web/js/ext/advisors/core/data.js`, `web/js/ext/advisors/index.js`, `web/js/ext/advisors/views/kazakhstan.js`, `web/js/ext/advisors/views/explorer.js` | Явный KZ capability model вместо определения страны по `million_kzt` | P1, P8-P10 |
| P6 : layers | `web/js/ext/layers/index.js`, `layers.js`, `model.js`, `tips.js`, `web/js/app/urlstate.js` | Capability-driven toggles, полноценная модель power/resources и автоматическое включение будущих слоёв | P1, P10 |
| P7 : подписи и баннеры | `web/js/render/banners.js`, `web/js/render/map.js`, `web/js/render/declutter.js`, `web/js/render/art/city.js`, `web/js/world.js` | Закрепить истинные координаты, общий declutter и reference focus/pinned semantics | P1 |
| P8 : регион/город | `pipeline/build/kz_scaffold.py`, `pipeline/build/kz_places.py`, `pipeline/build/states.py`, `pipeline/build/cities.py`, `tests/test_kz_cities.py` | Разделить state/city outputs и приблизить их к reference contracts | P1 |
| P9 : жители и специализация | `pipeline/build/kz_citizens.py`, `pipeline/build/kz_districts.py`, `pipeline/build/kz_specialization.py`, `tests/test_kz_phase5.py`, `tests/test_city_view.py` | Единые regional/city null semantics и данные для City View | P8 |
| P10 : инфраструктура и ресурсы | `pipeline/build/kz_infrastructure.py`, `pipeline/build/kz_resources.py`, `pipeline/build/kz_territorial.py`, `tests/test_kz_infrastructure.py`, `tests/test_kz_resources.py` | Полные layer contracts, validation и provenance | P8 |
| P11 : вода и рельеф | `pipeline/build/kz_world.py`, `pipeline/core/geo_validation.py`, `web/js/render/art/water.js`, `web/js/render/art/terrain.js`, `tests/test_geo_validation.py` | Зафиксировать векторные озёра, relief/field thresholds и visual/data contract | P7 |
| P12 : отсутствующие слои | `pipeline/build/kz_disasters.py`, `pipeline/build/trade.py`, `pipeline/sources/kz_emergency.py`, `pipeline/sources/faf5.py`, `tests/test_trade.py` | Сначала унифицировать unavailable/capability schema; подключать данные без изменения UI | P6 |
| P13 : integration | `pipeline/__main__.py`, `pipeline/build/catalog.py`, `pipeline/check.py`, `web/js/main.js`, `tests/test_check.py`, `tests/test_builder_checks.py` | Явный реестр country builders/capabilities и сквозная проверка | P2-P12 |

Параллельно после P1 можно выполнять P2, P7 и P8. После P8 параллельны P9 и P10; P3-P5 затем могут идти параллельно. P13 : финальная интеграция.
