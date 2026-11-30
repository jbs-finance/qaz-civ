# Сверка с эталоном usaciv (30.11.2026, Codex read-only)

| Файл / пункт | Как у эталона | Как у нас | Откл. | Причина | Что сделать |
|---|---|---|---|---|---|
| Pipeline conventions | Автообнаружение Source/Builder, standard library, offline, checks | Архитектура сохранена; добавлена country-развилка и KZ builders | Нет | : | Обновить US-специфичные формулировки `_world` |
| `world.json` | Grid, owner/county, elevation, water, relief, cover, pct, states/counties/rivers | Полный v2; добавлены projection, lakes, geo_validation; 79×56, 20 регионов, 227 единиц | Нет | Осознанные KZ-решения | Согласовать комментарии `states/counties/fips` с фактической временной семантикой |
| `cities.json` | Один общий ACS vintage; metro/county footprint; сопоставимые ranks/peers; экономические поля | Поселения, не metros; footprint по одному гексу; population vintages 1939-2026; `counties:[]`; все экономические поля null | Да | Нет городских данных + ошибка переноса | Ввести `population_year` как контрактное поле; не ранжировать разные годы; документировать settlement contract |
| `cities.population/source` | Сопоставимое современное значение с общей provenance | 68 городов без `reference_url`, хотя есть `stated_in`; UI заявляет ссылку на первоисточник | Частично | Ошибка переноса | Превращать `stated_in` в кликабельную provenance; не утверждать, что у каждой записи есть direct URL |
| `states.json` | Полная economic shape; `jobs` : отрасли; `land`, `energy`, ranks, labels | Основные totals есть; `jobs` содержит `food/production/science/culture`, то есть yield-группы, не отрасли; energy null | Да | Нет energy; семантика `jobs` : ошибка | Переименовать в `yield_jobs` или построить настоящий industry map |
| `nation.json` | Та же economic shape, industries и yield definitions | `jobs` снова yield-группы; `industries` содержит ключи `A`, `B-F`, `M,P`, `R`, которые не совпадают с ключами `jobs` | Да | Ошибка переноса | Нормализовать отраслевой словарь и отделить ОКЭД-секции от yield buckets |
| `million_kzt` | В KZ-контракт добавлено специально, чтобы не показывать `$` | Browser знает только `usd`; `gdpRow`, отчёт и City View вызывают `$` formatter | Да | Ошибка переноса | Единый formatter по unit; хранить либо млн KZT с явным суффиксом, либо приводить к KZT |
| `lenses.json` | 19 линз, 7 групп, значения per cell, note/caveat, category rules | 7 линз, 2 группы; schema валидна; региональные показатели равномерно размазаны по региону | Частично | Нет данных | Добавить `geography_level`/`value_vintage`; исправить note density, сейчас он ошибочно говорит «по гексам региона», хотя density районная |
| `resources.json` | 21 type, items, state/cbsa, summary national/states | Пустые arrays, summary и дополнительный coverage | Да по паритету; Нет по null-policy | Решение в DECISIONS | Документировать допустимый empty-resource variant |
| `counties.json` | 32 поля; корректные formats (`pct` как 0..1), land shares, `cell`, cbsa, community fields | 23 поля; 16 колонок полностью null; pct-поля объявлены как `int`; land shares отсутствуют; `cell` null у 43 из 227 | Да | Нет данных + ошибка контракта | Исправить formats даже для null-колонок; вычислить land shares из уже имеющихся samples; объяснить 43 отсутствующих cells |
| `counties.fields` | Label/description человекочитаемые и отражают смысл | Для `geoid`, `name`, `state`, `cell` описание «Нет опубликованного машиночитаемого значения», хотя значения заполнены; null demographics имеют source `kz_boundaries` | Да | Ошибка переноса | Задать корректные descriptions/source; для отсутствующего источника использовать `null`/явный reason |
| `places.json` | В KZ-контракте добавлен close-zoom settlement layer | Реализован и наполнен 5361 объектом | Частично | Новый слой | Добавить localized names и общий collision contract |
| `citizens.json` | `figures`, `rows`, `groups`, `rule`, national и cities | Фактический alternative schema: `available:false`, `reason`, `attempts`, 112 null cities; контракт такого union не описывает | Да | Нет данных + ошибка документации | Описать `available:false` variant или выпускать минимально контрактный объект |
| `districts.json` | Catalog, industries, national/cities/counties, district selection rules | `available:false`, пустые catalog/cities, нет `industries` и `year`; regional specialization вынесена в другой файл | Да | Нет городских данных + ошибка документации | Описать empty variant и `specialization.json`; не считать кастомный check заменой контракта |
| `infrastructure.json` | Interstate/major, rail thresholds, hubs, ports/airports schema | Roads/rail есть, но ids и правила KZ отличаются; сам раздел DATA_CONTRACTS остался американским | Частично | Map art адаптирован; документация не перенесена | Переписать классы и thresholds под actual KZ output |
| `trade.json` | Полный eager contract | Файл отсутствует | Да по паритету | Нет данных, решение не записано в DECISIONS | Зафиксировать исключение и оставить UI empty state |
| `military.json` | Installations, ranges, personnel/spending, cities | Файл отсутствует | Да по паритету | Нет данных, решение не записано в DECISIONS | То же |
| `wonders.json` | Rules parks/universities/landmarks, 52 объектов | KZ rules `baikonur` и `unesco_world_heritage`, 6 объектов; контракт по-прежнему описывает США | Частично | Решение + ошибка документации | Добавить KZ rule/kind/metrics schema |
| `disasters.json` | FEMA + NOAA, county/state/national analytics | Файл отсутствует | Да по паритету | Нет данных, решение не записано | Описать исключение и UI empty state |
| `sources.json` | Точные files с URL, retrieved, SHA-256, bytes; Almanac их показывает | JSON содержит 11 источников и 83 файла, но Альманах игнорирует `files[]` | Частично | UI-регрессия | Вернуть таблицу файлов, checksum, дату и размер |
| Browser module boundaries | Core структура и state shape | В основном сохранено; добавлены i18n, geo, timeline, bizlens, support | Нет | : | Документировать новые модули |
| Extension API / loading | Infrastructure, military, wonders, trade eager; citizens/districts/disasters lazy | Код eager-loads infrastructure, wonders, places; military/trade исключены; docs одновременно заявляют оба варианта | Да | Ошибка документации | Сделать единый список loading policy |
| Extension API / advisors | Советники читают counties, military, districts, citizens и связываются с картой | Общий KZ view почти ничего из этого не читает и map linking не реализует | Да | Ошибка переноса | Вернуть предметные adapters поверх существующих advisor modules |
| URL contract | Core `lens/city/state/at`, extension keys | Добавлен `lang`; modes/layers работают; текст всё ещё говорит, что отрицательный zoom допустим | Частично | Решение по min zoom + документация | Добавить `lang`; изменить допустимый диапазон `at.z` |
| `timeline.json` | KZ extension contract | Три метрики есть, все пусты с reason | Нет | Явное решение в DECISIONS | Сохранять empty state |
| `bizlens.json` | 20 регионов, null score при неполных inputs, disclaimer | Соответствует; support заполнен, остальные входы null | Нет | Явное решение в DECISIONS | Без изменений |
| `specialization.json` | В эталонном контракте отсутствует | Отдельный KZ-файл с региональными LQ | Частично | Осознанное расширение, но недокументировано | Добавить отдельный раздел DATA_CONTRACTS |

## Приоритет исправлений

### P0 : смысловые ошибки и сломанные базовые функции

1. Исправить Unicode-поиск по русским и казахским названиям.
2. Реализовать `million_kzt` во всех форматтерах, отчётах, карточках и City View; убрать `$`.
3. Прекратить показывать региональные данные как городские. Допустим отдельный блок «Региональный контекст».
4. Не ранжировать и не сравнивать население городов 1939-2026 как один современный срез; показывать год в баннере и карточке.
5. Исправить семантику `jobs`: сейчас поле контрактно означает отрасли, но содержит четыре yield-группы.
6. Исправить форматы и provenance полей `counties.json`.

### P1 : восстановление механики и глубины эталона

7. Вернуть отдельные предметные советники и исходный Explorer: counties, произвольные колонки, scatter plot, подсветка карты.
8. Восстановить полноценный каркас City View: citizens, districts, economy, workforce, resources, peers, compare : с empty states там, где данных нет.
9. Восстановить полный Альманах: точные файлы, URL, SHA-256, даты, размеры, правила и caveats.
10. Вернуть видимые empty states для Resources, Trade, Military и Disasters, чтобы функции не исчезали молча.
11. Интегрировать OSM-подписи в общий declutter с баннерами, чудесами и региональными надписями.

### P2 : контракты и документация

12. Переписать README по структуре эталона.
13. Документировать alternative schemas `available:false` для citizens/districts/resources.
14. Адаптировать infrastructure/wonders contracts под фактические KZ ids, rules и metrics.
15. Добавить контракты `places.json` collision behavior и `specialization.json`.
16. Синхронизировать документацию eager/lazy loading, `lang` и запрет отрицательного zoom.
17. Зафиксировать в DECISIONS отсутствие trade, military и disasters : сейчас эти исключения не удовлетворяют правилу владельца «отличаться можно только по DECISIONS».

