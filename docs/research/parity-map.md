Reading additional input from stdin...
OpenAI Codex v0.167.0
--------
workdir: /Users/bagdatzhaxy/Desktop/Claude/projects/qaz-civ/.worktrees/w4
model: gpt-5.6-sol
provider: openai
approval: never
sandbox: read-only
reasoning effort: medium
reasoning summaries: none
session id: 01a22d83-0a49-70c0-9828-a98f8550bd90
--------
user
Составь карту соответствия эталона и нашей версии, ТОЛЬКО ЧТЕНИЕ. Эталон: upstream/usaciv (pipeline/, web/, tests/). Наша версия: корень (pipeline/, web/, tests/). Для КАЖДОГО файла эталона (Python и JS, без .venv): путь эталона | наш файл (или нет) | статус: «один в один» (логика та же, допустимы i18n и параметры страны), «адаптирован» (то же поведение, источник данных КЗ), «отличается по решению» (ссылка на строку DECISIONS.md), «переписан» (поведение другое без решения), «потерян» (функции нет) | что конкретно отличается в поведении (кратко, по функциям) | что сделать, чтобы вернуть поведение эталона при данных Казахстана. Отдельно наши файлы без аналога в эталоне (новые) с пометкой, оправдан ли новый файл. Особое внимание web/js/ui (панели региона и города, легенда, поиск, справка, Альманах), web/js/render (баннеры, рельеф, подписи, линзы), web/js/ext (советники, cityView, слои), pipeline/build. Итог: markdown-таблица и в конце упорядоченный план переноса пакетами по 3-6 файлов, которые можно делать параллельно без пересечения файлов (укажи зависимости между пакетами). Ничего не меняй.
codex
Сначала зафиксирую состав обоих деревьев и правила репозитория, затем сопоставлю файлы по содержимому, импортам и функциям. Ничего изменять не буду; итог дам как полную Markdown-карту, отдельно отмечу новые файлы и пакеты переноса с зависимостями.
exec
/bin/zsh -lc "pwd && rg --files -g 'AGENTS.md' -g '"'!**/.venv/**'"' -g '"'!**/node_modules/**'"' && git status --short && git rev-parse --verify upstream/usaciv && git ls-tree -r --name-only upstream/usaciv -- pipeline web tests | sed -n '1,240p'" in /Users/bagdatzhaxy/Desktop/Claude/projects/qaz-civ/.worktrees/w4
 exited 1 in 0ms:
/Users/bagdatzhaxy/Desktop/Claude/projects/qaz-civ/.worktrees/w4

exec
/bin/zsh -lc "pwd
rg --files -g 'AGENTS.md' -g '"'!**/.venv/**'"' -g '"'!**/node_modules/**'"' || true
git status --short
git rev-parse --verify upstream/usaciv
git ls-tree -r --name-only upstream/usaciv -- pipeline web tests | sed -n '1,320p'" in /Users/bagdatzhaxy/Desktop/Claude/projects/qaz-civ/.worktrees/w4
 succeeded in 0ms:
/Users/bagdatzhaxy/Desktop/Claude/projects/qaz-civ/.worktrees/w4
git: warning: confstr() failed with code 5: couldn't get path of DARWIN_USER_TEMP_DIR; using /tmp instead
git: error: couldn't create cache file '/tmp/xcrun_db-LJEft8rh' (errno=Operation not permitted)
git: warning: confstr() failed with code 5: couldn't get path of DARWIN_USER_TEMP_DIR; using /tmp instead
git: error: couldn't create cache file '/tmp/xcrun_db-XSOplWiN' (errno=Operation not permitted)
 M pipeline/build/kz_scaffold.py
 M web/js/i18n/ru.js
?? docs/screenshots/w4/
git: warning: confstr() failed with code 5: couldn't get path of DARWIN_USER_TEMP_DIR; using /tmp instead
git: error: couldn't create cache file '/tmp/xcrun_db-uX9AIZvd' (errno=Operation not permitted)
git: warning: confstr() failed with code 5: couldn't get path of DARWIN_USER_TEMP_DIR; using /tmp instead
git: error: couldn't create cache file '/tmp/xcrun_db-MZPoxRfo' (errno=Operation not permitted)
fatal: Needed a single revision
git: warning: confstr() failed with code 5: couldn't get path of DARWIN_USER_TEMP_DIR; using /tmp instead
git: error: couldn't create cache file '/tmp/xcrun_db-xxv5OznN' (errno=Operation not permitted)
git: warning: confstr() failed with code 5: couldn't get path of DARWIN_USER_TEMP_DIR; using /tmp instead
git: error: couldn't create cache file '/tmp/xcrun_db-w3bcJ9Bp' (errno=Operation not permitted)
fatal: Not a valid object name upstream/usaciv

exec
/bin/zsh -lc "find .. -maxdepth 3 -type d -name usaciv -o -path '*/upstream/*' | sed -n '1,120p'
find . -maxdepth 3 -type d | sed -n '1,180p'
git remote -v
git branch -a" in /Users/bagdatzhaxy/Desktop/Claude/projects/qaz-civ/.worktrees/w4
 succeeded in 0ms:
../w4/upstream/usaciv
../w4/upstream/usaciv-source.zip
../w5/upstream/usaciv
../w5/upstream/usaciv-source.zip
.
./pipeline
./pipeline/core
./pipeline/sources
./pipeline/build
./web
./web/css
./web/js
./web/js/ui
./web/js/app
./web/js/ext
./web/js/render
./web/js/i18n
./web/img
./web/us-reference
./web/us-reference/data
./web/dev
./web/dev/trailer
./web/data
./tests
./tests/fixtures
./docs
./docs/research
./docs/screenshots
./docs/screenshots/hex125
./docs/screenshots/wave2
./docs/screenshots/wave3
./docs/screenshots/geo
./docs/screenshots/w4
./docs/screenshots/integ
./docs/screenshots/f0
./docs/screenshots/f7
./docs/screenshots/f1
./.venv
./.venv/bin
./.venv/lib
./.venv/lib/python3.12
./scripts
./data
./data/interim
./data/raw
./data/raw/kz_osm_power
./data/raw/kz_bns_age
./data/raw/kz_macroradar
./data/raw/kz_natural_earth
./data/raw/kz_boundaries
./data/raw/kz_osm_places
./data/raw/kz_support_map
./data/raw/kz_osm_landuse
./data/raw/kz_bns_wages
./data/raw/kz_wikidata_cities
./data/raw/kz_worldcover
./data/raw/kz_bns_labor
./data/raw/kz_emergency
./data/raw/kz_bns_higher_education
./data/raw/kz_census2021
./data/raw/kz_etopo
./data/raw/kz_unesco
./data/raw/kz_employment
./data/raw/kz_bns_housing
./data/raw/kz_bns_migration
./upstream
./upstream/usaciv
./upstream/usaciv/pipeline
./upstream/usaciv/web
./upstream/usaciv/tests
./upstream/usaciv/docs
git: warning: confstr() failed with code 5: couldn't get path of DARWIN_USER_TEMP_DIR; using /tmp instead
git: error: couldn't create cache file '/tmp/xcrun_db-hnWKH0FV' (errno=Operation not permitted)
git: warning: confstr() failed with code 5: couldn't get path of DARWIN_USER_TEMP_DIR; using /tmp instead
git: error: couldn't create cache file '/tmp/xcrun_db-OcNMhSUM' (errno=Operation not permitted)
origin	https://github.com/jbs-finance/qaz-civ.git (fetch)
origin	https://github.com/jbs-finance/qaz-civ.git (push)
git: warning: confstr() failed with code 5: couldn't get path of DARWIN_USER_TEMP_DIR; using /tmp instead
git: error: couldn't create cache file '/tmp/xcrun_db-EgdSRzJ6' (errno=Operation not permitted)
git: warning: confstr() failed with code 5: couldn't get path of DARWIN_USER_TEMP_DIR; using /tmp instead
git: error: couldn't create cache file '/tmp/xcrun_db-ibfhBBdp' (errno=Operation not permitted)
  adv
  alm
  bns
  cv
  data
  docs
  emblem
  f0
  f1
  f23
  f4
  f4-research
  f5
  f6
  geo
  hex125
  integ
  l12
  l3
  labels
+ main
  mech
  mech-research
  names
  p0
  res
  theme
  ui
* w4
+ w5
  wave2
  wave3
  remotes/origin/HEAD -> origin/main
  remotes/origin/data
  remotes/origin/docs
  remotes/origin/f0
  remotes/origin/f1
  remotes/origin/f4-research
  remotes/origin/f5
  remotes/origin/geo
  remotes/origin/hex125
  remotes/origin/integ
  remotes/origin/main
  remotes/origin/mech-research
  remotes/origin/wave2
  remotes/origin/wave3

exec
/bin/zsh -lc "find upstream/usaciv/pipeline upstream/usaciv/web upstream/usaciv/tests -type f \\( -name '*.py' -o -name '*.js' \\) "'! -path '"'*/.venv/*' | sort
printf '\\nCOUNTS\\n'
find upstream/usaciv/pipeline upstream/usaciv/web upstream/usaciv/tests -type f \\( -name '*.py' -o -name '*.js' \\) "'! -path '"'*/.venv/*' | wc -l
find pipeline web tests -type f \\( -name '*.py' -o -name '*.js' \\) "'! -path '"'*/.venv/*' | wc -l
printf '\\nDECISIONS HEADINGS\\n'
rg -n '"'^#{1,4} |DECISION|решен'"' DECISIONS.md | sed -n '1,240p'" in /Users/bagdatzhaxy/Desktop/Claude/projects/qaz-civ/.worktrees/w4
 succeeded in 0ms:
upstream/usaciv/pipeline/__init__.py
upstream/usaciv/pipeline/__main__.py
upstream/usaciv/pipeline/build/__init__.py
upstream/usaciv/pipeline/build/catalog.py
upstream/usaciv/pipeline/build/cities.py
upstream/usaciv/pipeline/build/citizens.py
upstream/usaciv/pipeline/build/counties.py
upstream/usaciv/pipeline/build/disasters.py
upstream/usaciv/pipeline/build/districts.py
upstream/usaciv/pipeline/build/growth.py
upstream/usaciv/pipeline/build/infrastructure.py
upstream/usaciv/pipeline/build/lenses.py
upstream/usaciv/pipeline/build/military.py
upstream/usaciv/pipeline/build/resources.py
upstream/usaciv/pipeline/build/states.py
upstream/usaciv/pipeline/build/trade.py
upstream/usaciv/pipeline/build/wonders.py
upstream/usaciv/pipeline/build/world.py
upstream/usaciv/pipeline/build/yields.py
upstream/usaciv/pipeline/check.py
upstream/usaciv/pipeline/core/__init__.py
upstream/usaciv/pipeline/core/fetch.py
upstream/usaciv/pipeline/core/geo.py
upstream/usaciv/pipeline/core/hexgrid.py
upstream/usaciv/pipeline/core/paths.py
upstream/usaciv/pipeline/core/source.py
upstream/usaciv/pipeline/core/store.py
upstream/usaciv/pipeline/package.py
upstream/usaciv/pipeline/sources/__init__.py
upstream/usaciv/pipeline/sources/_resource_util.py
upstream/usaciv/pipeline/sources/acs.py
upstream/usaciv/pipeline/sources/bea_gdp.py
upstream/usaciv/pipeline/sources/bls_qcew.py
upstream/usaciv/pipeline/sources/cbsa_delineation.py
upstream/usaciv/pipeline/sources/cdc_places.py
upstream/usaciv/pipeline/sources/census_boundaries.py
upstream/usaciv/pipeline/sources/census_gazetteer.py
upstream/usaciv/pipeline/sources/dmdc.py
upstream/usaciv/pipeline/sources/eia_860m.py
upstream/usaciv/pipeline/sources/eia_coal.py
upstream/usaciv/pipeline/sources/eia_shale_plays.py
upstream/usaciv/pipeline/sources/etopo.py
upstream/usaciv/pipeline/sources/faf5.py
upstream/usaciv/pipeline/sources/ipeds.py
upstream/usaciv/pipeline/sources/mirta.py
upstream/usaciv/pipeline/sources/msha_mines.py
upstream/usaciv/pipeline/sources/natural_earth.py
upstream/usaciv/pipeline/sources/nlcd.py
upstream/usaciv/pipeline/sources/noaa_billion.py
upstream/usaciv/pipeline/sources/nps.py
upstream/usaciv/pipeline/sources/nps_visits.py
upstream/usaciv/pipeline/sources/nrhp_nhl.py
upstream/usaciv/pipeline/sources/nsf_herd.py
upstream/usaciv/pipeline/sources/oldcc.py
upstream/usaciv/pipeline/sources/openfema.py
upstream/usaciv/pipeline/sources/pep.py
upstream/usaciv/pipeline/sources/transport_hubs.py
upstream/usaciv/pipeline/sources/usrc_2020.py
upstream/usaciv/tests/make_hex_fixture.py
upstream/usaciv/tests/test_builder_checks.py
upstream/usaciv/tests/test_builders.py
upstream/usaciv/tests/test_check.py
upstream/usaciv/tests/test_citizens.py
upstream/usaciv/tests/test_city_view.py
upstream/usaciv/tests/test_county_lenses.py
upstream/usaciv/tests/test_districts.py
upstream/usaciv/tests/test_fetch.py
upstream/usaciv/tests/test_gdp_fill.py
upstream/usaciv/tests/test_growth.py
upstream/usaciv/tests/test_hexgrid.py
upstream/usaciv/tests/test_infrastructure.py
upstream/usaciv/tests/test_military.py
upstream/usaciv/tests/test_store.py
upstream/usaciv/tests/test_trade.py
upstream/usaciv/tests/test_wonders.py
upstream/usaciv/web/dev/gallery.js
upstream/usaciv/web/dev/trailer/main.js
upstream/usaciv/web/dev/trailer/mp4.js
upstream/usaciv/web/dev/trailer/mp4.test.js
upstream/usaciv/web/dev/trailer/overlays.js
upstream/usaciv/web/dev/trailer/score.js
upstream/usaciv/web/dev/trailer/stage.js
upstream/usaciv/web/dev/trailer/storyboard.js
upstream/usaciv/web/js/app/api.js
upstream/usaciv/web/js/app/help.js
upstream/usaciv/web/js/app/search.js
upstream/usaciv/web/js/app/share.js
upstream/usaciv/web/js/app/urlstate.js
upstream/usaciv/web/js/camera.js
upstream/usaciv/web/js/color.js
upstream/usaciv/web/js/ext/advisors/core/charts.js
upstream/usaciv/web/js/ext/advisors/core/data.js
upstream/usaciv/web/js/ext/advisors/core/emblems.js
upstream/usaciv/web/js/ext/advisors/core/fmt.js
upstream/usaciv/web/js/ext/advisors/core/frame.js
upstream/usaciv/web/js/ext/advisors/core/lenses.js
upstream/usaciv/web/js/ext/advisors/core/link.js
upstream/usaciv/web/js/ext/advisors/core/scatter.js
upstream/usaciv/web/js/ext/advisors/core/table.js
upstream/usaciv/web/js/ext/advisors/core/util.js
upstream/usaciv/web/js/ext/advisors/core/view.js
upstream/usaciv/web/js/ext/advisors/index.js
upstream/usaciv/web/js/ext/advisors/views/commerce.js
upstream/usaciv/web/js/ext/advisors/views/culture.js
upstream/usaciv/web/js/ext/advisors/views/economy.js
upstream/usaciv/web/js/ext/advisors/views/energy.js
upstream/usaciv/web/js/ext/advisors/views/explorer.js
upstream/usaciv/web/js/ext/advisors/views/knowledge.js
upstream/usaciv/web/js/ext/advisors/views/land.js
upstream/usaciv/web/js/ext/advisors/views/military.js
upstream/usaciv/web/js/ext/advisors/views/people.js
upstream/usaciv/web/js/ext/advisors/views/prosperity.js
upstream/usaciv/web/js/ext/cityView/bannerFocus.js
upstream/usaciv/web/js/ext/cityView/charts.js
upstream/usaciv/web/js/ext/cityView/citizens.js
upstream/usaciv/web/js/ext/cityView/districts.js
upstream/usaciv/web/js/ext/cityView/figures.js
upstream/usaciv/web/js/ext/cityView/fmt.js
upstream/usaciv/web/js/ext/cityView/index.js
upstream/usaciv/web/js/ext/cityView/mapLayer.js
upstream/usaciv/web/js/ext/cityView/model.js
upstream/usaciv/web/js/ext/cityView/screen.js
upstream/usaciv/web/js/ext/index.js
upstream/usaciv/web/js/ext/layers/index.js
upstream/usaciv/web/js/ext/layers/layers.js
upstream/usaciv/web/js/ext/layers/model.js
upstream/usaciv/web/js/ext/layers/tips.js
upstream/usaciv/web/js/format.js
upstream/usaciv/web/js/hex.js
upstream/usaciv/web/js/icons.js
upstream/usaciv/web/js/main.js
upstream/usaciv/web/js/render/art/city.js
upstream/usaciv/web/js/render/art/improvements.js
upstream/usaciv/web/js/render/art/lod.js
upstream/usaciv/web/js/render/art/people.js
upstream/usaciv/web/js/render/art/sites.js
upstream/usaciv/web/js/render/art/sprites.js
upstream/usaciv/web/js/render/art/terrain.js
upstream/usaciv/web/js/render/art/water.js
upstream/usaciv/web/js/render/banners.js
upstream/usaciv/web/js/render/map.js
upstream/usaciv/web/js/render/overlays.js
upstream/usaciv/web/js/render/snapshot.js
upstream/usaciv/web/js/terrain.js
upstream/usaciv/web/js/ui/cityPanel.js
upstream/usaciv/web/js/ui/icon.js
upstream/usaciv/web/js/ui/infoPanel.js
upstream/usaciv/web/js/ui/lenses.js
upstream/usaciv/web/js/ui/minimap.js
upstream/usaciv/web/js/ui/pedia.js
upstream/usaciv/web/js/ui/statePanel.js
upstream/usaciv/web/js/ui/tooltip.js
upstream/usaciv/web/js/ui/topbar.js
upstream/usaciv/web/js/ui/yieldReport.js
upstream/usaciv/web/js/world.js

COUNTS
     155
     216

DECISIONS HEADINGS
1:# Решения
3:Формат: дата, решение, причина.
9:- 30.11.2026: отдельный репо `jbs-finance/qaz-civ` по решению владельца; публикация на `jbs.finance/qaz-civ/`.
13:- 30.11.2026: только десктопная версия, мобильная вёрстка и скриншоты 375 и 768 не делаются (решение владельца); проверка и скриншоты на 1280 и шире, это правило сильнее пунктов суперпромпта про 375 и 768.
15:- 30.11.2026: радиус гекса в фазе 1 оставлен 25 км; получено 4 424 гекса, из них 1 662 принадлежат Казахстану, решение о 20 км отложено до замера фазы 4.
23:- 30.11.2026: визуально карта отличается от usaciv: своя палитра (степь, Каспий, горы), шрифты, оформление панелей и баннеров; механика, слои, линзы и глубина анализа остаются как в эталоне (решение владельца). Делается отдельным потоком «тема» после фазы 1, правит только палитру, CSS и шрифты.
31:- 30.11.2026: названия регионов на карте и в карточках без слова «область» (Акмолинская, Ұлытау), решение владельца; полное официальное название остаётся в справочнике КАТО. Города из Wikidata берутся только со ссылкой на источник (P248 или P854): 113 городов.
36:- 30.11.2026: подписи регионов казахскими названиями без «облысы» (Ақтөбе, Батыс Қазақстан, Павлодар); минимальный зум равен виду «вся страна в кадре»; интерфейс на двух языках, русский и английский, с переключателем (решения владельца).
41:- 30.11.2026: открытые данные БНС (stat.gov.kz) брать можно, решение владельца; без обхода 403, капч и авторизации, Taldau по-прежнему через MacroRadar; в SourceInfo.license: «Открытые данные БНС АСПиР РК, использование разрешено владельцем проекта 30.11.2026, ссылка на БНС обязательна».
47:- 30.11.2026: решение о растеризации озёр по центру гекса и порогу 20 процентов заменено после приёмки. Контуры шести озёр Natural Earth 1:10m публикуются в проекции карты с упрощением 0,5 км и рисуются поверх рельефа; водным считается гекс с долей контура не меньше 35 процентов по 1 617 точкам. Узкое озеро может не получить водный гекс, но его настоящий векторный контур остаётся видимым.
49:- 30.11.2026: радиус гекса 12.5 км вместо 25 (решение владельца): у Казахстана при 25 км около 1 660 гексов против около 5 000 у usaciv, агломерации сливались; при 12.5 км около 6 600 гексов, плотность сетки как у эталона.
56:- 30.11.2026: региональная возрастная структура принята из машиночитаемой динамической XLSX таблицы БНС на начало 2026 года. Это заменяет прежнее решение оставить региональный возраст `null`, принятое при наличии только материалов переписи PDF; городской возраст по-прежнему не публикуется.
58:- 30.11.2026: поток res принимает более позднее прямое указание владельца на публичный слой OSM `landuse=military` как узкое исключение из прежнего решения об отсутствии военных объектов. Публикуются только открытый контур, центроид и площадь от 1 км². Назначение, персонал, готовность и оценка важности не публикуются и не выводятся.
63:- 30.11.2026: названия городов и пунктов на карте казахские (Өскемен, Қарағанды, Теміртау, Қостанай), в режиме EN английские (решение владельца).

codex
В эталоне 155 Python/JS-файлов, в нашей версии : 216. В рабочем дереве уже есть пользовательские изменения (`pipeline/build/kz_scaffold.py`, `web/js/i18n/ru.js`, скриншоты); я их только читаю и не затрагиваю. Сейчас строю машинную матрицу: точное совпадение, сходство, набор экспортов/функций и наличие одноимённого файла, после чего вручную проверю все неоднозначные и приоритетные модули.
exec
/bin/zsh -lc "find pipeline web tests -type f \\( -name '*.py' -o -name '*.js' \\) "'! -path '"'*/.venv/*' | sort
printf '\\nDECISIONS FULL\\n'
nl -ba DECISIONS.md" in /Users/bagdatzhaxy/Desktop/Claude/projects/qaz-civ/.worktrees/w4
 succeeded in 0ms:
pipeline/__init__.py
pipeline/__main__.py
pipeline/build/__init__.py
pipeline/build/bizlens.py
pipeline/build/catalog.py
pipeline/build/cities.py
pipeline/build/citizens.py
pipeline/build/counties.py
pipeline/build/disasters.py
pipeline/build/districts.py
pipeline/build/growth.py
pipeline/build/infrastructure.py
pipeline/build/kz_citizens.py
pipeline/build/kz_disasters.py
pipeline/build/kz_districts.py
pipeline/build/kz_infrastructure.py
pipeline/build/kz_phase4.py
pipeline/build/kz_places.py
pipeline/build/kz_resources.py
pipeline/build/kz_scaffold.py
pipeline/build/kz_specialization.py
pipeline/build/kz_territorial.py
pipeline/build/kz_world.py
pipeline/build/lenses.py
pipeline/build/military.py
pipeline/build/resources.py
pipeline/build/states.py
pipeline/build/timeline.py
pipeline/build/trade.py
pipeline/build/wonders.py
pipeline/build/world.py
pipeline/build/yields.py
pipeline/check.py
pipeline/core/__init__.py
pipeline/core/country.py
pipeline/core/fetch.py
pipeline/core/geo.py
pipeline/core/geo_validation.py
pipeline/core/hexgrid.py
pipeline/core/kz_regions.py
pipeline/core/paths.py
pipeline/core/source.py
pipeline/core/store.py
pipeline/core/xlsx.py
pipeline/package.py
pipeline/sources/__init__.py
pipeline/sources/_kz_bns_common.py
pipeline/sources/_resource_util.py
pipeline/sources/acs.py
pipeline/sources/bea_gdp.py
pipeline/sources/bls_qcew.py
pipeline/sources/cbsa_delineation.py
pipeline/sources/cdc_places.py
pipeline/sources/census_boundaries.py
pipeline/sources/census_gazetteer.py
pipeline/sources/dmdc.py
pipeline/sources/eia_860m.py
pipeline/sources/eia_coal.py
pipeline/sources/eia_shale_plays.py
pipeline/sources/etopo.py
pipeline/sources/faf5.py
pipeline/sources/ipeds.py
pipeline/sources/kz_bns_age.py
pipeline/sources/kz_bns_higher_education.py
pipeline/sources/kz_bns_housing.py
pipeline/sources/kz_bns_labor.py
pipeline/sources/kz_bns_migration.py
pipeline/sources/kz_bns_wages.py
pipeline/sources/kz_boundaries.py
pipeline/sources/kz_census2021.py
pipeline/sources/kz_emergency.py
pipeline/sources/kz_employment.py
pipeline/sources/kz_etopo.py
pipeline/sources/kz_macroradar.py
pipeline/sources/kz_natural_earth.py
pipeline/sources/kz_osm_landuse.py
pipeline/sources/kz_osm_places.py
pipeline/sources/kz_osm_power.py
pipeline/sources/kz_support_map.py
pipeline/sources/kz_unesco.py
pipeline/sources/kz_wikidata_cities.py
pipeline/sources/kz_worldcover.py
pipeline/sources/mirta.py
pipeline/sources/msha_mines.py
pipeline/sources/natural_earth.py
pipeline/sources/nlcd.py
pipeline/sources/noaa_billion.py
pipeline/sources/nps.py
pipeline/sources/nps_visits.py
pipeline/sources/nrhp_nhl.py
pipeline/sources/nsf_herd.py
pipeline/sources/oldcc.py
pipeline/sources/openfema.py
pipeline/sources/pep.py
pipeline/sources/transport_hubs.py
pipeline/sources/usrc_2020.py
tests/make_hex_fixture.py
tests/test_builder_checks.py
tests/test_builders.py
tests/test_check.py
tests/test_citizens.py
tests/test_city_view.py
tests/test_county_lenses.py
tests/test_districts.py
tests/test_fetch.py
tests/test_gdp_fill.py
tests/test_geo_validation.py
tests/test_growth.py
tests/test_hexgrid.py
tests/test_infrastructure.py
tests/test_kazakhstan.py
tests/test_kz_bns_mechanics.py
tests/test_kz_cities.py
tests/test_kz_infrastructure.py
tests/test_kz_osm_places.py
tests/test_kz_phase4.py
tests/test_kz_phase5.py
tests/test_kz_regions.py
tests/test_kz_resources.py
tests/test_labels.py
tests/test_layer_infrastructure.py
tests/test_military.py
tests/test_phase6.py
tests/test_store.py
tests/test_trade.py
tests/test_ui_acceptance.py
tests/test_wonders.py
web/dev/gallery.js
web/dev/trailer/main.js
web/dev/trailer/mp4.js
web/dev/trailer/mp4.test.js
web/dev/trailer/overlays.js
web/dev/trailer/score.js
web/dev/trailer/stage.js
web/dev/trailer/storyboard.js
web/js/app/api.js
web/js/app/help.js
web/js/app/search.js
web/js/app/share.js
web/js/app/urlstate.js
web/js/camera.js
web/js/color.js
web/js/ext/advisors/core/charts.js
web/js/ext/advisors/core/data.js
web/js/ext/advisors/core/emblems.js
web/js/ext/advisors/core/fmt.js
web/js/ext/advisors/core/frame.js
web/js/ext/advisors/core/lenses.js
web/js/ext/advisors/core/link.js
web/js/ext/advisors/core/scatter.js
web/js/ext/advisors/core/table.js
web/js/ext/advisors/core/util.js
web/js/ext/advisors/core/view.js
web/js/ext/advisors/index.js
web/js/ext/advisors/views/commerce.js
web/js/ext/advisors/views/culture.js
web/js/ext/advisors/views/economy.js
web/js/ext/advisors/views/energy.js
web/js/ext/advisors/views/explorer.js
web/js/ext/advisors/views/kazakhstan.js
web/js/ext/advisors/views/knowledge.js
web/js/ext/advisors/views/land.js
web/js/ext/advisors/views/military.js
web/js/ext/advisors/views/people.js
web/js/ext/advisors/views/prosperity.js
web/js/ext/bizlens/index.js
web/js/ext/cityView/bannerFocus.js
web/js/ext/cityView/charts.js
web/js/ext/cityView/citizens.js
web/js/ext/cityView/districts.js
web/js/ext/cityView/figures.js
web/js/ext/cityView/fmt.js
web/js/ext/cityView/index.js
web/js/ext/cityView/mapLayer.js
web/js/ext/cityView/model.js
web/js/ext/cityView/screen.js
web/js/ext/geo/index.js
web/js/ext/index.js
web/js/ext/layers/index.js
web/js/ext/layers/layers.js
web/js/ext/layers/model.js
web/js/ext/layers/tips.js
web/js/ext/support/index.js
web/js/ext/timeline/index.js
web/js/format.js
web/js/geo.js
web/js/hex.js
web/js/i18n/en.js
web/js/i18n/ru.js
web/js/icons.js
web/js/main.js
web/js/render/art/city.js
web/js/render/art/improvements.js
web/js/render/art/lod.js
web/js/render/art/people.js
web/js/render/art/sites.js
web/js/render/art/sprites.js
web/js/render/art/terrain.js
web/js/render/art/water.js
web/js/render/banners.js
web/js/render/declutter.js
web/js/render/map.js
web/js/render/overlays.js
web/js/render/snapshot.js
web/js/terrain.js
web/js/ui/cityPanel.js
web/js/ui/icon.js
web/js/ui/infoPanel.js
web/js/ui/lenses.js
web/js/ui/minimap.js
web/js/ui/pedia.js
web/js/ui/statePanel.js
web/js/ui/tooltip.js
web/js/ui/topbar.js
web/js/ui/yieldReport.js
web/js/world.js

DECISIONS FULL
     1	# Решения
     2	
     3	Формат: дата, решение, причина.
     4	
     5	- 30.11.2026: торговые маршруты не публикуются: нет открытых данных о межрегиональных потоках Казахстана, пригодных для публикации без предположений.
     6	- 30.11.2026: прежнее полное исключение военных объектов заменено узким публичным слоем OpenStreetMap. Публикуются только контуры `landuse=military` от 1 км², их центроиды, площадь и регион. Назначение, персонал, готовность и оценка важности не публикуются.
     7	- 30.11.2026: бедствия по районам не публикуются: не найден сопоставимый открытый набор для Казахстана; отсутствие не заменяется нулём.
     8	
     9	- 30.11.2026: отдельный репо `jbs-finance/qaz-civ` по решению владельца; публикация на `jbs.finance/qaz-civ/`.
    10	- 30.11.2026: эталон usaciv хранится в репо как есть (архив и распакованная копия), чтобы работа не зависела от сайта Карпатого.
    11	- 30.11.2026: интерфейс сначала на русском; казахский и английский позже через таблицу строк.
    12	- 30.11.2026: полная пересборка usaciv из первоисточников не выполняется: www2.census.gov отвечает 403, обход запрещён инвариантом 3; эталон принят по поставленным данным (176 тестов OK, check 0 FAIL).
    13	- 30.11.2026: только десктопная версия, мобильная вёрстка и скриншоты 375 и 768 не делаются (решение владельца); проверка и скриншоты на 1280 и шире, это правило сильнее пунктов суперпромпта про 375 и 768.
    14	- 30.11.2026: для Казахстана выбрана проекция Albers с параллелями 43 и 53,5 градуса, lat0 48, lon0 67; поиск по сетке bbox 40,5..55,5 и 46..88 дал максимальное линейное искажение около 0,45 процента и численную площадную погрешность около 0,00014 процента, вариант 44 и 52 давал около 0,73 процента.
    15	- 30.11.2026: радиус гекса в фазе 1 оставлен 25 км; получено 4 424 гекса, из них 1 662 принадлежат Казахстану, решение о 20 км отложено до замера фазы 4.
    16	- 30.11.2026: границы берутся из открытой OSM выгрузки Tolegen Akynzhanov, потому что она содержит все 20 регионов после реформы 2022 года; geoBoundaries с 16 регионами отвергнут как устаревший.
    17	- 30.11.2026: для единиц второго уровня до фазы 2 используется идентификатор объекта источника (`osm-*`, один отсутствующий OSM id заменён опубликованным `arcgis-211`); это не код КАТО и будет заменено единым справочником КАТО в фазе 2.
    18	- 30.11.2026: WorldCover берётся как публичный RGB WMS примерно 1 км на пиксель; это сохраняет стандартную библиотеку Python и даёт 1 617 точек внутри формы гекса без скачивания 10 м тайлов.
    19	- 30.11.2026: необязательные готовые JSON США перенесены в `web/us-reference/data/`, чтобы они не смешивались с Казахстаном; исходный эталон в `upstream/usaciv/` не изменён, американский код сохранён за `--country us`.
    20	- 30.11.2026: крупные озёра растрируются из полигонов Natural Earth 1:10m по центру 25 км гекса; для узкого Капшагайского водохранилища берутся гексы с покрытием контура от 20 процентов. Малый и Большой Арал остаются отдельными контурами, прочие озёра за пределами Казахстана не рисуются точечными гексами.
    21	- 30.11.2026: контуры крупных водоёмов и линии семи рек заменены на OSM из закреплённой выгрузки Geofabrik Kazakhstan, ODbL 1.0, полученной 30.11.2026. Natural Earth v5.1.2 оставлен для соседних стран и транспортной графики, но не используется для берегов Арала и Балхаша: его Арал не отражает актуальное разделение воды. Северный Арал, западный остаток Южного Арала и сезонный восточный остаток показываются отдельными OSM контурами. Западный контур целиком сохраняется над территорией Узбекистана. Для узких частей Балхаша порог водного гекса равен 25 процентам, для остальных водоёмов 35 процентам; видимый вектор не зависит от порога.
    22	- 30.11.2026: WorldCover читается по точной официальной RGB легенде из WMS около 1 км и агрегируется по 1 617 точкам внутри формы гекса. Класс 60 показывается как основной от 20 процентов площади гекса, чтобы значимый открытый грунт не исчезал за преобладающим классом 30 на сетке 25 км; доли классов остаются исходными.
    23	- 30.11.2026: визуально карта отличается от usaciv: своя палитра (степь, Каспий, горы), шрифты, оформление панелей и баннеров; механика, слои, линзы и глубина анализа остаются как в эталоне (решение владельца). Делается отдельным потоком «тема» после фазы 1, правит только палитру, CSS и шрифты.
    24	- 30.11.2026: радиус гекса оставлен 25 км по замеру фазы 4; сетка 20 км увеличивает число гексов Казахстана с 1 660 до 2 604 (на 57 процентов), весь `world.json` с 255 до 338 кБ, но Астана, Алматы и Шымкент всё равно получают по одному гексу из-за размера их границ, поэтому измеримого выигрыша читаемости нет.
    25	- 30.11.2026: транспорт Natural Earth v5.1.2 используется только как графика карты; аэропорты и порты не публикуются без пассажиропотока и грузооборота, ресурсы не публикуются без подтверждённой лицензированной прямой выгрузки, неизвестные значения не заменяются нулями.
    26	- 30.11.2026: Байконур включён как отдельное чудо по правилу проекта; координата и тип `spaceport` берутся из Natural Earth v5.1.2, остальные чудеса остаются без данных до подтверждённой прямой выгрузки ЮНЕСКО или открытой посещаемости национальных парков.
    27	- 30.11.2026: фазы 2-3: исторические идентификаторы публичного каталога MacroRadar нормализуются к двухзначному КАТО: `aqmola→11`, `sko→59`, `vko→63`, `zko→27`, `almaty-obl→19`, `turkestan→61`. КАТО остаётся единственным внутренним ключом региона. Причина: живой каталог ещё содержит алиасы до публикации PR 58 в radars.
    28	- 30.11.2026: фаза 3: города, ВРП, занятость по отраслям, плотность и рост населения остаются `null`. Причина: проверка БНС в `docs/research/sources-f3-f4.md` не подтвердила одновременно лицензию и стабильный машиночитаемый файл; оценки и подстановка нулей запрещены.
    29	- 30.11.2026: UNESCO DataHub `whc001` принят для чудес: API подтверждает CC BY-SA 4.0 и атрибуцию UNESCO. В актуальной выгрузке семь записей с ISO KZ, из них пять имеют опубликованную координату внутри сетки Казахстана и показаны; две трансграничные записи имеют опубликованную опорную точку вне сетки и не переносятся в соседний гекс.
    30	- 30.11.2026: источник городов Wikidata подготовлен как один публичный SPARQL-запрос с нейтральным User-Agent, P1082, P585, P625, P1938/P131 и P248/P854. Ответ `HTTP 429` после проверочного запроса не обходится и не повторяется: до штатного следующего прогона города остаются без данных.
    31	- 30.11.2026: названия регионов на карте и в карточках без слова «область» (Акмолинская, Ұлытау), решение владельца; полное официальное название остаётся в справочнике КАТО. Города из Wikidata берутся только со ссылкой на источник (P248 или P854): 113 городов.
    32	- 30.11.2026: фаза 5: состав жителей по переписи 2021 и отраслевые специализации не публикуются до принятия БНС машиночитаемой выгрузки с подтверждённой лицензией. City View, советники и Explorer показывают реальные города и доступные региональные значения, а отсутствующие разделы подписывают по-русски; ACS и QCEW США для Казахстана не используются.
    33	- 30.11.2026: фаза 6: FinRadar-слой не публикуется. В публичном каталоге MacroRadar доступны только общенациональные агрегаты FinRadar с `geo_id: KZ`, без региона или адреса организации; подстановка регионов запрещена.
    34	- 30.11.2026: фаза 6: временной слайдер и линза «Где открывать бизнес» показывают явное пустое состояние. Публичный каталог на дату сборки не содержит полного сопоставимого регионального ряда зарплаты, жилья и безработицы с 2020 года, а также полного набора аренды и доходов бюджета для всех 20 регионов.
    35	- 30.11.2026: фаза 6: ссылка на карту мер поддержки ведёт в её публичный раздел регионов, но не имитирует выбор региона: проверенный `app.js` не публикует параметр или hash-контракт для карточки конкретного региона. КАТО выбранного региона сохранён в элементе ссылки для будущего документированного deep-link.
    36	- 30.11.2026: подписи регионов казахскими названиями без «облысы» (Ақтөбе, Батыс Қазақстан, Павлодар); минимальный зум равен виду «вся страна в кадре»; интерфейс на двух языках, русский и английский, с переключателем (решения владельца).
    37	- 30.11.2026: `cities.json.cell` хранит содержащий город гекс для данных и владения, но значок и выноска баннера всегда привязаны к истинным проецированным `x, y`; занятый гекс больше не переносит город. Близкие города могут делить гекс, а пластины баннеров разводятся в экранном пространстве с линией к истинной точке.
    38	- 30.11.2026: населённые пункты берутся из официальной свободной выгрузки Geofabrik OpenStreetMap, лицензия ODbL: точки `place=city,town,village` из shapefile, русское имя и метаданные `population` дополняются тегами той же PBF выгрузки собственным декодером стандартной библиотеки. Число без тега `population` не показывается.
    39	- 30.11.2026: Восточный Коунрад сохранён как `locality` по опубликованному OSM контуру `landuse=residential`, way 330457876, потому что OSM не классифицирует его как `place`; категория города или села и население ему не приписываются. Современная подпись Конырат берётся из `name:ru`, прежняя форма Коунрад не подменяет её.
    40	- 30.11.2026: параметры Albers добавлены в публичный `world.json`, чтобы браузер и Python использовали один контракт проекции для координатной сетки и детерминированной калибровки известных точек.
    41	- 30.11.2026: открытые данные БНС (stat.gov.kz) брать можно, решение владельца; без обхода 403, капч и авторизации, Taldau по-прежнему через MacroRadar; в SourceInfo.license: «Открытые данные БНС АСПиР РК, использование разрешено владельцем проекта 30.11.2026, ссылка на БНС обязательна».
    42	- 30.11.2026: население 20 регионов берётся из XLSX БНС на 1 октября 2026 года; районный разрез берётся из официального динамического CSV на начало 2025 года. Более свежий XLSX не содержит районов, поэтому даты не смешиваются и записаны отдельно. Суммы 20 регионов и районных контрольных итогов в точности совпадают с соответствующими итогами страны.
    43	- 30.11.2026: занятость берётся из XLSX БНС за III квартал 2026 года. Группы доходностей определены по ОКЭД: Еда это A; Производство это B..F; Наука это M и P; Культура это R. Коэффициент локализации равен доле группы в занятых региона, делённой на долю той же группы по стране; специализация это максимальный LQ не меньше 1.
    44	- 30.11.2026: выгрузка ВРП БНС объявляет единицу «млн тенге», но числовое поле CSV масштабировано на 10^12; парсер приводит его к опубликованной единице и проверяет правдоподобный диапазон. Контракт доходности расширен единицей `million_kzt`, чтобы тенге не маркировались как доллары.
    45	- 30.11.2026: на странице итогов переписи 2021 для населения, образования и занятости найдены только PDF с ответом HTTP 200 `application/pdf`, а сопоставимые региональные XLSX не найдены. Стандартный пайплайн PDF не разбирает, поэтому возраст, образование и переписная занятость остаются `null`; точные URL и ответы записаны в `citizens.json`.
    46	- 30.11.2026: бизнес-линза не рассчитывается. Для всех 20 регионов нет полного набора зарплаты, аренды, безработицы, мер поддержки и доходов бюджета; частичные входы и причина сохранены, итоговый score равен `null`.
    47	- 30.11.2026: решение о растеризации озёр по центру гекса и порогу 20 процентов заменено после приёмки. Контуры шести озёр Natural Earth 1:10m публикуются в проекции карты с упрощением 0,5 км и рисуются поверх рельефа; водным считается гекс с долей контура не меньше 35 процентов по 1 617 точкам. Узкое озеро может не получить водный гекс, но его настоящий векторный контур остаётся видимым.
    48	- 30.11.2026: лицензия источников БНС по условиям stat.gov.kz/ru/description/: свободное, бесплатное и бессрочное использование в любых целях со ссылкой на источник; в Альманахе текст условий и ссылка.
    49	- 30.11.2026: радиус гекса 12.5 км вместо 25 (решение владельца): у Казахстана при 25 км около 1 660 гексов против около 5 000 у usaciv, агломерации сливались; при 12.5 км около 6 600 гексов, плотность сетки как у эталона.
    50	- 30.11.2026: для сетки радиусом 12,5 км озёра используют единый порог 35 процентов по 397 точкам с шагом 1 км; порог застройки WorldCover снижен до 5 процентов, около 20 км², чтобы фактические агломерации Астаны и Алматы занимали несколько гексов; пороги стандартного отклонения рельефа пересчитаны с 85 и 260 м на 45 и 130 м, абсолютные высотные и береговой порог 200 м сохранены.
    51	- 30.11.2026: для рельефа сетки 12,5 км ETOPO1 берётся с шагом 2 узла, около 3,7 км, вместо шага 5, около 9 км. Причина: одна или две точки на гекс не дают устойчивой дисперсии; пороги 32 и 110 м и высоты вершин публикуются в tables.relief, низкие плоские долины снижаются на один класс.
    52	- 30.11.2026: картографическое поле вокруг Казахстана расширено до 450 км. Это показывает пять сухопутных соседей и Россию, Азербайджан и Иран через Каспий; границы и берега берутся из закреплённого Natural Earth 1:50m v5.1.2, подписи локализуются в ru.js и en.js.
    53	- 30.11.2026: межрегиональная миграция публикуется как зарегистрированные БНС прибытия, выбытия и их сальдо за 2025 год. Сальдо не называется причинной оценкой привлекательности региона; формула, дата и это ограничение показаны в описании линзы.
    54	- 30.11.2026: рынок труда берётся за III квартал 2026 года, а среднемесячная номинальная зарплата имеет собственную дату II квартала 2026 года. Более позднего регионального выпуска зарплаты на дату среза нет, поэтому периоды не приравниваются и не интерполируются.
    55	- 30.11.2026: цены жилья БНС за октябрь 2026 года публикуются только для 20 крупных городов и только в гексе точки города. Показатель равен цене жилья за квадратный метр, не распространяется на область и не называется стоимостью земли.
    56	- 30.11.2026: региональная возрастная структура принята из машиночитаемой динамической XLSX таблицы БНС на начало 2026 года. Это заменяет прежнее решение оставить региональный возраст `null`, принятое при наличии только материалов переписи PDF; городской возраст по-прежнему не публикуется.
    57	- 30.11.2026: число студентов вузов публикуется по 20 регионам на начало 2025/26 учебного года. Контрольная сумма регионов обязана совпадать с опубликованным итогом страны; показатель не трактуется как качество образования или предложение рабочей силы.
    58	- 30.11.2026: поток res принимает более позднее прямое указание владельца на публичный слой OSM `landuse=military` как узкое исключение из прежнего решения об отсутствии военных объектов. Публикуются только открытый контур, центроид и площадь от 1 км². Назначение, персонал, готовность и оценка важности не публикуются и не выводятся.
    59	- 30.11.2026: электростанции OSM включаются только при машиночитаемом `plant:output:electricity` или `generator:output:electricity` от 100 МВт. Линии и подстанции включаются только при опубликованном напряжении от 220 кВ. Пропуски не оцениваются, потоки и баланс сети не моделируются.
    60	- 30.11.2026: добыча OSM показывается как контуры `landuse=quarry` и `industrial=mine` от 1 км² с площадью в км², а точки `man_made=mineshaft` со значением 1 объект. Это картографический реестр OSM, а не оценка запасов, работников или добычи.
    61	- 30.11.2026: набор МЧС `kazakstan_respublikasy_aumagyn5` оставлен явным пустым вариантом. Публичный паспорт обновлён 30.12.2025, но не содержит ссылки на строки или файл, API требует ключ и возвращает 403 без него. Авторизация и обход ограничения не добавляются.
    62	- 30.11.2026: OSM relation 6725906 «Космодром Байконур» исключён только из слоя территориального контроля, потому что тот же объект уже опубликован как чудо по отдельному правилу. Остальные ресурсы и территории проверяются по точным полигонам границы Казахстана, а не переносятся в ближайший гекс через границу.
    63	- 30.11.2026: названия городов и пунктов на карте казахские (Өскемен, Қарағанды, Теміртау, Қостанай), в режиме EN английские (решение владельца).
    64	- 30.11.2026: текстура пашни начинается с `pct.crop` 10 процентов и занимает долю гекса, округлённую до десятых; доминирующий класс `cover` больше не скрывает поливные поля юга. Причина: в Түркістан 45 гексов имеют не менее 30 процентов пашни, но только 15 имели доминирующий класс пашни; в Жамбыл соотношение было 33 и 12.
    65	- 30.11.2026: баннер города при коллизии смещается не дальше 1,5 радиуса гекса. Город ближе 40 км к более населённому скрыт до масштаба 0,96, затем использует компактный баннер до масштаба 2,8. Причина: Теміртау не должен выглядеть равным Қарағанды или получать длинную выноску.
    66	- 30.11.2026: население города выбирается из самого свежего датированного утверждения Wikidata со ссылкой на первоисточник и сверяется с таблицей БНС по городским администрациям на начало 2025 года. При расхождении больше 20 процентов используется БНС, координата остаётся Wikidata. Для Теміртау 296 523 за 2017 год отклоняется от БНС 176 738 на 67,78 процента, поэтому опубликовано значение БНС.

exec
/bin/zsh -lc 'python3 -c $'"'from pathlib import Path\\nfrom difflib import SequenceMatcher\\nimport ast,re\\nU=Path(\"upstream/usaciv\")\\nfiles=sorted(p for root in (\"pipeline\",\"web\",\"tests\") for p in (U/root).rglob(\"*\") if p.suffix in (\".py\",\".js\") and \".venv\" not in p.parts)\\ndef np(s):\\n try:\\n  t=ast.parse(s); return [n.name for n in ast.walk(t) if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))]\\n except: return []\\ndef nj(s):\\n pats=[r\"export\\\\s+(?:async\\\\s+)?function\\\\s+(\\\\w+)\",r\"(?:"'^|'"\\\\n)\\\\s*(?:async\\\\s+)?function\\\\s+(\\\\w+)\",r\"export\\\\s+class\\\\s+(\\\\w+)\",r\"export\\\\s+const\\\\s+(\\\\w+)\\\\s*=\"]\\n return sorted(set(sum((re.findall(p,s) for p in pats),[])))\\nfor up in files:\\n rel=up.relative_to(U); lp=Path(rel); a=up.read_text(errors=\"replace\"); b=lp.read_text(errors=\"replace\") if lp.exists() else \"\"; exact=a==b; ratio=SequenceMatcher(None,a,b,autojunk=False).ratio() if lp.exists() else 0; fa=np(a) if up.suffix==\".py\" else nj(a); fb=np(b) if up.suffix==\".py\" else nj(b); lost=\",\".join(x for x in fa if x not in fb) or \"-\"; added=\",\".join(x for x in fb if x not in fa) or \"-\"; stat=\"EXACT\" if exact else format(ratio,\".3f\"); print(f\"{rel}\\\\t{stat}\\\\t{len(a.splitlines())}/{len(b.splitlines())}\\\\tlost:{lost}\\\\tadd:{added}\")'" in /Users/bagdatzhaxy/Desktop/Claude/projects/qaz-civ/.worktrees/w4
exec
/bin/zsh -lc 'python3 -c $'"'from pathlib import Path\\nfrom difflib import SequenceMatcher\\nimport ast,re\\nU=Path(\"upstream/usaciv\")\\nfiles=sorted(p for root in (\"pipeline\",\"web\",\"tests\") for p in (U/root).rglob(\"*\") if p.suffix in (\".py\",\".js\") and \".venv\" not in p.parts)\\ndef np(s):\\n try:\\n  t=ast.parse(s); return [n.name for n in ast.walk(t) if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))]\\n except: return []\\ndef nj(s):\\n pats=[r\"export\\\\s+(?:async\\\\s+)?function\\\\s+(\\\\w+)\",r\"(?:"'^|'"\\\\n)\\\\s*(?:async\\\\s+)?function\\\\s+(\\\\w+)\",r\"export\\\\s+class\\\\s+(\\\\w+)\",r\"export\\\\s+const\\\\s+(\\\\w+)\\\\s*=\"]\\n return sorted(set(sum((re.findall(p,s) for p in pats),[])))\\nfor up in files:\\n rel=up.relative_to(U); lp=Path(rel); a=up.read_text(errors=\"replace\"); b=lp.read_text(errors=\"replace\") if lp.exists() else \"\"; exact=a==b; ratio=SequenceMatcher(None,a,b).ratio() if lp.exists() else 0; fa=np(a) if up.suffix==\".py\" else nj(a); fb=np(b) if up.suffix==\".py\" else nj(b); lost=\",\".join(x for x in fa if x not in fb) or \"-\"; added=\",\".join(x for x in fb if x not in fa) or \"-\"; stat=\"EXACT\" if exact else format(ratio,\".3f\"); print(f\"{rel}\\\\t{stat}\\\\t{len(a.splitlines())}/{len(b.splitlines())}\\\\tlost:{lost}\\\\tadd:{added}\")'" in /Users/bagdatzhaxy/Desktop/Claude/projects/qaz-civ/.worktrees/w4
 succeeded in 23931ms:
python3: warning: confstr() failed with code 5: couldn't get path of DARWIN_USER_TEMP_DIR; using /tmp instead
python3: error: couldn't create cache file '/tmp/xcrun_db-Hx1bAwQV' (errno=Operation not permitted)
python3: warning: confstr() failed with code 5: couldn't get path of DARWIN_USER_TEMP_DIR; using /tmp instead
python3: error: couldn't create cache file '/tmp/xcrun_db-AXhAYCfc' (errno=Operation not permitted)
pipeline/__init__.py	EXACT	0/0	lost:-	add:-
pipeline/__main__.py	0.923	204/217	lost:-	add:-
pipeline/build/__init__.py	EXACT	58/58	lost:-	add:-
pipeline/build/catalog.py	0.948	35/39	lost:-	add:-
pipeline/build/cities.py	EXACT	339/339	lost:-	add:-
pipeline/build/citizens.py	0.991	329/333	lost:-	add:-
pipeline/build/counties.py	EXACT	213/213	lost:-	add:-
pipeline/build/disasters.py	0.970	208/212	lost:-	add:-
pipeline/build/districts.py	0.998	535/537	lost:-	add:-
pipeline/build/growth.py	EXACT	70/70	lost:-	add:-
pipeline/build/infrastructure.py	0.948	450/483	lost:-	add:-
pipeline/build/lenses.py	EXACT	533/533	lost:-	add:-
pipeline/build/military.py	0.998	691/692	lost:-	add:-
pipeline/build/resources.py	EXACT	525/525	lost:-	add:-
pipeline/build/states.py	EXACT	196/196	lost:-	add:-
pipeline/build/trade.py	EXACT	414/414	lost:-	add:-
pipeline/build/wonders.py	EXACT	397/397	lost:-	add:-
pipeline/build/world.py	EXACT	544/544	lost:-	add:-
pipeline/build/yields.py	EXACT	327/327	lost:-	add:-
pipeline/check.py	0.982	1028/1051	lost:-	add:-
pipeline/core/__init__.py	EXACT	0/0	lost:-	add:-
pipeline/core/fetch.py	0.947	243/268	lost:-	add:reuse_cached
pipeline/core/geo.py	0.984	194/201	lost:-	add:-
pipeline/core/hexgrid.py	EXACT	74/74	lost:-	add:-
pipeline/core/paths.py	EXACT	10/10	lost:-	add:-
pipeline/core/source.py	0.943	74/78	lost:-	add:reuse_cached
pipeline/core/store.py	EXACT	59/59	lost:-	add:-
pipeline/package.py	EXACT	87/87	lost:-	add:-
pipeline/sources/__init__.py	EXACT	34/34	lost:-	add:-
pipeline/sources/_resource_util.py	EXACT	120/120	lost:-	add:-
pipeline/sources/acs.py	EXACT	172/172	lost:-	add:-
pipeline/sources/bea_gdp.py	EXACT	87/87	lost:-	add:-
pipeline/sources/bls_qcew.py	EXACT	202/202	lost:-	add:-
pipeline/sources/cbsa_delineation.py	EXACT	97/97	lost:-	add:-
pipeline/sources/cdc_places.py	EXACT	96/96	lost:-	add:-
pipeline/sources/census_boundaries.py	EXACT	46/46	lost:-	add:-
pipeline/sources/census_gazetteer.py	EXACT	81/81	lost:-	add:-
pipeline/sources/dmdc.py	EXACT	106/106	lost:-	add:-
pipeline/sources/eia_860m.py	EXACT	165/165	lost:-	add:-
pipeline/sources/eia_coal.py	EXACT	64/64	lost:-	add:-
pipeline/sources/eia_shale_plays.py	EXACT	48/48	lost:-	add:-
pipeline/sources/etopo.py	EXACT	48/48	lost:-	add:-
pipeline/sources/faf5.py	EXACT	222/222	lost:-	add:-
pipeline/sources/ipeds.py	EXACT	112/112	lost:-	add:-
pipeline/sources/mirta.py	EXACT	203/203	lost:-	add:-
pipeline/sources/msha_mines.py	EXACT	96/96	lost:-	add:-
pipeline/sources/natural_earth.py	EXACT	125/125	lost:-	add:-
pipeline/sources/nlcd.py	EXACT	86/86	lost:-	add:-
pipeline/sources/noaa_billion.py	EXACT	108/108	lost:-	add:-
pipeline/sources/nps.py	EXACT	82/82	lost:-	add:-
pipeline/sources/nps_visits.py	EXACT	89/89	lost:-	add:-
pipeline/sources/nrhp_nhl.py	EXACT	70/70	lost:-	add:-
pipeline/sources/nsf_herd.py	EXACT	105/105	lost:-	add:-
pipeline/sources/oldcc.py	EXACT	134/134	lost:-	add:-
pipeline/sources/openfema.py	EXACT	169/169	lost:-	add:-
pipeline/sources/pep.py	EXACT	125/125	lost:-	add:-
pipeline/sources/transport_hubs.py	EXACT	235/235	lost:-	add:-
pipeline/sources/usrc_2020.py	EXACT	99/99	lost:-	add:-
tests/make_hex_fixture.py	EXACT	73/73	lost:-	add:-
tests/test_builder_checks.py	EXACT	131/131	lost:-	add:-
tests/test_builders.py	EXACT	179/179	lost:-	add:-
tests/test_check.py	EXACT	308/308	lost:-	add:-
tests/test_citizens.py	EXACT	145/145	lost:-	add:-
tests/test_city_view.py	0.946	98/108	lost:-	add:test_kazakhstan_land_shares_use_county_samples_and_are_fractions
tests/test_county_lenses.py	EXACT	160/160	lost:-	add:-
tests/test_districts.py	EXACT	201/201	lost:-	add:-
tests/test_fetch.py	0.994	275/278	lost:-	add:-
tests/test_gdp_fill.py	EXACT	51/51	lost:-	add:-
tests/test_growth.py	EXACT	165/165	lost:-	add:-
tests/test_hexgrid.py	EXACT	77/77	lost:-	add:-
tests/test_infrastructure.py	0.942	162/176	lost:-	add:test_kazakhstan_requires_rail_validation
tests/test_military.py	EXACT	228/228	lost:-	add:-
tests/test_store.py	EXACT	63/63	lost:-	add:-
tests/test_trade.py	EXACT	150/150	lost:-	add:-
tests/test_wonders.py	EXACT	173/173	lost:-	add:-
web/dev/gallery.js	0.997	708/713	lost:-	add:-
web/dev/trailer/main.js	EXACT	438/438	lost:-	add:-
web/dev/trailer/mp4.js	EXACT	415/415	lost:-	add:-
web/dev/trailer/mp4.test.js	EXACT	125/125	lost:-	add:-
web/dev/trailer/overlays.js	EXACT	571/571	lost:-	add:-
web/dev/trailer/score.js	EXACT	693/693	lost:-	add:-
web/dev/trailer/stage.js	EXACT	146/146	lost:-	add:-
web/dev/trailer/storyboard.js	EXACT	410/410	lost:-	add:-
web/js/app/api.js	0.984	544/545	lost:-	add:-
web/js/app/help.js	0.609	71/50	lost:-	add:-
web/js/app/search.js	0.849	165/190	lost:-	add:cityMatchesQuery,citySearchAliases,matchScore,normalizeSearch
web/js/app/share.js	0.940	294/294	lost:-	add:-
web/js/app/urlstate.js	0.951	91/93	lost:-	add:-
web/js/camera.js	0.994	184/184	lost:-	add:-
web/js/color.js	0.835	46/48	lost:-	add:-
web/js/ext/advisors/core/charts.js	EXACT	294/294	lost:-	add:-
web/js/ext/advisors/core/data.js	0.815	465/616	lost:-	add:buildKazakhstanData,groupOfKz,localizedYieldLabel
web/js/ext/advisors/core/emblems.js	EXACT	88/88	lost:-	add:-
web/js/ext/advisors/core/fmt.js	0.962	89/95	lost:-	add:-
web/js/ext/advisors/core/frame.js	EXACT	99/99	lost:-	add:-
web/js/ext/advisors/core/lenses.js	0.970	117/118	lost:-	add:-
web/js/ext/advisors/core/link.js	EXACT	298/298	lost:-	add:-
web/js/ext/advisors/core/scatter.js	0.993	364/365	lost:-	add:-
web/js/ext/advisors/core/table.js	0.784	195/196	lost:-	add:-
web/js/ext/advisors/core/util.js	EXACT	191/191	lost:-	add:-
web/js/ext/advisors/core/view.js	0.978	169/171	lost:-	add:-
web/js/ext/advisors/index.js	0.887	341/348	lost:-	add:-
web/js/ext/advisors/views/commerce.js	0.995	411/412	lost:-	add:-
web/js/ext/advisors/views/culture.js	0.995	369/370	lost:-	add:-
web/js/ext/advisors/views/economy.js	0.981	221/222	lost:-	add:-
web/js/ext/advisors/views/energy.js	EXACT	247/247	lost:-	add:-
web/js/ext/advisors/views/explorer.js	0.884	425/420	lost:-	add:-
web/js/ext/advisors/views/knowledge.js	0.996	164/165	lost:-	add:-
web/js/ext/advisors/views/land.js	0.998	183/184	lost:-	add:-
web/js/ext/advisors/views/military.js	0.997	388/389	lost:-	add:-
web/js/ext/advisors/views/people.js	0.990	179/180	lost:-	add:-
web/js/ext/advisors/views/prosperity.js	0.974	182/183	lost:-	add:-
web/js/ext/cityView/bannerFocus.js	EXACT	53/53	lost:-	add:-
web/js/ext/cityView/charts.js	EXACT	68/68	lost:-	add:-
web/js/ext/cityView/citizens.js	0.999	276/276	lost:-	add:-
web/js/ext/cityView/districts.js	0.997	206/207	lost:-	add:-
web/js/ext/cityView/figures.js	EXACT	697/697	lost:-	add:-
web/js/ext/cityView/fmt.js	0.926	21/21	lost:-	add:-
web/js/ext/cityView/index.js	0.963	475/480	lost:-	add:-
web/js/ext/cityView/mapLayer.js	EXACT	440/440	lost:-	add:-
web/js/ext/cityView/model.js	0.995	237/238	lost:-	add:-
web/js/ext/cityView/screen.js	0.802	435/572	lost:-	add:kzAge,kzCompare,kzDistricts,kzPeerRows,renderKazakhstan,wireKzTabs
web/js/ext/index.js	0.994	32/32	lost:-	add:-
web/js/ext/layers/index.js	0.622	50/65	lost:-	add:-
web/js/ext/layers/layers.js	0.910	225/251	lost:-	add:-
web/js/ext/layers/model.js	0.938	303/338	lost:-	add:normalizeInfrastructure
web/js/ext/layers/tips.js	0.956	109/118	lost:-	add:-
web/js/format.js	0.472	27/83	lost:-	add:millionKzt,millionKztFull,safeHttpUrl,tenge,tengePerSquareMeter,unitPerPerson,unitValue
web/js/hex.js	EXACT	56/56	lost:-	add:-
web/js/icons.js	EXACT	1352/1352	lost:-	add:-
web/js/main.js	0.968	1279/1327	lost:-	add:-
web/js/render/art/city.js	0.999	1646/1647	lost:-	add:-
web/js/render/art/improvements.js	0.741	746/767	lost:-	add:networkLod
web/js/render/art/lod.js	EXACT	32/32	lost:-	add:-
web/js/render/art/people.js	EXACT	472/472	lost:-	add:-
web/js/render/art/sites.js	EXACT	1317/1317	lost:-	add:-
web/js/render/art/sprites.js	EXACT	137/137	lost:-	add:-
web/js/render/art/terrain.js	0.985	2385/2452	lost:-	add:FIELD_CROP_THRESHOLD,clipLeft,fieldSharePath,fieldShareShape,fieldTextureFraction,polygonArea
web/js/render/art/water.js	0.949	891/938	lost:-	add:drawLakeVectors
web/js/render/banners.js	0.892	676/734	lost:popFloor	add:BANNER_YIELDS_MIN_SCALE,MAX_CALLOUT_HEX_RADII,NEARBY_CITY_KM,bannerCalloutOffsets,bannerLeaderDistance,bannerPopulationFloor,cityBannerTier
web/js/render/map.js	0.881	722/877	lost:-	add:drawNeighbourBoundaries,drawNeighbourLabels,neighbourLabelGeometry
web/js/render/overlays.js	EXACT	153/153	lost:-	add:-
web/js/render/snapshot.js	0.754	73/150	lost:-	add:drawShareEmblem,renderShareCard
web/js/terrain.js	0.622	78/83	lost:-	add:-
web/js/ui/cityPanel.js	0.707	47/53	lost:-	add:-
web/js/ui/icon.js	EXACT	19/19	lost:-	add:-
web/js/ui/infoPanel.js	0.760	173/200	lost:-	add:-
web/js/ui/lenses.js	0.991	468/470	lost:-	add:-
web/js/ui/minimap.js	0.937	60/67	lost:-	add:-
web/js/ui/pedia.js	0.112	175/58	lost:-	add:-
web/js/ui/statePanel.js	0.754	60/62	lost:-	add:-
web/js/ui/tooltip.js	0.929	75/79	lost:-	add:-
web/js/ui/topbar.js	0.954	49/51	lost:-	add:-
web/js/ui/yieldReport.js	0.873	613/627	lost:-	add:-
web/js/world.js	0.988	467/475	lost:-	add:cityXY

exec
/bin/zsh -lc 'for f in pipeline/__main__.py pipeline/build/catalog.py pipeline/build/citizens.py pipeline/build/disasters.py pipeline/build/districts.py pipeline/build/infrastructure.py pipeline/build/military.py pipeline/check.py pipeline/core/fetch.py pipeline/core/geo.py pipeline/core/source.py; do diff -u -U1 "upstream/usaciv/$f" "$f" || true; done' in /Users/bagdatzhaxy/Desktop/Claude/projects/qaz-civ/.worktrees/w4
 succeeded in 0ms:
--- upstream/usaciv/pipeline/__main__.py	2026-11-30 21:34:45
+++ pipeline/__main__.py	2026-11-30 21:34:45
@@ -28,2 +28,3 @@
 import http.server
+import os
 import sys
@@ -176,10 +177,22 @@
     p.add_argument("--port", type=int, default=8765)
+    p.add_argument("--country", choices=["kz", "us"], default="kz", help="country pipeline to run (default: kz)")
     a = p.parse_args(argv)
+    os.environ["QAZ_CIV_COUNTRY"] = a.country
+    kz_sources = ["kz_boundaries", "kz_etopo", "kz_natural_earth", "kz_worldcover", "kz_macroradar", "kz_support_map",
+                  "kz_wikidata_cities", "kz_unesco", "kz_census2021", "kz_employment", "kz_osm_places",
+                  "kz_bns_migration", "kz_bns_labor", "kz_bns_wages", "kz_bns_housing",
+                  "kz_bns_higher_education", "kz_bns_age", "kz_osm_power", "kz_osm_landuse", "kz_emergency"]
+    kz_builders = ["kz_world", "kz_scaffold", "kz_places", "kz_citizens", "kz_specialization", "kz_districts",
+                   "kz_infrastructure", "kz_resources", "kz_territorial", "kz_disasters", "catalog"]
+    default_sources = kz_sources if a.country == "kz" and set(kz_sources) <= set(BY_ID) else [s for s in BY_ID if not s.startswith("kz_")]
+    default_builders = kz_builders if a.country == "kz" and set(kz_builders) <= set(BUILDERS) else [b for b in BUILDERS if not b.startswith("kz_")]
+    source_names = a.names or default_sources
+    builder_names = a.names or default_builders
     fetch.OFFLINE = a.offline
     if a.command == "fetch":
-        cmd_fetch(a.names, a.force)
+        cmd_fetch(source_names, a.force)
     elif a.command == "process":
-        cmd_process(a.names)
+        cmd_process(source_names)
     elif a.command == "build":
-        cmd_build(a.names, a.force, a.deps)
+        cmd_build(builder_names, a.force, a.deps)
     elif a.command == "check":
@@ -187,5 +200,5 @@
     elif a.command == "all":
-        cmd_fetch([], a.force)
-        cmd_process([])
-        cmd_build([], a.force)
+        cmd_fetch(default_sources, a.force)
+        cmd_process(default_sources)
+        cmd_build(default_builders, a.force)
         if cmd_check():  # WARNs are reported but don't fail the run; FAILs do
--- upstream/usaciv/pipeline/build/catalog.py	2026-11-30 21:34:45
+++ pipeline/build/catalog.py	2026-11-30 21:34:45
@@ -6,2 +6,4 @@
 
+import os
+
 from ..core.fetch import read_manifest
@@ -17,3 +19,5 @@
     out = []
-    for s in SOURCES:
+    country = os.environ.get("QAZ_CIV_COUNTRY", "kz")
+    sources = [s for s in SOURCES if (s.id.startswith("kz_")) == (country == "kz")]
+    for s in sources:
         try:
--- upstream/usaciv/pipeline/build/citizens.py	2026-11-30 21:34:45
+++ pipeline/build/citizens.py	2026-11-30 21:34:45
@@ -271,2 +271,6 @@
         return [("FAIL", "citizens.json: top level is not an object")]
+    # Kazakhstan uses a separate, explicit-null contract until BNS publishes
+    # an accepted city-level Census 2021 export.  Its owner validates it.
+    if doc.get("country") == "kz":
+        return [("NOTE", "citizens.json: казахстанский контракт проверяется kz_citizens")]
     for k in ("version", "vintage", "year", "sources", "figures", "groups", "national", "cities"):
--- upstream/usaciv/pipeline/build/disasters.py	2026-11-30 21:34:45
+++ pipeline/build/disasters.py	2026-11-30 21:34:45
@@ -160,2 +160,6 @@
     doc = json.loads(path.read_text())
+    if doc.get("country") == "kz" and doc.get("available") is False:
+        if not doc.get("reason") or doc.get("regions") != {} or doc.get("types") != []:
+            return [("FAIL", "disasters.json: malformed Kazakhstan unavailable variant")]
+        return [("NOTE", f"disasters.json: Kazakhstan unavailable variant: {doc['reason']}")]
     for k in ("version", "vintage", "sources", "fema", "noaa"):
--- upstream/usaciv/pipeline/build/districts.py	2026-11-30 21:34:45
+++ pipeline/build/districts.py	2026-11-30 21:34:45
@@ -449,2 +449,4 @@
         return [("FAIL", "districts.json: top level is not an object")]
+    if doc.get("country") == "kz":
+        return [("NOTE", "districts.json: казахстанский контракт проверяется kz_districts")]
     for k in ("version", "vintage", "year", "sources", "rule", "catalog", "industries", "national", "cities", "counties"):
--- upstream/usaciv/pipeline/build/infrastructure.py	2026-11-30 21:34:45
+++ pipeline/build/infrastructure.py	2026-11-30 21:34:45
@@ -43,2 +43,6 @@
 HUBS = {"L": "Large hub", "M": "Medium hub", "S": "Small hub", "N": "Nonhub primary"}
+KZ_RAIL_CORRIDORS = {
+    "Караганда, Балхаш, Мойынты, Шу, Алматы", "Алматы, Достык", "Алматы, Хоргос",
+    "Жезказган, Бейнеу", "Шалкар, Макат", "Астана, Петропавловск", "Павлодар, Экибастуз",
+}
 
@@ -394,4 +398,4 @@
             return "not neighbours"
-        if len(owner) == n and owner[a] < 0 and owner[b] < 0:
-            return "no US land end"
+        if doc.get("country") != "kz" and len(owner) == n and owner[a] < 0 and owner[b] < 0:
+            return "no mapped land end"
         if not 0 <= c < ncls:
@@ -418,3 +422,3 @@
             if not isinstance(c, int) or not 0 <= c < n or (len(owner) == n and owner[c] < 0):
-                probs.append(f"{s.get('id')}: cell {c!r} is not US land")
+                probs.append(f"{s.get('id')}: cell {c!r} is not mapped land")
                 continue
@@ -449,2 +453,31 @@
         out.append(("WARN", f"infrastructure.json is {size / 1e3:.0f} kB (eager files should stay under ~300 kB)"))
+    validation = doc.get("network_validation")
+    if doc.get("country") == "kz":
+        if not isinstance(validation, dict) or not isinstance(validation.get("corridors"), dict):
+            out.append(("FAIL", "infrastructure.json: Kazakhstan rail connectivity validation is missing"))
+        else:
+            bad = []
+            threshold = validation.get("max_gap_km")
+            if not isinstance(threshold, (int, float)) or threshold != 5:
+                bad.append(f"max_gap_km: expected 5, got {threshold!r}")
+            missing = KZ_RAIL_CORRIDORS - set(validation["corridors"])
+            if missing:
+                bad.append(f"missing corridors: {sorted(missing)}")
+            for name in KZ_RAIL_CORRIDORS & set(validation["corridors"]):
+                row = validation["corridors"][name]
+                anchors = row.get("anchors") if isinstance(row, dict) else None
+                gap = row.get("max_gap_km") if isinstance(row, dict) else None
+                if not isinstance(anchors, list) or len(anchors) < 2:
+                    bad.append(f"{name}: fewer than two anchors")
+                    continue
+                for anchor in anchors:
+                    if not isinstance(anchor, dict) or anchor.get("component") is None or anchor.get("distance_km", 999) > 50:
+                        bad.append(f"{name}: no rail within 50 km")
+                if not isinstance(gap, (int, float)) or gap > 5 or row.get("connected") is not True:
+                    bad.append(f"{name}: rail break {gap!r} km exceeds 5 km")
+            if bad:
+                out.append(("FAIL", f"infrastructure.json Kazakhstan rail corridors: {bad[:3]}"))
+            else:
+                maximum = max(validation["corridors"][name]["max_gap_km"] for name in KZ_RAIL_CORRIDORS)
+                out.append(("PASS", f"infrastructure.json Kazakhstan rail: {len(KZ_RAIL_CORRIDORS)} corridors connected, maximum break {maximum:g} km"))
     return out
--- upstream/usaciv/pipeline/build/military.py	2026-11-30 21:34:45
+++ pipeline/build/military.py	2026-11-30 21:34:45
@@ -603,2 +603,3 @@
     d = json.loads(path.read_text())
+    kz_variant = "kz_osm_landuse" in (d.get("sources") or [])
     world = _load(web_dir, "world.json") or {}
@@ -632,3 +633,3 @@
             bad.append(f"{tag}: unknown component {i.get('component')!r}")
-        if i.get("status") not in STATUSES or i.get("tier") not in TIERS or not isinstance(i.get("joint"), bool):
+        if (i.get("status") not in STATUSES and not (kz_variant and i.get("status") is None)) or i.get("tier") not in TIERS or not isinstance(i.get("joint"), bool):
             bad.append(f"{tag}: bad status/tier/joint")
--- upstream/usaciv/pipeline/check.py	2026-11-30 21:34:45
+++ pipeline/check.py	2026-11-30 21:34:45
@@ -296,2 +296,6 @@
 def check_cities(r: Report, cities, ctx: dict | None, yield_keys=YIELD_KEYS) -> None:
+    is_kz = bool(ctx and ctx.get("states") and all(str(s.get("abbr", "")).startswith("KZ-") for s in ctx["states"]))
+    if isinstance(cities, list) and not cities and is_kz:
+        r.note("cities.json: города добавляются в фазе 3")
+        return
     if not isinstance(cities, list) or not cities:
@@ -308,5 +312,6 @@
         r.fail(f"cities.json: duplicate ids {_sample(dup)}")
-    bad_id = [c.get("id") for c in cities if not (isinstance(c.get("id"), str) and re.fullmatch(r"\d{5}", c["id"]))]
+    id_pattern = r"Q\d+" if is_kz else r"\d{5}"
+    bad_id = [c.get("id") for c in cities if not (isinstance(c.get("id"), str) and re.fullmatch(id_pattern, c["id"]))]
     if bad_id:
-        r.fail(f"cities.json: ids must be 5-digit CBSA strings: {_sample(bad_id)}")
+        r.fail(f"cities.json: ids must be {'Wikidata Q identifiers' if is_kz else '5-digit CBSA strings'}: {_sample(bad_id)}")
     pops = [c.get("population") for c in cities]
@@ -338,6 +343,7 @@
             return
-    _check_city_ranks(r, cities, CITY_RANK_BASE + list(yield_keys))
+    _check_city_ranks(r, cities, CITY_RANK_BASE + list(yield_keys), scoped_population=is_kz)
     if r.count("FAIL") == fails_before:
+        rank_note = "population ranks are per-year permutations" if is_kz else "ranks are 1..N permutations"
         r.ok(f"cities.json: {len(cities)} cities, footprints {sum(len(c.get('footprint') or []) for c in cities)} hexes, "
-             f"ranks are 1..N permutations")
+             f"{rank_note}")
 
@@ -368,3 +374,3 @@
 
-def _check_city_ranks(r: Report, cities: list, keys: list) -> None:
+def _check_city_ranks(r: Report, cities: list, keys: list, scoped_population=False) -> None:
     """ranks: exactly `keys`; per key the non-null ranks are a permutation of 1..N, null exactly where the value is."""
@@ -381,2 +387,18 @@
     for k in keys:
+        if k == "population" and scoped_population:
+            groups = defaultdict(list)
+            for c in rows:
+                scope = c.get("population_rank_scope")
+                year = c.get("population_year")
+                if not isinstance(year, int) or scope != {"year": year, "count": sum(x.get("population_year") == year for x in rows)}:
+                    r.fail(f"cities.json {c.get('id')}: invalid population_rank_scope for year {year!r}")
+                    continue
+                groups[year].append(c)
+            for year, group in groups.items():
+                have = sorted((c["ranks"][k], c["population"]) for c in group)
+                if [rk for rk, _ in have] != list(range(1, len(have) + 1)):
+                    r.fail(f"cities.json ranks.population {year}: not a permutation of 1..{len(have)}")
+                elif any(have[i][1] < have[i + 1][1] for i in range(len(have) - 1)):
+                    r.fail(f"cities.json ranks.population {year}: rank order does not follow the value")
+            continue
         ranked = [(c["ranks"][k], value(c, k), c.get("id")) for c in rows]
@@ -471,4 +493,4 @@
         keys.append(y["key"])
-        if y["unit"] not in ("workers", "usd") or not COLOR.match(str(y["color"])):
-            r.fail(f"nation.json yield {y['key']}: unit must be workers|usd and color #hex")
+        if y["unit"] not in ("workers", "usd", "million_kzt") or not COLOR.match(str(y["color"])):
+            r.fail(f"nation.json yield {y['key']}: unit must be workers|usd|million_kzt and color #hex")
     if not isinstance(nat["industries"], dict) or not all(isinstance(v, str) for v in nat["industries"].values()):
@@ -662,2 +684,3 @@
     errs = Counter()
+    is_kz = bool(ctx and ctx.get("states") and all(str(s.get("abbr", "")).startswith("KZ-") for s in ctx["states"]))
     for row in rows:
@@ -672,3 +695,3 @@
                 errs[f"{k} out of range"] += 1
-        if not (isinstance(rec["geoid"], str) and re.fullmatch(r"\d{5}", rec["geoid"])):
+        if not (isinstance(rec["geoid"], str) and (re.fullmatch(r"\d{5}", rec["geoid"]) or (is_kz and re.fullmatch(r"(?:osm|arcgis)-\d+", rec["geoid"])))):
             errs["geoid not 5 digits"] += 1
--- upstream/usaciv/pipeline/core/fetch.py	2026-11-30 21:34:45
+++ pipeline/core/fetch.py	2026-11-30 21:34:45
@@ -23,2 +23,3 @@
 import json
+import os
 import time
@@ -243 +244,25 @@
         atomic_write_text(manifest_path(source_id), json.dumps(manifest, indent=2, sort_keys=True))
+
+
+def reuse_cached(source_id: str, rel_path: str, other_source_id: str, other_rel_path: str | None = None) -> Path:
+    """Reuse exact cached bytes from another source and copy their provenance.
+
+    A hard link avoids storing the same large publisher file twice.  Each
+    source still gets its own manifest entry for catalog attribution.
+    """
+    other_rel_path = other_rel_path or rel_path
+    source = RAW / other_source_id / other_rel_path
+    entry = read_manifest(other_source_id).get(other_rel_path)
+    if not source.exists() or not entry:
+        raise FileNotFoundError(f"cached source missing: {other_source_id}/{other_rel_path}")
+    dest = RAW / source_id / rel_path
+    if not dest.exists():
+        dest.parent.mkdir(parents=True, exist_ok=True)
+        tmp = dest.with_name(dest.name + ".reuse")
+        tmp.unlink(missing_ok=True)
+        os.link(source, tmp)
+        tmp.replace(dest)
+    manifest = read_manifest(source_id)
+    manifest[rel_path] = {**entry, "reused_from": f"{other_source_id}/{other_rel_path}"}
+    atomic_write_text(manifest_path(source_id), json.dumps(manifest, indent=2, sort_keys=True))
+    return dest
--- upstream/usaciv/pipeline/core/geo.py	2026-11-30 21:34:45
+++ pipeline/core/geo.py	2026-11-30 21:34:45
@@ -84,5 +84,9 @@
     margin: float
+    lat1: float = 29.5
+    lat2: float = 45.5
+    lat0: float = 37.5
+    lon0: float = -96.0
 
     def __post_init__(self):
-        self._albers = Albers()
+        self._albers = Albers(self.lat1, self.lat2, self.lat0, self.lon0)
 
@@ -97,3 +101,6 @@
     def to_dict(self) -> dict:
-        return {"min_x": self.min_x, "max_y": self.max_y, "margin": self.margin}
+        return {
+            "min_x": self.min_x, "max_y": self.max_y, "margin": self.margin,
+            "lat1": self.lat1, "lat2": self.lat2, "lat0": self.lat0, "lon0": self.lon0,
+        }
 
--- upstream/usaciv/pipeline/core/source.py	2026-11-30 21:34:45
+++ pipeline/core/source.py	2026-11-30 21:34:45
@@ -64,2 +64,6 @@
 
+    def reuse_cached(self, rel_path: str, other_source_id: str, other_rel_path: str | None = None) -> Path:
+        """Reuse exact bytes and provenance already cached by another source."""
+        return fetch.reuse_cached(self.id, rel_path, other_source_id, other_rel_path)
+
     def fetch(self, force: bool = False) -> None:

exec
/bin/zsh -lc 'for f in web/js/app/api.js web/js/app/help.js web/js/app/search.js web/js/app/share.js web/js/app/urlstate.js web/js/camera.js web/js/color.js web/js/format.js web/js/main.js web/js/terrain.js web/js/world.js web/js/ui/cityPanel.js web/js/ui/infoPanel.js web/js/ui/lenses.js web/js/ui/minimap.js web/js/ui/pedia.js web/js/ui/statePanel.js web/js/ui/tooltip.js web/js/ui/topbar.js web/js/ui/yieldReport.js; do diff -u -U0 "upstream/usaciv/$f" "$f" || true; done' in /Users/bagdatzhaxy/Desktop/Claude/projects/qaz-civ/.worktrees/w4
 succeeded in 0ms:
--- upstream/usaciv/web/js/app/api.js	2026-11-30 21:34:45
+++ web/js/app/api.js	2026-11-30 21:34:45
@@ -14,0 +15 @@
+import { t, tf } from "../i18n/ru.js";
@@ -54 +55 @@
-const CORE_KEYS = new Set(["lens", "city", "state", "at"]);
+const CORE_KEYS = new Set(["lang", "lens", "city", "state", "at"]);
@@ -94 +95 @@
-  const sig = (core, ex) => `${core.lens || ""}|${core.city || ""}|${core.state || ""}|${ex.map((e) => e.join("=")).join("&")}`;
+  const sig = (core, ex) => `${core.lang || ""}|${core.lens || ""}|${core.city || ""}|${core.state || ""}|${ex.map((e) => e.join("=")).join("&")}`;
@@ -375 +376 @@
- * app.ui.addMapToggle({id, label, icon, get() → bool, set(on), title?, default?}) → remove function
+ * app.ui.addMapToggle({id, label, icon, get() → bool, set(on), title?, default?, disabled?}) → remove function
@@ -391 +392 @@
-  const toggles = new Map(); // id → {id, label, icon, title, get, set, def}
+  const toggles = new Map(); // id → {id, label, icon, title, get, set, def, disabled}
@@ -437 +438 @@
-    btn.title = "Map layers: roads, rail, military and more";
+    btn.title = t("mapLayersTitle");
@@ -444 +445 @@
-    pop.setAttribute("aria-label", "Map layers");
+    pop.setAttribute("aria-label", t("mapLayers"));
@@ -451 +452 @@
-      if (!t) return;
+      if (!t || t.disabled) return;
@@ -459 +460 @@
-      const rows = [...pop.querySelectorAll("[data-toggle]")];
+      const rows = [...pop.querySelectorAll("[data-toggle]:not([disabled])")];
@@ -478,2 +479,2 @@
-    btn.setAttribute("aria-label", `Map layers (${nOn} of ${list.length} on)`);
-    btn.innerHTML = `${glyph("terrain", 15)}<span>Map</span>${nOn ? `<b class="ml-count">${nOn}</b>` : ""}`;
+    btn.setAttribute("aria-label", tf("mapLayersStatus", { on: nOn, total: list.length }));
+    btn.innerHTML = `${glyph("terrain", 15)}<span>${t("mapLayers")}</span>${nOn ? `<b class="ml-count">${nOn}</b>` : ""}`;
@@ -481,4 +482,4 @@
-    pop.innerHTML = `<div class="ml-head">Map layers</div>` + list.map((t) => {
-      const on = isOn(t);
-      return `<button type="button" class="ml-row${on ? " on" : ""}" role="menuitemcheckbox" aria-checked="${on}" data-toggle="${esc(t.id)}"
-        ${t.title ? `title="${esc(t.title)}"` : ""}><span class="ml-ic">${glyph(t.icon, 16)}</span><span class="ml-lbl">${esc(t.label)}</span>
+    pop.innerHTML = `<div class="ml-head">${t("mapLayers")}</div>` + list.map((toggle) => {
+      const on = isOn(toggle);
+      return `<button type="button" class="ml-row${on ? " on" : ""}" role="menuitemcheckbox" aria-checked="${on}" aria-disabled="${toggle.disabled}" data-toggle="${esc(toggle.id)}"
+        ${toggle.disabled ? "disabled" : ""} ${toggle.title ? `title="${esc(toggle.title)}"` : ""}><span class="ml-ic">${glyph(toggle.icon, 16)}</span><span class="ml-lbl">${esc(toggle.label)}</span>
@@ -505 +506 @@
-  function add({ id, label, icon: ic = "", get, set, title = "", default: def } = {}) {
+  function add({ id, label, icon: ic = "", get, set, title = "", default: def, disabled = false } = {}) {
@@ -507 +508 @@
-    const t = { id: String(id), label: label || String(id), icon: ic, title, get, set, def: false };
+    const t = { id: String(id), label: label || String(id), icon: ic, title, get, set, def: false, disabled: !!disabled };
@@ -511 +512 @@
-    if (wanted) {
+    if (wanted && !t.disabled) {
@@ -527 +528 @@
-    if (!t) return false;
+    if (!t || t.disabled) return false;
@@ -539 +540 @@
-    list: () => [...toggles.values()].map((t) => ({ id: t.id, label: t.label, on: isOn(t) })),
+    list: () => [...toggles.values()].map((t) => ({ id: t.id, label: t.label, on: isOn(t), disabled: t.disabled })),
--- upstream/usaciv/web/js/app/help.js	2026-11-30 21:34:45
+++ web/js/app/help.js	2026-11-30 21:34:45
@@ -2,0 +3 @@
+import { getHelpStrings } from "../i18n/ru.js";
@@ -7,22 +7,0 @@
-const ROWS = [
-  ["Move", [
-    [["Drag", "←↑→↓", "WASD"], "Pan the map"],
-    [["Scroll", "+", "-"], "Zoom in and out"],
-    [["Double-click"], "Zoom in on a spot"],
-    [["Two fingers"], "Pinch to zoom, drag to pan (touch)"],
-    [["Minimap"], "Click or drag to jump"],
-  ]],
-  ["Explore", [
-    [["Click city"], "Open the city screen"],
-    [["Click land"], "Open that state"],
-    [["/", `${MOD} K`], "Search cities and states"],
-    [["L", "Shift L"], "Next / previous lens"],
-    [["Legend"], "Hover or drag the scale to show only that range"],
-    [["R"], "Show or hide resources"],
-  ]],
-  ["Panels", [
-    [["?"], "This help"],
-    [["Esc"], "Close help, search, Almanac, then the panel"],
-  ]],
-];
-
@@ -29,0 +9,2 @@
+  const help = getHelpStrings();
+  const rows = help.groups.map(([group, items]) => [group, items.map(([keys, text]) => [keys.replace("Ctrl", MOD).split(", "), text])]);
@@ -35,4 +16,4 @@
-    <button class="icon-btn help-close" data-close aria-label="Close help">${icon("close", "✕", { size: 13 })}</button>
-    <h2 id="help-title">${icon("help", "?", { size: 22 })}<span>Controls</span></h2>
-    <div class="help-cols">${ROWS.map(([title, rows]) => `
-      <section><h3>${title}</h3>${rows.map(([keys, what]) => `
+    <button class="icon-btn help-close" data-close aria-label="${help.close}">${icon("close", "✕", { size: 13 })}</button>
+    <h2 id="help-title">${icon("help", "?", { size: 22 })}<span>${help.title}</span></h2>
+    <div class="help-cols">${rows.map(([title, items]) => `
+      <section><h3>${title}</h3>${items.map(([keys, what]) => `
@@ -41,3 +22 @@
-    <p class="help-foot">Every number traces back to public data: open the <b>Almanac</b> for sources.
-      The link in the address bar always reopens this exact view.
-      Source code: <a href="usaciv-source.zip" download>usaciv-source.zip</a> (MIT; run it with uv, see its README).</p>`;
+    <p class="help-foot">${help.foot}</p>`;
--- upstream/usaciv/web/js/app/search.js	2026-11-30 21:34:45
+++ web/js/app/search.js	2026-11-30 21:58:17
@@ -3,0 +4 @@
+import { t, tf } from "../i18n/ru.js";
@@ -5 +6,11 @@
-const norm = (s) => String(s || "").normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase().replace(/[^a-z0-9]+/g, " ").trim();
+// Keep every Unicode letter and number. NFKD plus mark removal makes case and
+// accents harmless, while the explicit ё fold lets users type е. Kazakh
+// letters (ә, ғ, қ, ң, ө, ұ, ү, һ, і) remain searchable as themselves.
+export const normalizeSearch = (s) => String(s || "")
+  .normalize("NFKD")
+  .replace(/\p{M}+/gu, "")
+  .toLocaleLowerCase("ru")
+  .replace(/ё/g, "е")
+  .replace(/[^\p{L}\p{N}]+/gu, " ")
+  .trim();
+const norm = normalizeSearch;
@@ -7,0 +19,18 @@
+export const citySearchAliases = (city) => [city.name, city.full, city.name_ru, city.name_kk, city.name_en,
+  ...(city.aliases || [])].filter(Boolean).join(" ");
+
+function matchScore(name, full, abbr, q) {
+  if (abbr && abbr === q) return 0;
+  if (name.startsWith(q)) return name === q ? 0 : 1;
+  if ((" " + name).includes(" " + q)) return 2;
+  if ((" " + full).includes(" " + q)) return 3;
+  if (name.includes(q)) return 4;
+  if (full.includes(q)) return 5;
+  return -1;
+}
+
+export function cityMatchesQuery(city, query) {
+  const q = norm(query);
+  return !!q && matchScore(norm(city.name), norm(citySearchAliases(city)), null, q) >= 0;
+}
+
@@ -17 +46 @@
-  const setPlaceholder = () => (input.placeholder = narrow.matches ? "Search" : "Search cities & states");
+  const setPlaceholder = () => (input.placeholder = narrow.matches ? t("searchShort") : t("searchPlaceholder"));
@@ -23 +52,2 @@
-    entries.push({ kind: "city", city: c, name: c.name, n: norm(c.name), full: norm(c.full), pop: c.population || 0,
+    const aliases = citySearchAliases(c);
+    entries.push({ kind: "city", city: c, name: c.name, n: norm(c.name), full: norm(aliases), pop: c.population || 0,
@@ -28,2 +58,3 @@
-    entries.push({ kind: "state", index, name: s.name, n: norm(s.name), full: norm(s.abbr), abbr: (s.abbr || "").toLowerCase(),
-      pop: s.population || 0, sub: "State", label: s.name });
+    const aliases = [s.name, s.name_ru, s.name_kk, s.name_en, s.abbr, ...(s.aliases || [])].filter(Boolean).join(" ");
+    entries.push({ kind: "state", index, name: s.name, n: norm(s.name), full: norm(aliases), abbr: norm(s.abbr),
+      pop: s.population || 0, sub: t("state"), label: s.name });
@@ -36,7 +67 @@
-    if (e.abbr && e.abbr === q) return 0;
-    if (e.n.startsWith(q)) return e.n === q ? 0 : 1;
-    if ((" " + e.n).includes(" " + q)) return 2;
-    if ((" " + e.full).includes(" " + q)) return 3;
-    if (e.n.includes(q)) return 4;
-    if (e.full.includes(q)) return 5;
-    return -1;
+    return matchScore(e.n, e.full, e.abbr, q);
@@ -67 +92 @@
-      box.innerHTML = input.value.trim() ? `<div class="sr-empty">No city or state matches “${esc(input.value.trim())}”</div>` : "";
+      box.innerHTML = input.value.trim() ? `<div class="sr-empty">${esc(tf("searchNone", { query: input.value.trim() }))}</div>` : "";
--- upstream/usaciv/web/js/app/share.js	2026-11-30 21:34:45
+++ web/js/app/share.js	2026-11-30 21:34:45
@@ -3,0 +4 @@
+import { t, tf } from "../i18n/ru.js";
@@ -7,2 +8,2 @@
-export const SITE_URL = "karpathy.ai/usaciv";
-const SITE_FALLBACK = "usaciv";
+export const SITE_URL = "jbs.finance/qaz-civ";
+const SITE_FALLBACK = "qaz-civ";
@@ -28 +28,0 @@
-const CREDIT = "Data: Census ACS, BEA, NOAA, USGS/MRLC, EIA, Natural Earth";
@@ -118 +118 @@
-  ctx.fillText("UNITED STATES", 112, cy + 2);
+  ctx.fillText(t("country").toUpperCase(), 112, cy + 2);
@@ -122 +122 @@
-  ctx.fillText("A strategy-map atlas of the real economy", 114, cy + 28);
+  ctx.fillText(t("shareAtlasSubtitle"), 114, cy + 28);
@@ -133 +133 @@
-  ctx.fillText((lens ? lens.name : "Terrain").toUpperCase() + (lens ? " LENS" : ""), mx + 50, cy - 8);
+  ctx.fillText((lens ? lens.name : t("terrain")).toUpperCase() + (lens ? ` ${t("lensSuffix").toUpperCase()}` : ""), mx + 50, cy - 8);
@@ -153 +153 @@
-    ctx.fillText("Land cover, relief, rivers and resources", mx + 50, cy + 16);
+    ctx.fillText(t("shareTerrain"), mx + 50, cy + 16);
@@ -164 +164 @@
-    ctx.fillText(sel.kind === "state" ? "STATE" : "CITY", rx, cy - 30);
+    ctx.fillText(sel.kind === "state" ? t("state").toUpperCase() : t("city").toUpperCase(), rx, cy - 30);
@@ -172 +172 @@
-  ctx.fillText(CREDIT, rx, cy + 20);
+  ctx.fillText(t("shareCredit"), rx, cy + 20);
@@ -216,3 +216,3 @@
-    <div class="sp-title">Share this view</div>
-    <button class="sp-item" data-act="copy">${icon("share", "🔗", { size: 16 })}<span>Copy link</span></button>
-    <button class="sp-item" data-act="image">${icon("terrain", "🖼️", { size: 16 })}<span>Download image <span class="muted">1600×900 PNG</span></span></button>
+    <div class="sp-title">${t("share")}</div>
+    <button class="sp-item" data-act="copy">${icon("share", "🔗", { size: 16 })}<span>${t("copyLink")}</span></button>
+    <button class="sp-item" data-act="image">${icon("terrain", "🖼️", { size: 16 })}<span>${t("downloadImage")} <span class="muted">1600×900 PNG</span></span></button>
@@ -220 +220 @@
-    <input class="sp-url" type="text" readonly hidden aria-label="Link to this view">`;
+    <input class="sp-url" type="text" readonly hidden aria-label="${t("linkToView")}">`;
@@ -258,2 +258,2 @@
-        status.textContent = "Link copied to the clipboard";
-        opts.onToast?.("Link copied");
+        status.textContent = t("linkCopiedFull");
+        opts.onToast?.(t("linkCopied"));
@@ -261 +261 @@
-        status.textContent = "Copy this link:";
+        status.textContent = t("copyThisLink");
@@ -268 +268 @@
-      status.textContent = "Drawing the map…";
+      status.textContent = t("drawingMap");
@@ -281 +281 @@
-        status.textContent = `Saved ${a.download}`;
+        status.textContent = tf("savedFile", { file: a.download });
@@ -284 +284 @@
-        status.textContent = "Could not create the image in this browser.";
+        status.textContent = t("imageError");
--- upstream/usaciv/web/js/app/urlstate.js	2026-11-30 21:34:45
+++ web/js/app/urlstate.js	2026-11-30 21:34:45
@@ -1 +1 @@
-// Shareable URL state:  #lens=income&city=35620&state=06&at=x,y,zoom
+// Shareable URL state:  #lang=en&lens=income&city=35620&state=06&at=x,y,zoom
@@ -9 +9,2 @@
-  const out = { lens: p.get("lens") || null, city: p.get("city") || null, state: p.get("state") || null, at: null };
+  const lang = p.get("lang");
+  const out = { lang: lang === "en" || lang === "ru" ? lang : null, lens: p.get("lens") || null, city: p.get("city") || null, state: p.get("state") || null, at: null };
@@ -11 +12 @@
-  if (at.length === 3 && at.every(Number.isFinite)) out.at = at;
+  if (at.length === 3 && at.every(Number.isFinite) && at[2] >= 0) out.at = at;
@@ -16,0 +18 @@
+  if (o.lang === "en") parts.push("lang=en");
@@ -24 +26 @@
-const sig = (o) => `${o.lens || ""}|${o.city || ""}|${o.state || ""}`;
+const sig = (o) => `${o.lang || ""}|${o.lens || ""}|${o.city || ""}|${o.state || ""}`;
--- upstream/usaciv/web/js/camera.js	2026-11-30 21:34:45
+++ web/js/camera.js	2026-11-30 21:34:45
@@ -39 +39 @@
-    this.minScale = s * 0.6;
+    this.minScale = s; // zoom-out stops at the whole country in view (owner, 30.11.2026)
--- upstream/usaciv/web/js/color.js	2026-11-30 21:34:45
+++ web/js/color.js	2026-11-30 21:34:45
@@ -28 +28,3 @@
-// Civ-style "player colours" for states; neighbouring states get different ones.
+// Region colours drawn from Kazakhstan's landscape and ornament: Caspian turquoise, steppe ochre,
+// saxaul green, clay, sky and Alatau violet. All are deliberately mid-tone so both the pale and dark
+// banner inks selected from luminance() remain readable.
@@ -30,2 +32,2 @@
-  "#d8483f", "#3b7dd8", "#e2b23a", "#3aa865", "#9a58d0", "#e57c32",
-  "#2fb3b0", "#d9549b", "#8cb83a", "#5b6fd8", "#b8653a", "#56c1e6",
+  "#167d78", "#bd7a2d", "#557a4a", "#3f78a5", "#9a593f", "#76669b",
+  "#8a842f", "#287f91", "#a34f55", "#617f70", "#b36b3f", "#596db0",
--- upstream/usaciv/web/js/format.js	2026-11-30 21:34:45
+++ web/js/format.js	2026-11-30 21:59:21
@@ -1,0 +1,8 @@
+import { getLanguage, t } from "./i18n/ru.js";
+
+const locale = () => getLanguage() === "en" ? "en-US" : "ru-RU";
+const localizedDecimal = (value, maximumFractionDigits = 1) => Number(value).toLocaleString(locale(), {
+  minimumFractionDigits: 0,
+  maximumFractionDigits,
+});
+
@@ -13,2 +21,25 @@
-export const int = (n) => (n == null ? "-" : Math.round(n).toLocaleString("en-US"));
-export const pct = (x, d = 1) => (x == null ? "-" : (x * 100).toFixed(d) + "%");
+export const int = (n) => (n == null ? "-" : Math.round(n).toLocaleString(locale()));
+export const pct = (x, d = 1) => (x == null ? "-" : (x * 100).toLocaleString(locale(), {
+  minimumFractionDigits: d,
+  maximumFractionDigits: d,
+}) + "%");
+export function tenge(n, { full = false, perSquareMeter = false } = {}) {
+  if (n == null) return "-";
+  const suffix = perSquareMeter ? t("currencyPerSquareMeter") : "";
+  if (full) return `₸${Math.round(n).toLocaleString(locale())}${suffix}`;
+  const a = Math.abs(n);
+  const en = getLanguage() === "en";
+  const scaled = (divisor, suffixKey) => {
+    const scaledValue = n / divisor;
+    const digits = Math.abs(scaledValue) >= 100 ? 0 : 1;
+    return `₸${localizedDecimal(scaledValue, digits)}${en ? "" : " "}${t(suffixKey)}${suffix}`;
+  };
+  if (a >= 1e12) return scaled(1e12, "currencyTrillion");
+  if (a >= 1e9) return scaled(1e9, "currencyBillion");
+  if (a >= 1e6) return scaled(1e6, "currencyMillion");
+  if (a >= 1e3) return scaled(1e3, "currencyThousand");
+  return `₸${Math.round(n).toLocaleString(locale())}${suffix}`;
+}
+export const millionKzt = (n) => (n == null ? "-" : tenge(n * 1_000_000));
+export const millionKztFull = (n) => (n == null ? "-" : tenge(n * 1_000_000, { full: true }));
+export const tengePerSquareMeter = (n) => tenge(n, { perSquareMeter: true });
@@ -15,0 +47,15 @@
+export function unitValue(unit, value, { full = false } = {}) {
+  if (unit === "usd") return full ? dollars(value) : money(value);
+  if (unit === "million_kzt") return full ? millionKztFull(value) : millionKzt(value);
+  return compact(value);
+}
+
+export function unitPerPerson(unit, value, population, { full = false } = {}) {
+  if (value == null || !population) return "-";
+  if (unit === "million_kzt") {
+    const perPerson = value * 1_000_000 / population;
+    return tenge(perPerson, { full });
+  }
+  return unitValue(unit, value / population, { full });
+}
+
@@ -17 +63 @@
-  return y.unit === "usd" ? money(v) : compact(v);
+  return unitValue(y.unit, v);
@@ -27,0 +74,10 @@
+
+export function safeHttpUrl(value) {
+  if (typeof value !== "string" || !value.trim()) return null;
+  try {
+    const url = new URL(value);
+    return url.protocol === "http:" || url.protocol === "https:" ? url.href : null;
+  } catch {
+    return null;
+  }
+}
--- upstream/usaciv/web/js/main.js	2026-11-30 21:34:45
+++ web/js/main.js	2026-11-30 21:34:45
@@ -2 +2 @@
-import { prepareWorld, applyLens, stateIndex } from "./world.js";
+import { prepareWorld, applyLens, cityXY, stateIndex } from "./world.js";
@@ -19,0 +20,3 @@
+import { install as installTimeline } from "./ext/timeline/index.js";
+import { install as installBizlens } from "./ext/bizlens/index.js";
+import { install as installSupport } from "./ext/support/index.js";
@@ -21,0 +25 @@
+import { applyDocumentStrings, getLanguage, localizedName, localizedYieldName, setLanguage, t } from "./i18n/ru.js";
@@ -22,0 +27,3 @@
+applyDocumentStrings();
+if (getLanguage() === "en") setLanguage("en");
+
@@ -38 +45 @@
-const EAGER_DATA = ["infrastructure", "military", "wonders", "trade"];
+const EAGER_DATA = ["infrastructure", "wonders", "places", "power_grid", "military", "disasters"];
@@ -57,0 +65,15 @@
+  const states = Array.isArray(statesData) ? statesData : null;
+  states?.forEach((row) => { row.name = localizedName(row, row.name); });
+  cities.forEach((row) => {
+    row.name = localizedName(row, row.name);
+    row.full = localizedName({ ...row, en: row.full_en || row.en, ru: row.full_ru || row.ru, name: row.full }, row.full);
+  });
+  lensFile.groups?.forEach((row) => { row.name = localizedName(row, row.name); });
+  lensFile.lenses?.forEach((row) => { row.name = localizedName(row, row.name); });
+  nation.yields?.forEach((row) => {
+    row.label = localizedYieldName(row.key, row.label);
+    if (getLanguage() === "en" && /нет данных/i.test(row.description || "")) row.description = t("noData");
+  });
+  // Map labels are read from world.json. Use the directory's English name in
+  // memory when it exists, while leaving the committed data untouched.
+  world.states?.forEach((row, i) => { row.name = localizedName(states?.[i] || row, row.name); });
@@ -64 +85,0 @@
-  const states = Array.isArray(statesData) ? statesData : null;
@@ -99 +120 @@
-  const pedia = initPedia({ world, nation, lenses: lensFile, sources: sources || [], w, resources, states });
+  const pedia = initPedia({ world, cities, nation, lenses: lensFile, sources: sources || [], w, resources, states });
@@ -323 +344 @@
-    const base = fs * (isPortraitPhone() ? 0.9 : 0.6);
+    const base = fs; // zoom-out stops at the whole country in view (owner, 30.11.2026)
@@ -370 +391 @@
-  // (css px). Open docks always count (an extension's dashboard covers the map whether or not a panel is open);
+  // (css px). Visible docks always count (an extension's dashboard covers the map whether or not a panel is open);
@@ -533 +554 @@
-  const stateName = (idx) => states?.[idx]?.name || w.raw.states[idx]?.name || "State";
+  const stateName = (idx) => localizedName(states?.[idx] || w.raw.states[idx], t("region"));
@@ -536,3 +557,3 @@
-    const parts = ["Hex map of the contiguous United States", state.lens ? `coloured by the ${state.lens.name} lens` : "showing terrain"];
-    if (state.selectedCity) parts.push(`${state.selectedCity.name} selected`);
-    else if (state.selectedState != null) parts.push(`${stateName(state.selectedState)} selected`);
+    const parts = [t("mapLabel"), state.lens ? state.lens.name : ""];
+    if (state.selectedCity) parts.push(`${localizedName(state.selectedCity, state.selectedCity.name)} ${t("selected")}`);
+    else if (state.selectedState != null) parts.push(`${stateName(state.selectedState)} ${t("selected")}`);
@@ -545 +566 @@
-    onPedia: () => pedia.open("Yields"),
+    onPedia: () => pedia.open(t("pediaYields")),
@@ -556 +577 @@
-    announce(`${city.name} selected. ${city.full || ""}`);
+    announce(`${localizedName(city, city.name)} ${t("selected")}. ${city.full || ""}`);
@@ -566 +587 @@
-    announce(`${stateName(idx)} selected.`);
+    announce(`${stateName(idx)} ${t("selected")}.`);
@@ -575 +596 @@
-    if (had) announce("Selection closed.");
+    if (had) announce(t("selectionClosed"));
@@ -617,0 +639 @@
+        lang: getLanguage() === "en" ? "en" : null,
@@ -625,0 +648,4 @@
+      if (!initial && (p.lang === "en" ? "en" : "ru") !== getLanguage()) {
+        setLanguage(p.lang === "en" ? "en" : "ru", { reload: true });
+        return;
+      }
@@ -663 +689 @@
-  setBtn("btn-share", `${icon("share", "🔗", { size: 15 })}<span class="lbl">Share</span>`);
+  setBtn("btn-share", `${icon("share", "🔗", { size: 15 })}<span class="lbl">${t("shareButton")}</span>`);
@@ -665 +691,7 @@
-  setBtn("btn-pedia", `${icon("pedia", "📖", { size: 16 })}<span class="lbl">Almanac</span>`);
+  setBtn("btn-pedia", `${icon("pedia", "📖", { size: 16 })}<span class="lbl">${t("pediaTitle")}</span>`);
+  const langBtn = setBtn("btn-lang", getLanguage() === "en" ? "RU" : "EN");
+  if (langBtn) {
+    langBtn.setAttribute("aria-label", t("language"));
+    langBtn.title = t("switchLanguage");
+    langBtn.onclick = () => setLanguage(getLanguage() === "en" ? "ru" : "en", { reload: true });
+  }
@@ -668 +700 @@
-  document.querySelector(".search-kbd")?.setAttribute("title", "Press / or Ctrl K to search");
+  document.querySelector(".search-kbd")?.setAttribute("title", t("searchShortcut"));
@@ -672 +704,2 @@
-    states: w.raw.states.map((s, i) => ({ name: states?.[i]?.name || s.name, abbr: s.abbr, population: states?.[i]?.population })),
+    states: w.raw.states.map((s, i) => ({ ...s, ...(states?.[i] || {}),
+      name: localizedName(states?.[i] || s, s.name), abbr: s.abbr, population: states?.[i]?.population })),
@@ -789 +822 @@
-      return `united-states-${state.lens?.id || "terrain"}${sel ? "-" + slug(sel.name) : ""}.png`;
+      return `${t("terrainShareName")}-${state.lens?.id || "terrain"}${sel ? "-" + slug(sel.name) : ""}.png`;
@@ -822 +855 @@
-    resBtn.innerHTML = `${icon("resources", "⛏️", { size: 15 })}<span>Resources</span>`;
+    resBtn.innerHTML = `${icon("resources", "⛏️", { size: 15 })}<span>${t("resourcesButton")}</span>`;
@@ -841 +874 @@
-      mmBtn.setAttribute("aria-label", on ? "Hide the minimap" : "Show the minimap");
+      mmBtn.setAttribute("aria-label", on ? t("hideMinimap") : t("showMinimap"));
@@ -857,0 +891,11 @@
+  const hitCityPoint = (mx, my) => {
+    const radius = Math.max(7, Math.min(18, w.grid.R * cam.scale * 0.55));
+    let best = null;
+    for (const city of cities) {
+      const [x, y] = cityXY(city, w.grid);
+      const [sx, sy] = cam.toScreen(x, y);
+      const d = Math.hypot(mx - sx, my - sy);
+      if (d <= radius && (!best || d < best.d)) best = { city, d };
+    }
+    return best?.city || null;
+  };
@@ -938 +982,2 @@
-    if (city) showCityTooltip(mx, my, city);
+    const pointCity = city || hitCityPoint(mx, my);
+    if (pointCity) showCityTooltip(mx, my, pointCity);
@@ -942 +987 @@
-    if (events.has("hover")) emitHover(cell, city || w.cityByCell.get(cell) || null, hitResource(mx, my), mx, my, lh);
+    if (events.has("hover")) emitHover(cell, pointCity || w.cityByCell.get(cell) || null, hitResource(mx, my), mx, my, lh);
@@ -1013 +1058 @@
-    const city = banner || w.cityByCell.get(cell);
+    const city = banner || hitCityPoint(mx, my) || w.cityByCell.get(cell);
@@ -1267,2 +1312,2 @@
-  requestAnimationFrame(() => setTimeout(kickEager, 0));
-  setTimeout(kickEager, 400);
+  if (cities.length) requestAnimationFrame(() => setTimeout(kickEager, 0));
+  if (cities.length) setTimeout(kickEager, 400);
@@ -1270 +1315,4 @@
-  installExtensions(app);
+  if (cities.length) installExtensions(app);
+  if (cities.length) installTimeline(app);
+  if (cities.length) installBizlens(app);
+  if (cities.length) installSupport(app);
@@ -1278 +1326 @@
-  el.textContent = `Could not load the map data (${err.message}). Run "uv run python -m pipeline all" and serve web/ over HTTP.`;
+  el.textContent = `${t("loadError")}: ${err.message}`;
--- upstream/usaciv/web/js/terrain.js	2026-11-30 21:34:45
+++ web/js/terrain.js	2026-11-30 21:34:45
@@ -15,3 +15,3 @@
-    { id: 1, name: "Ocean", color: "#1b4266", rule: "Water deeper than ~200 m, away from land." },
-    { id: 2, name: "Coast", color: "#2d6d97", rule: "Water next to land or shallower than 200 m." },
-    { id: 3, name: "Lake", color: "#3a80b0", rule: "Hex centre inside a Natural Earth lake." },
+    { id: 1, name: "Ocean", color: "#07505b", rule: "Water deeper than ~200 m, away from land." },
+    { id: 2, name: "Coast", color: "#087d83", rule: "Water next to land or shallower than 200 m." },
+    { id: 3, name: "Lake", color: "#15969a", rule: "Hex centre inside a Natural Earth lake." },
@@ -27,11 +27,11 @@
-    { id: 1, key: "forest_deciduous", name: "Deciduous forest", color: "#4f7a35" },
-    { id: 2, key: "forest_evergreen", name: "Evergreen forest", color: "#2f5f3a" },
-    { id: 3, key: "forest_mixed", name: "Mixed forest", color: "#436d36" },
-    { id: 4, key: "scrub", name: "Scrub & desert", color: "#b8a26a" },
-    { id: 5, key: "grassland", name: "Grassland", color: "#9fb35a" },
-    { id: 6, key: "pasture", name: "Pasture & hay", color: "#a8b862" },
-    { id: 7, key: "cropland", name: "Cropland", color: "#c2b65c" },
-    { id: 8, key: "wetland", name: "Wetland", color: "#4f7f68" },
-    { id: 9, key: "urban", name: "Urban", color: "#8c8780" },
-    { id: 10, key: "barren", name: "Barren", color: "#b9ab94" },
-    { id: 11, key: "ice", name: "Ice & snow", color: "#e8eef2" },
+    { id: 1, key: "forest_deciduous", name: "Deciduous forest", color: "#527349" },
+    { id: 2, key: "forest_evergreen", name: "Evergreen forest", color: "#315b49" },
+    { id: 3, key: "forest_mixed", name: "Mixed forest", color: "#42684d" },
+    { id: 4, key: "scrub", name: "Scrub & desert", color: "#b59255" },
+    { id: 5, key: "grassland", name: "Grassland", color: "#a8a45c" },
+    { id: 6, key: "pasture", name: "Pasture & hay", color: "#91a25d" },
+    { id: 7, key: "cropland", name: "Cropland", color: "#c1a956" },
+    { id: 8, key: "wetland", name: "Wetland", color: "#4f8071" },
+    { id: 9, key: "urban", name: "Urban", color: "#8d7770" },
+    { id: 10, key: "barren", name: "Barren", color: "#c49a62" },
+    { id: 11, key: "ice", name: "Ice & snow", color: "#dbe8e7" },
@@ -52,0 +53,5 @@
+    // Colours are presentation, not source data. Keep publisher names and rules, but make every country file use
+    // qaz-civ's visual language instead of inheriting usaciv's palette from world.json.
+    for (const t of DEFAULT_TABLES[key]) {
+      if (t.color && byId.has(t.id)) byId.get(t.id).color = t.color;
+    }
@@ -60,2 +65,2 @@
-  [-100, "#5d8a39"], [250, "#7c9744"], [700, "#a39c58"], [1400, "#b09366"], [2200, "#9a8068"], [3000, "#8c8078"],
-  [3800, "#d8dde0"],
+  [-100, "#6f8a4b"], [250, "#9c9a50"], [700, "#b39759"], [1400, "#a77e58"], [2200, "#876f65"], [3000, "#6d6b76"],
+  [3800, "#d8e4e4"],
@@ -77,2 +82,2 @@
-export const OCEAN_DEEP = parseHex("#0d2a47");
-export const OCEAN_DEEP_CSS = "#0d2a47";
+export const OCEAN_DEEP = parseHex("#063b49");
+export const OCEAN_DEEP_CSS = "#063b49";
--- upstream/usaciv/web/js/world.js	2026-11-30 21:34:45
+++ web/js/world.js	2026-11-30 21:34:45
@@ -8,0 +9,6 @@
+
+/** True projected city point; the containing cell is never a drawing coordinate. */
+export function cityXY(city, grid) {
+  return [Number.isFinite(city?.x) ? city.x : grid.cx(city.cell),
+    Number.isFinite(city?.y) ? city.y : grid.cy(city.cell)];
+}
@@ -102 +108 @@
-    stateLines, nationLines, coastLines, foreignCoast, cityByCell, coverRGB: null, stateLabels: null,
+    stateLines, nationLines, coastLines, foreignCoast, cities, cityByCell, coverRGB: null, stateLabels: null,
@@ -305 +311,3 @@
-    if (pick.size < 18 && states[s].abbr) {
+    // Kazakhstan has no familiar postal-style region abbreviations: KZ-59 is an opaque ISO code, so retain the
+    // Russian name at every zoom even when a long official name needs smaller type.
+    if (pick.size < 18 && states[s].abbr && !states[s].abbr.startsWith("KZ-")) {
--- upstream/usaciv/web/js/ui/cityPanel.js	2026-11-30 21:34:45
+++ web/js/ui/cityPanel.js	2026-11-30 21:59:21
@@ -2 +2 @@
-import { esc } from "../format.js";
+import { esc, safeHttpUrl } from "../format.js";
@@ -4,0 +5 @@
+import { t, localizedName } from "../i18n/ru.js";
@@ -13,0 +15,2 @@
+  const region = owner >= 0 ? ctx.states?.[owner] || w.raw.states[owner] : null;
+  const cityName = localizedName(city, city.name);
@@ -19 +22 @@
-      ? `<button class="chip" data-state="${i}" title="Open ${esc(w.raw.states[i].name)}">${esc(abbr)}</button>`
+      ? `<button class="chip" data-state="${i}" title="${esc(localizedName(ctx.states?.[i] || w.raw.states[i], w.raw.states[i].name))}">${esc(abbr)}</button>`
@@ -23,0 +27,4 @@
+  const sourceUrl = safeHttpUrl(city.source?.url);
+  const source = sourceUrl
+    ? `<a href="${esc(sourceUrl)}" target="_blank" rel="noopener noreferrer">${t("cityPopulationSourceLink")}</a>`
+    : t("cityPopulationSourceMissing");
@@ -28,2 +35,2 @@
-    title: city.name,
-    titleHtml: `${isCapital(city) ? `<span class="cap" title="National capital">★</span> ` : ""}${esc(city.name)}`,
+    title: cityName,
+    titleHtml: `${isCapital(city) ? `<span class="cap" title="${t("cityCapital")}">★</span> ` : ""}${esc(cityName)}`,
@@ -33,3 +40,3 @@
-      { title: "Yields", html: `<div class="yield-grid">${yieldGrid(nation, city.yields)}</div>` },
-      { title: "Amenities &amp; Housing", html: amenities(city, n) + gdpRow(city) },
-      { title: "Districts · where people work", html: industries(city, nation) },
+      { title: t("cityYields"), html: `<div class="yield-grid">${yieldGrid(nation, city.yields)}</div>` },
+      region && { title: t("cityRegionalContext"), html: `<p class="muted">${t("cityRegionalContextNote")}</p>${amenities(region, n)}${gdpRow(region, nation)}` },
+      { title: t("cityIndustries"), html: industries(city, nation) },
@@ -37,2 +44 @@
-    foot: `Source: ${esc(nation.vintage)} (tables C24030, B19025, B19013, B25064, B25077, B23025)${nation.gdp_vintage ? `; GDP: ${esc(nation.gdp_vintage)}` : ""}.
-      Green ×N = this industry's share of jobs is N× the U.S. share.`,
+    foot: `${t("stateSource")}: ${source}.`,
--- upstream/usaciv/web/js/ui/infoPanel.js	2026-11-30 21:34:45
+++ web/js/ui/infoPanel.js	2026-11-30 21:59:21
@@ -2 +2 @@
-import { compact, dollars, esc, int, money, pct, yieldValue } from "../format.js";
+import { compact, dollars, esc, int, pct, tenge, tengePerSquareMeter, unitPerPerson, unitValue, yieldValue } from "../format.js";
@@ -3,0 +4 @@
+import { t, tf, localizedYieldName } from "../i18n/ru.js";
@@ -10,0 +12 @@
+  A: "🌾", "B-F": "🏭", "M,P": "🎓", R: "🎭",
@@ -12,0 +15,11 @@
+const INDUSTRY_LABEL = Object.freeze({
+  agriculture: "industryAgriculture", mining: "industryMining", construction: "industryConstruction",
+  manufacturing: "industryManufacturing", wholesale: "industryWholesale", retail: "industryRetail",
+  transportation: "industryTransportation", utilities: "industryUtilities", information: "industryInformation",
+  finance: "industryFinance", real_estate: "industryRealEstate", professional: "industryProfessional",
+  management: "industryManagement", admin: "industryAdmin", education: "industryEducation",
+  health: "industryHealth", arts: "industryArts", accommodation: "industryAccommodation",
+  public_admin: "industryPublicAdmin", other: "industryOther",
+  A: "industryGroupA", "B-F": "industryGroupBF", "M,P": "industryGroupMP", R: "industryGroupR",
+});
+
@@ -21,2 +34,3 @@
-      const label = y.key === "gold" ? "GDP" : y.label;
-      return `<div class="yield-tile" title="${esc(y.label)}${y.key === "gold" ? " (GDP)" : ""}: ${esc(y.description || "")}">
+      const label = localizedYieldName(y.key, y.label);
+      const detail = v == null ? t("noDataLower") : y.description || "";
+      return `<div class="yield-tile" title="${esc(y.label)}${y.key === "gold" ? ` (${t("regionalProductShort")})` : ""}: ${esc(detail)}">
@@ -26 +40 @@
-        ${r ? `<div class="rank" title="Rank among the ${rankOf} mapped states (1 = largest)">#${r} of ${rankOf}</div>` : ""}</div>`;
+        ${r ? `<div class="rank" title="${esc(tf("rankAmongRegions", { count: rankOf, rank: r }))}">#${r} / ${rankOf}</div>` : ""}</div>`;
@@ -31 +45 @@
-// One "value ▲ US value" row. higherIsGood: true / false / null (neutral).
+// One "value ▲ РК value" row. higherIsGood: true / false / null (neutral).
@@ -37 +51 @@
-    // Within 3% of the U.S. value reads as level: no arrow, no colour (the colour uses the same band).
+    // Within 3% of the national value reads as level: no arrow, no colour.
@@ -39 +53 @@
-    cmp = `<span class="cmp ${cls}">${arrow} US ${fmt(nv)}</span>`;
+    cmp = `<span class="cmp ${cls}">${arrow} ${t("countryShort")} ${fmt(nv)}</span>`;
@@ -44 +58,11 @@
-export function amenities(o, n) {
+const firstValue = (o, keys) => keys.map((key) => o?.[key]).find((value) => value != null) ?? null;
+const kzt = (value) => value == null || !Number.isFinite(value) ? t("noDataLower") : tenge(value);
+const kztSquareMeter = (value) => value == null || !Number.isFinite(value) ? t("noDataLower") : tengePerSquareMeter(value);
+
+// Kazakhstan regional indicators. City cards pass their owning region because
+// MacroRadar publishes these values by region, not by city.
+export function amenities(o, n = {}) {
+  const unemployment = firstValue(o, ["unemployment"]);
+  const salary = firstValue(o, ["average_salary", "salary", "avg_salary", "median_income"]);
+  const housing = firstValue(o, ["housing_price_sqm", "housing_price", "home_price_sqm", "home_value"]);
+  const rent = firstValue(o, ["rent_price_sqm", "average_rent", "rent", "median_rent"]);
@@ -46,5 +70,4 @@
-    ${statRow("unemployment", "😐", "Unemployment", o.unemployment, n.unemployment, (x) => pct(x), false)}
-    ${statRow("l-income", "💵", "Median household income", o.median_income, n.median_income, dollars, true)}
-    ${statRow("l-home", "🏠", "Median home value", o.home_value, n.home_value, dollars, null)}
-    ${statRow("l-homeownership", "🔑", "Median gross rent / mo", o.median_rent, n.median_rent, dollars, false)}
-    ${statRow(null, "⚖️", "Rent ÷ income", o.rent_burden, n.rent_burden, (x) => pct(x), false)}`;
+    ${statRow("unemployment", "😐", t("unemployment"), unemployment, firstValue(n, ["unemployment"]), (x) => x == null ? t("noDataLower") : pct(x), false)}
+    ${statRow("l-income", "💵", t("averageSalary"), salary, firstValue(n, ["average_salary", "salary", "avg_salary", "median_income"]), kzt, true)}
+    ${statRow("l-home", "🏠", t("housingPriceSqm"), housing, firstValue(n, ["housing_price_sqm", "housing_price", "home_price_sqm", "home_value"]), kztSquareMeter, false)}
+    ${statRow("l-homeownership", "🔑", t("rent"), rent, firstValue(n, ["rent_price_sqm", "average_rent", "rent", "median_rent"]), kzt, false)}`;
@@ -62 +85 @@
-  if (!rows.length) return `<p class="muted">No industry data.</p>`;
+  if (!rows.length) return `<p class="muted">${t("noIndustryData")}</p>`;
@@ -69,5 +92,6 @@
-      const tip = `Share of jobs is ${lq.toFixed(1)}× the national share`;
-      const badge = lq >= 1.3 ? `<span class="lq hi" title="${tip}">×${lq.toFixed(1)}</span>`
-        : lq <= 0.6 ? `<span class="lq lo" title="${tip}">×${lq.toFixed(1)}</span>` : "";
-      return `<div class="ind"><span aria-hidden="true">${icon(`i-${k}`, DISTRICT_ICON[k] || "•")}</span>
-        <span>${esc(nation.industries?.[k] || k)}${badge}</span><span class="n">${compact(v)} · ${pct(share, 0)}</span>
+      const tip = tf("industryLqHint", { value: lq.toFixed(1) });
+      const badgeClass = lq >= 1.3 ? "hi" : lq <= 0.6 ? "lo" : "mid";
+      const badge = `<span class="lq ${badgeClass}" title="${esc(tip)}">×${lq.toFixed(1)}</span>`;
+      const label = INDUSTRY_LABEL[k] ? t(INDUSTRY_LABEL[k]) : nation.industries?.[k] || k;
+      return `<div class="ind"><span aria-hidden="true">${icon(`i-${k}`, DISTRICT_ICON[k] || "🏢")}</span>
+        <span>${esc(label)}${badge}</span><span class="n">${compact(v)} · ${pct(share, 0)}</span>
@@ -79,4 +103,5 @@
-export const gdpRow = (o) =>
-  o.gdp != null
-    ? `<div class="stat-row"><span class="sl">${icon("y-gold", "💰", { size: 14 })}GDP${o.gdp_year ? ` (${o.gdp_year})` : ""}</span><span><b>${money(o.gdp)}</b>${
-        o.population ? `<span class="cmp">${money(o.gdp / o.population)} per person</span>` : ""}</span></div>`
+export const gdpRow = (o, nation) => {
+  const unit = nation?.yields?.find((y) => y.key === "gold")?.unit || "usd";
+  return o.gdp != null
+    ? `<div class="stat-row"><span class="sl">${icon("y-gold", "💰", { size: 14 })}${t("regionalProductShort")}${o.gdp_year ? ` (${o.gdp_year})` : ""}</span><span><b>${unitValue(unit, o.gdp)}</b>${
+        o.population ? `<span class="cmp">${unitPerPerson(unit, o.gdp, o.population)} ${t("perPerson")}</span>` : ""}</span></div>`
@@ -83,0 +109 @@
+};
@@ -90,4 +116,4 @@
-  const p = (g) => `${g >= 0 ? "+" : "−"}${Math.abs(g * 100).toFixed(1)}%`;
-  const period = yrs ? `${yrs[0]}-${yrs[1]}` : "the last few years";
-  const us = Number.isFinite(n?.growth) ? ` (U.S. ${p(n.growth)})` : "";
-  const tip = `Population change ${period}, Census population estimates: ${p(o.growth)}${us}`;
+  const p = (g) => `${g >= 0 ? "+" : "−"}${pct(Math.abs(g))}`;
+  const period = yrs ? `${yrs[0]}-${yrs[1]}` : t("lastFewYears");
+  const us = Number.isFinite(n?.growth) ? tf("countryGrowthComparison", { value: p(n.growth) }) : "";
+  const tip = tf("populationChangeTooltip", { period, source: t("populationEstimateSource"), value: p(o.growth), country: us });
@@ -95,2 +121,2 @@
-  return ` · <span class="growth ${cls}" title="${esc(tip)}">${o.growth >= 0 ? "▲" : "▼"} ${Math.abs(o.growth * 100).toFixed(1)}%${
-    yrs ? ` <span class="since">since ${yrs[0]}</span>` : ""}</span>`;
+  return ` · <span class="growth ${cls}" title="${esc(tip)}">${o.growth >= 0 ? "▲" : "▼"} ${pct(Math.abs(o.growth))}${
+    yrs ? ` <span class="since">${tf("sinceYearLabel", { year: yrs[0] })}</span>` : ""}</span>`;
@@ -100 +126,2 @@
-  `<div class="cp-pop">${icon("pop", "👥", { size: 16 })} <b>${int(o.population)}</b> people · ${int(o.employed)} employed${extra}</div>`;
+  `<div class="cp-pop">${icon("pop", "👥", { size: 16 })} <b>${o.population == null ? t("noDataLower") : int(o.population)}</b> ${t("population").toLowerCase()}${
+    o.population_year ? ` (${esc(o.population_year)})` : ""} · ${o.employed == null ? t("noDataLower") : int(o.employed)} ${t("employed").toLowerCase()}${extra}</div>`;
@@ -109 +136 @@
-  panel.setAttribute("aria-label", `${spec.kind === "state" ? "State" : "City"}: ${spec.title}`);
+  panel.setAttribute("aria-label", `${spec.kind === "state" ? t("state") : t("city")}: ${spec.title}`);
@@ -114,2 +141,2 @@
-      <button class="icon-btn cp-close" aria-label="Close panel (Esc)" title="Close (Esc)">${icon("close", "✕", { size: 13 })}</button>
-      <div class="cp-kind">${spec.kind === "state" ? "State" : "City"}</div>
+      <button class="icon-btn cp-close" aria-label="${t("closePanel")}" title="${t("closePanel")}">${icon("close", "✕", { size: 13 })}</button>
+      <div class="cp-kind">${spec.kind === "state" ? t("state") : t("city")}</div>
@@ -121 +148 @@
-    <div class="cp-foot">${spec.foot || ""} <a href="#" data-pedia>Almanac ›</a></div>`;
+    <div class="cp-foot">${spec.foot || ""} <a href="#" data-pedia>${t("almanacLink")}</a></div>`;
--- upstream/usaciv/web/js/ui/lenses.js	2026-11-30 21:34:45
+++ web/js/ui/lenses.js	2026-11-30 21:34:45
@@ -3 +3 @@
-import { compact, esc } from "../format.js";
+import { compact, esc, millionKzt } from "../format.js";
@@ -6,0 +7 @@
+import { t } from "../i18n/ru.js";
@@ -16 +17 @@
-  if (v == null || !Number.isFinite(v)) return "no data";
+  if (v == null || !Number.isFinite(v)) return t("noData");
@@ -18 +19 @@
-    case "category": return lens.categories?.[Math.round(v)]?.name ?? "no data";
+    case "category": return lens.categories?.[Math.round(v)]?.name ?? t("noData");
@@ -19,0 +21 @@
+    case "million_kzt": return millionKzt(v);
@@ -53,2 +55,2 @@
-const TERRAIN = { id: null, icon: "terrain", emoji: "🗺️", name: "Terrain" };
-const RECENT_KEY = "civusa.recentLenses";
+const TERRAIN = { id: null, icon: "terrain", emoji: "🗺️", name: t("terrain") };
+const RECENT_KEY = "qazciv.recentLenses";
@@ -100 +102 @@
-      title="${esc(l.name)}${l.id ? " lens" : " (no lens)"}">${glyph(l, 15)}<span>${esc(l.name)}</span></button>`;
+      title="${esc(l.name)}${l.id ? `: ${t("lensSuffix")}` : ` (${t("noLens")})`}">${glyph(l, 15)}<span>${esc(l.name)}</span></button>`;
@@ -107,2 +109,2 @@
-    moreBtn.innerHTML = `${icon("layers", "▤", { size: 15 })}<span>${inRow ? "Lenses" : esc(active.name)}</span><span class="caret" aria-hidden="true">▾</span>`;
-    moreBtn.title = "All lenses (L cycles)";
+    moreBtn.innerHTML = `${icon("layers", "▤", { size: 15 })}<span>${inRow ? t("lensesButton") : esc(active.name)}</span><span class="caret" aria-hidden="true">▾</span>`;
+    moreBtn.title = t("allLenses");
@@ -115 +117 @@
-    if (lenses.some((l) => !known.has(l.group))) groups.push({ id: "__other", name: "Other" });
+    if (lenses.some((l) => !known.has(l.group))) groups.push({ id: "__other", name: t("other") });
@@ -123 +125 @@
-    picker.innerHTML = `<div class="lp-head"><span>Choose a lens</span><button class="icon-btn lp-close" aria-label="Close lens picker">${icon("close", "✕", { size: 12 })}</button></div>
+    picker.innerHTML = `<div class="lp-head"><span>${t("chooseLensTitle")}</span><button class="icon-btn lp-close" aria-label="${t("closeLensPicker")}">${icon("close", "✕", { size: 12 })}</button></div>
@@ -125 +127 @@
-      ${sec({ id: "base", name: "Base map", icon: "terrain" }, [TERRAIN])}
+      ${sec({ id: "base", name: t("baseMap"), icon: "terrain" }, [TERRAIN])}
--- upstream/usaciv/web/js/ui/minimap.js	2026-11-30 21:34:45
+++ web/js/ui/minimap.js	2026-11-30 21:34:45
@@ -37,0 +38 @@
+    const byColor = new Map();
@@ -39,2 +40,4 @@
-      ctx.fillStyle = this.w.colors[i];
-      ctx.fillRect((g.cx(i) - g.W / 2) * k, (g.cy(i) - g.H / 2) * k, cw, ch);
+      const color = this.w.colors[i];
+      let cells = byColor.get(color);
+      if (!cells) byColor.set(color, (cells = []));
+      cells.push(i);
@@ -41,0 +45,4 @@
+    for (const [color, cells] of byColor) {
+      ctx.fillStyle = color;
+      for (const i of cells) ctx.fillRect((g.cx(i) - g.W / 2) * k, (g.cy(i) - g.H / 2) * k, cw, ch);
+    }
--- upstream/usaciv/web/js/ui/pedia.js	2026-11-30 21:34:45
+++ web/js/ui/pedia.js	2026-11-30 21:34:45
@@ -1 +1 @@
-// The Almanac: what every number means and exactly where it comes from.
+// Альманах Казахстана: все пользовательские строки берутся из активной таблицы i18n.
@@ -3,3 +3,3 @@
-import { esc } from "../format.js";
-import { parseHex, luminance } from "../color.js";
-import { icon, glyph } from "./icon.js";
+import { esc, safeHttpUrl } from "../format.js";
+import { icon } from "./icon.js";
+import { getStrings } from "../i18n/ru.js";
@@ -7,7 +6,0 @@
-const COVER_ICON = { forest_deciduous: "l-forest", forest_evergreen: "l-forest", forest_mixed: "l-forest", cropland: "l-farmland", pasture: "l-farmland", urban: "l-developed" };
-// Glyph colour that reads on a resource medallion (dark on light faces such as nuclear yellow or silver).
-const inkOn = (hex) => {
-  try { return /^#[0-9a-f]{6}$/i.test(hex || "") && luminance(parseHex(hex)) > 0.4 ? "#1c1710" : "#f8f0d8"; } catch { return "#f8f0d8"; }
-};
-const CATEGORY = { energy: "Energy", mineral: "Minerals", agri: "Agriculture" };
-
@@ -15,5 +8,3 @@
-  const modal = document.getElementById("pedia");
-  const card = modal.querySelector(".modal-card");
-  const nav = document.getElementById("pedia-nav");
-  const body = document.getElementById("pedia-body");
-  const srcName = (id) => data.sources?.find((s) => s.id === id)?.title || id || "";
+  const S = getStrings();
+  const modal = document.getElementById("pedia"), card = modal.querySelector(".modal-card");
+  const nav = document.getElementById("pedia-nav"), body = document.getElementById("pedia-body");
@@ -21,106 +12,5 @@
-
-  const h2 = (ic, fb, text) => `<h2>${icon(ic, fb, { size: 24 })}<span>${esc(text)}</span></h2>`;
-
-  const pages = {
-    "About this map": () => `
-      ${h2("pedia", "📖", "About this map")}
-      <p>This is the real United States, drawn like a strategy game. Nothing is invented: every tile, city and
-      number comes from public data, listed under <i>Sources</i>.</p>
-      <h4>How it's built</h4>
-      <p>The lower 48 states are projected (Albers equal-area) and cut into ${data.world.grid.cols}×${data.world.grid.rows}
-      hexes, each ${data.world.grid.radius * 2} km corner to corner. Each hex belongs to the state and county under its centre.
-      Terrain comes from elevation samples inside each hex.</p>
-      <p><b>Cities</b> are the metropolitan and micropolitan areas published in the ACS 1-year estimates (the Census Bureau
-      includes areas of roughly 65,000+ people, so a few now fall slightly below that), placed at their principal city. Their numbers cover the whole metro area, not just the city proper.</p>
-      <h4>Controls</h4>
-      <p>Drag or arrow keys / WASD to pan · scroll, +/- or double-click to zoom · click a city or a state to open it ·
-      / or ⌘K to search · L to cycle lenses · R to show or hide resources · ? for all shortcuts · Esc to close.</p>
-      <p>The address bar always holds a link to what you're looking at (lens, selection and view); use <i>Share</i> to copy it
-      or to download a picture.</p>`,
-    Yields: () => `
-      ${h2("y-production", "⚙️", "Yields")}
-      <p>Civilization's yields mapped onto real measures. Job-based yields count <i>residents</i> employed in an industry
-      (where workers live, not where they work). <b>Gold is GDP</b>: output per year, counted where the work is done.</p>
-      <table>${data.nation.yields.map((y) => `<tr><td class="ic" style="color:${esc(y.color)}">${glyph(y, 26)}</td><td><b style="color:${esc(y.color)}">${esc(y.label)}${y.key === "gold" ? " (GDP)" : ""}</b><br>${esc(y.description)}</td></tr>`).join("")}</table>
-      <h4>Amenities &amp; housing</h4>
-      <p>Unemployment = unemployed ÷ civilian labour force (B23025). Rent ÷ income = median gross rent × 12 ÷ median household
-      income: a rough affordability signal, not a household-level burden rate.</p>`,
-    States: () => `
-      ${h2("terrain", "🗺️", "States")}
-      <p>Click any land hex without a city to open its state. A state's numbers are the state totals and medians from the
-      same tables as the cities (${esc(data.nation.vintage)}${data.nation.gdp_vintage ? `; GDP from ${esc(data.nation.gdp_vintage)}` : ""}),
-      not the sum of its cities, so rural areas count too.</p>
-      <p><b>Ranks</b> ("#3 of 49") compare the 48 contiguous states and the District of Columbia; 1 is the largest. Alaska,
-      Hawaii and the territories are not mapped yet, so they are not ranked.</p>
-      <p>Metro areas that cross state lines (New York-Newark, Kansas City, Philadelphia…) are listed under every state they
-      touch, with their whole-metro numbers.</p>
-      ${data.states ? "" : `<p class="muted">This data build has no states.json, so state panels show names and cities only.</p>`}`,
-    Terrain: () => {
-      const t = data.w?.tables || resolveTables(data.world.tables);
-      const hasCover = Array.isArray(data.world.cover);
-      const row = (x) => `<tr><td class="nm">${x.color ? `<span class="swatch" style="background:${esc(x.color)}"></span>` : ""}${
-        COVER_ICON[x.key] ? icon(COVER_ICON[x.key], "", { size: 15 }) + " " : ""}<b>${esc(x.name)}</b></td><td>${esc(x.rule || "")}</td></tr>`;
-      return `
-      ${h2("terrain", "🗺️", "Terrain")}
-      <p>Each hex averages the ETOPO1 elevation samples inside it. Relief comes from the mean elevation and roughness
-      (standard deviation) of those samples; shading comes from elevation differences with neighbouring hexes, lit from the
-      north-west.</p>
-      <h4>${icon("l-forest", "🌲", { size: 16 })} Land cover</h4>
-      ${hasCover
-        ? `<p>The base colour of each hex is its dominant land-cover group: the largest group among the land samples inside it.
-           Small symbols show the mix: trees scale with the forest share, and fields, reeds, shrubs and grass tufts mark farmland,
-           wetland, scrub and grassland.</p>
-           <table>${t.cover.filter((x) => x.id > 0).map(row).join("")}</table>`
-        : `<p class="muted">This data build has no land-cover layer yet; land is coloured by elevation.</p>`}
-      <h4>Relief</h4>
-      <table>${t.relief.map(row).join("")}</table>
-      <h4>${icon("r-hydro", "💧", { size: 16 })} Water</h4>
-      <table>${t.water.filter((x) => x.id > 0).map(row).join("")}</table>
-      <h4>Beyond the borders</h4>
-      <p class="muted">Foreign land (Canada, Mexico, and in the Caribbean Cuba and the Bahamas) is drawn under a light fog:
-      it is shown for context and not mapped in detail.</p>`;
-    },
-    Lenses: () => `
-      ${h2("layers", "▤", "Lenses")}
-      <p>Lenses recolour the map by one measure, built from county data (${esc(data.lenses.vintage)}). Each hex is sampled
-      at 7 points. A county covering some of them is assumed to cover that share of the hex. Small dense counties that no
-      sample hits (Manhattan, Virginia's independent cities) are added to the hex containing their centre. Income and home
-      value are averaged over the counties in a hex, weighted by population.</p>
-      <p>The legend shows how many hexes fall at each value. Hover or drag on it to show only that range on the map.</p>
-      ${(data.lenses.groups || [{ id: null, name: "" }]).map((g) => {
-        const ls = data.lenses.lenses.filter((l) => !g.id || l.group === g.id);
-        if (!ls.length) return "";
-        return `${g.name ? `<h3 class="grp">${icon(`g-${g.id}`, "", { size: 16 })} ${esc(g.name)}</h3>` : ""}${ls.map((l) => `
-          <div class="lens-entry"><div class="le-ic">${glyph(l, 26)}</div><div>
-          <h4>${esc(l.name)}</h4><p>${esc(l.description)}<br>
-          <i class="le-ramp" style="background:linear-gradient(90deg, ${(l.ramp || []).map(esc).join(",")})"></i>
-          <span class="muted">Scale: ${esc(l.scale)}, ${l.domain[0].toLocaleString()}-${l.domain[1].toLocaleString()} ${esc(l.unit)}${
-            l.higher_is === "good" ? " · higher is better" : l.higher_is === "bad" ? " · higher is worse" : ""}${l.source ? " · " + esc(srcName(l.source)) : ""}</span></p></div></div>`).join("")}`;
-      }).join("")}`,
-    Resources: () => {
-      const r = data.resources;
-      if (!r?.types?.length) return `${h2("resources", "⛏️", "Resources")}<p class="muted">This data build has no resources layer.</p>`;
-      const count = new Map();
-      for (const it of r.items || []) count.set(it.type, (count.get(it.type) || 0) + 1);
-      const cats = [...new Set(r.types.map((t) => t.category || "other"))];
-      return `
-      ${h2("resources", "⛏️", "Resources")}
-      <p>Resources mark the country's biggest power plants, mines and oil &amp; gas fields on the tiles where they are.
-      Only meaningful sites are shown: each type's threshold is in its description. When zoomed out, a hex shows its
-      highest-ranked resource; zoom in to see more. Press <b>R</b> to show or hide them.</p>
-      ${cats.map((c) => `<h4>${esc(CATEGORY[c] || c)}</h4><table class="res-table">
-        <tr><th></th><th>Type</th><th>What counts</th><th>Sites</th></tr>
-        ${r.types.filter((t) => (t.category || "other") === c).map((t) => `<tr>
-          <td class="ic"><span class="res-ic" style="background:${esc(t.color || "#24384f")};color:${inkOn(t.color)}">${glyph(t, 20)}</span></td>
-          <td class="nm"><b>${esc(t.name)}</b>${t.unit ? `<br><span class="muted">value in ${esc(t.unit)}</span>` : ""}</td>
-          <td>${esc(t.description || "")}<br><span class="muted">Source: ${esc(srcName(t.source))}</span></td>
-          <td class="num">${count.get(t.id) || 0}</td></tr>`).join("")}</table>`).join("")}`;
-    },
-    Sources: () => `
-      ${h2("pedia", "📖", "Sources")}
-      ${data.sources.map((s) => `
-        <h4>${esc(s.title)}</h4>
-        <p>${esc(s.description)}<br>
-        <span class="muted">${esc(s.publisher)} · ${esc(s.license)}${s.vintage ? " · " + esc(s.vintage) : ""} ·
-        <a href="${esc(s.homepage)}" target="_blank" rel="noopener">homepage</a></span></p>
-        <table>${(s.files || []).map((f) => `<tr><td><code>${esc(f.url)}</code></td><td class="muted" style="white-space:nowrap">${esc((f.retrieved || "").slice(0, 10))}<br>${((f.bytes || 0) / 1e6).toFixed(1)} MB</td></tr>`).join("")}</table>`).join("")}`,
+  const h = (text) => `<h2>${icon("pedia", "📖", { size: 24 })}<span>${esc(text)}</span></h2>`;
+  const source = (s) => {
+    const homepage = safeHttpUrl(s.homepage);
+    const link = homepage ? `<a href="${esc(homepage)}" target="_blank" rel="noopener">${esc(S.pediaHomepage)}</a>` : esc(S.noData);
+    return `<h4>${esc(s.title)}</h4><p>${esc(s.description)}<br><span class="muted">${esc(s.publisher)} · ${esc(s.license)}${s.vintage ? ` · ${esc(s.vintage)}` : ""} · ${link}</span></p>`;
@@ -128,10 +18,20 @@
-
-  const show = (name) => {
-    if (!pages[name]) name = "About this map";
-    body.innerHTML = pages[name]();
-    body.scrollTop = 0;
-    nav.querySelectorAll("button").forEach((b) => {
-      const on = b.dataset.page === name;
-      b.classList.toggle("active", on);
-      b.setAttribute("aria-current", on ? "page" : "false");
-    });
+  const bytes = (n) => n == null ? S.noData : n < 1024 ? `${n} B` : n < 1048576 ? `${(n / 1024).toFixed(1)} KB` : `${(n / 1048576).toFixed(1)} MB`;
+  const fileRows = (files = []) => files.length ? `<table><thead><tr><th>${esc(S.pediaFileUrl)}</th><th>${esc(S.pediaRetrieved)}</th><th>${esc(S.pediaSha256)}</th><th>${esc(S.pediaSize)}</th></tr></thead><tbody>${files.map((f) => {
+    const url = safeHttpUrl(f.url), label = `<code>${esc(f.file || f.url)}</code>`;
+    return `<tr><td>${url ? `<a href="${esc(url)}" target="_blank" rel="noopener">${label}</a>` : label}</td><td>${esc(f.retrieved || S.noData)}</td><td><code>${esc(f.sha256 || S.noData)}</code></td><td>${esc(bytes(f.bytes))}</td></tr>`;
+  }).join("")}</tbody></table>` : `<p class="muted">${esc(S.noData)}</p>`;
+  const sourceIds = new Set((data.sources || []).map((s) => s.id));
+  const unavailable = () => `<h3>${esc(S.pediaUnavailable)}</h3><table>${[
+    [S.pediaTrade, S.pediaTradeReason],
+    ...(!sourceIds.has("kz_osm_landuse") ? [[S.pediaMilitary, S.pediaMilitaryReason]] : []),
+    [S.pediaDisasters, S.pediaDisastersReason],
+    ...(!(data.resources?.items || []).length ? [[S.pediaResources, S.pediaResourcesReason]] : []),
+  ].map(([name, reason]) => `<tr><td><b>${esc(name)}</b></td><td>${esc(reason)}</td></tr>`).join("")}</table>`;
+  const rules = () => {
+    const entries = [
+      ...(data.infrastructure?.rules ? Object.entries(data.infrastructure.rules) : []),
+      ...((data.wonders?.rules || []).map((r) => [r.id, r.text])),
+      ...((data.resources?.types || []).map((r) => [r.name, r.description])),
+    ];
+    const resourceNote = data.resources?.summary?.note;
+    return `<h3>${esc(S.pediaRules)}</h3>${entries.length ? `<table>${entries.map(([name, text]) => `<tr><td><b>${esc(name)}</b></td><td>${esc(text)}</td></tr>`).join("")}</table>` : ""}${resourceNote ? `<p class="muted">${esc(resourceNote)}</p>` : ""}`;
@@ -139,4 +39,3 @@
-  nav.innerHTML = `<div class="hd">Almanac</div>` + Object.keys(pages).map((p) => `<button data-page="${esc(p)}">${esc(p)}</button>`).join("");
-  nav.onclick = (e) => {
-    const b = e.target.closest("button[data-page]");
-    if (b) show(b.dataset.page);
+  const terrain = () => {
+    const x = data.w?.tables || resolveTables(data.world.tables), row = (v) => `<tr><td><b>${esc(v.name)}</b></td><td>${esc(v.rule || "")}</td></tr>`;
+    return `${h(S.pediaTerrainTab)}<p>${esc(S.pediaTerrainText)}</p><h4>${esc(S.pediaCover)}</h4><table>${x.cover.filter((v) => v.id).map(row).join("")}</table><h4>${esc(S.pediaWater)}</h4><table>${x.water.filter((v) => v.id).map(row).join("")}</table>`;
@@ -144,5 +43,8 @@
-  const close = () => {
-    if (modal.hidden) return;
-    modal.hidden = true;
-    if (restoreFocus && document.contains(restoreFocus)) restoreFocus.focus();
-    restoreFocus = null;
+  const pages = {
+    [S.pediaMap]: () => `${h(S.pediaMap)}<p>${esc(S.pediaKzAbout)}</p><p>${esc(S.pediaKzCities)}</p><p>${esc(S.pediaKzMetrics)}</p><p>${esc(S.pediaCredit)}</p>`,
+    [S.pediaYields]: () => `${h(S.pediaYields)}<p>${esc(S.pediaKzMetrics)}</p><table>${(data.nation?.yields || []).map((y) => `<tr><td><b>${esc(y.label)}</b></td><td>${esc(y.description || S.noData)}</td></tr>`).join("")}</table>`,
+    [S.pediaStates]: () => `${h(S.pediaStates)}<p>${esc(S.stateRanks.replace("{count}", String(data.states?.length || 0)))}</p><p>${esc(S.pediaKzMetrics)}</p>`,
+    [S.pediaTerrainTab]: terrain,
+    [S.pediaLenses]: () => `${h(S.pediaLenses)}<p>${esc(S.pediaKzLenses)}</p>${(data.lenses?.lenses || []).map((l) => `<h4>${esc(l.name)}</h4><p>${esc(l.description || "")}<br><span class="muted">${esc(l.unit || "")} · ${esc(l.source || "")}</span></p>`).join("") || `<p class="muted">${esc(S.noData)}</p>`}`,
+    [S.pediaResources]: () => `${h(S.pediaResources)}<p>${esc(S.pediaResCoverage)}</p>${rules()}${unavailable()}`,
+    [S.pediaSourcesTab]: () => `${h(S.pediaSourcesTab)}<p>${esc(S.pediaSourcesIntro)}</p>${(data.sources || []).map((s) => `${source(s)}${fileRows(s.files)}`).join("")}${rules()}${unavailable()}`,
@@ -150,25 +52,6 @@
-  modal.onclick = (e) => {
-    if (e.target === modal || e.target.closest("[data-close]")) close();
-  };
-  // Keep Tab inside the dialog.
-  modal.addEventListener("keydown", (e) => {
-    if (e.key !== "Tab") return;
-    const f = [...card.querySelectorAll("button, a[href], [tabindex]:not([tabindex='-1'])")].filter((x) => x.offsetParent);
-    if (!f.length) return;
-    const first = f[0], last = f[f.length - 1];
-    if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
-    else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
-  });
-
-  return {
-    open(page = "About this map") {
-      if (modal.hidden) restoreFocus = document.activeElement;
-      show(page);
-      modal.hidden = false;
-      (nav.querySelector("button.active") || card.querySelector("[data-close]"))?.focus();
-    },
-    close,
-    get isOpen() {
-      return !modal.hidden;
-    },
-  };
+  const show = (name) => { if (!pages[name]) name = S.pediaMap; body.innerHTML = pages[name](); body.scrollTop = 0; nav.querySelectorAll("button").forEach((b) => b.classList.toggle("active", b.dataset.page === name)); };
+  nav.innerHTML = `<div class="hd">${esc(S.pediaTitle)}</div>` + Object.keys(pages).map((p) => `<button data-page="${esc(p)}">${esc(p)}</button>`).join("");
+  nav.onclick = (e) => { const b = e.target.closest("button[data-page]"); if (b) show(b.dataset.page); };
+  const close = () => { modal.hidden = true; if (restoreFocus && document.contains(restoreFocus)) restoreFocus.focus(); restoreFocus = null; };
+  modal.onclick = (e) => { if (e.target === modal || e.target.closest("[data-close]")) close(); };
+  return { open(page = S.pediaMap) { if (modal.hidden) restoreFocus = document.activeElement; show(page); modal.hidden = false; nav.querySelector("button.active")?.focus(); }, close, get isOpen() { return !modal.hidden; } };
--- upstream/usaciv/web/js/ui/statePanel.js	2026-11-30 21:34:45
+++ web/js/ui/statePanel.js	2026-11-30 21:59:21
@@ -4,0 +5 @@
+import { t, tf, localizedName } from "../i18n/ru.js";
@@ -18 +19 @@
-  const name = st.name || geo.name || "State";
+  const name = localizedName(st, localizedName(geo, t("stateFallback")));
@@ -26 +27 @@
-          const multi = (c.states || []).length > 1 ? `<span class="muted"> · ${esc(c.states.join("-"))}</span>` : "";
+          const multi = (c.states || []).length > 1 ? `<span class="muted"> · ${esc(c.states.join(", "))}</span>` : "";
@@ -28 +29 @@
-            <span class="cr-name">${isCapital(c) ? "★ " : ""}${esc(c.name)}${multi}</span>
+            <span class="cr-name">${isCapital(c) ? "★ " : ""}${esc(localizedName(c, c.name))}${multi}</span>
@@ -32 +33 @@
-    : `<p class="muted">No metro or micro areas in this state's data.</p>`;
+    : `<p class="muted">${t("stateCitiesEmpty")}</p>`;
@@ -39 +40 @@
-    sub: `${esc(abbr)}${geo.fips ? ` · FIPS ${esc(geo.fips)}` : ""}`,
+    sub: `${esc(abbr)}${geo.fips ? ` · ${t("kato")} ${esc(geo.fips)}` : ""}`,
@@ -42,5 +43,6 @@
-      st.yields && { title: "Yields · rank among states", html: `<div class="yield-grid">${yieldGrid(nation, st.yields, st.ranks, count)}</div>` },
-      hasEcon && { title: "Amenities &amp; Housing", html: amenities(st, n) + gdpRow(st) },
-      st.jobs && { title: "Top industries · where people work", html: industries(st, nation, 8) },
-      { title: "Biggest cities", html: cityRows },
-      !hasEcon && { title: "Data", html: `<p class="muted">State statistics are not in this data build (states.json is missing).</p>` },
+      st.yields && { title: t("stateYields"), html: `<div class="yield-grid">${yieldGrid(nation, st.yields, st.ranks, count)}</div>` },
+      hasEcon && { title: t("stateLiving"), html: amenities(st, n) + gdpRow(st, nation) },
+      st.support_coverage != null && { title: t("stateSupport"), html: `<p>${tf("stateSupportValue", { value: st.support_coverage })}</p>` },
+      st.jobs && { title: t("stateIndustries"), html: industries(st, nation, 8) },
+      { title: t("stateCities"), html: cityRows },
+      !hasEcon && { title: t("stateData"), html: `<p class="muted">${t("stateMissing")}</p>` },
@@ -48 +50 @@
-    foot: `Source: ${esc(nation.vintage)}${nation.gdp_vintage ? `; GDP: ${esc(nation.gdp_vintage)}` : ""}. Ranks are among the ${count} mapped states + DC (1 = largest).`,
+    foot: `${t("stateSource")}: ${esc(nation.vintage)}. ${tf("stateRanks", { count })}`,
--- upstream/usaciv/web/js/ui/tooltip.js	2026-11-30 21:34:45
+++ web/js/ui/tooltip.js	2026-11-30 21:34:45
@@ -4,0 +5 @@
+import { t, tf } from "../i18n/ru.js";
@@ -14 +15 @@
-  if (city) lines.push(`<b>${esc(city.name)}</b> <span class="muted">· ${popShort(city.population)} people</span>`);
+  if (city) lines.push(`<b>${esc(city.name)}</b> <span class="muted">· ${tf("residentsCount", { value: popShort(city.population) })}</span>`);
@@ -18,2 +19,2 @@
-    const depth = raw.elev[i] < 0 ? ` <span class="muted">· ${int(-raw.elev[i])} m deep</span>` : "";
-    lines.push(`<b>${esc(nameOf(w.tables.water, wt) || "Water")}</b>${depth}`);
+    const depth = raw.elev[i] < 0 ? ` <span class="muted">· ${tf("depthMeters", { value: int(-raw.elev[i]) })}</span>` : "";
+    lines.push(`<b>${esc(nameOf(w.tables.water, wt) || t("water"))}</b>${depth}`);
@@ -23,2 +24,2 @@
-    const terrain = [cover, relief].filter(Boolean).join(" · ") || (relief ?? "Land");
-    lines.push(`<b>${esc(terrain)}</b> <span class="muted">· ${int(raw.elev[i])} m</span>`);
+    const terrain = [cover, relief].filter(Boolean).join(" · ") || (relief ?? t("land"));
+    lines.push(`<b>${esc(terrain)}</b> <span class="muted">· ${tf("meters", { value: int(raw.elev[i]) })}</span>`);
@@ -30 +31,4 @@
-    if (lens) lines.push(`${glyph(lens, 13)} ${esc(lens.name)}: <b>${formatLensValue(lens, lens.values[i])}</b>`);
+    if (lens) {
+      lines.push(`${glyph(lens, 13)} ${esc(lens.name)}: <b>${formatLensValue(lens, lens.values[i])}</b>`);
+      if (lens.description) lines.push(`<span class="muted">${esc(lens.description)}</span>`);
+    }
@@ -32 +36 @@
-    lines.push(`<span class="muted">Beyond the borders (not mapped)</span>`);
+    lines.push(`<span class="muted">${t("outsideMap")}</span>`);
@@ -43 +47 @@
-    if (res.length > 4) lines.push(`<span class="muted">+${res.length - 4} more</span>`);
+    if (res.length > 4) lines.push(`<span class="muted">${tf("moreCount", { value: res.length - 4 })}</span>`);
@@ -45,2 +49,2 @@
-  if (city) lines.push(`<span class="muted">Click to open the city</span>`);
-  else if (o >= 0) lines.push(`<span class="muted">Click to open ${esc(raw.states[o].name)}</span>`);
+  if (city) lines.push(`<span class="muted">${t("openCityHint")}</span>`);
+  else if (o >= 0) lines.push(`<span class="muted">${esc(tf("openRegionHint", { name: raw.states[o].name }))}</span>`);
@@ -61 +65 @@
-  show(mx, my, `<b>${esc(city.full)}</b><br><span class="muted">Click to open the city</span>`);
+  show(mx, my, `<b>${esc(city.full)}</b><br><span class="muted">${t("openCityHint")}</span>`);
--- upstream/usaciv/web/js/ui/topbar.js	2026-11-30 21:34:45
+++ web/js/ui/topbar.js	2026-11-30 21:34:45
@@ -3,0 +4 @@
+import { t } from "../i18n/ru.js";
@@ -10 +11,2 @@
-    const tip = `${d.name}: ${d.description} Click for the report.`;
+    const missing = d.value == null || !Number.isFinite(d.value);
+    const tip = `${d.name}: ${missing ? t("noDataLower") : d.description} ${t("reportHint")}`;
@@ -12 +14 @@
-      title="${esc(tip)}" aria-label="${esc(d.name)}: ${esc(value)}. Open the report">
+      title="${esc(tip)}" aria-label="${esc(d.name)}: ${esc(missing ? t("noDataLower") : value)}. ${t("openReport")}">
@@ -23 +25 @@
-  document.getElementById("turn").innerHTML = `Turn <b>${esc(nation.year ?? "")}</b> · ${esc(nation.vintage || "")}`;
+  document.getElementById("turn").innerHTML = `${t("turn")} <b>${esc(nation.year ?? "")}</b> · ${esc(nation.vintage || "")}`;
--- upstream/usaciv/web/js/ui/yieldReport.js	2026-11-30 21:34:45
+++ web/js/ui/yieldReport.js	2026-11-30 21:34:45
@@ -6 +6 @@
-import { compact, dollars, esc, int, money, pct } from "../format.js";
+import { compact, dollars, esc, int, money, pct, tenge, unitPerPerson, unitValue } from "../format.js";
@@ -9,0 +10 @@
+import { localizedYieldName, t, tf } from "../i18n/ru.js";
@@ -14 +15 @@
-const GDP_ROWS = 8; // industries shown before "Show all"
+const GDP_ROWS = 8; // industries shown before the expansion control
@@ -21,7 +22,7 @@
-  population: [{ id: "people", label: "People" }],
-  gold: [{ id: "economy", label: "Economy" }],
-  food: [{ id: "land", label: "Land" }, { id: "economy", label: "Economy (farming)", industry: "agriculture" }],
-  production: [{ id: "economy", label: "Economy (manufacturing)", industry: "manufacturing" }, { id: "energy", label: "Energy & Resources" }],
-  science: [{ id: "knowledge", label: "Knowledge" }],
-  culture: [{ id: "economy", label: "Economy (arts)", industry: "arts" }],
-  unemployment: [{ id: "prosperity", label: "Prosperity" }],
+  population: [{ id: "people", labelKey: "advisorRolePeople" }],
+  gold: [{ id: "economy", labelKey: "advisorRoleEconomy" }],
+  food: [{ id: "land", labelKey: "advisorRoleLand" }, { id: "economy", labelKey: "advisorEconomyFarming", industry: "agriculture" }],
+  production: [{ id: "economy", labelKey: "advisorEconomyManufacturing", industry: "manufacturing" }, { id: "energy", labelKey: "advisorRoleEnergy" }],
+  science: [{ id: "knowledge", labelKey: "advisorRoleKnowledge" }],
+  culture: [{ id: "economy", labelKey: "advisorEconomyArts", industry: "arts" }],
+  unemployment: [{ id: "prosperity", labelKey: "advisorRoleProsperity" }],
@@ -50 +51 @@
-  if (def.unit === "usd") return money(v);
+  if (def.unit === "usd" || def.unit === "million_kzt") return unitValue(def.unit, v);
@@ -58,11 +59,14 @@
-  const yields = (nation?.yields || []).map((y) => ({
-    key: y.key,
-    label: y.label,
-    name: y.key === "gold" ? `${y.label} (GDP)` : y.label,
-    color: y.color,
-    yield: y,
-    unit: y.unit,
-    description: y.description || "",
-    source: y.key === "gold" ? nation.gdp_vintage || nation.vintage || "" : nation.vintage || "",
-    value: y.key === "gold" ? n.gdp ?? n.yields?.gold ?? null : n.yields?.[y.key] ?? null,
-  }));
+  const yields = (nation?.yields || []).map((y) => {
+    const label = localizedYieldName(y.key, y.label);
+    return {
+      key: y.key,
+      label,
+      name: y.key === "gold" ? `${label} (${t("regionalProductShort")})` : label,
+      color: y.color,
+      yield: y,
+      unit: y.unit,
+      description: y.description || "",
+      source: y.key === "gold" ? nation.gdp_vintage || nation.vintage || "" : nation.vintage || "",
+      value: y.key === "gold" ? n.gdp ?? n.yields?.gold ?? null : n.yields?.[y.key] ?? null,
+    };
+  });
@@ -71,2 +75,2 @@
-      key: "population", label: "Population", name: "Population", color: "#e8dcc0", iconId: "pop", emoji: "👥", unit: "people",
-      description: "Residents (ACS B01003).", source: nation?.vintage || "", value: n.population ?? null,
+      key: "population", label: t("population"), name: t("population"), color: "#e8dcc0", iconId: "pop", emoji: "👥", unit: "people",
+      description: t("populationDescription"), source: nation?.vintage || "", value: n.population ?? null,
@@ -76,2 +80,2 @@
-      key: "unemployment", label: "Unemployment", name: "Unemployment rate", color: "#e8dcc0", iconId: "unemployment", emoji: "😐",
-      unit: "rate", description: "Unemployed ÷ civilian labour force (ACS B23025).", source: nation?.vintage || "", value: n.unemployment ?? null,
+      key: "unemployment", label: t("unemployment"), name: t("unemploymentRate"), color: "#e8dcc0", iconId: "unemployment", emoji: "😐",
+      unit: "rate", description: t("unemploymentDescription"), source: nation?.vintage || "", value: n.unemployment ?? null,
@@ -83 +87 @@
-  const full = (gdp ? nation.gdp_industries?.[k] : null) || nation.industries?.[k] || (k === "government" ? "Government" : k);
+  const full = (gdp ? nation.gdp_industries?.[k] : null) || nation.industries?.[k] || (k === "government" ? t("government") : k);
@@ -118 +122 @@
-  const label = hasDC ? "States & DC" : "States";
+  const label = t(hasDC ? "reportStatesAndCapital" : "reportStates");
@@ -120,3 +124,5 @@
-  const missing = [["AK", "Alaska"], ["HI", "Hawaii"]].filter(([a]) => !abbrs.has(a)).map(([, name]) => name);
-  const outside = missing.length ? missing.join(" and ") : `${compact(n.population - sum)} residents`;
-  const what = `${st.length - (hasDC ? 1 : 0)} states on the map${hasDC ? " + DC" : ""}`;
+  const missing = ["AK", "HI"].filter((abbr) => !abbrs.has(abbr));
+  const outside = missing.length ? missing.join(t("reportAnd")) : tf("reportScopeResidents", { value: compact(n.population - sum) });
+  const what = tf("reportScopeMap", {
+    count: st.length - (hasDC ? 1 : 0), capital: hasDC ? t("reportCapitalSuffix") : "",
+  });
@@ -124,2 +130,2 @@
-    label, inMap: `${hasDC ? "Map states & DC" : "Map states"}`,
-    note: `Ranks the ${what}; ${outside} ${missing.length > 1 ? "are" : "is"} in the U.S. total but not ranked.`,
+    label, inMap: t(hasDC ? "reportMapStatesAndCapital" : "reportMapStates"),
+    note: tf("reportScopeNote", { map: what, outside }),
@@ -166 +172 @@
-  else if (def.unit === "usd") reportGold(rep, nation, n, st, metros);
+  else if (def.unit === "usd" || def.unit === "million_kzt") reportGold(rep, nation, n, st, metros);
@@ -173,2 +179,2 @@
-  const since = yrs ? ` since ${yrs[0]}` : "";
-  if (fin(n.growth)) rep.context.push(`${signedPct(n.growth)}${since} (Census population estimates)`);
+  const since = yrs ? tf("populationSince", { year: yrs[0] }) : "";
+  if (fin(n.growth)) rep.context.push(`${signedPct(n.growth)}${since} (${t("populationEstimateSource")})`);
@@ -176 +182 @@
-  if (emp != null) rep.context.push(`${compact(n.employed)} employed, ${pct(emp)} of residents`);
+  if (emp != null) rep.context.push(tf("employedResidentsContext", { employed: compact(n.employed), share: pct(emp) }));
@@ -183 +189 @@
-  if (fin(n.growth)) groups.push({ rows: [{ label: "United States", value: n.growth, text: signedPct(n.growth), tone: n.growth >= 0 ? "good" : "bad", strong: true }] });
+  if (fin(n.growth)) groups.push({ rows: [{ label: t("country"), value: n.growth, text: signedPct(n.growth), tone: n.growth >= 0 ? "good" : "bad", strong: true }] });
@@ -188,2 +194,2 @@
-    groups.push({ title: `Fastest-growing ${what}`, rows: top.map((x) => row(x)) });
-    groups.push({ title: bottom.every((x) => x.v < 0) ? `Shrinking ${what}` : `Slowest-growing ${what}`, rows: bottom.map((x) => row(x)) });
+    groups.push({ title: tf("fastestGrowingAreas", { areas: what }), rows: top.map((x) => row(x)) });
+    groups.push({ title: tf(bottom.every((x) => x.v < 0) ? "shrinkingAreas" : "slowestGrowingAreas", { areas: what }), rows: bottom.map((x) => row(x)) });
@@ -191,3 +197,3 @@
-  extremes(sorted(st, g), "states");
-  extremes(sorted(metros, g, METRO_MIN), `metros (${compact(METRO_MIN)}+)`);
-  if (groups.length) rep.breakdown = { title: yrs ? `Population change ${yrs[0]}-${yrs[1]}` : "Population change", note: rep.scope.note, groups };
+  extremes(sorted(st, g), t("regionsLower"));
+  extremes(sorted(metros, g, METRO_MIN), tf("citiesMinimum", { value: compact(METRO_MIN) }));
+  if (groups.length) rep.breakdown = { title: yrs ? tf("populationChangeYears", { from: yrs[0], to: yrs[1] }) : t("populationChange"), note: rep.scope.note, groups };
@@ -196 +202 @@
-    { id: "abs", label: "Largest", states: rank(st, (o) => o.population), metros: rank(metros, (o) => o.population) },
+    { id: "abs", label: t("largest"), states: rank(st, (o) => o.population), metros: rank(metros, (o) => o.population) },
@@ -198 +204 @@
-      id: "rel", label: "Fastest growing", hint: `Population change${since}; metros of ${compact(METRO_MIN)}+ people.`,
+      id: "rel", label: t("fastestGrowing"), hint: tf("populationChangeHint", { since, value: compact(METRO_MIN) }),
@@ -206 +212 @@
-  if (fin(n.unemployment) && n.unemployment > 0) rep.context.push(`About 1 in ${Math.round(1 / n.unemployment)} people in the labour force is out of work`);
+  if (fin(n.unemployment) && n.unemployment > 0) rep.context.push(tf("unemploymentContext", { value: Math.round(1 / n.unemployment) }));
@@ -208 +214 @@
-  if (ss.length >= 2) rep.context.push(`${rep.scope.note ? rep.scope.inMap : rep.scope.label} range from ${pct(ss.at(-1).v)} to ${pct(ss[0].v)}`);
+  if (ss.length >= 2) rep.context.push(tf("rangeFromTo", { areas: rep.scope.note ? rep.scope.inMap : rep.scope.label, from: pct(ss.at(-1).v), to: pct(ss[0].v) }));
@@ -212 +218 @@
-  const spread = (list) => (list.length >= 3 ? [row("Highest", list[0]), row("Median", list[Math.floor(list.length / 2)]), row("Lowest", list.at(-1))] : []);
+  const spread = (list) => (list.length >= 3 ? [row(t("highest"), list[0]), row(t("median"), list[Math.floor(list.length / 2)]), row(t("lowest"), list.at(-1))] : []);
@@ -214 +220 @@
-  if (fin(n.unemployment)) groups.push({ rows: [{ label: "United States", value: n.unemployment, text: pct(n.unemployment), strong: true }] });
+  if (fin(n.unemployment)) groups.push({ rows: [{ label: t("country"), value: n.unemployment, text: pct(n.unemployment), strong: true }] });
@@ -217,2 +223,2 @@
-  if (mRows.length) groups.push({ title: `Large metros (${compact(BIG_METRO_MIN)}+)`, rows: mRows });
-  if (groups.length) rep.breakdown = { title: "Spread", note: rep.scope.note, groups };
+  if (mRows.length) groups.push({ title: tf("largeCities", { value: compact(BIG_METRO_MIN) }), rows: mRows });
+  if (groups.length) rep.breakdown = { title: t("spread"), note: rep.scope.note, groups };
@@ -220 +226 @@
-  const hint = `Metros of ${compact(BIG_METRO_MIN)}+ people.`;
+  const hint = tf("citiesOfPeople", { value: compact(BIG_METRO_MIN) });
@@ -223,2 +229,2 @@
-    { id: "abs", label: "Highest", hint, states: rank(st, u, o), metros: rank(metros, u, { ...o, min: BIG_METRO_MIN }) },
-    { id: "rel", label: "Lowest", hint, states: rank(st, u, { ...o, asc: true }), metros: rank(metros, u, { ...o, asc: true, min: BIG_METRO_MIN }) },
+    { id: "abs", label: t("highest"), hint, states: rank(st, u, o), metros: rank(metros, u, { ...o, min: BIG_METRO_MIN }) },
+    { id: "rel", label: t("lowest"), hint, states: rank(st, u, { ...o, asc: true }), metros: rank(metros, u, { ...o, asc: true, min: BIG_METRO_MIN }) },
@@ -230,0 +237,2 @@
+  const currency = (v, full = false) => unitValue(rep.def.unit, v, { full });
+  const perPersonText = (v, population, full = false) => unitPerPerson(rep.def.unit, v, population, { full });
@@ -233,3 +241,3 @@
-  const years = n.gdp_year && popYear && n.gdp_year !== popYear ? `${n.gdp_year} GDP ÷ ${popYear} residents` : "GDP ÷ residents";
-  if (pp != null) rep.context.push(`${money(pp)} per person (${years})`);
-  if (n.gdp_year) rep.context.push(`Year ${n.gdp_year}, current dollars`);
+  const years = n.gdp_year && popYear && n.gdp_year !== popYear ? `${n.gdp_year} ${t("regionalProductShort")} ÷ ${popYear}` : t("regionalProductPerPerson");
+  if (pp != null) rep.context.push(`${perPersonText(rep.total, n.population)} ${t("perPerson")} (${years})`);
+  if (n.gdp_year) rep.context.push(tf("yearCurrentPrices", { year: n.gdp_year }));
@@ -243 +251 @@
-      return { label, full, iconId: industryIcon(k), emoji: DISTRICT_ICON[k] || "•", value: v, text: money(v), sub: s != null ? pct(s) : "" };
+      return { label, full, iconId: industryIcon(k), emoji: DISTRICT_ICON[k] || "•", value: v, text: currency(v), sub: s != null ? pct(s) : "" };
@@ -245 +253 @@
-  if (rows.length) rep.breakdown = { title: "GDP by industry", groups: [{ rows }], collapseAfter: GDP_ROWS };
+  if (rows.length) rep.breakdown = { title: t("regionalProductByIndustry"), groups: [{ rows }], collapseAfter: GDP_ROWS };
@@ -247,0 +256,2 @@
+  const perPersonFmt = (v) => rep.def.unit === "million_kzt" ? tenge(v * 1_000_000) : currency(v);
+  const perPersonExact = (v) => rep.def.unit === "million_kzt" ? `${Math.round(v * 1_000_000).toLocaleString("ru-RU")} ₸` : currency(v, true);
@@ -249 +259 @@
-    { id: "abs", label: "Largest GDP", states: rank(st, gdp, { fmt: money, exact: dollars }), metros: rank(metros, gdp, { fmt: money, exact: dollars }) },
+    { id: "abs", label: t("largestRegionalProduct"), states: rank(st, gdp, { fmt: currency, exact: (v) => currency(v, true) }), metros: rank(metros, gdp, { fmt: currency, exact: (v) => currency(v, true) }) },
@@ -251,2 +261,3 @@
-      id: "rel", label: "Per person", hint: `${years}; metros of ${compact(METRO_MIN)}+ people.`,
-      states: rank(st, perPerson, { fmt: money, exact: dollars }), metros: rank(metros, perPerson, { fmt: money, exact: dollars, min: METRO_MIN }),
+      id: "rel", label: t("perPersonLabel"), hint: `${years}; ${tf("citiesOfPeople", { value: compact(METRO_MIN) })}`,
+      states: rank(st, perPerson, { fmt: perPersonFmt, exact: perPersonExact }),
+      metros: rank(metros, perPerson, { fmt: perPersonFmt, exact: perPersonExact, min: METRO_MIN }),
@@ -260 +271 @@
-  if (nShare != null) rep.context.push(`${pct(nShare)} of the ${compact(n.employed)} employed`);
+  if (nShare != null) rep.context.push(tf("employedShare", { share: pct(nShare), value: compact(n.employed) }));
@@ -262 +273 @@
-  if (per1k != null) rep.context.push(`${Math.round(per1k * 1000)} per 1,000 residents`);
+  if (per1k != null) rep.context.push(tf("perThousandResidents", { value: Math.round(per1k * 1000) }));
@@ -268 +279 @@
-    rep.context.push(`${inds.length > 1 ? "These industries produce" : "The industry produces"} ${money(sum)} of GDP (${pct(sum / n.gdp)}${n.gdp_year ? `, ${n.gdp_year}` : ""})`);
+    rep.context.push(`${t("regionalProductShort")}: ${money(sum)} (${pct(sum / n.gdp)}${n.gdp_year ? `, ${n.gdp_year}` : ""})`);
@@ -272 +283 @@
-    rep.source = `${rep.source ? `${rep.source} (workers); ` : ""}${nation.gdp_vintage} (GDP)`;
+    rep.source = `${rep.source ? `${rep.source}; ` : ""}${nation.gdp_vintage} (${t("regionalProductShort")})`;
@@ -281 +292 @@
-      const sub = [s != null ? `${pct(s)} of all jobs` : "", fin(g) ? `GDP ${money(g)}` : ""].filter(Boolean).join(" · ");
+      const sub = [s != null ? tf("jobsShare", { share: pct(s) }) : "", fin(g) ? `${t("regionalProductShort")} ${money(g)}` : ""].filter(Boolean).join(" · ");
@@ -286 +297 @@
-  if (rows.length) rep.breakdown = { title: "Workers by industry", note: "Employed residents, where they live.", groups: [{ rows }] };
+  if (rows.length) rep.breakdown = { title: t("workersByIndustry"), note: t("employedWhereLive"), groups: [{ rows }] };
@@ -292 +303 @@
-    return s != null ? `${pct(s)} of jobs` : "";
+    return s != null ? tf("jobsShareShort", { share: pct(s) }) : "";
@@ -297 +308 @@
-    { id: "abs", label: "Most workers", states: rank(st, y), metros: rank(metros, y) },
+    { id: "abs", label: t("mostWorkers"), states: rank(st, y), metros: rank(metros, y) },
@@ -299,2 +310,2 @@
-      id: "rel", label: "Specialisation",
-      hint: `Share of the area's employed in ${def.label.toLowerCase()} jobs ÷ the U.S. share (${pct(nShare)}); metros of ${compact(METRO_MIN)}+ people.`,
+      id: "rel", label: t("specialisation"),
+      hint: tf("specialisationHint", { industry: def.label.toLowerCase(), share: pct(nShare), value: compact(METRO_MIN) }),
@@ -335 +346 @@
-    ? `<button class="yr-more" data-more aria-expanded="${expanded}">${expanded ? "Show fewer" : `Show all ${all.length}`}</button>` : "";
+    ? `<button class="yr-more" data-more aria-expanded="${expanded}">${expanded ? t("showFewer") : tf("showAllCount", { count: all.length })}</button>` : "";
@@ -340 +351 @@
-  if (!rows?.length) return `<p class="muted yr-empty">No data.</p>`;
+  if (!rows?.length) return `<p class="muted yr-empty">${t("noData")}</p>`;
@@ -345 +356 @@
-      const tip = `Open ${r.name}${r.exact && r.exact !== r.text ? ` (${r.exact})` : ""}`;
+      const tip = `${tf("openNamed", { name: r.name })}${r.exact && r.exact !== r.text ? ` (${r.exact})` : ""}`;
@@ -405,2 +416,2 @@
-        <div class="yr-titles"><div class="yr-kind">National report</div><h2 id="yr-title">${esc(def.name)}</h2></div>
-        <button class="icon-btn yr-close" aria-label="Close report (Esc)" title="Close (Esc)">${icon("close", "✕", { size: 12 })}</button>
+        <div class="yr-titles"><div class="yr-kind">${t("nationalReport")}</div><h2 id="yr-title">${esc(def.name)}</h2></div>
+        <button class="icon-btn yr-close" aria-label="${t("closeReport")}" title="${t("closeReport")}">${icon("close", "✕", { size: 12 })}</button>
@@ -411 +422 @@
-      ${rep.source ? `<div class="yr-src">Source: ${esc(rep.source)}</div>` : ""}
+      ${rep.source ? `<div class="yr-src">${t("source")}: ${esc(rep.source)}</div>` : ""}
@@ -415,5 +426,5 @@
-      ${modes.length ? `<section class="yr-sec"><h3>Leaderboards</h3>
-        <div class="yr-controls">
-          <div class="yr-tabs" role="tablist" aria-label="Areas">
-            <button role="tab" id="yr-tab-states" data-tab="states" aria-controls="yr-board" aria-selected="${tab === "states"}" tabindex="${tab === "states" ? 0 : -1}" ${hasStates ? "" : "disabled"}>States</button>
-            <button role="tab" id="yr-tab-metros" data-tab="metros" aria-controls="yr-board" aria-selected="${tab === "metros"}" tabindex="${tab === "metros" ? 0 : -1}" ${hasMetros ? "" : "disabled"}>Metros</button>
+      ${modes.length ? `<section class="yr-sec"><h3>${t("leaderboards")}</h3>
+        <div class="yr-controls">
+          <div class="yr-tabs" role="tablist" aria-label="${t("areas")}">
+            <button role="tab" id="yr-tab-states" data-tab="states" aria-controls="yr-board" aria-selected="${tab === "states"}" tabindex="${tab === "states" ? 0 : -1}" ${hasStates ? "" : "disabled"}>${t("advisorRegions")}</button>
+            <button role="tab" id="yr-tab-metros" data-tab="metros" aria-controls="yr-board" aria-selected="${tab === "metros"}" tabindex="${tab === "metros" ? 0 : -1}" ${hasMetros ? "" : "disabled"}>${t("advisorCities")}</button>
@@ -421 +432 @@
-          ${modes.length > 1 ? `<div class="yr-modes" role="group" aria-label="Ranking">${modes
+          ${modes.length > 1 ? `<div class="yr-modes" role="group" aria-label="${t("ranking")}">${modes
@@ -426,2 +437,2 @@
-      ${rep.lens ? `<div class="yr-foot"><p class="yr-note yr-lens-note">Related measure, not this total: ${esc(rep.lens.unit || rep.lens.name)}${rep.lens.vintage ? ` (${esc(rep.lens.vintage)})` : ""}.</p>
-        <button class="btn yr-lens" data-lens="${esc(rep.lens.id)}">${icon("layers", "🗺️", { size: 14 })}Related map: ${esc(rep.lens.name)} lens</button></div>` : ""}
+      ${rep.lens ? `<div class="yr-foot"><p class="yr-note yr-lens-note">${esc(tf("relatedMeasure", { measure: rep.lens.unit || rep.lens.name, vintage: rep.lens.vintage ? ` (${rep.lens.vintage})` : "" }))}</p>
+        <button class="btn yr-lens" data-lens="${esc(rep.lens.id)}">${icon("layers", "🗺️", { size: 14 })}${esc(tf("relatedMap", { name: rep.lens.name }))}</button></div>` : ""}
@@ -431 +442 @@
-  // "Open advisor" buttons (ext/advisors): a full dashboard on the report's subject.
+  // Advisor buttons (ext/advisors): a full dashboard on the report's subject.
@@ -435,2 +446,5 @@
-    return `<div class="yr-foot yr-adv">${list.map((a) => `<button class="btn yr-advisor" data-advisor="${esc(a.id)}"${a.industry ? ` data-industry="${esc(a.industry)}"` : ""}
-      title="Open the ${esc(a.label.replace(/ \(.*\)$/, ""))} advisor: charts, tables and the map linked together">${icon("g-people", "👥", { size: 14 })}Open advisor: ${esc(a.label)}</button>`).join("")}</div>`;
+    return `<div class="yr-foot yr-adv">${list.map((a) => {
+      const label = t(a.labelKey);
+      return `<button class="btn yr-advisor" data-advisor="${esc(a.id)}"${a.industry ? ` data-industry="${esc(a.industry)}"` : ""}
+      title="${esc(tf("openAdvisor", { name: label.replace(/ \(.*\)$/, "") }))}">${icon("g-people", "👥", { size: 14 })}${esc(tf("openAdvisor", { name: label }))}</button>`;
+    }).join("")}</div>`;

exec
/bin/zsh -lc "for f in web/js/ui/cityPanel.js web/js/ui/infoPanel.js web/js/ui/lenses.js web/js/ui/minimap.js web/js/ui/pedia.js web/js/ui/statePanel.js web/js/ui/tooltip.js web/js/ui/topbar.js; do printf '\\nFILE %s\\n' \""'$f"; diff -u -U1 "upstream/usaciv/$f" "$f" || true; done' in /Users/bagdatzhaxy/Desktop/Claude/projects/qaz-civ/.worktrees/w4
 succeeded in 0ms:

FILE web/js/ui/cityPanel.js
--- upstream/usaciv/web/js/ui/cityPanel.js	2026-11-30 21:34:45
+++ web/js/ui/cityPanel.js	2026-11-30 21:59:21
@@ -1,5 +1,6 @@
 import { css } from "../color.js";
-import { esc } from "../format.js";
+import { esc, safeHttpUrl } from "../format.js";
 import { isCapital } from "../world.js";
 import { yieldGrid, amenities, industries, gdpRow, popLine, growthSpan, showPanel, hidePanel } from "./infoPanel.js";
+import { t, localizedName } from "../i18n/ru.js";
 
@@ -13,2 +14,4 @@
   const col = css(w.stateColor[owner] || [190, 190, 190]);
+  const region = owner >= 0 ? ctx.states?.[owner] || w.raw.states[owner] : null;
+  const cityName = localizedName(city, city.name);
 
@@ -18,3 +21,3 @@
     .map(({ abbr, i }) => (i >= 0 && ctx.onState
-      ? `<button class="chip" data-state="${i}" title="Open ${esc(w.raw.states[i].name)}">${esc(abbr)}</button>`
+      ? `<button class="chip" data-state="${i}" title="${esc(localizedName(ctx.states?.[i] || w.raw.states[i], w.raw.states[i].name))}">${esc(abbr)}</button>`
       : `<span class="chip">${esc(abbr)}</span>`))
@@ -23,2 +26,6 @@
   const growth = growthSpan(city, n);
+  const sourceUrl = safeHttpUrl(city.source?.url);
+  const source = sourceUrl
+    ? `<a href="${esc(sourceUrl)}" target="_blank" rel="noopener noreferrer">${t("cityPopulationSourceLink")}</a>`
+    : t("cityPopulationSourceMissing");
 
@@ -27,4 +34,4 @@
     stripe: col,
-    title: city.name,
-    titleHtml: `${isCapital(city) ? `<span class="cap" title="National capital">★</span> ` : ""}${esc(city.name)}`,
+    title: cityName,
+    titleHtml: `${isCapital(city) ? `<span class="cap" title="${t("cityCapital")}">★</span> ` : ""}${esc(cityName)}`,
     sub: `${esc(city.full || "")}${states ? `<div class="chips">${states}</div>` : ""}`,
@@ -32,8 +39,7 @@
     sections: [
-      { title: "Yields", html: `<div class="yield-grid">${yieldGrid(nation, city.yields)}</div>` },
-      { title: "Amenities &amp; Housing", html: amenities(city, n) + gdpRow(city) },
-      { title: "Districts · where people work", html: industries(city, nation) },
+      { title: t("cityYields"), html: `<div class="yield-grid">${yieldGrid(nation, city.yields)}</div>` },
+      region && { title: t("cityRegionalContext"), html: `<p class="muted">${t("cityRegionalContextNote")}</p>${amenities(region, n)}${gdpRow(region, nation)}` },
+      { title: t("cityIndustries"), html: industries(city, nation) },
     ],
-    foot: `Source: ${esc(nation.vintage)} (tables C24030, B19025, B19013, B25064, B25077, B23025)${nation.gdp_vintage ? `; GDP: ${esc(nation.gdp_vintage)}` : ""}.
-      Green ×N = this industry's share of jobs is N× the U.S. share.`,
+    foot: `${t("stateSource")}: ${source}.`,
     onClose: ctx.onClose,

FILE web/js/ui/infoPanel.js
--- upstream/usaciv/web/js/ui/infoPanel.js	2026-11-30 21:34:45
+++ web/js/ui/infoPanel.js	2026-11-30 21:59:21
@@ -1,4 +1,5 @@
 // Shared building blocks for the city and state panels (both render into #city-panel).
-import { compact, dollars, esc, int, money, pct, yieldValue } from "../format.js";
+import { compact, dollars, esc, int, pct, tenge, tengePerSquareMeter, unitPerPerson, unitValue, yieldValue } from "../format.js";
 import { icon, glyph } from "./icon.js";
+import { t, tf, localizedYieldName } from "../i18n/ru.js";
 
@@ -10,4 +11,16 @@
   public_admin: "🏛️",
+  A: "🌾", "B-F": "🏭", "M,P": "🎓", R: "🎭",
 };
 
+const INDUSTRY_LABEL = Object.freeze({
+  agriculture: "industryAgriculture", mining: "industryMining", construction: "industryConstruction",
+  manufacturing: "industryManufacturing", wholesale: "industryWholesale", retail: "industryRetail",
+  transportation: "industryTransportation", utilities: "industryUtilities", information: "industryInformation",
+  finance: "industryFinance", real_estate: "industryRealEstate", professional: "industryProfessional",
+  management: "industryManagement", admin: "industryAdmin", education: "industryEducation",
+  health: "industryHealth", arts: "industryArts", accommodation: "industryAccommodation",
+  public_admin: "industryPublicAdmin", other: "industryOther",
+  A: "industryGroupA", "B-F": "industryGroupBF", "M,P": "industryGroupMP", R: "industryGroupR",
+});
+
 const panelEl = () => document.getElementById("city-panel");
@@ -20,4 +33,5 @@
       const r = ranks?.[y.key];
-      const label = y.key === "gold" ? "GDP" : y.label;
-      return `<div class="yield-tile" title="${esc(y.label)}${y.key === "gold" ? " (GDP)" : ""}: ${esc(y.description || "")}">
+      const label = localizedYieldName(y.key, y.label);
+      const detail = v == null ? t("noDataLower") : y.description || "";
+      return `<div class="yield-tile" title="${esc(y.label)}${y.key === "gold" ? ` (${t("regionalProductShort")})` : ""}: ${esc(detail)}">
         <div class="ico" style="color:${esc(y.color)}">${glyph(y, 20)}</div>
@@ -25,3 +39,3 @@
         <div class="lbl">${esc(label)}</div>
-        ${r ? `<div class="rank" title="Rank among the ${rankOf} mapped states (1 = largest)">#${r} of ${rankOf}</div>` : ""}</div>`;
+        ${r ? `<div class="rank" title="${esc(tf("rankAmongRegions", { count: rankOf, rank: r }))}">#${r} / ${rankOf}</div>` : ""}</div>`;
     })
@@ -30,3 +44,3 @@
 
-// One "value ▲ US value" row. higherIsGood: true / false / null (neutral).
+// One "value ▲ РК value" row. higherIsGood: true / false / null (neutral).
 export function statRow(ic, fallback, label, v, nv, fmt, higherIsGood) {
@@ -36,5 +50,5 @@
     const cls = Math.abs(ratio - 1) < 0.03 || higherIsGood == null ? "" : (higherIsGood ? ratio >= 1 : ratio <= 1) ? "good" : "bad";
-    // Within 3% of the U.S. value reads as level: no arrow, no colour (the colour uses the same band).
+    // Within 3% of the national value reads as level: no arrow, no colour.
     const arrow = Math.abs(ratio - 1) < 0.03 ? "≈" : ratio > 1 ? "▲" : "▼";
-    cmp = `<span class="cmp ${cls}">${arrow} US ${fmt(nv)}</span>`;
+    cmp = `<span class="cmp ${cls}">${arrow} ${t("countryShort")} ${fmt(nv)}</span>`;
   }
@@ -43,9 +57,18 @@
 
-export function amenities(o, n) {
+const firstValue = (o, keys) => keys.map((key) => o?.[key]).find((value) => value != null) ?? null;
+const kzt = (value) => value == null || !Number.isFinite(value) ? t("noDataLower") : tenge(value);
+const kztSquareMeter = (value) => value == null || !Number.isFinite(value) ? t("noDataLower") : tengePerSquareMeter(value);
+
+// Kazakhstan regional indicators. City cards pass their owning region because
+// MacroRadar publishes these values by region, not by city.
+export function amenities(o, n = {}) {
+  const unemployment = firstValue(o, ["unemployment"]);
+  const salary = firstValue(o, ["average_salary", "salary", "avg_salary", "median_income"]);
+  const housing = firstValue(o, ["housing_price_sqm", "housing_price", "home_price_sqm", "home_value"]);
+  const rent = firstValue(o, ["rent_price_sqm", "average_rent", "rent", "median_rent"]);
   return `
-    ${statRow("unemployment", "😐", "Unemployment", o.unemployment, n.unemployment, (x) => pct(x), false)}
-    ${statRow("l-income", "💵", "Median household income", o.median_income, n.median_income, dollars, true)}
-    ${statRow("l-home", "🏠", "Median home value", o.home_value, n.home_value, dollars, null)}
-    ${statRow("l-homeownership", "🔑", "Median gross rent / mo", o.median_rent, n.median_rent, dollars, false)}
-    ${statRow(null, "⚖️", "Rent ÷ income", o.rent_burden, n.rent_burden, (x) => pct(x), false)}`;
+    ${statRow("unemployment", "😐", t("unemployment"), unemployment, firstValue(n, ["unemployment"]), (x) => x == null ? t("noDataLower") : pct(x), false)}
+    ${statRow("l-income", "💵", t("averageSalary"), salary, firstValue(n, ["average_salary", "salary", "avg_salary", "median_income"]), kzt, true)}
+    ${statRow("l-home", "🏠", t("housingPriceSqm"), housing, firstValue(n, ["housing_price_sqm", "housing_price", "home_price_sqm", "home_value"]), kztSquareMeter, false)}
+    ${statRow("l-homeownership", "🔑", t("rent"), rent, firstValue(n, ["rent_price_sqm", "average_rent", "rent", "median_rent"]), kzt, false)}`;
 }
@@ -61,3 +84,3 @@
   if (limit) rows = rows.slice(0, limit);
-  if (!rows.length) return `<p class="muted">No industry data.</p>`;
+  if (!rows.length) return `<p class="muted">${t("noIndustryData")}</p>`;
   const maxShare = rows[0][1] / total;
@@ -68,7 +91,8 @@
       const lq = nShare > 0 ? share / nShare : 1;
-      const tip = `Share of jobs is ${lq.toFixed(1)}× the national share`;
-      const badge = lq >= 1.3 ? `<span class="lq hi" title="${tip}">×${lq.toFixed(1)}</span>`
-        : lq <= 0.6 ? `<span class="lq lo" title="${tip}">×${lq.toFixed(1)}</span>` : "";
-      return `<div class="ind"><span aria-hidden="true">${icon(`i-${k}`, DISTRICT_ICON[k] || "•")}</span>
-        <span>${esc(nation.industries?.[k] || k)}${badge}</span><span class="n">${compact(v)} · ${pct(share, 0)}</span>
+      const tip = tf("industryLqHint", { value: lq.toFixed(1) });
+      const badgeClass = lq >= 1.3 ? "hi" : lq <= 0.6 ? "lo" : "mid";
+      const badge = `<span class="lq ${badgeClass}" title="${esc(tip)}">×${lq.toFixed(1)}</span>`;
+      const label = INDUSTRY_LABEL[k] ? t(INDUSTRY_LABEL[k]) : nation.industries?.[k] || k;
+      return `<div class="ind"><span aria-hidden="true">${icon(`i-${k}`, DISTRICT_ICON[k] || "🏢")}</span>
+        <span>${esc(label)}${badge}</span><span class="n">${compact(v)} · ${pct(share, 0)}</span>
         <div class="bar"><i style="width:${(share / maxShare) * 100}%;background:${lq >= 1.3 ? "#9fd76a" : "#c9a45c"}"></i></div></div>`;
@@ -78,7 +102,9 @@
 
-export const gdpRow = (o) =>
-  o.gdp != null
-    ? `<div class="stat-row"><span class="sl">${icon("y-gold", "💰", { size: 14 })}GDP${o.gdp_year ? ` (${o.gdp_year})` : ""}</span><span><b>${money(o.gdp)}</b>${
-        o.population ? `<span class="cmp">${money(o.gdp / o.population)} per person</span>` : ""}</span></div>`
+export const gdpRow = (o, nation) => {
+  const unit = nation?.yields?.find((y) => y.key === "gold")?.unit || "usd";
+  return o.gdp != null
+    ? `<div class="stat-row"><span class="sl">${icon("y-gold", "💰", { size: 14 })}${t("regionalProductShort")}${o.gdp_year ? ` (${o.gdp_year})` : ""}</span><span><b>${unitValue(unit, o.gdp)}</b>${
+        o.population ? `<span class="cmp">${unitPerPerson(unit, o.gdp, o.population)} ${t("perPerson")}</span>` : ""}</span></div>`
     : "";
+};
 
@@ -89,9 +115,9 @@
   const yrs = Array.isArray(o.growth_years) && o.growth_years.length === 2 ? o.growth_years : null;
-  const p = (g) => `${g >= 0 ? "+" : "−"}${Math.abs(g * 100).toFixed(1)}%`;
-  const period = yrs ? `${yrs[0]}-${yrs[1]}` : "the last few years";
-  const us = Number.isFinite(n?.growth) ? ` (U.S. ${p(n.growth)})` : "";
-  const tip = `Population change ${period}, Census population estimates: ${p(o.growth)}${us}`;
+  const p = (g) => `${g >= 0 ? "+" : "−"}${pct(Math.abs(g))}`;
+  const period = yrs ? `${yrs[0]}-${yrs[1]}` : t("lastFewYears");
+  const us = Number.isFinite(n?.growth) ? tf("countryGrowthComparison", { value: p(n.growth) }) : "";
+  const tip = tf("populationChangeTooltip", { period, source: t("populationEstimateSource"), value: p(o.growth), country: us });
   const cls = o.growth >= 0 ? "good" : "bad";
-  return ` · <span class="growth ${cls}" title="${esc(tip)}">${o.growth >= 0 ? "▲" : "▼"} ${Math.abs(o.growth * 100).toFixed(1)}%${
-    yrs ? ` <span class="since">since ${yrs[0]}</span>` : ""}</span>`;
+  return ` · <span class="growth ${cls}" title="${esc(tip)}">${o.growth >= 0 ? "▲" : "▼"} ${pct(Math.abs(o.growth))}${
+    yrs ? ` <span class="since">${tf("sinceYearLabel", { year: yrs[0] })}</span>` : ""}</span>`;
 }
@@ -99,3 +125,4 @@
 export const popLine = (o, extra = "") =>
-  `<div class="cp-pop">${icon("pop", "👥", { size: 16 })} <b>${int(o.population)}</b> people · ${int(o.employed)} employed${extra}</div>`;
+  `<div class="cp-pop">${icon("pop", "👥", { size: 16 })} <b>${o.population == null ? t("noDataLower") : int(o.population)}</b> ${t("population").toLowerCase()}${
+    o.population_year ? ` (${esc(o.population_year)})` : ""} · ${o.employed == null ? t("noDataLower") : int(o.employed)} ${t("employed").toLowerCase()}${extra}</div>`;
 
@@ -108,3 +135,3 @@
   panel.dataset.kind = spec.kind;
-  panel.setAttribute("aria-label", `${spec.kind === "state" ? "State" : "City"}: ${spec.title}`);
+  panel.setAttribute("aria-label", `${spec.kind === "state" ? t("state") : t("city")}: ${spec.title}`);
   panel.innerHTML = `
@@ -113,4 +140,4 @@
       <div class="stripe" style="background:${spec.stripe}"></div>
-      <button class="icon-btn cp-close" aria-label="Close panel (Esc)" title="Close (Esc)">${icon("close", "✕", { size: 13 })}</button>
-      <div class="cp-kind">${spec.kind === "state" ? "State" : "City"}</div>
+      <button class="icon-btn cp-close" aria-label="${t("closePanel")}" title="${t("closePanel")}">${icon("close", "✕", { size: 13 })}</button>
+      <div class="cp-kind">${spec.kind === "state" ? t("state") : t("city")}</div>
       <h2 class="cp-name">${spec.titleHtml ?? esc(spec.title)}</h2>
@@ -120,3 +147,3 @@
     ${spec.sections.filter(Boolean).map((s) => `<section class="cp-section"><h3>${s.title}</h3>${s.html}</section>`).join("")}
-    <div class="cp-foot">${spec.foot || ""} <a href="#" data-pedia>Almanac ›</a></div>`;
+    <div class="cp-foot">${spec.foot || ""} <a href="#" data-pedia>${t("almanacLink")}</a></div>`;
   panel.hidden = false;

FILE web/js/ui/lenses.js
--- upstream/usaciv/web/js/ui/lenses.js	2026-11-30 21:34:45
+++ web/js/ui/lenses.js	2026-11-30 21:34:45
@@ -2,3 +2,3 @@
 // histogram of hex values whose ramp can be hovered or dragged to highlight a band of values on the map.
-import { compact, esc } from "../format.js";
+import { compact, esc, millionKzt } from "../format.js";
 import { lensScale } from "../world.js";
@@ -6,2 +6,3 @@
 import { icon, glyph } from "./icon.js";
+import { t } from "../i18n/ru.js";
 
@@ -15,6 +16,7 @@
 export function formatLensValue(lens, v) {
-  if (v == null || !Number.isFinite(v)) return "no data";
+  if (v == null || !Number.isFinite(v)) return t("noData");
   switch (lens.format) {
-    case "category": return lens.categories?.[Math.round(v)]?.name ?? "no data";
+    case "category": return lens.categories?.[Math.round(v)]?.name ?? t("noData");
     case "usd": return "$" + compact(v);
+    case "million_kzt": return millionKzt(v);
     case "pct": return (v * 100).toFixed(v < 0.1 ? 1 : 0) + "%";
@@ -52,4 +54,4 @@
 
-const TERRAIN = { id: null, icon: "terrain", emoji: "🗺️", name: "Terrain" };
-const RECENT_KEY = "civusa.recentLenses";
+const TERRAIN = { id: null, icon: "terrain", emoji: "🗺️", name: t("terrain") };
+const RECENT_KEY = "qazciv.recentLenses";
 const DEFAULT_RECENT = ["density", "income", "bachelors"];
@@ -99,3 +101,3 @@
     `<button class="lens-btn ${isActive(l) ? "active" : ""}" data-id="${esc(l.id ?? "")}" aria-pressed="${isActive(l)}"
-      title="${esc(l.name)}${l.id ? " lens" : " (no lens)"}">${glyph(l, 15)}<span>${esc(l.name)}</span></button>`;
+      title="${esc(l.name)}${l.id ? `: ${t("lensSuffix")}` : ` (${t("noLens")})`}">${glyph(l, 15)}<span>${esc(l.name)}</span></button>`;
 
@@ -106,4 +108,4 @@
     moreBtn.classList.toggle("active", !inRow);
-    moreBtn.innerHTML = `${icon("layers", "▤", { size: 15 })}<span>${inRow ? "Lenses" : esc(active.name)}</span><span class="caret" aria-hidden="true">▾</span>`;
-    moreBtn.title = "All lenses (L cycles)";
+    moreBtn.innerHTML = `${icon("layers", "▤", { size: 15 })}<span>${inRow ? t("lensesButton") : esc(active.name)}</span><span class="caret" aria-hidden="true">▾</span>`;
+    moreBtn.title = t("allLenses");
     moreBtn.hidden = !lenses.length;
@@ -114,3 +116,3 @@
     const known = new Set(groups.map((g) => g.id));
-    if (lenses.some((l) => !known.has(l.group))) groups.push({ id: "__other", name: "Other" });
+    if (lenses.some((l) => !known.has(l.group))) groups.push({ id: "__other", name: t("other") });
     const tile = (l) => `<button class="lp-tile ${isActive(l) ? "active" : ""}" data-id="${esc(l.id ?? "")}" aria-pressed="${isActive(l)}"
@@ -122,5 +124,5 @@
         <div class="lp-tiles">${items.map(tile).join("")}</div></section>`;
-    picker.innerHTML = `<div class="lp-head"><span>Choose a lens</span><button class="icon-btn lp-close" aria-label="Close lens picker">${icon("close", "✕", { size: 12 })}</button></div>
+    picker.innerHTML = `<div class="lp-head"><span>${t("chooseLensTitle")}</span><button class="icon-btn lp-close" aria-label="${t("closeLensPicker")}">${icon("close", "✕", { size: 12 })}</button></div>
       <div class="lp-body">
-      ${sec({ id: "base", name: "Base map", icon: "terrain" }, [TERRAIN])}
+      ${sec({ id: "base", name: t("baseMap"), icon: "terrain" }, [TERRAIN])}
       ${groups.map((g) => sec(g, lenses.filter((l) => (g.id === "__other" ? !known.has(l.group) : l.group === g.id)))).join("")}

FILE web/js/ui/minimap.js
--- upstream/usaciv/web/js/ui/minimap.js	2026-11-30 21:34:45
+++ web/js/ui/minimap.js	2026-11-30 21:34:45
@@ -37,6 +37,13 @@
     const cw = g.W * k + 1, ch = g.H * k + 1;
+    const byColor = new Map();
     for (let i = 0; i < g.size; i++) {
-      ctx.fillStyle = this.w.colors[i];
-      ctx.fillRect((g.cx(i) - g.W / 2) * k, (g.cy(i) - g.H / 2) * k, cw, ch);
+      const color = this.w.colors[i];
+      let cells = byColor.get(color);
+      if (!cells) byColor.set(color, (cells = []));
+      cells.push(i);
     }
+    for (const [color, cells] of byColor) {
+      ctx.fillStyle = color;
+      for (const i of cells) ctx.fillRect((g.cx(i) - g.W / 2) * k, (g.cy(i) - g.H / 2) * k, cw, ch);
+    }
     this.sig = "";

FILE web/js/ui/pedia.js
--- upstream/usaciv/web/js/ui/pedia.js	2026-11-30 21:34:45
+++ web/js/ui/pedia.js	2026-11-30 21:34:45
@@ -1,175 +1,58 @@
-// The Almanac: what every number means and exactly where it comes from.
+// Альманах Казахстана: все пользовательские строки берутся из активной таблицы i18n.
 import { resolveTables } from "../terrain.js";
-import { esc } from "../format.js";
-import { parseHex, luminance } from "../color.js";
-import { icon, glyph } from "./icon.js";
+import { esc, safeHttpUrl } from "../format.js";
+import { icon } from "./icon.js";
+import { getStrings } from "../i18n/ru.js";
 
-const COVER_ICON = { forest_deciduous: "l-forest", forest_evergreen: "l-forest", forest_mixed: "l-forest", cropland: "l-farmland", pasture: "l-farmland", urban: "l-developed" };
-// Glyph colour that reads on a resource medallion (dark on light faces such as nuclear yellow or silver).
-const inkOn = (hex) => {
-  try { return /^#[0-9a-f]{6}$/i.test(hex || "") && luminance(parseHex(hex)) > 0.4 ? "#1c1710" : "#f8f0d8"; } catch { return "#f8f0d8"; }
-};
-const CATEGORY = { energy: "Energy", mineral: "Minerals", agri: "Agriculture" };
-
 export function initPedia(data) {
-  const modal = document.getElementById("pedia");
-  const card = modal.querySelector(".modal-card");
-  const nav = document.getElementById("pedia-nav");
-  const body = document.getElementById("pedia-body");
-  const srcName = (id) => data.sources?.find((s) => s.id === id)?.title || id || "";
+  const S = getStrings();
+  const modal = document.getElementById("pedia"), card = modal.querySelector(".modal-card");
+  const nav = document.getElementById("pedia-nav"), body = document.getElementById("pedia-body");
   let restoreFocus = null;
-
-  const h2 = (ic, fb, text) => `<h2>${icon(ic, fb, { size: 24 })}<span>${esc(text)}</span></h2>`;
-
-  const pages = {
-    "About this map": () => `
-      ${h2("pedia", "📖", "About this map")}
-      <p>This is the real United States, drawn like a strategy game. Nothing is invented: every tile, city and
-      number comes from public data, listed under <i>Sources</i>.</p>
-      <h4>How it's built</h4>
-      <p>The lower 48 states are projected (Albers equal-area) and cut into ${data.world.grid.cols}×${data.world.grid.rows}
-      hexes, each ${data.world.grid.radius * 2} km corner to corner. Each hex belongs to the state and county under its centre.
-      Terrain comes from elevation samples inside each hex.</p>
-      <p><b>Cities</b> are the metropolitan and micropolitan areas published in the ACS 1-year estimates (the Census Bureau
-      includes areas of roughly 65,000+ people, so a few now fall slightly below that), placed at their principal city. Their numbers cover the whole metro area, not just the city proper.</p>
-      <h4>Controls</h4>
-      <p>Drag or arrow keys / WASD to pan · scroll, +/- or double-click to zoom · click a city or a state to open it ·
-      / or ⌘K to search · L to cycle lenses · R to show or hide resources · ? for all shortcuts · Esc to close.</p>
-      <p>The address bar always holds a link to what you're looking at (lens, selection and view); use <i>Share</i> to copy it
-      or to download a picture.</p>`,
-    Yields: () => `
-      ${h2("y-production", "⚙️", "Yields")}
-      <p>Civilization's yields mapped onto real measures. Job-based yields count <i>residents</i> employed in an industry
-      (where workers live, not where they work). <b>Gold is GDP</b>: output per year, counted where the work is done.</p>
-      <table>${data.nation.yields.map((y) => `<tr><td class="ic" style="color:${esc(y.color)}">${glyph(y, 26)}</td><td><b style="color:${esc(y.color)}">${esc(y.label)}${y.key === "gold" ? " (GDP)" : ""}</b><br>${esc(y.description)}</td></tr>`).join("")}</table>
-      <h4>Amenities &amp; housing</h4>
-      <p>Unemployment = unemployed ÷ civilian labour force (B23025). Rent ÷ income = median gross rent × 12 ÷ median household
-      income: a rough affordability signal, not a household-level burden rate.</p>`,
-    States: () => `
-      ${h2("terrain", "🗺️", "States")}
-      <p>Click any land hex without a city to open its state. A state's numbers are the state totals and medians from the
-      same tables as the cities (${esc(data.nation.vintage)}${data.nation.gdp_vintage ? `; GDP from ${esc(data.nation.gdp_vintage)}` : ""}),
-      not the sum of its cities, so rural areas count too.</p>
-      <p><b>Ranks</b> ("#3 of 49") compare the 48 contiguous states and the District of Columbia; 1 is the largest. Alaska,
-      Hawaii and the territories are not mapped yet, so they are not ranked.</p>
-      <p>Metro areas that cross state lines (New York-Newark, Kansas City, Philadelphia…) are listed under every state they
-      touch, with their whole-metro numbers.</p>
-      ${data.states ? "" : `<p class="muted">This data build has no states.json, so state panels show names and cities only.</p>`}`,
-    Terrain: () => {
-      const t = data.w?.tables || resolveTables(data.world.tables);
-      const hasCover = Array.isArray(data.world.cover);
-      const row = (x) => `<tr><td class="nm">${x.color ? `<span class="swatch" style="background:${esc(x.color)}"></span>` : ""}${
-        COVER_ICON[x.key] ? icon(COVER_ICON[x.key], "", { size: 15 }) + " " : ""}<b>${esc(x.name)}</b></td><td>${esc(x.rule || "")}</td></tr>`;
-      return `
-      ${h2("terrain", "🗺️", "Terrain")}
-      <p>Each hex averages the ETOPO1 elevation samples inside it. Relief comes from the mean elevation and roughness
-      (standard deviation) of those samples; shading comes from elevation differences with neighbouring hexes, lit from the
-      north-west.</p>
-      <h4>${icon("l-forest", "🌲", { size: 16 })} Land cover</h4>
-      ${hasCover
-        ? `<p>The base colour of each hex is its dominant land-cover group: the largest group among the land samples inside it.
-           Small symbols show the mix: trees scale with the forest share, and fields, reeds, shrubs and grass tufts mark farmland,
-           wetland, scrub and grassland.</p>
-           <table>${t.cover.filter((x) => x.id > 0).map(row).join("")}</table>`
-        : `<p class="muted">This data build has no land-cover layer yet; land is coloured by elevation.</p>`}
-      <h4>Relief</h4>
-      <table>${t.relief.map(row).join("")}</table>
-      <h4>${icon("r-hydro", "💧", { size: 16 })} Water</h4>
-      <table>${t.water.filter((x) => x.id > 0).map(row).join("")}</table>
-      <h4>Beyond the borders</h4>
-      <p class="muted">Foreign land (Canada, Mexico, and in the Caribbean Cuba and the Bahamas) is drawn under a light fog:
-      it is shown for context and not mapped in detail.</p>`;
-    },
-    Lenses: () => `
-      ${h2("layers", "▤", "Lenses")}
-      <p>Lenses recolour the map by one measure, built from county data (${esc(data.lenses.vintage)}). Each hex is sampled
-      at 7 points. A county covering some of them is assumed to cover that share of the hex. Small dense counties that no
-      sample hits (Manhattan, Virginia's independent cities) are added to the hex containing their centre. Income and home
-      value are averaged over the counties in a hex, weighted by population.</p>
-      <p>The legend shows how many hexes fall at each value. Hover or drag on it to show only that range on the map.</p>
-      ${(data.lenses.groups || [{ id: null, name: "" }]).map((g) => {
-        const ls = data.lenses.lenses.filter((l) => !g.id || l.group === g.id);
-        if (!ls.length) return "";
-        return `${g.name ? `<h3 class="grp">${icon(`g-${g.id}`, "", { size: 16 })} ${esc(g.name)}</h3>` : ""}${ls.map((l) => `
-          <div class="lens-entry"><div class="le-ic">${glyph(l, 26)}</div><div>
-          <h4>${esc(l.name)}</h4><p>${esc(l.description)}<br>
-          <i class="le-ramp" style="background:linear-gradient(90deg, ${(l.ramp || []).map(esc).join(",")})"></i>
-          <span class="muted">Scale: ${esc(l.scale)}, ${l.domain[0].toLocaleString()}-${l.domain[1].toLocaleString()} ${esc(l.unit)}${
-            l.higher_is === "good" ? " · higher is better" : l.higher_is === "bad" ? " · higher is worse" : ""}${l.source ? " · " + esc(srcName(l.source)) : ""}</span></p></div></div>`).join("")}`;
-      }).join("")}`,
-    Resources: () => {
-      const r = data.resources;
-      if (!r?.types?.length) return `${h2("resources", "⛏️", "Resources")}<p class="muted">This data build has no resources layer.</p>`;
-      const count = new Map();
-      for (const it of r.items || []) count.set(it.type, (count.get(it.type) || 0) + 1);
-      const cats = [...new Set(r.types.map((t) => t.category || "other"))];
-      return `
-      ${h2("resources", "⛏️", "Resources")}
-      <p>Resources mark the country's biggest power plants, mines and oil &amp; gas fields on the tiles where they are.
-      Only meaningful sites are shown: each type's threshold is in its description. When zoomed out, a hex shows its
-      highest-ranked resource; zoom in to see more. Press <b>R</b> to show or hide them.</p>
-      ${cats.map((c) => `<h4>${esc(CATEGORY[c] || c)}</h4><table class="res-table">
-        <tr><th></th><th>Type</th><th>What counts</th><th>Sites</th></tr>
-        ${r.types.filter((t) => (t.category || "other") === c).map((t) => `<tr>
-          <td class="ic"><span class="res-ic" style="background:${esc(t.color || "#24384f")};color:${inkOn(t.color)}">${glyph(t, 20)}</span></td>
-          <td class="nm"><b>${esc(t.name)}</b>${t.unit ? `<br><span class="muted">value in ${esc(t.unit)}</span>` : ""}</td>
-          <td>${esc(t.description || "")}<br><span class="muted">Source: ${esc(srcName(t.source))}</span></td>
-          <td class="num">${count.get(t.id) || 0}</td></tr>`).join("")}</table>`).join("")}`;
-    },
-    Sources: () => `
-      ${h2("pedia", "📖", "Sources")}
-      ${data.sources.map((s) => `
-        <h4>${esc(s.title)}</h4>
-        <p>${esc(s.description)}<br>
-        <span class="muted">${esc(s.publisher)} · ${esc(s.license)}${s.vintage ? " · " + esc(s.vintage) : ""} ·
-        <a href="${esc(s.homepage)}" target="_blank" rel="noopener">homepage</a></span></p>
-        <table>${(s.files || []).map((f) => `<tr><td><code>${esc(f.url)}</code></td><td class="muted" style="white-space:nowrap">${esc((f.retrieved || "").slice(0, 10))}<br>${((f.bytes || 0) / 1e6).toFixed(1)} MB</td></tr>`).join("")}</table>`).join("")}`,
+  const h = (text) => `<h2>${icon("pedia", "📖", { size: 24 })}<span>${esc(text)}</span></h2>`;
+  const source = (s) => {
+    const homepage = safeHttpUrl(s.homepage);
+    const link = homepage ? `<a href="${esc(homepage)}" target="_blank" rel="noopener">${esc(S.pediaHomepage)}</a>` : esc(S.noData);
+    return `<h4>${esc(s.title)}</h4><p>${esc(s.description)}<br><span class="muted">${esc(s.publisher)} · ${esc(s.license)}${s.vintage ? ` · ${esc(s.vintage)}` : ""} · ${link}</span></p>`;
   };
-
-  const show = (name) => {
-    if (!pages[name]) name = "About this map";
-    body.innerHTML = pages[name]();
-    body.scrollTop = 0;
-    nav.querySelectorAll("button").forEach((b) => {
-      const on = b.dataset.page === name;
-      b.classList.toggle("active", on);
-      b.setAttribute("aria-current", on ? "page" : "false");
-    });
+  const bytes = (n) => n == null ? S.noData : n < 1024 ? `${n} B` : n < 1048576 ? `${(n / 1024).toFixed(1)} KB` : `${(n / 1048576).toFixed(1)} MB`;
+  const fileRows = (files = []) => files.length ? `<table><thead><tr><th>${esc(S.pediaFileUrl)}</th><th>${esc(S.pediaRetrieved)}</th><th>${esc(S.pediaSha256)}</th><th>${esc(S.pediaSize)}</th></tr></thead><tbody>${files.map((f) => {
+    const url = safeHttpUrl(f.url), label = `<code>${esc(f.file || f.url)}</code>`;
+    return `<tr><td>${url ? `<a href="${esc(url)}" target="_blank" rel="noopener">${label}</a>` : label}</td><td>${esc(f.retrieved || S.noData)}</td><td><code>${esc(f.sha256 || S.noData)}</code></td><td>${esc(bytes(f.bytes))}</td></tr>`;
+  }).join("")}</tbody></table>` : `<p class="muted">${esc(S.noData)}</p>`;
+  const sourceIds = new Set((data.sources || []).map((s) => s.id));
+  const unavailable = () => `<h3>${esc(S.pediaUnavailable)}</h3><table>${[
+    [S.pediaTrade, S.pediaTradeReason],
+    ...(!sourceIds.has("kz_osm_landuse") ? [[S.pediaMilitary, S.pediaMilitaryReason]] : []),
+    [S.pediaDisasters, S.pediaDisastersReason],
+    ...(!(data.resources?.items || []).length ? [[S.pediaResources, S.pediaResourcesReason]] : []),
+  ].map(([name, reason]) => `<tr><td><b>${esc(name)}</b></td><td>${esc(reason)}</td></tr>`).join("")}</table>`;
+  const rules = () => {
+    const entries = [
+      ...(data.infrastructure?.rules ? Object.entries(data.infrastructure.rules) : []),
+      ...((data.wonders?.rules || []).map((r) => [r.id, r.text])),
+      ...((data.resources?.types || []).map((r) => [r.name, r.description])),
+    ];
+    const resourceNote = data.resources?.summary?.note;
+    return `<h3>${esc(S.pediaRules)}</h3>${entries.length ? `<table>${entries.map(([name, text]) => `<tr><td><b>${esc(name)}</b></td><td>${esc(text)}</td></tr>`).join("")}</table>` : ""}${resourceNote ? `<p class="muted">${esc(resourceNote)}</p>` : ""}`;
   };
-  nav.innerHTML = `<div class="hd">Almanac</div>` + Object.keys(pages).map((p) => `<button data-page="${esc(p)}">${esc(p)}</button>`).join("");
-  nav.onclick = (e) => {
-    const b = e.target.closest("button[data-page]");
-    if (b) show(b.dataset.page);
+  const terrain = () => {
+    const x = data.w?.tables || resolveTables(data.world.tables), row = (v) => `<tr><td><b>${esc(v.name)}</b></td><td>${esc(v.rule || "")}</td></tr>`;
+    return `${h(S.pediaTerrainTab)}<p>${esc(S.pediaTerrainText)}</p><h4>${esc(S.pediaCover)}</h4><table>${x.cover.filter((v) => v.id).map(row).join("")}</table><h4>${esc(S.pediaWater)}</h4><table>${x.water.filter((v) => v.id).map(row).join("")}</table>`;
   };
-  const close = () => {
-    if (modal.hidden) return;
-    modal.hidden = true;
-    if (restoreFocus && document.contains(restoreFocus)) restoreFocus.focus();
-    restoreFocus = null;
+  const pages = {
+    [S.pediaMap]: () => `${h(S.pediaMap)}<p>${esc(S.pediaKzAbout)}</p><p>${esc(S.pediaKzCities)}</p><p>${esc(S.pediaKzMetrics)}</p><p>${esc(S.pediaCredit)}</p>`,
+    [S.pediaYields]: () => `${h(S.pediaYields)}<p>${esc(S.pediaKzMetrics)}</p><table>${(data.nation?.yields || []).map((y) => `<tr><td><b>${esc(y.label)}</b></td><td>${esc(y.description || S.noData)}</td></tr>`).join("")}</table>`,
+    [S.pediaStates]: () => `${h(S.pediaStates)}<p>${esc(S.stateRanks.replace("{count}", String(data.states?.length || 0)))}</p><p>${esc(S.pediaKzMetrics)}</p>`,
+    [S.pediaTerrainTab]: terrain,
+    [S.pediaLenses]: () => `${h(S.pediaLenses)}<p>${esc(S.pediaKzLenses)}</p>${(data.lenses?.lenses || []).map((l) => `<h4>${esc(l.name)}</h4><p>${esc(l.description || "")}<br><span class="muted">${esc(l.unit || "")} · ${esc(l.source || "")}</span></p>`).join("") || `<p class="muted">${esc(S.noData)}</p>`}`,
+    [S.pediaResources]: () => `${h(S.pediaResources)}<p>${esc(S.pediaResCoverage)}</p>${rules()}${unavailable()}`,
+    [S.pediaSourcesTab]: () => `${h(S.pediaSourcesTab)}<p>${esc(S.pediaSourcesIntro)}</p>${(data.sources || []).map((s) => `${source(s)}${fileRows(s.files)}`).join("")}${rules()}${unavailable()}`,
   };
-  modal.onclick = (e) => {
-    if (e.target === modal || e.target.closest("[data-close]")) close();
-  };
-  // Keep Tab inside the dialog.
-  modal.addEventListener("keydown", (e) => {
-    if (e.key !== "Tab") return;
-    const f = [...card.querySelectorAll("button, a[href], [tabindex]:not([tabindex='-1'])")].filter((x) => x.offsetParent);
-    if (!f.length) return;
-    const first = f[0], last = f[f.length - 1];
-    if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
-    else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
-  });
-
-  return {
-    open(page = "About this map") {
-      if (modal.hidden) restoreFocus = document.activeElement;
-      show(page);
-      modal.hidden = false;
-      (nav.querySelector("button.active") || card.querySelector("[data-close]"))?.focus();
-    },
-    close,
-    get isOpen() {
-      return !modal.hidden;
-    },
-  };
+  const show = (name) => { if (!pages[name]) name = S.pediaMap; body.innerHTML = pages[name](); body.scrollTop = 0; nav.querySelectorAll("button").forEach((b) => b.classList.toggle("active", b.dataset.page === name)); };
+  nav.innerHTML = `<div class="hd">${esc(S.pediaTitle)}</div>` + Object.keys(pages).map((p) => `<button data-page="${esc(p)}">${esc(p)}</button>`).join("");
+  nav.onclick = (e) => { const b = e.target.closest("button[data-page]"); if (b) show(b.dataset.page); };
+  const close = () => { modal.hidden = true; if (restoreFocus && document.contains(restoreFocus)) restoreFocus.focus(); restoreFocus = null; };
+  modal.onclick = (e) => { if (e.target === modal || e.target.closest("[data-close]")) close(); };
+  return { open(page = S.pediaMap) { if (modal.hidden) restoreFocus = document.activeElement; show(page); modal.hidden = false; nav.querySelector("button.active")?.focus(); }, close, get isOpen() { return !modal.hidden; } };
 }

FILE web/js/ui/statePanel.js
--- upstream/usaciv/web/js/ui/statePanel.js	2026-11-30 21:34:45
+++ web/js/ui/statePanel.js	2026-11-30 21:59:21
@@ -4,2 +4,3 @@
 import { yieldGrid, amenities, industries, gdpRow, popLine, growthSpan, showPanel } from "./infoPanel.js";
+import { t, tf, localizedName } from "../i18n/ru.js";
 
@@ -17,3 +18,3 @@
   st = st || { ...geo };
-  const name = st.name || geo.name || "State";
+  const name = localizedName(st, localizedName(geo, t("stateFallback")));
   const abbr = st.abbr || geo.abbr || "";
@@ -25,5 +26,5 @@
         .map((c) => {
-          const multi = (c.states || []).length > 1 ? `<span class="muted"> · ${esc(c.states.join("-"))}</span>` : "";
+          const multi = (c.states || []).length > 1 ? `<span class="muted"> · ${esc(c.states.join(", "))}</span>` : "";
           return `<button class="city-row" data-city="${esc(c.id)}" title="${esc(c.full || c.name)}">
-            <span class="cr-name">${isCapital(c) ? "★ " : ""}${esc(c.name)}${multi}</span>
+            <span class="cr-name">${isCapital(c) ? "★ " : ""}${esc(localizedName(c, c.name))}${multi}</span>
             <span class="cr-pop">${popShort(c.population)}</span><span class="cr-go" aria-hidden="true">›</span></button>`;
@@ -31,3 +32,3 @@
         .join("")}</div>`
-    : `<p class="muted">No metro or micro areas in this state's data.</p>`;
+    : `<p class="muted">${t("stateCitiesEmpty")}</p>`;
 
@@ -38,12 +39,13 @@
     title: name,
-    sub: `${esc(abbr)}${geo.fips ? ` · FIPS ${esc(geo.fips)}` : ""}`,
+    sub: `${esc(abbr)}${geo.fips ? ` · ${t("kato")} ${esc(geo.fips)}` : ""}`,
     headExtra: hasEcon ? popLine(st, growthSpan(st, n)) : "",
     sections: [
-      st.yields && { title: "Yields · rank among states", html: `<div class="yield-grid">${yieldGrid(nation, st.yields, st.ranks, count)}</div>` },
-      hasEcon && { title: "Amenities &amp; Housing", html: amenities(st, n) + gdpRow(st) },
-      st.jobs && { title: "Top industries · where people work", html: industries(st, nation, 8) },
-      { title: "Biggest cities", html: cityRows },
-      !hasEcon && { title: "Data", html: `<p class="muted">State statistics are not in this data build (states.json is missing).</p>` },
+      st.yields && { title: t("stateYields"), html: `<div class="yield-grid">${yieldGrid(nation, st.yields, st.ranks, count)}</div>` },
+      hasEcon && { title: t("stateLiving"), html: amenities(st, n) + gdpRow(st, nation) },
+      st.support_coverage != null && { title: t("stateSupport"), html: `<p>${tf("stateSupportValue", { value: st.support_coverage })}</p>` },
+      st.jobs && { title: t("stateIndustries"), html: industries(st, nation, 8) },
+      { title: t("stateCities"), html: cityRows },
+      !hasEcon && { title: t("stateData"), html: `<p class="muted">${t("stateMissing")}</p>` },
     ],
-    foot: `Source: ${esc(nation.vintage)}${nation.gdp_vintage ? `; GDP: ${esc(nation.gdp_vintage)}` : ""}. Ranks are among the ${count} mapped states + DC (1 = largest).`,
+    foot: `${t("stateSource")}: ${esc(nation.vintage)}. ${tf("stateRanks", { count })}`,
     onClose: ctx.onClose,

FILE web/js/ui/tooltip.js
--- upstream/usaciv/web/js/ui/tooltip.js	2026-11-30 21:34:45
+++ web/js/ui/tooltip.js	2026-11-30 21:34:45
@@ -4,2 +4,3 @@
 import { FOREIGN } from "../world.js";
+import { t, tf } from "../i18n/ru.js";
 
@@ -13,3 +14,3 @@
   const city = w.cityByCell.get(i);
-  if (city) lines.push(`<b>${esc(city.name)}</b> <span class="muted">· ${popShort(city.population)} people</span>`);
+  if (city) lines.push(`<b>${esc(city.name)}</b> <span class="muted">· ${tf("residentsCount", { value: popShort(city.population) })}</span>`);
 
@@ -17,4 +18,4 @@
   if (wt) {
-    const depth = raw.elev[i] < 0 ? ` <span class="muted">· ${int(-raw.elev[i])} m deep</span>` : "";
-    lines.push(`<b>${esc(nameOf(w.tables.water, wt) || "Water")}</b>${depth}`);
+    const depth = raw.elev[i] < 0 ? ` <span class="muted">· ${tf("depthMeters", { value: int(-raw.elev[i]) })}</span>` : "";
+    lines.push(`<b>${esc(nameOf(w.tables.water, wt) || t("water"))}</b>${depth}`);
   } else {
@@ -22,4 +23,4 @@
     const relief = w.relief[i] > 0 ? nameOf(w.tables.relief, w.relief[i]) : null;
-    const terrain = [cover, relief].filter(Boolean).join(" · ") || (relief ?? "Land");
-    lines.push(`<b>${esc(terrain)}</b> <span class="muted">· ${int(raw.elev[i])} m</span>`);
+    const terrain = [cover, relief].filter(Boolean).join(" · ") || (relief ?? t("land"));
+    lines.push(`<b>${esc(terrain)}</b> <span class="muted">· ${tf("meters", { value: int(raw.elev[i]) })}</span>`);
   }
@@ -29,5 +30,8 @@
     lines.push(`${esc(county)}${esc(raw.states[o].name)}`);
-    if (lens) lines.push(`${glyph(lens, 13)} ${esc(lens.name)}: <b>${formatLensValue(lens, lens.values[i])}</b>`);
+    if (lens) {
+      lines.push(`${glyph(lens, 13)} ${esc(lens.name)}: <b>${formatLensValue(lens, lens.values[i])}</b>`);
+      if (lens.description) lines.push(`<span class="muted">${esc(lens.description)}</span>`);
+    }
   } else if (o === FOREIGN) {
-    lines.push(`<span class="muted">Beyond the borders (not mapped)</span>`);
+    lines.push(`<span class="muted">${t("outsideMap")}</span>`);
   }
@@ -42,6 +46,6 @@
     }
-    if (res.length > 4) lines.push(`<span class="muted">+${res.length - 4} more</span>`);
+    if (res.length > 4) lines.push(`<span class="muted">${tf("moreCount", { value: res.length - 4 })}</span>`);
   }
-  if (city) lines.push(`<span class="muted">Click to open the city</span>`);
-  else if (o >= 0) lines.push(`<span class="muted">Click to open ${esc(raw.states[o].name)}</span>`);
+  if (city) lines.push(`<span class="muted">${t("openCityHint")}</span>`);
+  else if (o >= 0) lines.push(`<span class="muted">${esc(tf("openRegionHint", { name: raw.states[o].name }))}</span>`);
   show(mx, my, lines.join("<br>"));
@@ -60,3 +64,3 @@
 export function showCityTooltip(mx, my, city) {
-  show(mx, my, `<b>${esc(city.full)}</b><br><span class="muted">Click to open the city</span>`);
+  show(mx, my, `<b>${esc(city.full)}</b><br><span class="muted">${t("openCityHint")}</span>`);
 }

FILE web/js/ui/topbar.js
--- upstream/usaciv/web/js/ui/topbar.js	2026-11-30 21:34:45
+++ web/js/ui/topbar.js	2026-11-30 21:34:45
@@ -3,2 +3,3 @@
 import { statDefs, fmtStat } from "./yieldReport.js";
+import { t } from "../i18n/ru.js";
 
@@ -9,5 +10,6 @@
     const value = fmtStat(d, d.value);
-    const tip = `${d.name}: ${d.description} Click for the report.`;
+    const missing = d.value == null || !Number.isFinite(d.value);
+    const tip = `${d.name}: ${missing ? t("noDataLower") : d.description} ${t("reportHint")}`;
     return `<button type="button" class="yield" data-report="${esc(d.key)}" aria-expanded="false" aria-haspopup="dialog" aria-controls="yield-report"
-      title="${esc(tip)}" aria-label="${esc(d.name)}: ${esc(value)}. Open the report">
+      title="${esc(tip)}" aria-label="${esc(d.name)}: ${esc(missing ? t("noDataLower") : value)}. ${t("openReport")}">
       <span class="ico" style="color:${esc(d.color)}">${ic}</span><span style="color:${esc(d.color)}">${esc(value)}</span><span class="caret" aria-hidden="true"></span></button>`;
@@ -22,3 +24,3 @@
   watchBarOverflow(document.getElementById("topbar"));
-  document.getElementById("turn").innerHTML = `Turn <b>${esc(nation.year ?? "")}</b> · ${esc(nation.vintage || "")}`;
+  document.getElementById("turn").innerHTML = `${t("turn")} <b>${esc(nation.year ?? "")}</b> · ${esc(nation.vintage || "")}`;
 }

exec
/bin/zsh -lc "for f in web/js/render/art/city.js web/js/render/art/improvements.js web/js/render/art/terrain.js web/js/render/art/water.js web/js/render/banners.js web/js/render/map.js web/js/render/snapshot.js; do printf '\\nFILE %s\\n' \""'$f"; diff -u -U1 "upstream/usaciv/$f" "$f" || true; done' in /Users/bagdatzhaxy/Desktop/Claude/projects/qaz-civ/.worktrees/w4
 succeeded in 0ms:

FILE web/js/render/art/city.js
--- upstream/usaciv/web/js/render/art/city.js	2026-11-30 21:34:45
+++ web/js/render/art/city.js	2026-11-30 21:34:45
@@ -6,3 +6,3 @@
 //
-//   cityTileVisible(city, Rpx) → bool     is the city drawn at all at this zoom (small towns vanish zoomed out)
+//   cityTileVisible(city, scale) → bool   is the city drawn at all at this map scale (small towns vanish zoomed out)
 //   cityIsDot(city, Rpx) → bool           drawn as a dot (true) or as a full tile (false)
@@ -79,4 +79,5 @@
 
-/** Zoomed far out only the big cities show at all. */
-export const cityTileVisible = (city, Rpx) => !(Rpx < 9 && city.population < (Rpx < 6 ? 1e6 : 2.5e5));
+/** Zoomed far out only the big cities show at all. Scale is px/km, so changing the grid radius does not hide them. */
+export const cityTileVisible = (city, scale) =>
+  !(scale < 0.36 && city.population < (scale < 0.24 ? 1e6 : 2.5e5));
 

FILE web/js/render/art/improvements.js
--- upstream/usaciv/web/js/render/art/improvements.js	2026-11-30 21:34:45
+++ web/js/render/art/improvements.js	2026-11-30 21:34:45
@@ -28,7 +28,21 @@
 
-export const ROAD_MIN_RPX = 10; // Interstates and main-line rail from the region view ("mid") in
-export const MAJOR_MIN_RPX = 18; // major highways and secondary rail once hexes are big enough to read them
+// The original art was tuned on the 25 km US grid.  Keep the same geographic
+// zoom on denser grids (Kazakhstan uses 12.5 km hexes), rather than requiring a
+// hex to occupy the same number of pixels before its network appears.
+const REFERENCE_RADIUS_KM = 25;
+export const ROAD_MIN_RPX = 10;
+export const MAJOR_MIN_RPX = 18;
 export const RAIL2_MIN_RPX = 18;
-const DETAIL_RPX = 30; // cobbles, centre dashes, sleepers
+const DETAIL_RPX = 30;
 
+export function networkLod(radiusKm) {
+  const k = Number.isFinite(radiusKm) && radiusKm > 0 ? radiusKm / REFERENCE_RADIUS_KM : 1;
+  return {
+    road: ROAD_MIN_RPX * k,
+    major: MAJOR_MIN_RPX * k,
+    rail2: RAIL2_MIN_RPX * k,
+    detail: DETAIL_RPX * k,
+  };
+}
+
 // --- network geometry ----------------------------------------------------------------------------------------------
@@ -101,2 +115,4 @@
   const rail = Array.isArray(infra?.rail) ? infra.rail : [];
+  const roadClasses = Array.isArray(infra?.road_classes) ? infra.road_classes : [];
+  const railTiers = Array.isArray(infra?.rail_tiers) ? infra.rail_tiers : [];
   const roadLinks = new Map(); // "a,b" → class
@@ -110,3 +126,6 @@
     roadLinks,
+    roadClasses,
+    railTiers,
     counts: { roads: roads.length, rail: rail.length },
+    lod: networkLod(R),
   };
@@ -136,3 +155,4 @@
 export function drawRoads(ctx, net, vp, o) {
-  if (!net || o.Rpx < ROAD_MIN_RPX) return;
+  const lod = net?.lod || networkLod(REFERENCE_RADIUS_KM);
+  if (!net || o.Rpx < lod.road) return;
   const s = vp.s, Rpx = o.Rpx;
@@ -141,3 +161,3 @@
   const { inter, major } = roadWidths(Rpx);
-  const fade = clamp((Rpx - ROAD_MIN_RPX) / 4, 0.55, 1); // softer while just switched on
+  const fade = clamp((Rpx - lod.road) / Math.max(2, 4 * lod.road / ROAD_MIN_RPX), 0.55, 1); // softer while just switched on
   ctx.lineCap = "round";
@@ -147,3 +167,3 @@
   // Major highways: a packed-earth track with a darker rut edge.
-  if (Rpx >= MAJOR_MIN_RPX) {
+  if (Rpx >= lod.major) {
     ctx.strokeStyle = "rgba(74,56,34,.55)";
@@ -154,3 +174,3 @@
     strokeAll(ctx, tiles, 1);
-    if (Rpx >= DETAIL_RPX) {
+    if (Rpx >= lod.detail) {
       ctx.strokeStyle = "rgba(120,92,56,.45)";
@@ -172,3 +192,3 @@
   strokeAll(ctx, tiles, 0);
-  if (Rpx >= DETAIL_RPX) {
+  if (Rpx >= lod.detail) {
     ctx.lineCap = "butt";
@@ -189,3 +209,4 @@
 export function drawRail(ctx, net, vp, o) {
-  if (!net || o.Rpx < ROAD_MIN_RPX) return;
+  const lod = net?.lod || networkLod(REFERENCE_RADIUS_KM);
+  if (!net || o.Rpx < lod.road) return;
   const s = vp.s, Rpx = o.Rpx;
@@ -193,3 +214,3 @@
   if (!tiles.length) return;
-  const fade = clamp((Rpx - ROAD_MIN_RPX) / 4, 0.55, 1);
+  const fade = clamp((Rpx - lod.road) / Math.max(2, 4 * lod.road / ROAD_MIN_RPX), 0.55, 1);
   const a0 = ctx.globalAlpha;
@@ -197,3 +218,3 @@
   ctx.lineJoin = "round";
-  const tiers = Rpx >= RAIL2_MIN_RPX ? [1, 0] : [0];
+  const tiers = Rpx >= lod.rail2 ? [1, 0] : [0];
   for (const tier of tiers) {
@@ -221,3 +242,3 @@
     strokeAll(ctx, tiles, tier);
-    if (Rpx >= DETAIL_RPX) {
+    if (Rpx >= lod.detail) {
       ctx.strokeStyle = "rgba(210,214,222,.7)";

FILE web/js/render/art/terrain.js
--- upstream/usaciv/web/js/render/art/terrain.js	2026-11-30 21:34:45
+++ web/js/render/art/terrain.js	2026-11-30 21:57:19
@@ -56,3 +56,7 @@
 /** Below this hex radius (css px) no terrain art is drawn at all (map.js checks it too). */
-export const GLYPHS_MIN_RPX = 7;
+// Kazakhstan uses 12.5 km hexes, half usaciv's radius.  A 7 px cutoff hid all
+// hill and mountain silhouettes in the home view even though their density on
+// screen matched the US overview.  The far LOD already limits these plans to
+// the large relief forms.
+export const GLYPHS_MIN_RPX = 3.5;
 
@@ -166,3 +170,3 @@
   for (const i of cells) {
-    if (w.water[i] || isFieldCell(w, i, Rpx)) continue; // fields are opaque: no texture under them
+    if (w.water[i] || fieldTextureFraction(w, i, Rpx) >= 0.95) continue; // keep base texture visible around partial fields
     const key = texFamily(w, i) + (owner[i] === FOREIGN ? "|f" : "");
@@ -440,9 +444,18 @@
 
-/** Cells that get the field patchwork: cropland on flat or hilly ground, not under a full city tile. */
-function isFieldCell(w, i, Rpx) {
-  if (w.cover[i] !== COVER.CROP || w.relief[i] > 1 || w.water[i]) return false;
+export const FIELD_CROP_THRESHOLD = 10;
+
+/** Fraction of a hex covered by field texture, from world.json pct.crop. */
+export function fieldTextureFraction(w, i, Rpx) {
+  if (w.relief[i] > 1 || w.water[i]) return 0;
   const city = w.cityByCell.get(i);
-  return !city || cityIsDot(city, Rpx);
+  if (city && !cityIsDot(city, Rpx)) return 0;
+  const crop = w.pct?.crop?.[i];
+  if (Number.isFinite(crop)) return crop >= FIELD_CROP_THRESHOLD ? Math.min(1, crop / 100) : 0;
+  return w.cover[i] === COVER.CROP ? 1 : 0;
 }
 
+function isFieldCell(w, i, Rpx) {
+  return fieldTextureFraction(w, i, Rpx) > 0;
+}
+
 /** Field orientation region of a cell: {key, ang (rad), ox, oy (km pattern offset)}. */
@@ -468,6 +481,7 @@
     if (!isFieldCell(w, i, Rpx)) continue;
+    const share = Math.max(1, Math.min(10, Math.round(fieldTextureFraction(w, i, Rpx) * 10)));
     const reg = fieldRegion(w, i);
-    const key = reg.key + (w.raw.owner[i] === FOREIGN ? "|f" : "");
+    const key = `${reg.key}|${share}` + (w.raw.owner[i] === FOREIGN ? "|f" : "");
     let gr = groups.get(key);
-    if (!gr) groups.set(key, (gr = { reg, foreign: key.endsWith("|f"), cells: [] }));
+    if (!gr) groups.set(key, (gr = { reg, share, foreign: key.endsWith("|f"), cells: [] }));
     gr.cells.push(i);
@@ -484,3 +498,3 @@
   }));
-  for (const { reg, foreign, cells: list } of groups.values()) {
+  for (const { reg, share, foreign, cells: list } of groups.values()) {
     pat.setTransform(new DOMMatrix().translateSelf(reg.ox, reg.oy).rotateSelf(reg.ang / RAD).scaleSelf(1 / dpx));
@@ -488,3 +502,3 @@
     ctx.fillStyle = pat;
-    ctx.fill(hexRunsPath(w.grid, list));
+    ctx.fill(fieldSharePath(w.grid, list, share));
   }
@@ -493,2 +507,55 @@
 
+const FIELD_SHARE_SHAPES = new Map();
+
+function polygonArea(points) {
+  return Math.abs(points.reduce((sum, p, i) => {
+    const q = points[(i + 1) % points.length];
+    return sum + p[0] * q[1] - q[0] * p[1];
+  }, 0)) / 2;
+}
+
+function clipLeft(points, limit) {
+  const out = [];
+  for (let i = 0; i < points.length; i++) {
+    const a = points[i], b = points[(i + 1) % points.length];
+    const ai = a[0] <= limit, bi = b[0] <= limit;
+    if (ai) out.push(a);
+    if (ai !== bi) {
+      const t = (limit - a[0]) / (b[0] - a[0]);
+      out.push([limit, a[1] + (b[1] - a[1]) * t]);
+    }
+  }
+  return out;
+}
+
+/** A deterministic patch whose polygon area is the requested tenth of a pointy hex. */
+function fieldShareShape(grid, share) {
+  if (share >= 10) return grid.corners;
+  const key = `${grid.R}|${share}`;
+  let shape = FIELD_SHARE_SHAPES.get(key);
+  if (shape) return shape;
+  const corners = grid.corners, target = polygonArea(corners) * share / 10;
+  let lo = -grid.W / 2, hi = grid.W / 2;
+  for (let k = 0; k < 24; k++) {
+    const mid = (lo + hi) / 2;
+    if (polygonArea(clipLeft(corners, mid)) < target) lo = mid; else hi = mid;
+  }
+  shape = clipLeft(corners, (lo + hi) / 2);
+  FIELD_SHARE_SHAPES.set(key, shape);
+  return shape;
+}
+
+function fieldSharePath(grid, list, share) {
+  if (share >= 10) return hexRunsPath(grid, list);
+  const shape = fieldShareShape(grid, share), path = new Path2D();
+  for (const i of list) {
+    const flip = hash01(i, 901) < .5 ? 1 : -1;
+    const x = grid.cx(i), y = grid.cy(i);
+    path.moveTo(x + shape[0][0] * flip, y + shape[0][1]);
+    for (let k = 1; k < shape.length; k++) path.lineTo(x + shape[k][0] * flip, y + shape[k][1]);
+    path.closePath();
+  }
+  return path;
+}
+
 // Crop colours (corn, soy, wheat, stubble, ploughed earth, hay) and their weights.

FILE web/js/render/art/water.js
--- upstream/usaciv/web/js/render/art/water.js	2026-11-30 21:34:45
+++ web/js/render/art/water.js	2026-11-30 21:34:45
@@ -37,7 +37,52 @@
 
-/** Lakes: one brighter, fresher blue than the coastal sea (and the same family as the rivers), so a lake two hexes
+/** Lakes: one brighter Caspian turquoise than the coastal sea (and the same family as the rivers), so a lake two hexes
  *  wide still reads as water at mid zoom. */
-export const LAKE_RGB = [64, 146, 202];
+export const LAKE_RGB = [21, 150, 154];
 const LAKE_CSS = `rgb(${LAKE_RGB.join(",")})`;
 
+let vectorLakeCache = null;
+
+/** Exact Natural Earth lake polygons, painted above the hex terrain at every zoom. The raster lake cells remain
+ *  useful for gameplay and hit logic, while this pass preserves long narrow outlines that a hex grid cannot. */
+export function drawLakeVectors(ctx, vp, w, opts = {}) {
+  const rows = w.raw?.lakes;
+  if (!Array.isArray(rows) || !rows.length || typeof Path2D === "undefined") return;
+  if (!vectorLakeCache || vectorLakeCache.rows !== rows) {
+    const lakes = [];
+    for (const lake of rows) {
+      const path = new Path2D();
+      let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
+      for (const ring of lake.rings || []) {
+        if (!Array.isArray(ring) || ring.length < 8) continue;
+        path.moveTo(ring[0], ring[1]);
+        x0 = Math.min(x0, ring[0]); y0 = Math.min(y0, ring[1]);
+        x1 = Math.max(x1, ring[0]); y1 = Math.max(y1, ring[1]);
+        for (let i = 2; i + 1 < ring.length; i += 2) {
+          path.lineTo(ring[i], ring[i + 1]);
+          x0 = Math.min(x0, ring[i]); y0 = Math.min(y0, ring[i + 1]);
+          x1 = Math.max(x1, ring[i]); y1 = Math.max(y1, ring[i + 1]);
+        }
+        path.closePath();
+      }
+      if (Number.isFinite(x0)) lakes.push({ path, bbox: [x0, y0, x1, y1] });
+    }
+    vectorLakeCache = { rows, lakes };
+  }
+  const visible = vectorLakeCache.lakes.filter(({ bbox: b }) =>
+    b[2] >= vp.x0 && b[0] <= vp.x1 && b[3] >= vp.y0 && b[1] <= vp.y1);
+  if (!visible.length) return;
+  const s = opts.s ?? vp.s;
+  ctx.save();
+  ctx.fillStyle = LAKE_CSS;
+  ctx.strokeStyle = opts.lens ? "rgba(218,244,239,.62)" : "rgba(226,248,237,.74)";
+  ctx.lineJoin = "round";
+  ctx.lineCap = "round";
+  ctx.lineWidth = Math.max(0.7, 1.4 / s);
+  for (const { path } of visible) {
+    ctx.fill(path, "evenodd");
+    ctx.stroke(path);
+  }
+  ctx.restore();
+}
+
 let pendingShore = null; // {w, cells, opts}: queued by drawWater, drawn by the next drawRivers (or drawShore)
@@ -390,5 +435,5 @@
 // Each loop runs with the water on its RIGHT (corners go clockwise on screen around a water cell).
-// The smoothed shoreline is the polygon through the edge MIDPOINTS (a hex zigzag becomes a straight line), rounded
-// by Chaikin corner cutting; it stays within ~0.3 R of the hex boundary. The smoothed water region is the even-odd
-// fill of a rectangle around the whole grid plus every loop (each loop flips water ↔ land).
+// Sea shorelines use edge midpoints and Chaikin corner cutting. Lake loops deliberately retain their exact outer
+// hex edges: Kazakhstan's narrow rasterised lakes otherwise collapse into rounded capsules even though their water
+// cells are present. The water region is the even-odd fill of a rectangle plus every loop (each flips water ↔ land).
 
@@ -445,5 +490,7 @@
     if (es.length < 3) continue;
-    let xs = es.map((e) => (ex0[e] + ex1[e]) / 2), ys = es.map((e) => (ey0[e] + ey1[e]) / 2);
+    const exactLake = es.every((e) => (eAttr[e] & A_LAKE) !== 0);
+    let xs = exactLake ? es.map((e) => ex0[e]) : es.map((e) => (ex0[e] + ex1[e]) / 2);
+    let ys = exactLake ? es.map((e) => ey0[e]) : es.map((e) => (ey0[e] + ey1[e]) / 2);
     let at = es.map((e) => eAttr[e]);
-    for (let it = 0; it < CHAIKIN_ITERS; it++) {
+    for (let it = 0; it < (exactLake ? 0 : CHAIKIN_ITERS); it++) {
       const m = xs.length;
@@ -632,3 +679,3 @@
   if (lens) {
-    ctx.strokeStyle = "rgba(225,240,245,.45)";
+    ctx.strokeStyle = "rgba(218,244,239,.52)";
     ctx.lineWidth = px(2.2);
@@ -641,3 +688,3 @@
     // Shallows: turquoise, strongest against the land; then a soft foam band and a crisp waterline.
-    const bands = [[1.3, "rgba(70,170,180,.07)"], [0.85, "rgba(80,185,190,.085)"], [0.48, "rgba(110,205,205,.11)"]];
+    const bands = [[1.3, "rgba(38,165,158,.08)"], [0.85, "rgba(58,188,176,.1)"], [0.48, "rgba(104,211,191,.12)"]];
     for (const [k, style] of bands) {
@@ -647,6 +694,6 @@
     }
-    ctx.strokeStyle = "rgba(225,245,248,.24)";
+    ctx.strokeStyle = "rgba(214,244,235,.26)";
     ctx.lineWidth = Math.max(R * 0.22, px(3));
     ctx.stroke(sea);
-    ctx.strokeStyle = "rgba(242,252,252,.62)";
+    ctx.strokeStyle = "rgba(235,251,242,.64)";
     ctx.lineWidth = Math.max(R * 0.075, px(2));
@@ -656,9 +703,9 @@
     // Lakes: a lighter, cleaner rim so even a narrow lake reads at mid zoom.
-    ctx.strokeStyle = "rgba(140,210,230,.16)";
+    ctx.strokeStyle = "rgba(105,215,203,.18)";
     ctx.lineWidth = Math.max(R * 0.7, px(4));
     ctx.stroke(lake);
-    ctx.strokeStyle = "rgba(170,225,236,.2)";
+    ctx.strokeStyle = "rgba(151,229,214,.22)";
     ctx.lineWidth = Math.max(R * 0.3, px(3));
     ctx.stroke(lake);
-    ctx.strokeStyle = "rgba(236,248,246,.7)";
+    ctx.strokeStyle = "rgba(226,248,237,.72)";
     ctx.lineWidth = Math.max(R * 0.07, px(2.2));

FILE web/js/render/banners.js
--- upstream/usaciv/web/js/render/banners.js	2026-11-30 21:34:45
+++ web/js/render/banners.js	2026-11-30 21:57:19
@@ -23,7 +23,8 @@
 import { compact, popShort } from "../ext/cityView/fmt.js"; // format.js plus a 1000K → 1.0M roll-over fix
-import { isCapital } from "../world.js";
+import { cityXY, isCapital } from "../world.js";
 import { cityIsDot } from "./art/city.js";
+import { LabelDeclutter, rect } from "./declutter.js";
 
-const SERIF = '"Palatino Linotype", Palatino, "Book Antiqua", Georgia, serif';
-const SANS = "-apple-system, system-ui, sans-serif";
+const SERIF = '"Segoe UI Variable Display", "Aptos Display", "Trebuchet MS", system-ui, sans-serif';
+const SANS = '"Segoe UI Variable Text", Aptos, "Segoe UI", system-ui, sans-serif';
 
@@ -53,7 +54,8 @@
 const FOCUS_FADE = 0.35; // alpha of the other banners while state.bannerFocus is set
+export const BANNER_YIELDS_MIN_SCALE = 0.96;
 
 // Frame metals: [top, middle, bottom]
-const BRONZE = ["#ecd08a", "#a8833f", "#4f3a1b"];
-const GOLD = ["#fff4c4", "#e6bd55", "#8d6418"];
-const INK = "rgba(6,8,12,0.75)";
+const BRONZE = ["#83d9cc", "#278e88", "#104d50"];
+const GOLD = ["#fff0ad", "#d9ab3f", "#76531b"];
+const INK = "rgba(3,24,27,0.82)";
 
@@ -132,3 +134,3 @@
   let m = metrics.get(key);
-  if (m && m.nation === nation && m.yields === yields && m.cityRef === city.name + city.population) return m;
+  if (m && m.nation === nation && m.yields === yields && m.cityRef === city.name + city.population + (city.population_year || "")) return m;
   ctx.save();
@@ -144,3 +146,3 @@
   ctx.font = L.pop;
-  const pop = popShort(city.population);
+  const pop = `${popShort(city.population)}${city.population_year ? ` · ${city.population_year}` : ""}`;
   const popW = ctx.measureText(pop).width;
@@ -164,3 +166,3 @@
     runs, nameW, capital, pop, popW, chevW, capW, parts, yieldsW, tierW, spec, specW, plateW,
-    growth, growthTxt, growthW, nation, yields, cityRef: city.name + city.population,
+    growth, growthTxt, growthW, nation, yields, cityRef: city.name + city.population + (city.population_year || ""),
   };
@@ -371,3 +373,3 @@
     const [ix, iy, iw, ih] = bevelFrame(ctx, tx, ty, tw, tierH + 2, 4, [metal[1], metal[2], metal[2]],
-      ["#0c1118", "#121a24"]);
+      ["#071d20", "#0d3334"]);
     ctx.save();
@@ -408,3 +410,3 @@
   // upper tier: the plate
-  const [ix, iy, iw, ih, ir] = bevelFrame(ctx, ox, oy, W, NH, 5, metal, ["#2b3849", "#18212d", "#0e141b"]);
+  const [ix, iy, iw, ih, ir] = bevelFrame(ctx, ox, oy, W, NH, 3, metal, ["#194e4d", "#0d3334", "#071f22"]);
   ctx.save();
@@ -477,3 +479,3 @@
   // small caps share one baseline: put it half a cap height (~0.7 em) below the optical centre
-  const nameCol = selected ? "#ffeaa6" : "#f4e8c8";
+  const nameCol = selected ? "#ffe494" : "#f5edd7";
   const base = ty + L.bigPx * 0.35;
@@ -558,5 +560,32 @@
 
-/** Population floor for a hex radius in screen px: national view shows the big metros, close zoom everything. */
-function popFloor(Rpx) {
-  return Rpx < 5 ? 2e6 : Rpx < 8 ? 7e5 : Rpx < 14 ? 2.5e5 : Rpx < 24 ? 1.5e5 : Rpx < 40 ? 1e5 : Rpx < 70 ? 4e4 : 0;
+/** Population floor for map scale in screen px/km: independent of the configured hex radius. */
+export function bannerPopulationFloor(scale) {
+  return scale < 0.2 ? 2e6 : scale < 0.32 ? 7e5 : scale < 0.56 ? 2.5e5
+    // A medium close-up is where regional centres become legible.  Балхаш
+    // (73,785 in the published city directory) must join at this step.
+    : scale < 0.96 ? 1.5e5 : scale < 1.6 ? 6e4 : scale < 2.8 ? 4e4 : 0;
+}
+
+export const NEARBY_CITY_KM = 40;
+export const MAX_CALLOUT_HEX_RADII = 1.5;
+
+/** Junior cities in one agglomeration wait for a closer zoom and keep a smaller plate. */
+export function cityBannerTier(city, cities, scale, pinned = false) {
+  if (pinned) return "full";
+  const nearLarger = cities.some((other) => other !== city && other.population > city.population
+    && Math.hypot(other.x - city.x, other.y - city.y) < NEARBY_CITY_KM);
+  if (!nearLarger) return "full";
+  if (scale < 0.96) return "hidden";
+  return scale < 2.8 ? "compact" : "full";
+}
+
+/** Candidate callout displacements, all within 1.5 hex radii from the natural banner anchor. */
+export function bannerCalloutOffsets(Rpx) {
+  const r = Math.max(0, Rpx);
+  return [[-.75 * r, 0], [.75 * r, 0], [-1.5 * r, 0], [1.5 * r, 0],
+    [-.75 * r, .75 * r], [.75 * r, .75 * r]];
+}
+
+export function bannerLeaderDistance(Rpx, lift = 0, dot = true) {
+  return Math.max(10, Rpx * (dot ? 0.55 : 0.75)) - POINTER + lift;
 }
@@ -579,7 +608,7 @@
   const Rpx = grid.R * cam.scale;
-  const minPop = popFloor(Rpx);
-  const showYields = Rpx > 24;
-  const L = Rpx < 8 ? LAYOUTS.compact : LAYOUTS.full;
+  const minPop = bannerPopulationFloor(cam.scale);
+  const showYields = cam.scale > BANNER_YIELDS_MIN_SCALE;
+  const baseL = cam.scale < 0.32 ? LAYOUTS.compact : LAYOUTS.full;
   // count budget: about 0.3 plates per plate-sized patch of screen (the plates themselves stay well under that)
-  const unit = L === LAYOUTS.compact ? 170 * 50 : 320 * 90;
+  const unit = baseL === LAYOUTS.compact ? 170 * 50 : 320 * 90;
   const budget = Math.max(6, Math.round(((cam.w * cam.h) / unit) * 0.3));
@@ -588,3 +617,3 @@
   const scale = t ? Math.max(0.5, Math.round(Math.hypot(t.a, t.b) * 4) / 4) : 1;
-  const placed = [];
+  const declutter = new LabelDeclutter();
   const hits = [];
@@ -597,3 +626,3 @@
   const badges = state.cityBadges || null; // Map id → {label, color}: the city-type tab on tiered banners
-  const blocked = (r) => placed.some((p) => r.x < p.x + p.w && p.x < r.x + r.w && r.y < p.y + p.h && p.y < r.y + r.h);
+  const blocked = (r) => declutter.blocked(r);
   let shown = 0, tiers = 0;
@@ -608,3 +637,7 @@
     if (city.cell == null) continue;
-    const [sx, sy] = cam.toScreen(grid.cx(city.cell), grid.cy(city.cell));
+    const bannerTier = cityBannerTier(city, cities, cam.scale, pinned);
+    if (bannerTier === "hidden") continue;
+    const L = bannerTier === "compact" ? LAYOUTS.compact : baseL;
+    const [ax, ay] = cityXY(city, grid);
+    const [sx, sy] = cam.toScreen(ax, ay);
     if (sx < -200 || sy < -80 || sx > cam.w + 200 || sy > cam.h + 100) continue;
@@ -617,7 +650,7 @@
     const badge0 = badges && showYields ? badgeFor(badges, city) : null;
-    let width, height, x, y, rect, ptr, tab;
-    const layout = () => {
+    let width, height, x, y, rect, ptr, tab, leader = false;
+    const layout = (offsetX = 0, lift = 0) => {
       width = Math.ceil(tiered ? Math.max(m.plateW, m.tierW + 12) : m.plateW);
       height = L.h + (tiered ? L.yieldH - 2 : 0);
-      x = Math.round(sx - width / 2);
+      x = Math.round(sx - width / 2 + offsetX);
       // A city near the screen edge keeps its whole plate on screen; the pointer still aims at the city.
@@ -631,6 +664,8 @@
       }
+      if (offsetX || lift) ptr = Math.round(Math.max(9, Math.min(width - 9, sx - x)));
       // Full city tiles (towers, the capitol dome) stand taller than a dot: lift the plate clear of them.
-      y = Math.round(sy - Math.max(10, Rpx * (cityIsDot(city, Rpx) ? 0.55 : 0.75)) - height);
+      y = Math.round(sy - Math.max(10, Rpx * (cityIsDot(city, Rpx) ? 0.55 : 0.75)) - height - lift);
       tab = tiered && badge0 ? TAB_H : 0;
       rect = { x: x - GAP_X, y: y - GAP_Y - tab, w: width + 2 * GAP_X, h: height + POINTER + 2 * GAP_Y + tab };
+      leader = Math.abs(offsetX) > 1 || lift > 1;
     };
@@ -641,4 +676,15 @@
     }
+    if (blocked(rect)) {
+      // Cartographic callouts: move only the plate, never the city. Prefer a short horizontal
+      // displacement, then a higher row, and keep the leader aimed at the true x,y point.
+      let found = false;
+      for (const [offsetX, lift] of bannerCalloutOffsets(Rpx)) {
+        layout(offsetX, lift);
+        const tipX = x + (ptr == null ? width / 2 : ptr), tipY = y + height + POINTER;
+        if (Math.hypot(tipX - sx, tipY - sy) > Rpx * MAX_CALLOUT_HEX_RADII) continue;
+        if (!blocked(rect)) { found = true; break; }
+      }
+    }
     if (blocked(rect)) continue;
-    placed.push(rect);
+    declutter.place(rect);
     const onScreen = x + width > 0 && x < cam.w && y + height > 0 && y < cam.h;
@@ -658,2 +704,14 @@
     if (alpha < 1) ctx.globalAlpha = alpha;
+    if (leader) {
+      const tipX = x + (ptr == null ? width / 2 : ptr), tipY = y + height + POINTER;
+      ctx.save();
+      ctx.beginPath();
+      ctx.moveTo(sx, sy);
+      ctx.lineTo(tipX, tipY);
+      ctx.strokeStyle = "rgba(239,225,184,0.82)";
+      ctx.lineWidth = 1.2;
+      ctx.setLineDash([3, 2]);
+      ctx.stroke();
+      ctx.restore();
+    }
     if (sp) {

FILE web/js/render/map.js
--- upstream/usaciv/web/js/render/map.js	2026-11-30 21:34:45
+++ web/js/render/map.js	2026-11-30 21:34:45
@@ -13,3 +13,3 @@
 import { OCEAN_DEEP_CSS } from "../terrain.js";
-import { LABEL_FONT, LABEL_SPACING, stateIndex, stateOutline } from "../world.js";
+import { cityXY, LABEL_SPACING, stateIndex, stateOutline } from "../world.js";
 import { drawIcon, hasIcon } from "../icons.js";
@@ -17,4 +17,6 @@
 import { drawCityTile, cityTileVisible, cityIsDot, metroSpill } from "./art/city.js";
-import { drawWater, drawRivers, strokeSegs } from "./art/water.js";
+import { drawWater, drawLakeVectors, drawRivers, strokeSegs } from "./art/water.js";
 import { lodFor } from "./art/lod.js";
+import { LabelDeclutter, rect } from "./declutter.js";
+import { t } from "../i18n/ru.js";
 
@@ -23,2 +25,4 @@
 
+const MAP_LABEL_FONT = '"Segoe UI Variable Display", "Aptos Display", "Trebuchet MS", system-ui, sans-serif';
+
 /**
@@ -147,9 +151,24 @@
   const K = grid.corners.map(([x, y]) => [x * grow, y * grow]);
-  const tile = (i) => {
-    const x = grid.cx(i), y = grid.cy(i);
-    ctx.beginPath();
-    ctx.moveTo(x + K[0][0], y + K[0][1]);
-    for (let k = 1; k < 6; k++) ctx.lineTo(x + K[k][0], y + K[k][1]);
-    ctx.fillStyle = w.colors[i];
-    ctx.fill();
+  const tiles = (wanted) => {
+    // One fill per colour instead of one fill per cell. At the national view this
+    // cuts thousands of canvas state changes while preserving the overlap seam guard.
+    const byColor = new Map();
+    for (const i of cells) {
+      if (!wanted(i)) continue;
+      const color = w.colors[i];
+      let group = byColor.get(color);
+      if (!group) byColor.set(color, (group = []));
+      group.push(i);
+    }
+    for (const [color, group] of byColor) {
+      ctx.beginPath();
+      for (const i of group) {
+        const x = grid.cx(i), y = grid.cy(i);
+        ctx.moveTo(x + K[0][0], y + K[0][1]);
+        for (let k = 1; k < 6; k++) ctx.lineTo(x + K[k][0], y + K[k][1]);
+        ctx.closePath();
+      }
+      ctx.fillStyle = color;
+      ctx.fill();
+    }
   };
@@ -157,3 +176,3 @@
   // 1. Water tiles, then the water art (texture, per-cell decoration, coast foam).
-  for (const i of cells) if (w.water[i]) tile(i);
+  tiles((i) => w.water[i]);
   drawWater(ctx, vp, w, cells, { Rpx, s, lod });
@@ -163,3 +182,3 @@
   upTo(Z.LAND);
-  for (const i of cells) if (!w.water[i]) tile(i);
+  tiles((i) => !w.water[i]);
   lap("land");
@@ -197,3 +216,5 @@
   ctx.clip();
+  drawLakeVectors(ctx, vp, w, { s, Rpx, lod, lens: !!opts.lens });
   drawRivers(ctx, w, { s, Rpx, lod, lens: !!opts.lens });
+  drawNeighbourBoundaries(ctx, w, s, !!opts.lens);
   drawBorders(ctx, w, s, Rpx, !!opts.lens);
@@ -220,3 +241,9 @@
   ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
-  if (opts.labels !== false) drawStateLabels(ctx, vp, w, Rpx);
+  if (opts.labels !== false) {
+    // One registry makes region and neighbour names negotiate the same screen
+    // space. Regions are the more local reference, so they get first claim.
+    const labels = new LabelDeclutter();
+    drawStateLabels(ctx, vp, w, Rpx, labels);
+    drawNeighbourLabels(ctx, vp, w, Rpx, labels);
+  }
   lap("labels");
@@ -232,6 +259,8 @@
   const m = 3 * R;
-  for (const [cell, city] of w.cityByCell) {
-    if (!cityTileVisible(city, Rpx)) continue;
+  for (const city of w.cities) {
+    if (!cityTileVisible(city, s)) continue;
+    const cell = city.cell;
+    if (cell == null) continue;
+    const [x, y] = cityXY(city, grid);
     if (vp) {
-      const x = grid.cx(cell), y = grid.cy(cell);
       if (x < vp.x0 - m || x > vp.x1 + m || y < vp.y0 - m || y > vp.y1 + m) continue;
@@ -239,3 +268,3 @@
     const stateColor = w.stateColor[w.raw.owner[cell]] || [200, 200, 200];
-    drawCityTile(ctx, city, grid.cx(cell), grid.cy(cell), R, { Rpx, s, lod, stateColor, seed: cell, selected: city === selectedCity });
+    drawCityTile(ctx, city, x, y, R, { Rpx, s, lod, stateColor, seed: cell, selected: city === selectedCity });
   }
@@ -244,3 +273,3 @@
   for (const [cell, spill] of metroSpill(w)) {
-    if (cityIsDot(spill, Rpx) || !cityTileVisible(spill.of, Rpx) || cityIsDot(spill.of, Rpx)) continue;
+    if (cityIsDot(spill, Rpx) || !cityTileVisible(spill.of, s) || cityIsDot(spill.of, Rpx)) continue;
     const x = grid.cx(cell), y = grid.cy(cell);
@@ -300,3 +329,3 @@
   // Beyond the map: misty deep ocean (not grey), so tall/portrait screens read as open sea.
-  const fog = (a) => `rgba(24,48,74,${a})`;
+  const fog = (a) => `rgba(7,55,64,${a})`;
   // Outside the rectangle: solid sea mist.
@@ -342,3 +371,30 @@
 
+function drawNeighbourBoundaries(ctx, w, s, lens) {
+  const neighbours = w.raw.neighbours || [];
+  if (!neighbours.length) return;
+  ctx.save();
+  ctx.beginPath();
+  for (const country of neighbours) {
+    for (const flat of country.rings || []) {
+      if (flat.length < 4) continue;
+      ctx.moveTo(flat[0], flat[1]);
+      for (let k = 2; k < flat.length; k += 2) ctx.lineTo(flat[k], flat[k + 1]);
+      ctx.closePath();
+    }
+  }
+  // A dark under-stroke and a restrained pale edge keep the real 1:50m
+  // coastline readable through the foreign-land mist without competing with
+  // Kazakhstan's gold national border.
+  ctx.lineJoin = "round";
+  ctx.lineCap = "round";
+  ctx.strokeStyle = `rgba(9,18,24,${lens ? 0.38 : 0.58})`;
+  ctx.lineWidth = 2.2 / s;
+  ctx.stroke();
+  ctx.strokeStyle = `rgba(188,202,194,${lens ? 0.18 : 0.32})`;
+  ctx.lineWidth = 0.85 / s;
+  ctx.stroke();
+  ctx.restore();
+}
 
+
 export function hexPath(ctx, grid, i, f = 1) {
@@ -559,5 +615,107 @@
 
+const NEIGHBOUR_KEYS = Object.freeze({
+  russia: "countryRussia", china: "countryChina", kyrgyzstan: "countryKyrgyzstan",
+  uzbekistan: "countryUzbekistan", turkmenistan: "countryTurkmenistan",
+  azerbaijan: "countryAzerbaijan", iran: "countryIran",
+});
+
+// The biggest visible connected component of each neighbour. Using the rasterised
+// country membership keeps the label inside the visible part of a huge polygon
+// (Russia and China), while PCA follows that part's long axis.
+export function neighbourLabelGeometry(w) {
+  if (w._neighbourLabels) return w._neighbourLabels;
+  const country = w.raw.foreign_country;
+  const neighbours = w.raw.neighbours || [];
+  if (!Array.isArray(country) || !neighbours.length) return (w._neighbourLabels = []);
+  const { grid } = w;
+  const seen = new Uint8Array(grid.size), out = [];
+  for (let index = 0; index < neighbours.length; index++) {
+    let best = [];
+    for (let start = 0; start < grid.size; start++) {
+      if (seen[start] || country[start] !== index) continue;
+      const cells = [], queue = [start];
+      seen[start] = 1;
+      for (let at = 0; at < queue.length; at++) {
+        const i = queue[at]; cells.push(i);
+        for (let d = 0; d < 6; d++) {
+          const j = grid.neighbour(i, d);
+          if (j >= 0 && !seen[j] && country[j] === index) { seen[j] = 1; queue.push(j); }
+        }
+      }
+      if (cells.length > best.length) best = cells;
+    }
+    if (best.length < 2) continue;
+    let mx = 0, my = 0;
+    for (const i of best) { mx += grid.cx(i); my += grid.cy(i); }
+    mx /= best.length; my /= best.length;
+    let xx = 0, xy = 0, yy = 0;
+    for (const i of best) {
+      const x = grid.cx(i) - mx, y = grid.cy(i) - my;
+      xx += x * x; xy += x * y; yy += y * y;
+    }
+    let angle = Math.atan2(2 * xy, xx - yy) / 2;
+    if (Math.cos(angle) < 0) angle += Math.PI;
+    angle = Math.max(-Math.PI / 6, Math.min(Math.PI / 6, angle));
+    const ux = Math.cos(angle), uy = Math.sin(angle);
+    let span = 0;
+    for (const i of best) span = Math.max(span, Math.abs((grid.cx(i) - mx) * ux + (grid.cy(i) - my) * uy));
+    const anchor = best.reduce((a, i) => ((grid.cx(i) - mx) ** 2 + (grid.cy(i) - my) ** 2 <
+      (grid.cx(a) - mx) ** 2 + (grid.cy(a) - my) ** 2 ? i : a), best[0]);
+    out.push({ index, id: neighbours[index].id, x: grid.cx(anchor), y: grid.cy(anchor), angle,
+      span: Math.max(grid.R * 2, span * 2), cells: best.length });
+  }
+  return (w._neighbourLabels = out);
+}
+
+function drawNeighbourLabels(ctx, vp, w, Rpx, placed = new LabelDeclutter()) {
+  const alpha = 0.72 * (1 - smoothstep(0.58, 0.95, vp.s));
+  if (alpha < 0.02) return;
+  ctx.textAlign = "center";
+  ctx.textBaseline = "middle";
+  ctx.lineJoin = "round";
+  for (const label of neighbourLabelGeometry(w)) {
+    const key = NEIGHBOUR_KEYS[label.id];
+    if (!key) continue;
+    const text = t(key).toLocaleUpperCase();
+    const sx = (label.x - vp.x0) * vp.s, sy = (label.y - vp.y0) * vp.s;
+    if (sx < -300 || sy < -100 || sx > vp.cssW + 300 || sy > vp.cssH + 100) continue;
+    const available = label.span * vp.s * 0.76;
+    const px = Math.max(10, Math.min(23, available / Math.max(4.5, text.length * 0.72),
+      8 + Math.sqrt(label.cells) * Rpx * 0.065));
+    if (px < 10.5) continue;
+    ctx.save();
+    ctx.translate(sx, sy);
+    ctx.rotate(label.angle);
+    ctx.font = `600 ${px.toFixed(1)}px ${MAP_LABEL_FONT}`;
+    const widths = [...text].map((ch) => ctx.measureText(ch).width);
+    const gap = px * 0.2;
+    const total = widths.reduce((a, b) => a + b, 0) + gap * (widths.length - 1);
+    // A curved label is slightly taller than its font box. The conservative
+    // axis-aligned envelope is enough to prevent collisions with region names.
+    if (!placed.place(rect(sx - total / 2, sy - px * 0.95, total, px * 1.9, 3))) { ctx.restore(); continue; }
+    let x = -total / 2;
+    const bend = Math.min(px * 0.42, total * 0.025) * (label.index % 2 ? -1 : 1);
+    for (let k = 0; k < widths.length; k++) {
+      const cx = x + widths[k] / 2;
+      const u = total ? cx / (total / 2) : 0;
+      const y = bend * (u * u - 0.45);
+      const tangent = total ? 4 * bend * u / total : 0;
+      ctx.save();
+      ctx.translate(cx, y);
+      ctx.rotate(Math.atan(tangent));
+      ctx.lineWidth = Math.max(2, px * 0.1);
+      ctx.strokeStyle = `rgba(12,20,24,${alpha * 0.75})`;
+      ctx.fillStyle = `rgba(218,224,210,${alpha})`;
+      ctx.strokeText(text[k], 0, 0);
+      ctx.fillText(text[k], 0, 0);
+      ctx.restore();
+      x += widths[k] + gap;
+    }
+    ctx.restore();
+  }
+}
+
 export function stateLabelAlpha(lbl, Rpx, s) {
   const px = lbl.size * s;
-  return smoothstep(8, 13, px) * (1 - smoothstep(13, 22, Rpx));
+  return smoothstep(8, 13, px) * (1 - smoothstep(0.52, 0.88, s));
 }
@@ -574,3 +732,3 @@
 
-function drawStateLabels(ctx, vp, w, Rpx) {
+function drawStateLabels(ctx, vp, w, Rpx, placed = new LabelDeclutter()) {
   const { s } = vp;
@@ -583,3 +741,2 @@
   const order = [...w.stateLabels].sort((a, b) => b.size - a.size);
-  const placed = [];
   for (const lbl of order) {
@@ -602,5 +759,3 @@
     const bw = (tw * c + th * sn) / 2, bh = (tw * sn + th * c) / 2;
-    const box = [sx - bw, sy - bh, sx + bw, sy + bh];
-    if (placed.some((p) => box[0] < p[2] && p[0] < box[2] && box[1] < p[3] && p[1] < box[3])) continue;
-    placed.push(box);
+    if (!placed.place(rect(sx - bw, sy - bh, bw * 2, bh * 2, 2))) continue;
     ctx.save();
@@ -608,3 +763,3 @@
     ctx.rotate(lbl.angle);
-    ctx.font = `${abbr ? "bold " : ""}${px.toFixed(1)}px ${LABEL_FONT}`;
+    ctx.font = `${abbr ? "700 " : "600 "}${px.toFixed(1)}px ${MAP_LABEL_FONT}`;
     ctx.lineWidth = Math.max(abbr ? 2.5 : 1.5, px * 0.07);

FILE web/js/render/snapshot.js
--- upstream/usaciv/web/js/render/snapshot.js	2026-11-30 21:34:45
+++ web/js/render/snapshot.js	2026-11-30 21:34:45
@@ -73 +73,78 @@
 }
+
+/**
+ * A deterministic 1600×900 map image for a regional card.  The caller owns
+ * translated caption text; this renderer owns only the map pixels, so it can
+ * also be used by a server-side canvas implementation later.
+ */
+export function renderShareCard(target, cam, w, state, nation, opts = {}) {
+  const ctx = typeof target.getContext === "function" ? target.getContext("2d") : target;
+  const canvas = ctx.canvas;
+  if (canvas.width !== 1600 || canvas.height !== 900) {
+    canvas.width = 1600;
+    canvas.height = 900;
+  }
+  ctx.save();
+  ctx.fillStyle = "#0b3638";
+  ctx.fillRect(0, 0, 1600, 900);
+  const result = renderToCanvas(target, cam, w, state, nation, {
+    ...opts, dpr: 1, fit: opts.fit || "contain", banners: opts.banners !== false,
+  });
+  drawShareEmblem(ctx, 28, 28, 64);
+  ctx.restore();
+  return result;
+}
+
+// An original, compact sun and soaring-eagle mark for the share card. It echoes
+// the palette of the interface without reproducing a flag or coat of arms.
+function drawShareEmblem(ctx, x, y, size) {
+  const k = size / 64;
+  ctx.save();
+  ctx.translate(x, y);
+  ctx.scale(k, k);
+
+  ctx.fillStyle = "#29aaa3";
+  ctx.beginPath();
+  ctx.moveTo(13, 1);
+  ctx.lineTo(51, 1);
+  ctx.quadraticCurveTo(63, 1, 63, 13);
+  ctx.lineTo(63, 51);
+  ctx.quadraticCurveTo(63, 63, 51, 63);
+  ctx.lineTo(13, 63);
+  ctx.quadraticCurveTo(1, 63, 1, 51);
+  ctx.lineTo(1, 13);
+  ctx.quadraticCurveTo(1, 1, 13, 1);
+  ctx.closePath();
+  ctx.fill();
+  ctx.strokeStyle = "#d6a83f";
+  ctx.lineWidth = 2;
+  ctx.stroke();
+
+  ctx.strokeStyle = "#f2cd6b";
+  ctx.lineWidth = 2.25;
+  ctx.lineCap = "round";
+  for (let i = 0; i < 12; i++) {
+    const a = (Math.PI * 2 * i) / 12 - Math.PI / 2;
+    ctx.beginPath();
+    ctx.moveTo(32 + Math.cos(a) * 11, 22 + Math.sin(a) * 11);
+    ctx.lineTo(32 + Math.cos(a) * 15, 22 + Math.sin(a) * 15);
+    ctx.stroke();
+  }
+  ctx.fillStyle = "#f2cd6b";
+  ctx.beginPath();
+  ctx.arc(32, 22, 7.5, 0, Math.PI * 2);
+  ctx.fill();
+
+  ctx.beginPath();
+  ctx.moveTo(10, 42);
+  ctx.quadraticCurveTo(18, 36, 27, 40);
+  ctx.quadraticCurveTo(31, 42, 32, 45);
+  ctx.quadraticCurveTo(33, 42, 37, 40);
+  ctx.quadraticCurveTo(46, 36, 54, 42);
+  ctx.quadraticCurveTo(45, 43, 39, 47);
+  ctx.quadraticCurveTo(35, 50, 32, 55);
+  ctx.quadraticCurveTo(29, 50, 25, 47);
+  ctx.quadraticCurveTo(19, 43, 10, 42);
+  ctx.fill();
+  ctx.restore();
+}

exec
/bin/zsh -lc "for f in web/js/ext/advisors/core/data.js web/js/ext/advisors/core/fmt.js web/js/ext/advisors/core/lenses.js web/js/ext/advisors/core/table.js web/js/ext/advisors/core/view.js web/js/ext/advisors/index.js web/js/ext/advisors/views/explorer.js web/js/ext/cityView/citizens.js web/js/ext/cityView/districts.js web/js/ext/cityView/fmt.js web/js/ext/cityView/index.js web/js/ext/cityView/model.js web/js/ext/cityView/screen.js web/js/ext/index.js web/js/ext/layers/index.js web/js/ext/layers/layers.js web/js/ext/layers/model.js web/js/ext/layers/tips.js; do printf '\\nFILE %s\\n' \""'$f"; diff -u -U0 "upstream/usaciv/$f" "$f" || true; done' in /Users/bagdatzhaxy/Desktop/Claude/projects/qaz-civ/.worktrees/w4
 succeeded in 0ms:

FILE web/js/ext/advisors/core/data.js
--- upstream/usaciv/web/js/ext/advisors/core/data.js	2026-11-30 21:34:45
+++ web/js/ext/advisors/core/data.js	2026-11-30 21:34:45
@@ -9,0 +10 @@
+import { t, tf } from "../../../i18n/ru.js";
@@ -35,0 +37 @@
+  if (nation.yields?.some((y) => y.unit === "million_kzt")) return buildKazakhstanData(app);
@@ -64,0 +67,3 @@
+  const goldUnit = nation.yields?.find((y) => y.key === "gold")?.unit || "usd";
+  const gdpFormat = goldUnit === "million_kzt" ? "million_kzt" : "money";
+  const gdpPcFormat = goldUnit === "million_kzt" ? "kzt" : "usd";
@@ -70,4 +75,4 @@
-    F("growth", "Growth", "signed", { unit: "population change", higher_is: "neutral", source: "pep_population", group: "People", description: `Population change ${(nat.growth_years || []).join("-")} (Census population estimates, same borders both years).` }),
-    F("gdp", "GDP", "money", { unit: "$ per year", source: "bea_gdp", description: `${nation.gdp_vintage || "BEA"}: GDP in current dollars, counted where the work is done.` }),
-    F("gdp_pc", "GDP per person", "usd", { unit: "$ per resident", higher_is: "good", source: "bea_gdp", description: "GDP ÷ residents (BEA GDP year ÷ ACS population year)." }),
-    F("median_income", "Income", "usd", { unit: "median household income", higher_is: "good", source: src, group: "Prosperity", description: `Median household income (${vintage}).`, lens: "income" }),
+    F("growth", "Growth", "signed", { unit: "population change", higher_is: "neutral", source: "pep_population", group: "People", description: tf("populationChangeDataDescription", { years: (nat.growth_years || []).join("-"), source: t("populationEstimateSource") }) }),
+    F("gdp", t("regionalProductShort"), gdpFormat, { unit: goldUnit === "million_kzt" ? "млн ₸" : "$ per year", source: goldUnit === "million_kzt" ? "kz_employment" : "bea_gdp", description: `${nation.gdp_vintage || "BEA"}: ${t("regionalProductShort")}.` }),
+    F("gdp_pc", t("regionalProductPerPerson"), gdpPcFormat, { unit: goldUnit === "million_kzt" ? "₸ на человека" : "$ per resident", higher_is: "good", source: goldUnit === "million_kzt" ? "kz_employment" : "bea_gdp", description: `${t("regionalProductShort")} ÷ residents.` }),
+    F("median_income", t("averageSalary"), "usd", { unit: "average salary", higher_is: "good", source: src, group: "Prosperity", description: `${t("averageSalary")} (${vintage}).`, lens: "income" }),
@@ -76,3 +81,3 @@
-    F("affordability", "Home value ÷ income", "ratio", { unit: "years of income", higher_is: "bad", group: "Prosperity", description: "Median home value ÷ median household income: how many years of income a typical home costs.", derived: true }),
-    F("rent_burden", "Rent ÷ income", "pct", { unit: "median rent × 12 ÷ median income", higher_is: "bad", source: src, group: "Prosperity", description: "Median rent × 12 ÷ median household income (a ratio of medians, not the share of renters who are burdened)." }),
-    F("unemployment", "Unemployment", "pct", { unit: "unemployed ÷ labour force", higher_is: "bad", source: src, group: "Prosperity", description: `Unemployed ÷ civilian labour force (${vintage}, B23025).` }),
+    F("affordability", t("housingPriceSqm"), "ratio", { unit: "housing cost ratio", higher_is: "bad", group: "Prosperity", description: "Housing cost ratio.", derived: true }),
+    F("rent_burden", t("rent"), "pct", { unit: "rent relative to income", higher_is: "bad", source: src, group: "Prosperity", description: "Rent relative to income." }),
+    F("unemployment", t("unemployment"), "pct", { unit: "unemployed ÷ labour force", higher_is: "bad", source: src, group: "Prosperity", description: `Unemployed ÷ civilian labour force (${vintage}, B23025).` }),
@@ -80 +85 @@
-    ...(nation.yields || []).filter((y) => y.unit !== "usd").map((y) => F(`y_${y.key}`, `${y.label} workers`, "int", { unit: "workers", source: src, group: "Yields", description: y.description })),
+    ...(nation.yields || []).filter((y) => y.unit === "workers").map((y) => F(`y_${y.key}`, `${y.label} workers`, "int", { unit: "workers", source: src, group: "Yields", description: y.description })),
@@ -160 +165 @@
-    gdp_pc: ratio(o.gdp ?? o.yields?.gold, o.population),
+    gdp_pc: (() => { const v = ratio(o.gdp ?? o.yields?.gold, o.population); return v == null ? null : goldUnit === "million_kzt" ? v * 1_000_000 : v; })(),
@@ -168 +173 @@
-    ...Object.fromEntries((nation.yields || []).filter((y) => y.unit !== "usd").map((y) => [`y_${y.key}`, o.yields?.[y.key] ?? null])),
+    ...Object.fromEntries((nation.yields || []).filter((y) => y.unit === "workers").map((y) => [`y_${y.key}`, o.yields?.[y.key] ?? null])),
@@ -283,0 +289,145 @@
+// Kazakhstan uses settlements rather than CBSAs and has a deliberately smaller set of comparable
+// indicators. Keep that meaning explicit instead of running the US county roll-up model over it.
+function buildKazakhstanData(app) {
+  const { cities = [], states = [], nation = {}, counties, resources, sources = [], specialization } = app.data;
+  const w = app.w, grid = w.grid, owner = w.raw.owner, countyOf = w.raw.county || [];
+  const stateCells = new Map(), countyCells = new Map(), cellCity = new Map();
+  for (let cell = 0; cell < grid.size; cell++) {
+    const state = owner[cell], county = countyOf[cell];
+    if (state >= 0) {
+      if (!stateCells.has(state)) stateCells.set(state, []);
+      stateCells.get(state).push(cell);
+    }
+    if (county >= 0) {
+      if (!countyCells.has(county)) countyCells.set(county, []);
+      countyCells.get(county).push(cell);
+    }
+  }
+  for (const city of cities) if (Number.isInteger(city.cell)) cellCity.set(city.cell, city);
+
+  const F = (key, label, format, o = {}) => ({
+    key, label, format, unit: o.unit || null, higher_is: o.higher_is || "neutral",
+    source: o.source || "", description: o.description || "", lens: o.lens || null,
+    group: o.group || t("advisorGroupEconomy"), derived: !!o.derived,
+  });
+  const sourceById = new Map(sources.map((s) => [s.id, s]));
+  const fields = {
+    name: F("name", t("name"), "text", { group: t("advisorGroupName") }),
+    population: F("population", t("population"), "int", { unit: t("peopleUnit"), source: "kz_census2021", group: t("advisorGroupPeople"), lens: "population" }),
+    population_year: F("population_year", t("observationYear"), "int", { unit: t("yearUnit"), source: "kz_wikidata_cities", group: t("advisorGroupPeople") }),
+    employed: F("employed", t("employed"), "int", { unit: t("peopleUnit"), source: "kz_employment", group: t("advisorGroupEconomy") }),
+    gdp: F("gdp", t("regionalProductShort"), "million_kzt", { unit: t("millionTengeUnit"), source: "kz_employment", group: t("advisorGroupEconomy") }),
+    gdp_pc: F("gdp_pc", t("regionalProductPerPerson"), "kzt", { unit: t("tengePerPersonUnit"), source: "kz_employment", group: t("advisorGroupEconomy"), derived: true }),
+    support_coverage: F("support_coverage", t("supportMeasuresCount"), "int", { source: "kz_support_map", group: t("advisorGroupProsperity") }),
+    unemployment: F("unemployment", t("unemployment"), "pct", { source: "kz_bns_labor", group: t("advisorGroupProsperity"), lens: "unemployment" }),
+    median_income: F("median_income", t("averageSalary"), "kzt", { unit: t("tengePerMonthUnit"), source: "kz_bns_wages", group: t("advisorGroupProsperity"), lens: "salary" }),
+    home_value: F("home_value", t("housingPriceSqm"), "kzt", { unit: t("tengePerSquareMetreUnit"), source: "kz_bns_housing", group: t("advisorGroupProsperity"), lens: "housing_new_m2" }),
+    migration_net: F("migration_net", t("migrationNet"), "int", { unit: t("peopleUnit"), source: "kz_bns_migration", group: t("advisorGroupPeople"), lens: "migration_net" }),
+    age_0_14: F("age_0_14", t("age0to14"), "pct", { source: "kz_bns_age", group: t("advisorGroupPeople") }),
+    age_15_29: F("age_15_29", t("age15to29"), "pct", { source: "kz_bns_age", group: t("advisorGroupPeople") }),
+    age_65_plus: F("age_65_plus", t("age65plus"), "pct", { source: "kz_bns_age", group: t("advisorGroupPeople"), lens: "age_65_plus" }),
+    higher_education_students: F("higher_education_students", t("higherEducationStudents"), "int", { unit: t("peopleUnit"), source: "kz_bns_higher_education", group: t("advisorGroupKnowledge"), lens: "higher_education_students" }),
+  };
+  const yieldFields = (nation.yields || []).filter((y) => y.unit === "workers").map((y) =>
+    F(`y_${y.key}`, localizedYieldLabel(y.key, y.label), "int", { unit: t("peopleUnit"), source: "kz_employment", group: t("advisorGroupSpecialization"), description: y.description }));
+  const lqFields = (specialization?.catalog || []).map((item) =>
+    F(`lq_${item.id}`, tf("locationQuotientField", { name: item.name }), "lq", { unit: t("locationQuotientUnit"), source: "kz_employment", group: t("advisorGroupSpecialization") }));
+  const landFields = LAND_KEYS.map((key) => F(`land_${key}`, t(`advisorLand_${key}`), "pct", {
+    unit: t("landShareUnit"), source: "kz_worldcover", group: t("advisorGroupLand"),
+    lens: key === "forest" ? "forest" : key === "developed" ? "developed" : null,
+  }));
+
+  const stateRows = states.map((s, index) => {
+    const spec = specialization?.states?.[s.fips] || null;
+    const population = s.population ?? null, gdp = s.gdp ?? s.yields?.gold ?? null;
+    return {
+      key: s.abbr, name: s.name_ru || s.name, sub: s.abbr, level: "states", ref: index,
+      v: {
+        name: s.name_ru || s.name, population, employed: s.employed ?? null, gdp,
+        gdp_pc: fin(gdp) && fin(population) && population > 0 ? gdp * 1_000_000 / population : null,
+        support_coverage: s.support_coverage ?? null,
+        unemployment: s.unemployment ?? null, median_income: s.median_income ?? null,
+        home_value: s.home_value ?? null, migration_net: s.migration?.net ?? null,
+        age_0_14: s.age?.shares?.age_0_14 ?? null, age_15_29: s.age?.shares?.age_15_29 ?? null,
+        age_65_plus: s.age?.shares?.age_65_plus ?? null,
+        higher_education_students: s.higher_education_students ?? null,
+        ...Object.fromEntries((nation.yields || []).filter((y) => y.unit === "workers").map((y) => [`y_${y.key}`, s.yields?.[y.key] ?? null])),
+        ...Object.fromEntries((specialization?.catalog || []).map((item) => [`lq_${item.id}`, spec?.groups?.[item.id]?.lq ?? null])),
+        ...Object.fromEntries(LAND_KEYS.map((key) => [`land_${key}`, s.land?.[key] ?? null])),
+      },
+    };
+  });
+  const stateByAbbr = new Map(stateRows.map((r) => [r.key, r]));
+  const statesLevel = makeLevel({
+    id: "states", label: t("advisorRegions"), noun: t("regionLower"), rows: stateRows,
+    fields: [fields.name, fields.population, fields.employed, fields.gdp, fields.gdp_pc,
+      fields.unemployment, fields.median_income, fields.home_value, fields.support_coverage,
+      fields.migration_net, fields.age_0_14, fields.age_15_29, fields.age_65_plus,
+      fields.higher_education_students, ...yieldFields, ...lqFields, ...landFields],
+    highlight: (rows) => ({ states: new Set(rows.map((r) => r.ref)) }),
+    rowAtCell: (cell) => owner[cell] >= 0 ? stateRows[owner[cell]] || null : null,
+    focus: (row) => app.selectState(row.ref, { fly: true }), cellsOf: (row) => stateCells.get(row.ref) || [],
+  });
+
+  const cityRows = cities.map((city) => ({
+    key: city.id, name: city.name, sub: (city.states || []).join(", "), level: "metros", ref: city,
+    v: { name: city.name, state: (city.states || [])[0] || null, population: city.population ?? null, population_year: city.population_year ?? city.year ?? null },
+  }));
+  const cityByObject = new Map(cityRows.map((r) => [r.ref, r]));
+  const citiesLevel = makeLevel({
+    id: "metros", label: t("advisorCities"), noun: t("cityLower"), rows: cityRows,
+    fields: [fields.name, F("state", t("region"), "text", { group: t("advisorGroupName") }), fields.population, fields.population_year],
+    highlight: (rows, o = {}) => ({ cells: new Set(rows.flatMap((r) => r.ref.footprint || [r.ref.cell]).filter(Number.isInteger)), cities: rows.length <= (o.ringMax ?? 30) ? new Set(rows.map((r) => r.key)) : undefined }),
+    rowAtCell: (cell) => cityByObject.get(cellCity.get(cell)) || null,
+    focus: (row) => app.selectCity(row.ref, { fly: true }), cellsOf: (row) => row.ref.footprint || [row.ref.cell],
+  });
+
+  let countiesLevel = null;
+  if (counties?.columns && counties?.rows) {
+    const cols = counties.columns;
+    const worldByGeoid = new Map((w.raw.counties || []).map((c, i) => [c.geoid, i]));
+    const countyRows = counties.rows.map((raw, sourceIndex) => {
+      const v = Object.fromEntries(cols.map((key, i) => [key, raw[i]]));
+      const ref = worldByGeoid.get(v.geoid) ?? sourceIndex;
+      return { key: v.geoid, name: v.name, full: v.name, sub: v.state, level: "counties", ref, v };
+    });
+    const rowByWorld = new Map(countyRows.map((r) => [r.ref, r]));
+    const cellsOf = (row) => countyCells.get(row.ref) || (Number.isInteger(row.v.cell) ? [row.v.cell] : []);
+    countiesLevel = makeLevel({
+      id: "counties", label: t("advisorDistricts"), noun: t("districtLower"), rows: countyRows,
+      fields: counties.fields.filter((f) => !["geoid", "cell", "cell_reason", "cbsa"].includes(f.key)).map((f) => ({ ...F(f.key, f.label, f.format, { unit: f.unit, higher_is: f.higher_is, source: f.source, description: f.description, lens: COUNTY_LENS[f.key], group: groupOfKz(f.key) }) })),
+      highlight: (rows) => ({ cells: new Set(rows.flatMap(cellsOf)) }),
+      rowAtCell: (cell) => countyOf[cell] >= 0 ? rowByWorld.get(countyOf[cell]) || null : null,
+      focus: (row) => {
+        const cells = cellsOf(row);
+        if (!cells.length) return stateByAbbr.get(row.v.state) && app.selectState(stateByAbbr.get(row.v.state).ref, { fly: true });
+        let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
+        for (const cell of cells) { const x = grid.cx(cell), y = grid.cy(cell); x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); }
+        const pad = grid.R * 4; frameBox(app, { x0: x0 - pad, y0: y0 - pad, x1: x1 + pad, y1: y1 + pad }, { pad: 24, maxScale: 2.4 });
+      },
+      cellsOf,
+    });
+  }
+  return {
+    app, nation, nat: nation.nation || {}, vintage: nation.vintage || "", countyVintage: counties?.vintage || "",
+    countiesOffMap: countiesLevel ? countiesLevel.rows.filter((r) => !countiesLevel.cellsOf(r).length).length : 0,
+    levels: { states: statesLevel, metros: citiesLevel, counties: countiesLevel }, stateCells, countyCells,
+    cellMetro: cellCity, metroByCity: cityByObject, items: resources?.items || [],
+    typeById: new Map((resources?.types || []).map((type) => [type.id, type])), source: (id) => sourceById.get(id) || null,
+  };
+}
+
+function localizedYieldLabel(key, fallback) {
+  const labels = { food: "yieldFood", production: "yieldProduction", science: "yieldScience", culture: "yieldCulture" };
+  return labels[key] ? t(labels[key]) : fallback;
+}
+
+function groupOfKz(key) {
+  if (["name", "state", "population_as_of"].includes(key)) return t("advisorGroupName");
+  if (["population", "density", "median_age", "foreign_born"].includes(key)) return t("advisorGroupPeople");
+  if (["forest", "crop", "pasture", "developed", "land_km2"].includes(key)) return t("advisorGroupLand");
+  if (["income", "home_value", "poverty", "homeownership", "uninsured"].includes(key)) return t("advisorGroupProsperity");
+  if (["bachelors", "broadband"].includes(key)) return t("advisorGroupKnowledge");
+  return t("advisorGroupOther");
+}
+
@@ -333 +483 @@
-    if (data.extended.has(n) || !files[n]) continue;
+    if (data.extended.has(n) || !files[n] || files[n].available === false) continue;
@@ -336,3 +486,4 @@
-      if (n === "military") extendMilitary(data, files[n]);
-      if (n === "districts") extendDistricts(data, files[n]);
-      if (n === "citizens") extendCitizens(data, files[n]);
+      const kz = data.nation?.yields?.some((y) => y.unit === "million_kzt");
+      if (!kz && n === "military") extendMilitary(data, files[n]);
+      if (!kz && n === "districts") extendDistricts(data, files[n]);
+      if (!kz && n === "citizens") extendCitizens(data, files[n]);
@@ -363 +514 @@
-    F4("installations", "Installations", "int", { unit: "MIRTA sites", source: "mirta", group: "Military", description: `Active, semi-active and caretaker DoD installations in the state (${v.installations || "MIRTA"}), by the state MIRTA files them under. Sizes are not comparable: a site can be an office or a training range.` }),
+    F4("installations", t("usInstallations"), "int", { unit: "MIRTA sites", source: "mirta", group: "Military", description: `Active, semi-active and caretaker DoD installations in the state (${v.installations || "MIRTA"}), by the state MIRTA files them under. Sizes are not comparable: a site can be an office or a training range.` }),
@@ -375,2 +526,2 @@
-    F4("encampment", "Garrison", "text", { source: "mirta", group: "Military", description: `Fortress or garrison when the metro passes the Encampment rule; blank otherwise. ${mil.rules?.encampment || mil.rule || ""}` }),
-    F4("installations", "Installations", "int", { unit: "MIRTA sites", source: "mirta", group: "Military", description: `DoD installations (MIRTA) whose point lies in the metro's member counties (${v.installations || "MIRTA"}). Sizes are not comparable.` }),
+    F4("encampment", t("usGarrison"), "text", { source: "mirta", group: "Military", description: `Fortress or garrison when the metro passes the Encampment rule; blank otherwise. ${mil.rules?.encampment || mil.rule || ""}` }),
+    F4("installations", t("usInstallations"), "int", { unit: "MIRTA sites", source: "mirta", group: "Military", description: `DoD installations (MIRTA) whose point lies in the metro's member counties (${v.installations || "MIRTA"}). Sizes are not comparable.` }),
@@ -380 +531 @@
-    r.v.encampment = c ? (c.tier === "fortress" ? "Fortress" : "Garrison") + (c.naval ? " (naval)" : "") : null;
+    r.v.encampment = c ? (c.tier === "fortress" ? t("usFortress") : t("usGarrison")) + (c.naval ? " (naval)" : "") : null;
@@ -391 +542 @@
-    F4("city_type", "City type", "text", { source: "bls_qcew", group: "Districts", description: `The city's badge: named after its strongest district, by its speciality when one is at least 3× the national share of jobs (${vint}). Blank: no district passes (a diversified economy).` }),
+    F4("city_type", t("usCityType"), "text", { source: "bls_qcew", group: "Districts", description: `The city's badge: named after its strongest district, by its speciality when one is at least 3× the national share of jobs (${vint}). Blank: no district passes (a diversified economy).` }),
@@ -394,2 +545,2 @@
-    F4("qcew_jobs", "Jobs (QCEW)", "int", { unit: "covered jobs, where the employer is", source: "bls_qcew", group: "Districts", description: `Annual average covered jobs, all ownerships, summed over member counties (${vint}). Counted where the employer is, unlike the ACS figures (where people live).` }),
-    F4("qcew_pay", "Average pay (QCEW)", "usd", { unit: "$ per job per year", source: "bls_qcew", group: "Districts", description: `Average annual pay per covered job (${vint}).` }),
+    F4("qcew_jobs", t("usQcewJobs"), "int", { unit: "covered jobs, where the employer is", source: "bls_qcew", group: "Districts", description: `Annual average covered jobs, all ownerships, summed over member counties (${vint}). Counted where the employer is, unlike the ACS figures (where people live).` }),
+    F4("qcew_pay", t("usQcewPay"), "usd", { unit: "$ per job per year", source: "bls_qcew", group: "Districts", description: `Average annual pay per covered job (${vint}).` }),
@@ -414 +565 @@
-      F4("qcew_jobs", "Jobs (QCEW)", "int", { unit: "covered jobs, where the employer is", source: "bls_qcew", group: "Districts", description: `Annual average covered jobs, all ownerships (${vint}).` }),
+      F4("qcew_jobs", t("usQcewJobs"), "int", { unit: "covered jobs, where the employer is", source: "bls_qcew", group: "Districts", description: `Annual average covered jobs, all ownerships (${vint}).` }),
@@ -426 +577 @@
-  ["workforce", "executive", "Executives & managers"], ["workforce", "engineer", "Engineers & scientists"], ["workforce", "healer", "Health workers"],
+  ["workforce", "executive", "usExecutivesManagers"], ["workforce", "engineer", "usEngineersScientists"], ["workforce", "healer", "usHealthWorkers"],
@@ -441 +592 @@
-    ...CZ.map(([row, key, lbl]) => F4(`cz_${key}`, lbl, "pct", {
+    ...CZ.map(([row, key, labelKey]) => F4(`cz_${key}`, labelKey.startsWith("us") ? t(labelKey) : labelKey, "pct", {
@@ -443 +594 @@
-      description: `${label.get(`${row}.${key}`) || lbl}: share of ${(rowDesc[row] || row).toLowerCase()} (${vint}). Blank where Census left the area out of that table.${row === "commute" ? " Shares of workers, not of all residents." : ""}`,
+      description: `${label.get(`${row}.${key}`) || (labelKey.startsWith("us") ? t(labelKey) : labelKey)}: share of ${(rowDesc[row] || row).toLowerCase()} (${vint}). Blank where Census left the area out of that table.${row === "commute" ? " Shares of workers, not of all residents." : ""}`,

FILE web/js/ext/advisors/core/fmt.js
--- upstream/usaciv/web/js/ext/advisors/core/fmt.js	2026-11-30 21:34:45
+++ web/js/ext/advisors/core/fmt.js	2026-11-30 21:34:45
@@ -4 +4 @@
-import { compact, dollars, int, money, pct } from "../../../format.js";
+import { compact, dollars, int, millionKzt, millionKztFull, money, pct, tenge } from "../../../format.js";
@@ -32,0 +33,2 @@
+    case "million_kzt": return Math.abs(v) >= 1 ? millionKzt(v) : millionKztFull(v);
+    case "kzt": return tenge(v);
@@ -56,0 +59,2 @@
+    case "million_kzt": return millionKzt(v);
+    case "kzt": return tenge(v);
@@ -67,0 +72,2 @@
+    case "million_kzt": return millionKzt(v);
+    case "kzt": return tenge(v);

FILE web/js/ext/advisors/core/lenses.js
--- upstream/usaciv/web/js/ext/advisors/core/lenses.js	2026-11-30 21:34:45
+++ web/js/ext/advisors/core/lenses.js	2026-11-30 21:34:45
@@ -4,0 +5 @@
+import { t, tf } from "../../../i18n/ru.js";
@@ -50,3 +51,3 @@
-      description: by === "states"
-        ? `Population change ${yrs} by state (Census population estimates).`
-        : `Population change ${yrs} by metro and micro area (Census population estimates). Grey hexes lie outside them.`,
+      description: tf(by === "states" ? "populationChangeStateLens" : "populationChangeCityLens", {
+        years: yrs, source: t("populationEstimateSource"),
+      }),

FILE web/js/ext/advisors/core/table.js
--- upstream/usaciv/web/js/ext/advisors/core/table.js	2026-11-30 21:34:45
+++ web/js/ext/advisors/core/table.js	2026-11-30 21:34:45
@@ -13,0 +14 @@
+import { t, tf } from "../../../i18n/ru.js";
@@ -34 +35 @@
-  root.setAttribute("aria-label", opts.caption || "Data table");
+  root.setAttribute("aria-label", opts.caption || t("explorerTable"));
@@ -51 +52 @@
-        <button type="button" data-sort="${esc(c.key)}" title="${esc(c.title || `Sort by ${c.label}`)}">${c.short ? c.short : esc(c.label)}${s ? `<span class="arr" aria-hidden="true">${s === "asc" ? "▲" : "▼"}</span>` : ""}</button></span>`;
+        <button type="button" data-sort="${esc(c.key)}" title="${esc(c.title || tf("explorerSortBy", { field: c.label }))}">${c.short ? c.short : esc(c.label)}${s ? `<span class="arr" aria-hidden="true">${s === "asc" ? "▲" : "▼"}</span>` : ""}</button></span>`;
@@ -71 +72 @@
-    if (cnt) cnt.textContent = `${view.length.toLocaleString("en-US")} of ${all.length.toLocaleString("en-US")}`;
+    if (cnt) cnt.textContent = tf("explorerRowsCounter", { shown: view.length.toLocaleString(), total: all.length.toLocaleString() });
@@ -102 +103 @@
-    space.innerHTML = html || `<div class="adv-empty pad">${esc(opts.empty || "No rows.")}</div>`;
+    space.innerHTML = html || `<div class="adv-empty pad">${esc(opts.empty || t("advisorEmpty"))}</div>`;
@@ -142 +143 @@
-  body.setAttribute("aria-label", `${opts.caption || "Table"}: use the arrow keys to move between rows and Enter to open one`);
+  body.setAttribute("aria-label", tf("explorerTableKeyboard", { table: opts.caption || t("explorerTable") }));

FILE web/js/ext/advisors/core/view.js
--- upstream/usaciv/web/js/ext/advisors/core/view.js	2026-11-30 21:34:45
+++ web/js/ext/advisors/core/view.js	2026-11-30 21:34:45
@@ -3,0 +4 @@
+import { t } from "../../../i18n/ru.js";
@@ -148 +149 @@
-export const frameBtn = () => `<button type="button" class="adv-mini adv-framebtn" data-frame title="Fly the map to the selection"><svg width="12" height="12" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M4 9V4h5M15 4h5v5M20 15v5h-5M9 20H4v-5" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/><circle cx="12" cy="12" r="2.6" fill="currentColor"/></svg>Frame on map</button>`;
+export const frameBtn = () => `<button type="button" class="adv-mini adv-framebtn" data-frame title="${esc(t("advisorFrameMap"))}"><svg width="12" height="12" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M4 9V4h5M15 4h5v5M20 15v5h-5M9 20H4v-5" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/><circle cx="12" cy="12" r="2.6" fill="currentColor"/></svg>${esc(t("advisorFrameMap"))}</button>`;
@@ -151,0 +153 @@
+  caveats = (Array.isArray(caveats) ? caveats : [caveats]).filter(Boolean); // data files carry a string or a list
@@ -154,2 +156,2 @@
-    ${caveats.length ? `<h4>Read with care</h4><ul class="adv-caveats">${caveats.map((c) => `<li>${c}</li>`).join("")}</ul>` : ""}
-    <h4>Sources</h4>
+    ${caveats.length ? `<h4>${esc(t("advisorReadCarefully"))}</h4><ul class="adv-caveats">${caveats.map((c) => `<li>${esc(c)}</li>`).join("")}</ul>` : ""}
+    <h4>${esc(t("advisorSources"))}</h4>
@@ -157 +159 @@
-    <button type="button" class="adv-link" data-pedia="Sources">All sources, files and checksums in the Almanac</button>
+    <button type="button" class="adv-link" data-pedia="Sources">${esc(t("advisorAllSources"))}</button>

FILE web/js/ext/advisors/index.js
--- upstream/usaciv/web/js/ext/advisors/index.js	2026-11-30 21:34:45
+++ web/js/ext/advisors/index.js	2026-11-30 21:34:45
@@ -14,0 +15 @@
+import { t, tf } from "../../i18n/ru.js";
@@ -17,11 +18,14 @@
-  { id: "energy", name: "Energy & Resources", role: "Minister of Power", color: "#d98a2b", dark: "#3a1f08", blurb: "Where the power comes from, and what lies underground.", load: () => import("./views/energy.js") },
-  { id: "economy", name: "Economy", role: "Treasurer", color: "#c9a43a", dark: "#3a2c08", blurb: "Who makes what: GDP by industry and the metros that lead it.", load: () => import("./views/economy.js") },
-  { id: "people", name: "People", role: "Keeper of the Census", color: "#c46a4f", dark: "#3a140c", blurb: "Where people live, where they are moving, how old and how new.", load: () => import("./views/people.js") },
-  { id: "prosperity", name: "Prosperity & Housing", role: "Steward of the Hearth", color: "#3f9c82", dark: "#082a22", blurb: "Incomes, home prices, rents and who is being left behind.", load: () => import("./views/prosperity.js") },
-  { id: "knowledge", name: "Knowledge", role: "Royal Scholar", color: "#4a86d6", dark: "#0a1c3a", blurb: "Degrees, broadband and the science workforce.", load: () => import("./views/knowledge.js") },
-  { id: "land", name: "Land", role: "Surveyor General", color: "#6e9a3c", dark: "#18280a", blurb: "Forest, farmland, desert and city: what covers the country.", load: () => import("./views/land.js") },
-  { id: "military", name: "Military", role: "General", color: "#8796ab", dark: "#141b26", blurb: "Bases and ranges, troops and defense dollars by state, and where veterans live.", load: () => import("./views/military.js") },
-  { id: "commerce", name: "Commerce", role: "Master of Trade", color: "#2fa4b8", dark: "#062630", blurb: "The great freight routes between metros, and the busiest ports and airports.", load: () => import("./views/commerce.js") },
-  { id: "culture", name: "Culture", role: "Keeper of Wonders", color: "#c25b9a", dark: "#2e0c22", blurb: "Wonders of the land, faith and wellbeing, and the disasters places endure.", load: () => import("./views/culture.js") },
-  { id: "explorer", name: "Explorer", role: "Cartographer", color: "#9a7bc9", dark: "#1e1236", blurb: "Slice and dice every number: any level, any columns, any chart.", load: () => import("./views/explorer.js") },
-];
+  { id: "economy", roleKey: "advisorRoleEconomy", blurbKey: "advisorBlurbEconomy", color: "#c9a43a", dark: "#3a2c08" },
+  { id: "people", roleKey: "advisorRolePeople", blurbKey: "advisorBlurbPeople", color: "#c46a4f", dark: "#3a140c" },
+  { id: "prosperity", roleKey: "advisorRoleProsperity", blurbKey: "advisorBlurbProsperity", color: "#3f9c82", dark: "#082a22" },
+  { id: "knowledge", roleKey: "advisorRoleKnowledge", blurbKey: "advisorBlurbKnowledge", color: "#4a86d6", dark: "#0a1c3a" },
+  { id: "land", roleKey: "advisorRoleLand", blurbKey: "advisorBlurbLand", color: "#6e9a3c", dark: "#18280a" },
+  { id: "energy", roleKey: "advisorRoleEnergy", blurbKey: "advisorBlurbEnergy", color: "#d98a2b", dark: "#3a1f08" },
+  { id: "commerce", roleKey: "advisorRoleCommerce", blurbKey: "advisorBlurbCommerce", color: "#5fbfbf", dark: "#0b2e2e" },
+  { id: "military", roleKey: "advisorRoleMilitary", blurbKey: "advisorBlurbMilitary", color: "#8b8070", dark: "#29241d" },
+  { id: "explorer", roleKey: "advisorRoleExplorer", blurbKey: "advisorBlurbExplorer", color: "#9a7bc9", dark: "#1e1236" },
+].map((a) => ({
+  ...a,
+  name: t(a.roleKey), role: t(a.roleKey), blurb: t(a.blurbKey),
+  load: () => a.id === "explorer" ? import("./views/explorer.js") : import("./views/kazakhstan.js"),
+}));
@@ -32,4 +36,4 @@
-    { label: "Wealth and work", ids: ["economy", "prosperity", "commerce", "energy"] },
-    { label: "People and land", ids: ["people", "knowledge", "culture", "land"] },
-    { label: "Defense", ids: ["military"] },
-    { label: "Your own questions", ids: ["explorer"] },
+    { label: t("advisorRoleEconomy"), ids: ["economy", "prosperity", "energy", "commerce"] },
+    { label: t("advisorRolePeople"), ids: ["people", "knowledge", "land"] },
+    { label: t("advisorRoleMilitary"), ids: ["military"] },
+    { label: t("explorerTitle"), ids: ["explorer"] },
@@ -68 +72,4 @@
-  const ensureData = () => (dataP ??= app.loadCounties().catch(() => null).then(() => (data = buildData(app))));
+  const ensureData = () => (dataP ??= Promise.all([
+    app.loadCounties().catch(() => null),
+    app.loadData("specialization").catch(() => null),
+  ]).then(() => (data = buildData(app))));
@@ -72 +79 @@
-    id: "btn-advisors", icon: "g-people", label: "Advisors", title: "Advisors: explore the data behind the map",
+    id: "btn-advisors", icon: "g-people", label: t("advisors"), title: t("advisorsTitle"),
@@ -76 +83 @@
-    btn.innerHTML = `<svg class="icon" width="16" height="16" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M12 2.5 3 7v2h18V7z" fill="currentColor"/><path d="M5 10.5h2.6v7H5zM10.7 10.5h2.6v7h-2.6zM16.4 10.5H19v7h-2.6zM3.5 19h17v2.5h-17z" fill="currentColor"/></svg><span class="lbl">Advisors</span>`;
+    btn.innerHTML = `<svg class="icon" width="16" height="16" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M12 2.5 3 7v2h18V7z" fill="currentColor"/><path d="M5 10.5h2.6v7H5zM10.7 10.5h2.6v7h-2.6zM16.4 10.5H19v7h-2.6zM3.5 19h17v2.5h-17z" fill="currentColor"/></svg><span class="lbl">${t("advisors")}</span>`;
@@ -83 +90 @@
-    dock = app.ui.dock("left", { width: dockW(), label: "Advisors" });
+    dock = app.ui.dock("left", { width: dockW(), label: t("advisors") });
@@ -91,3 +98,3 @@
-        <button type="button" class="adv-council-btn" data-adv="council" title="All advisors">${icon("g-people", "👥", { size: 14 })}<span>Council</span></button>
-        <nav class="adv-tabs" role="tablist" aria-label="Advisors">${ADVISORS.map((a) => `<button type="button" role="tab" data-adv="${a.id}" aria-selected="false" title="${esc(`${a.name}: ${a.role}`)}" style="--adv:${a.color}">${emblem(a, 30)}<span class="sr-only">${esc(a.name)}</span></button>`).join("")}</nav>
-        <button type="button" class="icon-btn adv-close" aria-label="Close the advisors (Esc)" title="Close (Esc)">${icon("close", "✕", { size: 12 })}</button>
+        <button type="button" class="adv-council-btn" data-adv="council" title="${esc(t("advisorCouncil"))}">${icon("g-people", "👥", { size: 14 })}<span>${esc(t("advisorCouncil"))}</span></button>
+        <nav class="adv-tabs" role="tablist" aria-label="${esc(t("advisors"))}">${ADVISORS.map((a) => `<button type="button" role="tab" data-adv="${a.id}" aria-selected="false" title="${esc(`${a.name}: ${a.role}`)}" style="--adv:${a.color}">${emblem(a, 30)}<span class="sr-only">${esc(a.name)}</span></button>`).join("")}</nav>
+        <button type="button" class="icon-btn adv-close" aria-label="${esc(t("advisorClose"))}" title="${esc(t("advisorClose"))}">${icon("close", "✕", { size: 12 })}</button>
@@ -167 +174 @@
-    main.innerHTML = `${titleHtml(adv)}<div class="adv-body"><div class="adv-loading">The ${esc(adv.role.toLowerCase())} is gathering the figures…</div></div>`;
+    main.innerHTML = `${titleHtml(adv)}<div class="adv-body"><div class="adv-loading">${esc(t("advisorLoading"))}</div></div>`;
@@ -173 +180 @@
-      if (my === token) main.querySelector(".adv-body").innerHTML = `<p class="adv-empty pad">This advisor could not load (${esc(err.message || err)}).</p>`;
+      if (my === token) main.querySelector(".adv-body").innerHTML = `<p class="adv-empty pad">${esc(tf("advisorLoadError", { error: err.message || err }))}</p>`;
@@ -221 +228 @@
-      body.insertAdjacentHTML("beforeend", `<p class="adv-empty pad">Something went wrong drawing this advisor.</p>`);
+      body.insertAdjacentHTML("beforeend", `<p class="adv-empty pad">${esc(t("advisorEmpty"))}</p>`);
@@ -247,2 +254,2 @@
-    return `<div class="adv-title council"><div class="adv-titles"><div class="adv-kind">Your council</div><h2>Advisors</h2>
-      <p>Each advisor opens a dashboard on one part of the real economy. Hover anything to see it on the map; hover the map to find it in the charts; click to drill in.</p></div></div>
+    return `<div class="adv-title council"><div class="adv-titles"><div class="adv-kind">${esc(t("advisorCouncil"))}</div><h2>${esc(t("advisors"))}</h2>
+      <p>${esc(t("advisorCouncilText"))}</p></div></div>
@@ -251 +258 @@
-      <p class="adv-note pad">All figures are public data: Census ACS and population estimates, BEA GDP, BLS QCEW, EIA and MSHA site lists, USGS land cover, DoD installation and spending files, FHWA freight flows, USACE and FAA traffic, NPS visits, NSF research spending, the U.S. Religion Census, CDC PLACES, FEMA and NOAA. Each dashboard lists its sources and caveats at the bottom.</p>`;
+      <p class="adv-note pad">${esc(t("advisorCouncilText"))}</p>`;

FILE web/js/ext/advisors/views/explorer.js
--- upstream/usaciv/web/js/ext/advisors/views/explorer.js	2026-11-30 21:34:45
+++ web/js/ext/advisors/views/explorer.js	2026-11-30 21:34:45
@@ -9,0 +10 @@
+import { t, tf } from "../../../i18n/ru.js";
@@ -12,3 +13,3 @@
-  states: ["population", "growth", "gdp_pc", "median_income", "unemployment"],
-  metros: ["states", "population", "growth", "gdp_pc", "median_income"],
-  counties: ["state", "population", "density", "income", "poverty"],
+  states: ["population", "employed", "gdp", "gdp_pc", "support_coverage"],
+  metros: ["state", "population", "population_year"],
+  counties: ["state", "population", "density", "land_km2", "forest", "crop"],
@@ -17,3 +18,3 @@
-  states: { x: "median_income", y: "growth", s: "population", c: "unemployment" },
-  metros: { x: "gdp_pc", y: "growth", s: "population", c: "median_income" },
-  counties: { x: "income", y: "bachelors", s: "population", c: "density" },
+  states: { x: "population", y: "gdp_pc", s: "employed", c: "support_coverage" },
+  metros: { x: "population", y: "population_year", s: "population", c: "state" },
+  counties: { x: "population", y: "density", s: "land_km2", c: "state" },
@@ -23,10 +24,4 @@
-  population: "People", gdp_pc: "GDP per person", median_income: "Income", median_rent: "Rent", unemployment: "Unemploy&shy;ment",
-  affordability: "Home ÷ income", rent_burden: "Rent ÷ income", homeownership: "Home&shy;owners", land_km2: "Land area",
-  energy_mw: "Mapped power", foreign_born: "Born abroad", median_age: "Median age", uninsured: "Unin&shy;sured", broadband: "Broad&shy;band",
-  // county lenses, military, industry districts, citizens
-  faith_tradition: "Largest tradition", amenities: "Amen&shy;ities", mhlth: "Mental distress", loneliness: "Lone&shy;liness", disasters: "Disas&shy;ters",
-  veterans_pct: "Veterans share", armed_forces: "Armed forces", armed_forces_pct: "Armed forces share", mil_active: "Active duty",
-  mil_guard_reserve: "Guard & Reserve", mil_civilian: "DoD civilians", def_spending: "Defense $", def_per_resident: "Defense $ per resident",
-  def_pct_gdp: "Defense % of GDP", installations: "Instal&shy;lations", encampment: "Garrison", city_type: "City type", n_districts: "Districts (n)",
-  qcew_jobs: "Jobs (QCEW)", qcew_pay: "Pay (QCEW)", top_industry: "Top industry", top_lq: "Top LQ", cz_median_age: "Median age (1-yr)",
-  cz_degree: "Degree (1-yr)", cz_specialist: "Top citizen", cz_drove_alone: "Drive alone", cz_transit: "Transit", cz_home: "Work from home",
+  population: t("population"), population_year: t("observationYear"), employed: t("employed"),
+  gdp: t("regionalProductShort"), gdp_pc: t("regionalProductPerPerson"), support_coverage: t("supportMeasuresCount"),
+  density: t("densityShort"), land_km2: t("landAreaShort"), forest: t("advisorLand_forest"), crop: t("advisorLand_crop"),
+  developed: t("advisorLand_developed"), state: t("region"),
@@ -34 +29 @@
-const OPS = { num: [">", "≥", "<", "≤", "="], text: ["=", "contains", "≠"] };
+const OPS = { num: [">", "≥", "<", "≤", "="], text: ["=", t("explorerContains"), "≠"] };
@@ -60 +55 @@
-  const top = section(el, { title: "Explore the data", note: "Choose what to compare, filter it, sort the table, and plot any two columns. Hover a row or a point to see it on the map; drag across the chart to select a group." });
+  const top = section(el, { title: t("explorerTitle"), note: esc(t("explorerInstructions")) });
@@ -65 +60 @@
-    label: "Level", value: st.level,
+    label: t("explorerLevel"), value: st.level,
@@ -84 +79 @@
-  const tBody = section(el, { title: "Table" });
+  const tBody = section(el, { title: t("explorerTable") });
@@ -93 +88 @@
-  const cBody = section(el, { title: "Chart" });
+  const cBody = section(el, { title: t("explorerChart") });
@@ -119 +114 @@
-    return [...(withNone ? [{ value: "", label: "None" }] : []), ...fs.map((f) => ({ value: f.key, label: f.label, group: f.group }))];
+    return [...(withNone ? [{ value: "", label: t("none") }] : []), ...fs.map((f) => ({ value: f.key, label: f.label, group: f.group }))];
@@ -142 +137 @@
-        if (f.op === "contains" && !s.includes(t)) return false;
+        if (f.op === t("explorerContains") && !s.includes(t)) return false;
@@ -157 +152 @@
-    colsBox.innerHTML = `<summary class="adv-mini">Columns (${on.size})</summary><div class="adv-cols-pop">${[...groups].map(([g, list]) => `<fieldset><legend>${esc(g)}</legend>${list.map((f) => `<label title="${esc(f.description)}"><input type="checkbox" value="${esc(f.key)}"${on.has(f.key) ? " checked" : ""}> ${esc(f.label)}</label>`).join("")}</fieldset>`).join("")}</div>`;
+    colsBox.innerHTML = `<summary class="adv-mini">${esc(tf("explorerColumnsCount", { count: on.size }))}</summary><div class="adv-cols-pop">${[...groups].map(([g, list]) => `<fieldset><legend>${esc(g)}</legend>${list.map((f) => `<label title="${esc(f.description)}"><input type="checkbox" value="${esc(f.key)}"${on.has(f.key) ? " checked" : ""}> ${esc(f.label)}</label>`).join("")}</fieldset>`).join("")}</div>`;
@@ -164 +159 @@
-    colsBox.querySelector("summary").textContent = `Columns (${list.length})`;
+    colsBox.querySelector("summary").textContent = tf("explorerColumnsCount", { count: list.length });
@@ -172 +167 @@
-    const fsel = selectBox(fRow, { label: "Filter", value: fs.find((f) => f.key === "population")?.key || fs[0].key, options: fs.map((f) => ({ value: f.key, label: f.label, group: f.group })) });
+    const fsel = selectBox(fRow, { label: t("explorerFilter"), value: fs.find((f) => f.key === "population")?.key || fs[0].key, options: fs.map((f) => ({ value: f.key, label: f.label, group: f.group })) });
@@ -174 +169 @@
-    ops.setAttribute("aria-label", "Comparison");
+    ops.setAttribute("aria-label", t("explorerComparison"));
@@ -177,2 +172,2 @@
-    valIn.placeholder = "e.g. 1M, 25%, TX";
-    valIn.setAttribute("aria-label", "Value");
+    valIn.placeholder = t("explorerValueExample");
+    valIn.setAttribute("aria-label", t("explorerValue"));
@@ -182 +177 @@
-    add.textContent = "Add";
+    add.textContent = t("explorerAdd");
@@ -186 +181 @@
-      valIn.placeholder = numeric(f) ? (f.format === "pct" || f.format === "signed" ? "e.g. 25%" : f.format === "usd" || f.format === "money" ? "e.g. 80K" : "e.g. 1M") : st.level === "counties" ? "e.g. TX" : "text";
+      valIn.placeholder = numeric(f) ? (f.format === "pct" || f.format === "signed" ? t("explorerPercentExample") : f.format === "usd" || f.format === "money" ? t("explorerMoneyExample") : t("explorerNumberExample")) : t("explorerTextExample");
@@ -194 +189 @@
-      if (v == null) { valIn.setCustomValidity("Not a number"); valIn.reportValidity(); return; }
+      if (v == null) { valIn.setCustomValidity(t("explorerNotNumber")); valIn.reportValidity(); return; }
@@ -206 +201 @@
-    const P = st.level === "counties" ? [["population", "≥", 1e5, "100K+ people"]] : [["population", "≥", 1e6, "1M+ people"], ["population", "≥", 2.5e5, "250K+"]];
+    const P = st.level === "counties" ? [["population", "≥", 1e5, t("explorerPreset100k")]] : [["population", "≥", 1e6, t("explorerPreset1m")], ["population", "≥", 2.5e5, t("explorerPreset250k")]];
@@ -223,2 +218,2 @@
-      return `<span class="adv-fchip">${esc(txt)}<button type="button" data-rm="${i}" aria-label="Remove filter ${esc(txt)}">✕</button></span>`;
-    }).join("") + (st.filters.length > 1 ? `<button type="button" class="adv-mini" data-rm="all">Clear all</button>` : "") + (st.filters.length && filterHighlight() ? frameBtn() : "");
+      return `<span class="adv-fchip">${esc(txt)}<button type="button" data-rm="${i}" aria-label="${esc(tf("explorerRemoveFilter", { filter: txt }))}">✕</button></span>`;
+    }).join("") + (st.filters.length > 1 ? `<button type="button" class="adv-mini" data-rm="all">${esc(t("explorerClearAll"))}</button>` : "") + (st.filters.length && filterHighlight() ? frameBtn() : "");
@@ -237 +232 @@
-    const sortKey = keys.includes("population") ? "population" : keys[0] || "name";
+    const sortKey = st.level === "metros" ? (keys.includes("population_year") ? "population_year" : "name") : keys.includes("population") ? "population" : keys[0] || "name";
@@ -240 +235 @@
-      { key: "name", label: lv.field("name")?.label || "Name", align: "l", width: "minmax(92px,1.7fr)", value: (r) => r.name, html: (r) => `${esc(r.name)}${st.level !== "states" && r.sub ? ` <span class="sub">${esc(r.sub)}</span>` : ""}` },
+      { key: "name", label: lv.field("name")?.label || t("name"), align: "l", width: "minmax(92px,1.7fr)", value: (r) => r.name, html: (r) => `${esc(r.name)}${st.level !== "states" && r.sub ? ` <span class="sub">${esc(r.sub)}</span>` : ""}` },
@@ -243 +238 @@
-        const title = `${f.label}${f.unit ? ` (${f.unit})` : ""}. Click to sort.`;
+        const title = tf("explorerSortBy", { field: `${f.label}${f.unit ? ` (${f.unit})` : ""}` });
@@ -254,2 +249,2 @@
-        caption: `${lv.label} table`, columns: cols, rows: [], sort: { key: sortKey, dir: "desc" }, rank: true, maxHeight: 360,
-        search: `Search ${lv.label.toLowerCase()}`,
+        caption: tf("advisorTableCaption", { level: lv.label }), columns: cols, rows: [], sort: { key: sortKey, dir: st.level === "metros" ? "asc" : "desc" }, rank: st.level !== "metros", maxHeight: 360,
+        search: tf("advisorSearchLevel", { level: lv.label.toLowerCase() }),
@@ -277,2 +272,2 @@
-    mk("s", "Size", true);
-    mk("c", "Colour", true);
+    mk("s", t("explorerSize"), true);
+    mk("c", t("explorerColour"), true);
@@ -281 +276 @@
-    logs.innerHTML = `<label class="adv-check"><input type="checkbox" data-log="x"> log X</label><label class="adv-check"><input type="checkbox" data-log="y"> log Y</label>`;
+    logs.innerHTML = `<label class="adv-check"><input type="checkbox" data-log="x">${esc(t("explorerLogX"))}</label><label class="adv-check"><input type="checkbox" data-log="y">${esc(t("explorerLogY"))}</label>`;
@@ -322 +317 @@
-        legendEl.innerHTML = swatchLegend([...cats.map((c) => ({ label: c ?? "-", color: m.get(c) })), ...(more ? [{ label: "others", color: "#8b8070" }] : [])], fc.label);
+        legendEl.innerHTML = swatchLegend([...cats.map((c) => ({ label: c ?? "-", color: m.get(c) })), ...(more ? [{ label: t("others"), color: "#8b8070" }] : [])], fc.label);
@@ -348 +343 @@
-      b.textContent = on ? `Showing the ${lens.name} lens` : `Show ${f.label} on the map as a lens`;
+      b.textContent = on ? tf("explorerShowingLens", { name: lens.name }) : tf("explorerShowLens", { name: f.label });
@@ -352 +347 @@
-    if (!lensFields.length) lensRow.innerHTML = `<span class="adv-note">No map lens for these columns: hover and brush to see places on the map.</span>`;
+    if (!lensFields.length) lensRow.innerHTML = `<span class="adv-note">${esc(t("explorerNoLens"))}</span>`;
@@ -355,5 +350,4 @@
-    srcEl.innerHTML = sourcesHtml(data, [...srcIds, st.level === "counties" ? "acs_5yr" : "acs_1yr"], [
-      "Columns marked ≈ are population-weighted means of county values: a fair guide, not the true median of the area.",
-      `Metro and state data are ${esc(data.vintage)}; county data are ${esc(data.countyVintage)}. GDP is BEA, counted where the work is done; jobs are counted where people live.`,
-      "Alaska and Hawaii are not on the map, so they are not in the tables.",
-      ...(st.level === "counties" && data.countiesOffMap ? [`${int(data.countiesOffMap)} small counties are smaller than one hex: they are in the table and chart but cannot be outlined on the map.`] : []),
+    srcEl.innerHTML = sourcesHtml(data, srcIds, [
+      t("advisorNullPolicy"),
+      tf("explorerVintage", { main: data.vintage || t("noDataLower"), districts: data.countyVintage || t("noDataLower") }),
+      ...(st.level === "counties" && data.countiesOffMap ? [tf("explorerOffMap", { count: int(data.countiesOffMap) })] : []),
@@ -368,2 +362,2 @@
-    selRow.innerHTML = st.sel ? `<span class="adv-fchip">${int(st.sel.size)} selected on the chart<button type="button" data-clear-sel aria-label="Clear the selection">✕</button></span>${frameBtn()}
-      <label class="adv-check"><input type="checkbox" data-only${st.onlySel ? " checked" : ""}> Only show the selection</label>` : `<span class="adv-note">Tip: drag across the chart below to select a group.</span>`;
+    selRow.innerHTML = st.sel ? `<span class="adv-fchip">${esc(tf("explorerSelectedChart", { count: int(st.sel.size) }))}<button type="button" data-clear-sel aria-label="${esc(t("explorerClearSelection"))}">✕</button></span>${frameBtn()}
+      <label class="adv-check"><input type="checkbox" data-only${st.onlySel ? " checked" : ""}>${esc(t("explorerOnlySelection"))}</label>` : `<span class="adv-note">${esc(t("explorerBrushTip"))}</span>`;
@@ -393 +387,2 @@
-    summary.innerHTML = `<b>${int(rows.length)}</b> of ${int(L().rows.length)} ${esc(L().label.toLowerCase())} · ${count3(pop)} people${st.sel ? ` · <b>${int(st.sel.size)}</b> selected` : ""}`;
+    const people = st.level === "metros" ? t("explorerMixedYears") : count3(pop);
+    summary.innerHTML = tf("explorerSummary", { shown: `<b>${int(rows.length)}</b>`, total: int(L().rows.length), level: esc(L().label.toLowerCase()), people: esc(people), selected: st.sel ? ` · <b>${int(st.sel.size)}</b> ${esc(t("selected"))}` : "" });

FILE web/js/ext/cityView/citizens.js
--- upstream/usaciv/web/js/ext/cityView/citizens.js	2026-11-30 21:34:45
+++ web/js/ext/cityView/citizens.js	2026-11-30 21:34:45
@@ -74 +74 @@
-/** Largest-remainder rounding of counts into n figures (the pipeline's method, for rows without figures). */
+/** Hamilton rounding of counts into n figures (the pipeline's method, for rows without figures). */

FILE web/js/ext/cityView/districts.js
--- upstream/usaciv/web/js/ext/cityView/districts.js	2026-11-30 21:34:45
+++ web/js/ext/cityView/districts.js	2026-11-30 21:34:45
@@ -12,0 +13 @@
+import { t } from "../../i18n/ru.js";
@@ -27 +28 @@
-const TIER = { garrison: "Garrison", fortress: "Fortress" };
+const TIER = { garrison: t("usGarrison"), fortress: t("usFortress") };
@@ -96 +97 @@
-  return `<span class="cv-type${b.district ? "" : " plain"}" style="--tc:${esc(b.color)}" title="City type: ${esc(b.text || b.label)} (BLS QCEW ${esc(String(ddata.year || ""))})">
+  return `<span class="cv-type${b.district ? "" : " plain"}" style="--tc:${esc(b.color)}" title="${esc(t("usCityType"))}: ${esc(b.text || b.label)} (${esc(String(ddata.year || ""))})">

FILE web/js/ext/cityView/fmt.js
--- upstream/usaciv/web/js/ext/cityView/fmt.js	2026-11-30 21:34:45
+++ web/js/ext/cityView/fmt.js	2026-11-30 21:34:45
@@ -4 +4 @@
-import { compact as baseCompact, popShort as basePopShort } from "../../format.js";
+import { compact as baseCompact, popShort as basePopShort, unitValue } from "../../format.js";
@@ -20 +20 @@
-export const yieldValue = (y, v) => (y.unit === "usd" ? money(v) : compact(v));
+export const yieldValue = (y, v) => unitValue(y.unit, v);

FILE web/js/ext/cityView/index.js
--- upstream/usaciv/web/js/ext/cityView/index.js	2026-11-30 21:34:45
+++ web/js/ext/cityView/index.js	2026-11-30 21:34:45
@@ -4 +4 @@
-//     "Open City View" button. Esc or the ✕ leaves it and flies back to the camera from before.
+//     City View button. Esc or the ✕ leaves it and flies back to the camera from before.
@@ -17 +17,2 @@
-import { render, goToSection } from "./screen.js";
+import { render, renderKazakhstan, goToSection } from "./screen.js";
+import { t, tf } from "../../i18n/ru.js";
@@ -19,0 +21 @@
+import { BANNER_YIELDS_MIN_SCALE } from "../../render/banners.js";
@@ -51 +53 @@
-  // --- the quick panel: keep it, add an "Open City View" button -------------------------------------------------
+  // --- the quick panel: keep it, add a City View button --------------------------------------------------------
@@ -59,2 +61,2 @@
-    b.innerHTML = `<span class="cv-open-ic" aria-hidden="true">${icon("layers", "▦", { size: 15 })}</span><span>Open City View</span><span class="cv-open-go" aria-hidden="true">›</span>`;
-    b.title = `Open ${city.name} in the City View: its metro on the map, citizens, economy, workforce, resources and peers`;
+    b.innerHTML = `<span class="cv-open-ic" aria-hidden="true">${icon("layers", "▦", { size: 15 })}</span><span>${esc(t("cityViewOpen"))}</span><span class="cv-open-go" aria-hidden="true">›</span>`;
+    b.title = tf("cityViewTitle", { name: city.name });
@@ -68,0 +71 @@
+    if (String(city.states?.[0] || "").startsWith("KZ-")) return;
@@ -124 +127,2 @@
-    cv.dock = app.ui.dock("right", { width: dockWidth(), label: `City View: ${city.name}` });
+    const kazakhstan = String(city.states?.[0] || "").startsWith("KZ-");
+    cv.dock = app.ui.dock("right", { width: dockWidth(), label: tf("cityViewTitle", { name: city.name }) });
@@ -126 +130 @@
-      render(cv.dock, m, {
+      (kazakhstan ? renderKazakhstan : render)(cv.dock, m, {
@@ -155 +159,3 @@
-    updateLegend(m);
+    if (kazakhstan) {
+      if (cv.legend) cv.legend.hidden = true;
+    } else updateLegend(m);
@@ -455 +460,0 @@
-  const BADGE_RPX = 24; // banners.js shows yield rows above this hex radius
@@ -467 +472 @@
-    if (Rpx > BADGE_RPX && app.data.districts === undefined) app.loadData("districts").catch(() => {});
+    if (Rpx > app.w.grid.R * BANNER_YIELDS_MIN_SCALE && app.data.districts === undefined) app.loadData("districts").catch(() => {});

FILE web/js/ext/cityView/model.js
--- upstream/usaciv/web/js/ext/cityView/model.js	2026-11-30 21:34:45
+++ web/js/ext/cityView/model.js	2026-11-30 21:34:45
@@ -2,0 +3 @@
+import { t } from "../../i18n/ru.js";
@@ -35 +36 @@
-  { key: "open", label: "Open land", icon: null, cover: 4, keys: ["grass", "shrub", "wetland"] },
+  { key: "open", label: t("openLand"), icon: null, cover: 4, keys: ["grass", "shrub", "wetland"] },
@@ -187 +188 @@
-    city, N, nation, stateIdx, hexArea: area, stateRGB, states, footprint, mask, tiles, residentsSum,
+    city, N, nation, stateIdx, region: app.data.states?.[stateIdx] || null, hexArea: area, stateRGB, states, footprint, mask, tiles, residentsSum,

FILE web/js/ext/cityView/screen.js
--- upstream/usaciv/web/js/ext/cityView/screen.js	2026-11-30 21:34:45
+++ web/js/ext/cityView/screen.js	2026-11-30 21:34:45
@@ -5 +5 @@
-import { dollars, esc, int, pct } from "../../format.js";
+import { dollars, esc, int, pct, safeHttpUrl, unitPerPerson, unitValue } from "../../format.js";
@@ -13,0 +14 @@
+import { t, tf } from "../../i18n/ru.js";
@@ -23,0 +25,133 @@
+const KZ_TABS = [
+  ["citizens", "cityViewTabResidents", "pop"],
+  ["districts", "cityViewTabDistricts", "l-developed"],
+  ["economy", "cityViewTabEconomy", "y-gold"],
+  ["workforce", "cityViewTabWorkforce", "y-production"],
+  ["resources", "cityViewTabResources", "resources"],
+  ["peers", "cityViewTabPeers", "layers"],
+  ["compare", "cityViewTabCompare", "layers"],
+];
+
+const kzMissing = () => esc(t("noDataLower"));
+const kzValue = (value, format) => Number.isFinite(value) ? esc(format(value)) : kzMissing();
+
+function kzAge(data, fips) {
+  const age = data?.states?.[fips]?.age;
+  if (!age?.counts || !age?.shares) return `<p class="muted cv-note">${esc(data?.reason || t("cityViewAgeEmpty"))}</p>`;
+  const labels = { child: t("cityViewAgeChild"), young: t("cityViewAgeYoung"), midlife: t("cityViewAgeMidlife"), elder: t("cityViewAgeElder") };
+  const keys = ["child", "young", "midlife", "elder"];
+  return `<div class="cv-kz-age">${keys.map((key) => `<div class="cv-kz-age-row">
+    <span>${esc(labels[key])}</span><b>${pct(age.shares[key], 1)}</b><small>${int(age.counts[key])}</small>
+    <i><em style="width:${Math.max(0, Math.min(100, age.shares[key] * 100))}%"></em></i>
+  </div>`).join("")}</div><p class="cv-note">${esc(data.note || t("cityRegionalContextNote"))}</p>`;
+}
+
+function kzDistricts(data, fips) {
+  const row = data?.states?.[fips];
+  if (!row?.groups) return `<p class="muted cv-note">${esc(data?.reason || t("cityViewSpecializationEmpty"))}</p>`;
+  const names = { food: t("yieldFood"), production: t("yieldProduction"), science: t("yieldScience"), culture: t("yieldCulture") };
+  const groups = Object.entries(row.groups).filter(([, value]) => value?.lq != null)
+    .sort((a, b) => b[1].lq - a[1].lq);
+  return `<p class="cv-lead">${esc(t("cityViewRegionalDistrictLead"))}</p><div class="cv-kz-lq">${groups.map(([key, value]) => `<div>
+    <span>${esc(names[key] || key)}</span><b>×${value.lq.toFixed(2)}</b><small>${value.employed == null ? kzMissing() : int(value.employed)}</small>
+  </div>`).join("")}</div><p class="cv-note">${esc(data.rule || "")}</p>`;
+}
+
+function kzPeerRows(m) {
+  const peers = m.peers || [];
+  if (!peers.length) return `<p class="muted cv-note">${esc(t("cityViewPeersEmpty"))}</p>`;
+  return `<div class="cv-kz-peers">${peers.map((peer) => `<button type="button" data-peer="${esc(peer.id)}">
+    <span><b>${esc(peer.name)}</b><small>${esc((peer.states || []).join(", "))}</small></span>
+    <strong>${int(peer.population)}</strong><i aria-hidden="true">›</i>
+  </button>`).join("")}</div>`;
+}
+
+function kzCompare(m) {
+  const rows = [m.city, ...(m.peers || [])];
+  const max = Math.max(...rows.map((city) => city.population || 0), 1);
+  return `<div class="cv-kz-compare" role="table" aria-label="${esc(t("cityViewComparePopulation"))}">${rows.map((city, index) => `<div role="row"${index ? "" : ' class="me"'}>
+    <span role="cell">${esc(city.name)}</span><b role="cell">${int(city.population)}</b>
+    <i role="cell"><em style="width:${Math.max(0, (city.population || 0) / max * 100)}%"></em></i>
+  </div>`).join("")}</div><p class="cv-note">${esc(t("cityViewComparePopulationNote"))}</p>`;
+}
+
+function wireKzTabs(el) {
+  const buttons = [...(el.querySelectorAll?.("[data-tab]") || [])];
+  const sections = [...(el.querySelectorAll?.("[data-sec]") || [])];
+  buttons.forEach((button) => {
+    button.onclick = () => goToSection(el, button.dataset.tab);
+  });
+  const update = () => {
+    const top = el.scrollTop + (el.querySelector(".cv-tabs")?.offsetHeight || 0) + 12;
+    let active = sections[0]?.dataset.sec;
+    for (const section of sections) if (section.offsetTop <= top) active = section.dataset.sec;
+    buttons.forEach((button) => button.classList.toggle("on", button.dataset.tab === active));
+  };
+  el.onscroll = update;
+  update();
+}
+
+// Kazakhstan keeps city values and regional context separate. Regional age and
+// employment data are never copied into a city row.
+export function renderKazakhstan(el, m, handlers = {}) {
+  const c = m.city, state = m.states.find((s) => s.index >= 0);
+  const region = m.region || {};
+  const fips = region.fips || String(state?.abbr || "").replace(/^KZ-/, "");
+  const first = (keys) => keys.map((key) => region[key]).find((value) => value != null) ?? null;
+  const value = (v, format) => v == null || !Number.isFinite(v) ? t("noDataLower") : format(v);
+  const kzt = (v) => value(v, (x) => `${int(x)} ${t("tenge")}`);
+  const sourceUrl = safeHttpUrl(c.source?.url);
+  const source = sourceUrl
+    ? `<a href="${esc(sourceUrl)}" target="_blank" rel="noopener noreferrer">${esc(t("cityPopulationSourceLink"))}</a>`
+    : esc(t("cityPopulationSourceMissing"));
+  const metrics = [
+    ["unemployment", "😐", t("unemployment"), value(first(["unemployment"]), pct)],
+    ["l-income", "💵", t("averageSalary"), kzt(first(["average_salary", "salary", "avg_salary", "median_income"]))],
+    ["l-home", "🏠", t("housingPriceSqm"), kzt(first(["housing_price_sqm", "housing_price", "home_price_sqm", "home_value"]))],
+    ["l-homeownership", "🔑", t("rent"), kzt(first(["rent_price_sqm", "average_rent", "rent", "median_rent"]))],
+  ];
+  const gdp = region.gdp ?? region.yields?.gold ?? null;
+  const jobs = region.employed ?? region.jobs?.total ?? null;
+  el.innerHTML = `<div class="sheet-grip cv-grip" aria-hidden="true"></div><header class="cv-head">
+    <button class="icon-btn cv-close" data-close aria-label="${esc(t("cityViewClose"))}" title="${esc(t("cityViewClose"))}">${icon("close", "✕", { size: 13 })}</button>
+    <div class="cv-kind">${esc(t("city"))}</div><div class="cv-title"><div class="cv-tt"><h2 class="cv-name" tabindex="-1">${esc(c.name)}</h2><div class="cv-full">${esc(c.full || c.name)}</div></div></div>
+    <div class="cv-headline"><div class="cv-big"><span class="lbl">${esc(t("cityViewPopulation"))}</span><b>${int(c.population)}</b><span class="cv-sub">${esc(tf("cityViewAsOf", { year: c.population_year || c.year || t("noData") }))}</span></div></div>
+    <p class="cv-note">${source}</p></header>
+    <nav class="cv-tabs" aria-label="${esc(t("cityViewSections"))}">${KZ_TABS.map(([id, key, ic]) => `<button type="button" data-tab="${id}">${icon(ic, "•", { size: 14 })}<span>${esc(t(key))}</span></button>`).join("")}</nav>
+    <section class="cv-sec" id="cv-citizens" data-sec="citizens"><h3>${esc(t("cityViewResidents"))}</h3>
+      <h4 class="cv-h4">${esc(t("cityViewPopulationStrata"))}</h4><div data-kz-age><p class="muted cv-note">${esc(t("loading"))}</p></div>
+      <h4 class="cv-h4">${esc(t("cityViewLifecycle"))}</h4><p class="muted cv-note">${esc(t("cityViewLifecycleRegional"))}</p>
+      <h4 class="cv-h4">${esc(t("cityViewEducationWorkforce"))}</h4><p class="muted cv-note">${esc(t("cityViewEducationEmpty"))}</p>
+      <h4 class="cv-h4">${esc(t("cityViewAgentInspection"))}</h4><p class="muted cv-note">${esc(t("cityViewAgentEmpty"))}</p>
+    </section>
+    <section class="cv-sec" id="cv-districts" data-sec="districts"><h3>${esc(t("cityViewTabDistricts"))}</h3><div data-kz-districts><p class="muted cv-note">${esc(t("loading"))}</p></div></section>
+    <section class="cv-sec" id="cv-economy" data-sec="economy"><h3>${esc(t("cityViewTabEconomy"))}</h3>
+      <p class="cv-context">${esc(tf("cityViewRegion", { name: state?.name || t("noData") }))}. ${esc(t("cityRegionalContextNote"))}</p>
+      <div class="cv-stats"><div class="cv-stat"><div class="cv-stat-top"><span class="sl">${icon("y-gold", "💰", { size: 14 })}${esc(t("regionalProductShort"))}</span><span class="sv"><b>${kzValue(gdp, (x) => unitValue("million_kzt", x))}</b></span></div></div>${metrics.map(([ic, fb, label, v]) => `<div class="cv-stat"><div class="cv-stat-top"><span class="sl">${icon(ic, fb, { size: 14 })}${esc(label)}</span><span class="sv"><b>${esc(v)}</b></span></div></div>`).join("")}</div>
+    </section>
+    <section class="cv-sec" id="cv-workforce" data-sec="workforce"><h3>${esc(t("cityViewTabWorkforce"))}</h3><p class="cv-context">${esc(t("cityRegionalContextNote"))}</p><div class="cv-big"><span class="lbl">${esc(t("employed"))}</span><b>${jobs == null ? kzMissing() : int(jobs)}</b></div><p class="cv-note">${esc(t("cityViewWorkforceNote"))}</p></section>
+    <section class="cv-sec" id="cv-resources" data-sec="resources"><h3>${esc(t("cityViewTabResources"))}</h3><p class="muted cv-note">${esc(m.sites?.length ? t("cityViewResourceThresholdNote") : t("phase4NoResources"))}</p></section>
+    <section class="cv-sec" id="cv-peers" data-sec="peers"><h3>${esc(t("cityViewTabPeers"))}</h3><p class="cv-note">${esc(t("cityViewPeersNote"))}</p>${kzPeerRows(m)}</section>
+    <section class="cv-sec" id="cv-compare" data-sec="compare"><h3>${esc(t("cityViewTabCompare"))}</h3>${kzCompare(m)}</section>
+    <div class="cv-foot">${esc(t("cityViewRegionalFooter"))}</div>`;
+  el.querySelector("[data-close]")?.addEventListener("click", handlers.onClose);
+  el.querySelectorAll?.("[data-peer]").forEach((button) => button.addEventListener("click", () => handlers.onPeer?.(button.dataset.peer)));
+  wireKzTabs(el);
+  const citizensPromise = handlers.loadData?.("citizens");
+  if (citizensPromise) citizensPromise.then((data) => {
+      const host = el.querySelector("[data-kz-age]");
+      if (host) host.innerHTML = kzAge(data, fips);
+    }).catch(() => {
+      const host = el.querySelector("[data-kz-age]");
+      if (host) host.innerHTML = `<p class="muted cv-note">${esc(t("cityViewAgeEmpty"))}</p>`;
+    });
+  const districtsPromise = handlers.loadData?.("districts");
+  if (districtsPromise) districtsPromise.then((data) => {
+      const host = el.querySelector("[data-kz-districts]");
+      if (host) host.innerHTML = kzDistricts(data, fips);
+    }).catch(() => {
+      const host = el.querySelector("[data-kz-districts]");
+      if (host) host.innerHTML = `<p class="muted cv-note">${esc(t("cityViewSpecializationEmpty"))}</p>`;
+    });
+}
+
@@ -57 +191 @@
-    ? `<button class="chip" data-state="${s.index}" title="Open ${esc(s.name)}">${esc(s.abbr)}</button>`
+    ? `<button class="chip" data-state="${s.index}" title="${esc(tf("openNamed", { name: s.name }))}">${esc(s.abbr)}</button>`
@@ -61 +195 @@
-  const growth = g == null ? "" : `<span class="cv-growth ${g >= 0 ? "good" : "bad"}" title="Population change ${yrs ? `${yrs[0]}-${yrs[1]}` : ""}, Census population estimates. U.S.: ${signed(n.growth)}">${g >= 0 ? "▲" : "▼"} ${Math.abs(g * 100).toFixed(1)}%${yrs ? ` <small>since ${yrs[0]}</small>` : ""}</span>`;
+  const growth = g == null ? "" : `<span class="cv-growth ${g >= 0 ? "good" : "bad"}" title="${esc(tf("cityGrowthTooltip", { period: yrs ? `${yrs[0]}-${yrs[1]}` : t("lastFewYears"), source: t("populationEstimateSource"), value: signed(n.growth) }))}">${g >= 0 ? "▲" : "▼"} ${Math.abs(g * 100).toFixed(1)}%${yrs ? ` <small>${tf("sinceYearLabel", { year: yrs[0] })}</small>` : ""}</span>`;
@@ -62,0 +197 @@
+  const gdpUnit = m.nation.yields?.find((y) => y.key === "gold")?.unit || "usd";
@@ -82,2 +217,2 @@
-      <div class="cv-big"><span class="lbl">${icon("y-gold", "💰", { size: 13 })} GDP${c.gdp_year ? ` ${c.gdp_year}` : ""}</span><b>${money(c.gdp)}</b>${
-        perCap != null ? `<span class="cv-sub">${money(perCap)} per person</span>` : ""}</div>
+      <div class="cv-big"><span class="lbl">${icon("y-gold", "💰", { size: 13 })} ${t("regionalProductShort")}${c.gdp_year ? ` ${c.gdp_year}` : ""}</span><b>${unitValue(gdpUnit, c.gdp)}</b>${
+        perCap != null ? `<span class="cv-sub">${unitPerPerson(gdpUnit, c.gdp, c.population)} ${t("perPerson")}</span>` : ""}</div>
@@ -87,2 +222,2 @@
-      ${rankBadge(r.gdp, N("gdp"), "GDP")}
-      ${rankBadge(r.gdp_per_capita, N("gdp_per_capita"), "GDP / person")}
+      ${rankBadge(r.gdp, N("gdp"), t("regionalProductShort"))}
+      ${rankBadge(r.gdp_per_capita, N("gdp_per_capita"), t("regionalProductPerPerson"))}
@@ -133,5 +268,4 @@
-      ${row("unemployment", "😐", "Unemployment", c.unemployment, n.unemployment, (x) => pct(x), "low")}
-      ${row("l-income", "💵", "Median household income", c.median_income, n.median_income, dollars, "high")}
-      ${row("l-homeownership", "🔑", "Median rent / month", c.median_rent, n.median_rent, dollars, null)}
-      ${row("l-home", "🏠", "Median home value", c.home_value, n.home_value, dollars, null)}
-      ${row(null, "⚖️", "Rent burden (rent ÷ income)", c.rent_burden, n.rent_burden, (x) => pct(x), "low")}
+      ${row("unemployment", "😐", t("unemployment"), c.unemployment, n.unemployment, (x) => pct(x), "low")}
+      ${row("l-income", "💵", t("averageSalary"), c.median_income, n.median_income, dollars, "high")}
+      ${row("l-homeownership", "🔑", t("rent"), c.median_rent, n.median_rent, dollars, null)}
+      ${row("l-home", "🏠", t("housingPriceSqm"), c.home_value, n.home_value, dollars, null)}
@@ -188,0 +323,3 @@
+  const gdpUnit = nat.yields?.find((y) => y.key === "gold")?.unit || "usd";
+  const gdpMoney = (v) => unitValue(gdpUnit, v);
+  const perPersonMoney = (v, pop) => unitPerPerson(gdpUnit, v, pop);
@@ -194 +331 @@
-      <div class="lbl">${esc(y.key === "gold" ? "GDP" : y.label)}</div>
+      <div class="lbl">${esc(y.key === "gold" ? t("regionalProductShort") : y.label)}</div>
@@ -203 +340 @@
-      <span class="cv-ind-v">${money(d.value)} <small>${pct(d.share, 0)}</small></span>
+      <span class="cv-ind-v">${gdpMoney(d.value)} <small>${pct(d.share, 0)}</small></span>
@@ -206 +343 @@
-    : `<div class="cv-ind" title="${esc(d.label)}: ${money(d.value)} (${pct(d.share)} of the metro's GDP; U.S. ${pct(d.natShare)})${d.estimated ? ". Includes an estimate for small counties whose figure BEA withholds." : ""}">
+    : `<div class="cv-ind" title="${esc(d.label)}: ${gdpMoney(d.value)} (${pct(d.share)} of the metro's GDP; U.S. ${pct(d.natShare)})${d.estimated ? ". Includes an estimate for small counties whose figure BEA withholds." : ""}">
@@ -209 +346 @@
-      <span class="cv-ind-v">${d.estimated ? "≈" : ""}${money(d.value)} <small>${pct(d.share, 0)}</small></span>
+      <span class="cv-ind-v">${d.estimated ? "≈" : ""}${gdpMoney(d.value)} <small>${pct(d.share, 0)}</small></span>
@@ -216,3 +353,3 @@
-      <div><span class="lbl">GDP${c.gdp_year ? ` (${c.gdp_year})` : ""}</span><b>${money(c.gdp)}</b>${r.gdp != null ? `<small>#${r.gdp} of ${countOf(cities, "gdp")}</small>` : ""}</div>
-      <div><span class="lbl">GDP per person</span><b>${money(perCap)}</b>${
-        usPerCap ? `<small class="${perCap >= usPerCap ? "good" : "bad"}">US ${money(usPerCap)}</small>` : ""}</div>
+      <div><span class="lbl">${t("regionalProductShort")}${c.gdp_year ? ` (${c.gdp_year})` : ""}</span><b>${gdpMoney(c.gdp)}</b>${r.gdp != null ? `<small>#${r.gdp} of ${countOf(cities, "gdp")}</small>` : ""}</div>
+      <div><span class="lbl">${t("regionalProductPerPerson")}</span><b>${perPersonMoney(c.gdp, c.population)}</b>${
+        usPerCap ? `<small class="${perCap >= usPerCap ? "good" : "bad"}">US ${perPersonMoney(n.gdp, n.population)}</small>` : ""}</div>
@@ -223 +360 @@
-    <h4 class="cv-h4">GDP by industry <span class="muted">tick = U.S. share</span></h4>
+    <h4 class="cv-h4">${t("regionalProductByIndustry")} <span class="muted">tick = U.S. share</span></h4>
@@ -285 +422 @@
-    ["GDP / person", (c) => (c.gdp != null && c.population ? c.gdp / c.population : null), money],
+    [t("regionalProductPerPerson"), (c) => (c.gdp != null && c.population ? c.gdp / c.population : null), money],
@@ -304 +441 @@
-      <span role="cell">${k === 0 ? `<b class="cv-cmp-n">${esc(c.name)}</b>` : `<button type="button" class="cv-cmp-n" data-peer="${esc(c.id)}" title="Open ${esc(c.full || c.name)} in the City View">${esc(c.name)}</button>`}<small>${esc((c.states || []).join("-"))}</small></span>
+      <span role="cell">${k === 0 ? `<b class="cv-cmp-n">${esc(c.name)}</b>` : `<button type="button" class="cv-cmp-n" data-peer="${esc(c.id)}" title="${esc(tf("openInCityView", { name: c.full || c.name }))}">${esc(c.name)}</button>`}<small>${esc((c.states || []).join("-"))}</small></span>

FILE web/js/ext/index.js
--- upstream/usaciv/web/js/ext/index.js	2026-11-30 21:34:45
+++ web/js/ext/index.js	2026-11-30 21:34:45
@@ -6 +6 @@
-const MODULES = ["./cityView/index.js", "./advisors/index.js", "./layers/index.js"];
+const MODULES = ["./cityView/index.js", "./advisors/index.js", "./layers/index.js", "./geo/index.js"];

FILE web/js/ext/layers/index.js
--- upstream/usaciv/web/js/ext/layers/index.js	2026-11-30 21:34:45
+++ web/js/ext/layers/index.js	2026-11-30 21:34:45
@@ -11,0 +12 @@
+import { t } from "../../i18n/ru.js";
@@ -14,6 +15,9 @@
-  { id: "roads", label: "Roads", icon: "t-road", def: true, title: "Interstates and major highways (Natural Earth, as map art)", layers: ["roads"] },
-  { id: "rail", label: "Railroads", icon: "t-rail", def: true, title: "Main and secondary rail lines (Natural Earth, as map art)", layers: ["rail"] },
-  { id: "hubs", label: "Ports & airports", icon: "d-harbor", def: true, title: "USACE principal ports by tonnage, FAA primary and cargo airports", layers: ["hubs"] },
-  { id: "military", label: "Military", icon: "m-army", def: true, title: "DoD installations as forts, the largest ranges as restricted ground", layers: ["forts", "restricted", "plates"] },
-  { id: "wonders", label: "Wonders", icon: "w-landmark", def: true, title: "Most-visited parks, top research universities and curated landmarks", layers: ["wonders", "protected", "plates"] },
-  { id: "trade", label: "Trade routes", icon: "t-trade", def: false, title: "The 40 largest freight flows between states (FAF5 estimates)", layers: ["trade"] },
+  { id: "roads", label: t("mapRoads"), icon: "t-road", def: true, title: t("mapRoadsTitle"), layers: ["roads"] },
+  { id: "rail", label: t("mapRail"), icon: "t-rail", def: true, title: t("mapRailTitle"), layers: ["rail"] },
+  { id: "power", label: t("mapPowerGrid"), icon: "r-hydro", def: true, title: t("mapPowerGridTitle"), layers: ["power_grid"] },
+  { id: "hubs", label: t("mapHubs"), icon: "d-harbor", def: true, title: t("mapHubsTitle"), layers: ["hubs"] },
+  { id: "wonders", label: t("mapWonders"), icon: "w-landmark", def: true, title: t("mapWondersTitle"), layers: ["wonders", "protected", "plates"] },
+  { id: "resources", label: t("mapResources"), icon: "r-mine", def: true, title: t("mapResourcesTitle") },
+  { id: "trade", label: t("mapTrade"), icon: "t-trade", def: false, title: t("mapTradeTitle"), disabled: true },
+  { id: "military", label: t("mapMilitary"), icon: "d-fort", def: false, title: t("mapMilitaryOsmTitle"), layers: ["restricted", "forts", "plates"] },
+  { id: "disasters", label: t("mapDisasters"), icon: "l-hazards", def: false, title: t("mapDisastersTitle"), disabled: true },
@@ -30,0 +35 @@
+      disabled: t.disabled,
@@ -33,0 +39 @@
+        if (t.id === "resources") app.setShowResources(on[t.id]);
@@ -39,0 +46,9 @@
+    // Network link names are optional.  The required labels are the class
+    // tables, whose snake_case keys are part of infrastructure.json's public
+    // contract; report a malformed payload but still let the model normalise
+    // and draw any valid numeric links it contains.
+    if (name === "infrastructure" && data) {
+      for (const key of ["road_classes", "rail_tiers"]) {
+        if (!Array.isArray(data[key])) console.warn(`map layers: infrastructure.${key} is missing`);
+      }
+    }
@@ -43 +58 @@
-  for (const name of ["infrastructure", "military", "wonders", "trade"]) {
+  for (const name of ["infrastructure", "wonders", "power_grid", "military", "disasters"]) {

FILE web/js/ext/layers/layers.js
--- upstream/usaciv/web/js/ext/layers/layers.js	2026-11-30 21:34:45
+++ web/js/ext/layers/layers.js	2026-11-30 21:34:45
@@ -10 +10 @@
-import { drawRoads, drawRail, drawPort, drawAirport, drawTradeRoutes, hitRoute, ROAD_MIN_RPX } from "../../render/art/improvements.js";
+import { drawRoads, drawRail, drawPort, drawAirport, drawTradeRoutes, hitRoute, networkLod } from "../../render/art/improvements.js";
@@ -13,0 +14 @@
+import { LabelDeclutter, rect } from "../../render/declutter.js";
@@ -31,0 +33 @@
+  const networkMinRpx = networkLod(m.w.grid.R).road;
@@ -43,0 +46,25 @@
+  const powerGrid = {
+    id: "power_grid", z: 54, minRpx: 4,
+    visible: () => !!on.power && (m.powerLines.length > 0 || m.substations.length > 0),
+    sig: ver,
+    draw(ctx, vp, w, o) {
+      const alpha = o.lens ? 0.42 : 0.72;
+      ctx.lineCap = "round";
+      for (const line of m.powerLines) {
+        const pts = line.pts;
+        ctx.beginPath(); ctx.moveTo(pts[0], pts[1]);
+        for (let i = 2; i < pts.length; i += 2) ctx.lineTo(pts[i], pts[i + 1]);
+        ctx.strokeStyle = line.voltage_kv >= 500 ? `rgba(128,55,145,${alpha})` : `rgba(166,82,150,${alpha})`;
+        ctx.lineWidth = (line.voltage_kv >= 500 ? 2.1 : 1.25) / vp.s;
+        ctx.stroke();
+      }
+      const size = Math.max(5, Math.min(10, o.Rpx * 0.3)) / vp.s;
+      ctx.fillStyle = `rgba(238,206,89,${Math.min(1, alpha + 0.2)})`;
+      ctx.strokeStyle = "rgba(70,45,25,.9)"; ctx.lineWidth = 1 / vp.s;
+      for (const sub of m.substations) {
+        if (!inVp(sub, vp, size)) continue;
+        ctx.beginPath(); ctx.rect(sub.x - size / 2, sub.y - size / 2, size, size); ctx.fill(); ctx.stroke();
+      }
+    },
+  };
+
@@ -45 +72 @@
-    id: "roads", z: 55, minRpx: ROAD_MIN_RPX,
+    id: "roads", z: 55, minRpx: networkMinRpx,
@@ -54 +81 @@
-    id: "rail", z: 56, minRpx: ROAD_MIN_RPX,
+    id: "rail", z: 56, minRpx: networkMinRpx,
@@ -196 +223 @@
-    const placed = bannerRects(o, vp);
+    const placed = new LabelDeclutter(bannerRects(o, vp).map(([x0, y0, x1, y1]) => rect(x0, y0, x1 - x0, y1 - y0)));
@@ -203 +230 @@
-      placed.push([hx - o.Rpx * 0.95, hy - o.Rpx, hx + o.Rpx * 0.95, hy + o.Rpx * 1.05]);
+      placed.place(rect(hx - o.Rpx * 0.95, hy - o.Rpx, o.Rpx * 1.9, o.Rpx * 2.05));
@@ -217,2 +244 @@
-      if (placed.some((p) => box[0] < p[2] && p[0] < box[2] && box[1] < p[3] && p[1] < box[3])) continue;
-      placed.push(box);
+      if (!placed.place(rect(box[0], box[1], box[2] - box[0], box[3] - box[1], 2))) continue;
@@ -224 +250 @@
-  return [roads, rail, protectedLand, restricted, hubs, forts, wonders, plates, trade];
+  return [powerGrid, roads, rail, protectedLand, restricted, hubs, forts, wonders, plates, trade];

FILE web/js/ext/layers/model.js
--- upstream/usaciv/web/js/ext/layers/model.js	2026-11-30 21:34:45
+++ web/js/ext/layers/model.js	2026-11-30 21:34:45
@@ -19,0 +20,29 @@
+// Infrastructure links used to be [a, b, class, name].  Kazakhstan deliberately
+// omits the per-link name and publishes [a, b, class]; names live on the class
+// tables instead.  Normalise both forms here, at the data boundary, so neither
+// drawing nor callers can accidentally make the fourth field mandatory.
+export function normalizeInfrastructure(data, grid) {
+  if (!data || typeof data !== "object") return null;
+  const normalizeLinks = (key, classKey) => {
+    const classes = Array.isArray(data[classKey]) ? data[classKey] : [];
+    const byId = new Map(classes.map((c, i) => [c?.id, i]));
+    const out = [];
+    for (const row of Array.isArray(data[key]) ? data[key] : []) {
+      if (!Array.isArray(row) || row.length < 3) continue;
+      let [a, b, cls] = row;
+      if (typeof cls === "string") cls = byId.get(cls);
+      if (!Number.isInteger(a) || !Number.isInteger(b) || !Number.isInteger(cls)) continue;
+      if (grid && (a < 0 || b < 0 || a >= grid.size || b >= grid.size)) continue;
+      if (classes.length && (cls < 0 || cls >= classes.length)) continue;
+      // Preserve an old optional name for compatibility, but never require it.
+      out.push(row.length > 3 && row[3] != null ? [a, b, cls, row[3]] : [a, b, cls]);
+    }
+    return out;
+  };
+  return {
+    ...data,
+    roads: normalizeLinks("roads", "road_classes"),
+    rail: normalizeLinks("rail", "rail_tiers"),
+  };
+}
+
@@ -78,0 +108 @@
+    powerLines: [], substations: [],
@@ -85,2 +115,4 @@
-      m.net = data ? prepareNetwork(w, data) : null;
-      m.ports = (data?.ports || []).filter(okCell(w)).map((p) => ({
+      const infra = normalizeInfrastructure(data, w.grid);
+      m.data[name] = infra;
+      m.net = infra ? prepareNetwork(w, infra) : null;
+      m.ports = (infra?.ports || []).filter(okCell(w)).map((p) => ({
@@ -90 +122 @@
-      m.airports = (data?.airports || []).filter(okCell(w)).map((a, k) => {
+      m.airports = (infra?.airports || []).filter(okCell(w)).map((a, k) => {
@@ -93,0 +126,3 @@
+    } else if (name === "power_grid") {
+      m.powerLines = (data?.lines || []).filter((line) => Array.isArray(line.pts) && line.pts.length >= 4 && line.pts.length % 2 === 0);
+      m.substations = (data?.substations || []).filter(okCell(w));

FILE web/js/ext/layers/tips.js
--- upstream/usaciv/web/js/ext/layers/tips.js	2026-11-30 21:34:45
+++ web/js/ext/layers/tips.js	2026-11-30 21:34:45
@@ -6,0 +7 @@
+import { t, tf } from "../../i18n/ru.js";
@@ -51,0 +53,4 @@
+    if (m.data.military?.sources?.includes("kz_osm_landuse")) {
+      return [`<b>${esc(f.name || t("osmUnnamedArea"))}</b> ${muted(esc(f.state || ""))}`,
+        tf("osmMilitaryArea", { value: num(f.area_km2) }), muted(t("osmMilitaryCaveat"))].join("<br>");
+    }
@@ -64,0 +70,4 @@
+    if (m.data.military?.sources?.includes("kz_osm_landuse")) {
+      return [`<b>${esc(r.name || t("osmUnnamedArea"))}</b> ${muted(esc(r.state || ""))}`,
+        tf("osmMilitaryArea", { value: num(r.area_km2) }), muted(t("osmMilitaryCaveat"))].join("<br>");
+    }

codex
Матрица показывает важную особенность: многие американские `pipeline/sources/*` сохранены буквально для режима `--country us`, а казахстанский путь реализован отдельными `kz_*`-адаптерами. Поэтому в карте я различу «одноимённая копия сохранена» и «функциональный KZ-аналог»: иначе точное совпадение файла ошибочно выглядело бы как наличие поведения в казахстанской сборке. Отдельно уже обнаружен явный кандидат на «переписан»: `web/js/ui/pedia.js` : Альманах сильно сокращён и утратил часть эталонной детализации/фокус-ловушки без отдельного решения на это.
exec
/bin/zsh -lc "for f in pipeline/build/kz_*.py pipeline/build/bizlens.py pipeline/build/timeline.py pipeline/sources/kz_*.py pipeline/core/country.py pipeline/core/geo_validation.py pipeline/core/kz_regions.py pipeline/core/xlsx.py web/js/ext/advisors/views/kazakhstan.js web/js/ext/bizlens/index.js web/js/ext/geo/index.js web/js/ext/support/index.js web/js/ext/timeline/index.js web/js/geo.js web/js/i18n/en.js web/js/i18n/ru.js web/js/render/declutter.js; do printf '\\nFILE %s\\n' \""'$f"; sed -n '"'1,90p' \""'$f" | rg -n '"'"'^("""|//|/'"\\*|export |def |class |ID|TITLE|DESCRIPTION|@builder|SOURCE|class )' || true; done" in /Users/bagdatzhaxy/Desktop/Claude/projects/qaz-civ/.worktrees/w4
 succeeded in 304ms:

FILE pipeline/build/kz_citizens.py
1:"""Kazakhstan City View demographics with honest regional context."""
11:def build():
33:def check(web_dir: Path):

FILE pipeline/build/kz_disasters.py
1:"""Explicit unavailable Kazakhstan natural hazard variant."""
14:def build():
21:def check(web_dir: Path):

FILE pipeline/build/kz_districts.py
1:"""Kazakhstan city-district contract; BNS employment is regional, not city-level."""
11:def build():
22:def check(web_dir: Path):

FILE pipeline/build/kz_infrastructure.py
1:"""Kazakhstan roads and railways from the cached Geofabrik OSM PBF."""
31:def simplify(points, tolerance=TOLERANCE_KM):
46:def line_links(grid, points, owner, inside=None):
58:def select_rail(records, proj=None):

FILE pipeline/build/kz_phase4.py
1:"""Kazakhstan phase 4 outputs which can be built from the approved open sources.
7:"""
52:def _rank(value) -> int:
59:def _road_links(grid: HexGrid, proj: MapProjection, owner: list[int], features: list[dict]) -> list[list]:
84:def _rail_links(grid: HexGrid, proj: MapProjection, owner: list[int], features: list[dict]) -> list[list]:

FILE pipeline/build/kz_places.py
1:"""Project OSM settlement points into map coordinates for the optional label layer."""
17:def build():
46:def check(web_dir: Path) -> list[tuple[str, str]]:

FILE pipeline/build/kz_resources.py
1:"""Kazakhstan OSM resources and the public high voltage grid."""
37:def parse_power(value) -> float | None:
51:def parse_voltage(value) -> float | None:
63:def join_lines(lines):
82:def polygon_metrics(rings):

FILE pipeline/build/kz_scaffold.py
1:"""Kazakhstan social, regional and lens files.
6:"""
45:def _normal(value):
49:def _is_administrative_row(row, regional_names):
60:def _settlement_row(row):
66:def _display_name(row):
70:def _osm_names(row, projected_places, x, y):
77:def bns_city_populations(district_population):
87:def _deduplicate_cities(cities, max_km=35.0):

FILE pipeline/build/kz_specialization.py
1:"""Regional employment specialisation from the BNS activity workbook."""
11:def build():
42:def check(web_dir: Path):

FILE pipeline/build/kz_territorial.py
1:"""Public OSM military land use as a territorial control layer."""
19:def build():
62:def check(web_dir: Path):

FILE pipeline/build/kz_world.py
1:"""Kazakhstan world grid: ownership, water, relief, WorldCover and major rivers."""
67:def majority(values, centre=None):
73:def relief_class(mean, std, high=None):
87:def is_valley_floor(samples):

FILE pipeline/build/bizlens.py
1:"""Transparent business-location score; null whenever an input is unpublished."""
16:def _latest(rows, code, words):
21:def build():
40:def check(web_dir: Path):

FILE pipeline/build/timeline.py
1:"""Published, regional MacroRadar time series for the map time slider."""
19:def _pick(rows, words):
24:def build():
44:def check(web_dir: Path):

FILE pipeline/sources/kz_bns_age.py
1:"""BNS population by age group and region at the start of 2026."""
11:def age_workbook(path):
37:class KazakhstanBnsAge(Source):

FILE pipeline/sources/kz_bns_higher_education.py
1:"""BNS higher-education students by region, 2025/26 academic year."""
10:def higher_education_workbook(path):
26:class KazakhstanBnsHigherEducation(Source):

FILE pipeline/sources/kz_bns_housing.py
1:"""BNS housing-market prices for major cities, October 2026."""
10:def housing_workbook(path):
26:class KazakhstanBnsHousing(Source):

FILE pipeline/sources/kz_bns_labor.py
1:"""BNS regional labour market, third quarter 2026."""
10:def labor_workbook(path):
33:class KazakhstanBnsLabor(Source):

FILE pipeline/sources/kz_bns_migration.py
1:"""BNS interregional migration for 2025."""
10:def migration_workbook(path):
26:class KazakhstanBnsMigration(Source):

FILE pipeline/sources/kz_bns_wages.py
1:"""BNS regional wages, latest released quarter available for this phase."""
10:def wages_workbook(path):
24:class KazakhstanBnsWages(Source):

FILE pipeline/sources/kz_boundaries.py
1:"""Current Kazakhstan administrative boundaries, distributed as GeoJSON."""
28:def clean(value: str | None) -> str:
32:def russian_name(value: str | None) -> str:
37:class KazakhstanBoundaries(Source):

FILE pipeline/sources/kz_census2021.py
1:"""Open BNS population publications, read with the standard library only."""
48:def _norm(value):
52:def _integer(value):
59:def xlsx_sheet_names(path):
64:def population_workbook(path):
88:def district_population_csv(path):

FILE pipeline/sources/kz_emergency.py
1:"""Metadata probe for the Ministry of Emergency Situations hazard dataset."""
12:class KazakhstanEmergency(Source):

FILE pipeline/sources/kz_employment.py
1:"""BNS regional GRP and employment by activity publications."""
17:def _norm(s): return " ".join((s or "").casefold().replace("ё", "е").split())
18:def _number(v):
23:def _grp_number(v):
38:def employment_workbook(path):
89:class KazakhstanEmployment(Source):

FILE pipeline/sources/kz_etopo.py
1:"""ETOPO1 elevation and Caspian bathymetry over Kazakhstan."""
20:class KazakhstanEtopo(Source):

FILE pipeline/sources/kz_macroradar.py
1:"""Public MacroRadar catalog and selected regional series."""
14:class KazakhstanMacroRadar(Source):

FILE pipeline/sources/kz_natural_earth.py
1:"""Natural Earth physical geography around Kazakhstan."""
27:class KazakhstanNaturalEarth(Source):

FILE pipeline/sources/kz_osm_landuse.py
1:"""Public OSM extraction and military land use from the Geofabrik PBF."""
12:class KazakhstanOsmLanduse(Source):

FILE pipeline/sources/kz_osm_places.py
1:"""Kazakhstan settlements from Geofabrik's free OSM shapefile export.
6:"""
32:def _members(zf: zipfile.ZipFile, layer=LAYER) -> dict[str, str]:
43:def _dbf_rows(data: bytes, encoding: str = "utf-8"):
80:def _shp_points(data: bytes):

FILE pipeline/sources/kz_osm_power.py
1:"""Power plants, high voltage grid and substations from the Geofabrik OSM PBF.
6:"""
29:def _tags(keys, values, strings):
33:def _wanted(tags: dict, mode: str) -> bool:
40:def _primitive(message: bytes, strings: list[str], kind: str, mode: str):
75:def _dense_features(message: bytes, strings: list[str], mode: str):

FILE pipeline/sources/kz_support_map.py
1:"""Public support-map application provenance.
5:"""
11:class KazakhstanSupportMap(Source):

FILE pipeline/sources/kz_unesco.py
1:"""Kazakhstan's World Heritage List records from the UNESCO DataHub API."""
15:class KazakhstanUnesco(Source):

FILE pipeline/sources/kz_wikidata_cities.py
1:"""Dated population statements for Kazakhstan settlements from Wikidata.
7:"""
38:""".strip()
52:""".strip()
55:def _value(row: dict, key: str) -> str | None:
60:class KazakhstanWikidataCities(Source):

FILE pipeline/sources/kz_worldcover.py
1:"""ESA WorldCover 2021 rendered to a categorical RGB grid by the public Terrascope WMS."""
27:def decode_rgb_png(data: bytes) -> tuple[int, int, bytes]:
57:class KazakhstanWorldCover(Source):

FILE pipeline/core/country.py
1:"""Country parameters shared by sources, builders and command line entry points."""
9:class Country:
38:def get(country_id: str) -> Country:

FILE pipeline/core/geo_validation.py
1:"""Deterministic geographic regression checks for Kazakhstan water and rivers."""
47:def _segment_distance(point, a, b):
54:def validate_geography(world: dict, cities: list[dict], tolerance=0.10, river_km=10.0):

FILE pipeline/core/kz_regions.py
1:"""Kazakhstan's 20 first-level units and legacy MacroRadar aliases.
6:"""
40:def kato(value: str | None) -> str | None:
45:def short_region_name(name: str) -> str:

FILE pipeline/core/xlsx.py
1:"""Tiny dependency-free reader for the cell values of an XLSX workbook."""
11:def _parse(data: bytes) -> ET.Element:
23:def column_index(reference: str) -> int:
32:def workbook_rows(path: str | Path) -> dict[str, list[dict[int, str]]]:
71:def sheet_names(path: str | Path) -> list[str]:

FILE web/js/ext/advisors/views/kazakhstan.js
1:// Subject dashboards for Kazakhstan. Every advisor declares its own published fields.
17:export async function mount(ctx) {

FILE web/js/ext/bizlens/index.js
3:export async function install(app) {

FILE web/js/ext/geo/index.js
1:// Geographic reference layers: OSM settlement labels and a toggleable 1 degree graticule.

FILE web/js/ext/support/index.js
5:export function install(app) {

FILE web/js/ext/timeline/index.js
3:export async function install(app) {

FILE web/js/geo.js
1:// Spherical Albers equal-area projection, mirroring pipeline/core/geo.py.
2:// Inputs are longitude/latitude degrees; outputs are map km with y down.
3:export const EARTH_RADIUS_KM = 6371.0088;
5:export function makeProjection({ min_x, max_y, margin, lat1 = 29.5, lat2 = 45.5, lat0 = 37.5, lon0 = -96 }) {

FILE web/js/i18n/en.js
1:// English strings. Keep this object's keys in exact parity with RU in ru.js.
2:export const EN = Object.freeze({

FILE web/js/i18n/ru.js
3:// Русский словарь является исходным списком ключей для всех языков.
4:export const RU = Object.freeze({

FILE web/js/render/declutter.js
1:// Small, deterministic screen-space label declutterer shared by map labels.
2:// Callers keep their own drawing style and priority, but all use the same
3:// inclusive rectangle collision rule and a little breathing room.
5:export function rect(x, y, w, h, pad = 0) {
9:export function overlaps(a, b) {
13:export class LabelDeclutter {

exec
/bin/zsh -lc "rg -n 'growth|trade|disaster|health|cdc|park|visit|airport|port|military|citizen|district|timeline|biz' pipeline/build/kz_*.py pipeline/build/bizlens.py pipeline/build/timeline.py | sed -n '1,260p'
printf '\\nNEW FILE COUNT\\n'
comm -13 <(find upstream/usaciv/pipeline upstream/usaciv/web upstream/usaciv/tests -type f \\( -name '*.py' -o -name '*.js' \\) "'! -path '"'*/.venv/*' | sed 's#"'^upstream/usaciv/##'"' | sort) <(find pipeline web tests -type f \\( -name '*.py' -o -name '*.js' \\) "'! -path '"'*/.venv/*' | sort) | nl -ba" in /Users/bagdatzhaxy/Desktop/Claude/projects/qaz-civ/.worktrees/w4
 succeeded in 0ms:
pipeline/build/kz_disasters.py:3:from __future__ import annotations
pipeline/build/kz_disasters.py:5:import json
pipeline/build/kz_disasters.py:6:from pathlib import Path
pipeline/build/kz_disasters.py:8:from ..core.store import load_interim, write_web
pipeline/build/kz_disasters.py:11:PRODUCES = ["disasters.json"]
pipeline/build/kz_disasters.py:16:    write_web("disasters.json", {"version": 1, "country": "kz", "sources": ["kz_emergency"],
pipeline/build/kz_disasters.py:22:    path = Path(web_dir) / "disasters.json"
pipeline/build/kz_disasters.py:23:    if not path.exists(): return [("NOTE", "disasters.json не построен")]
pipeline/build/kz_disasters.py:26:        return [("FAIL", "disasters.json должен быть явным пустым вариантом с причиной")]
pipeline/build/kz_disasters.py:27:    return [("NOTE", f"disasters.json: {doc['reason']}")]
pipeline/build/kz_specialization.py:2:from __future__ import annotations
pipeline/build/kz_specialization.py:3:from pathlib import Path
pipeline/build/kz_specialization.py:4:import json
pipeline/build/kz_specialization.py:5:from ..core.store import load_interim_payload, write_web
pipeline/build/kz_specialization.py:6:from ..core.paths import WEB_DATA
pipeline/build/kz_phase4.py:5:commercially reusable release for resource capacities, airport traffic or port
pipeline/build/kz_phase4.py:9:from __future__ import annotations
pipeline/build/kz_phase4.py:11:import json
pipeline/build/kz_phase4.py:12:from collections import Counter, defaultdict
pipeline/build/kz_phase4.py:13:from pathlib import Path
pipeline/build/kz_phase4.py:15:from ..core.geo import MapProjection
pipeline/build/kz_phase4.py:16:from ..core.hexgrid import HexGrid
pipeline/build/kz_phase4.py:17:from ..core.store import load_interim, load_interim_payload, write_web
pipeline/build/kz_phase4.py:18:from .infrastructure import links_of, sample_cells
pipeline/build/kz_phase4.py:40:    "ports": "Нет данных: не найден свежий машиночитаемый грузооборот с подтверждённой открытой лицензией. "
pipeline/build/kz_phase4.py:42:    "airports": "Нет данных: Natural Earth и OurAirports публикуют координаты, но не пассажиропоток. "
pipeline/build/kz_phase4.py:144:            "vintage": {"roads": vintage, "rail": vintage, "ports": "Нет данных", "airports": "Нет пассажиропотока"},
pipeline/build/kz_phase4.py:146:            "rail_tiers": RAIL_TIERS, "hubs": {}, "roads": roads, "rail": rail, "ports": [], "airports": [],
pipeline/build/kz_phase4.py:159:    spaceports = []
pipeline/build/kz_phase4.py:160:    for site in source.get("airports") or []:
pipeline/build/kz_phase4.py:161:        if site.get("type") != "spaceport":
pipeline/build/kz_phase4.py:165:            spaceports.append((site, at))
pipeline/build/kz_phase4.py:167:    for rank, (site, at) in enumerate(sorted(spaceports, key=lambda pair: pair[0]["id"]), 1):
pipeline/build/kz_phase4.py:194:            "text": "Байконур включён как отдельное чудо по правилу проекта. Координата и тип spaceport взяты из Natural Earth v5.1.2.",
pipeline/build/kz_phase4.py:199:        "national": {"unesco_sites": len(unesco.get("records") or []), "national_park_visits": None},
pipeline/build/kz_phase4.py:203:            "national_parks": "нет данных: сопоставимая открытая посещаемость не найдена",
pipeline/build/kz_scaffold.py:8:import json
pipeline/build/kz_scaffold.py:9:import itertools
pipeline/build/kz_scaffold.py:10:import re
pipeline/build/kz_scaffold.py:11:from collections import Counter, defaultdict
pipeline/build/kz_scaffold.py:12:from pathlib import Path
pipeline/build/kz_scaffold.py:14:from ..core.store import load_interim, load_interim_payload, save_interim, write_web
pipeline/build/kz_scaffold.py:15:from ..core.kz_regions import BY_KATO, short_region_name
pipeline/build/kz_scaffold.py:16:from .states import label_anchor, land_shares
pipeline/build/kz_scaffold.py:17:from .kz_phase4 import build_phase4
pipeline/build/kz_scaffold.py:18:from ..core.hexgrid import HexGrid
pipeline/build/kz_scaffold.py:19:from ..core.geo import MapProjection
pipeline/build/kz_scaffold.py:20:from .cities import add_ranks, nearest_land
pipeline/build/kz_scaffold.py:21:from ..sources.kz_census2021 import DISTRICT_POPULATION_URL
pipeline/build/kz_scaffold.py:23:REQUIRES = ["_kz_world", "kz_boundaries", "kz_macroradar", "kz_support_map", "kz_wikidata_cities", "kz_osm_places", "kz_unesco",
pipeline/build/kz_scaffold.py:50:    """Reject regions and districts without relying on a new Wikidata fetch."""
pipeline/build/kz_scaffold.py:54:    # A regional or district KATO with all subordinate positions zero is an
pipeline/build/kz_scaffold.py:77:def bns_city_populations(district_population):
pipeline/build/kz_scaffold.py:80:    for row in district_population.get("districts", []):
pipeline/build/kz_scaffold.py:84:    return {"as_of": district_population.get("as_of"), "year": int(district_population["as_of"][:4]), "values": out}
pipeline/build/kz_scaffold.py:108:            "rent_burden": None, "gdp": None, "gdp_year": None, "growth": None, "growth_years": None}
pipeline/build/kz_scaffold.py:138:def match_district_population(counties, population):
pipeline/build/kz_scaffold.py:142:    for row in population["districts"]:
pipeline/build/kz_scaffold.py:155:            raise ValueError(f"district population name mismatch: {name!r}, {len(indices)} boundaries, {len(values)} rows")
pipeline/build/kz_scaffold.py:176:        raise ValueError(f"district population duplicate resolution has {len(solutions)} solutions")
pipeline/build/kz_scaffold.py:179:        raise ValueError(f"district population coverage: {len(assigned)} of {len(counties)}")
pipeline/build/kz_scaffold.py:373:        support, sup_sid, sup_date = metric(macro, code, "support.region_coverage")
pipeline/build/kz_scaffold.py:378:                     "support_coverage": round(support) if support is not None else None,
pipeline/build/kz_scaffold.py:386:                     "support": [sup_sid, sup_date], "migration": ["kz_bns_migration", migration["as_of"]],
pipeline/build/kz_scaffold.py:406:                                  bns_city_populations(census["district_population"]), osm_places)
pipeline/build/kz_scaffold.py:467:    district_population = match_district_population(bounds["counties"], census["district_population"])
pipeline/build/kz_scaffold.py:472:        population = district_population[county_index]
pipeline/build/kz_scaffold.py:477:                               "population": population, "population_as_of": census["district_population"]["as_of"],
pipeline/build/kz_scaffold.py:586:    # Transport is built separately from the OSM PBF by kz_infrastructure.
pipeline/build/kz_places.py:3:from __future__ import annotations
pipeline/build/kz_places.py:5:import json
pipeline/build/kz_places.py:6:from pathlib import Path
pipeline/build/kz_places.py:8:from ..core.geo import MapProjection, Shape, ShapeIndex
pipeline/build/kz_places.py:9:from ..core.hexgrid import HexGrid
pipeline/build/kz_places.py:10:from ..core.store import load_interim, load_interim_payload, write_web
pipeline/build/kz_infrastructure.py:3:from __future__ import annotations
pipeline/build/kz_infrastructure.py:5:import json
pipeline/build/kz_infrastructure.py:6:import math
pipeline/build/kz_infrastructure.py:7:from collections import defaultdict, deque
pipeline/build/kz_infrastructure.py:8:from pathlib import Path
pipeline/build/kz_infrastructure.py:10:from ..core.geo import MapProjection, Shape, ShapeIndex
pipeline/build/kz_infrastructure.py:11:from ..core.hexgrid import HexGrid
pipeline/build/kz_infrastructure.py:12:from ..core.paths import WEB_DATA
pipeline/build/kz_infrastructure.py:13:from ..core.store import load_interim, load_interim_payload, write_web
pipeline/build/kz_infrastructure.py:14:from . import infrastructure as common
pipeline/build/kz_infrastructure.py:26:    "ports": "Нет данных: опубликованный грузооборот портов будет добавлен отдельным источником.",
pipeline/build/kz_infrastructure.py:27:    "airports": "Нет данных: опубликованный пассажиропоток будет добавлен отдельным источником.",
pipeline/build/kz_infrastructure.py:158:def build_network(grid, proj, owner, transport, inside=None):
pipeline/build/kz_infrastructure.py:160:    selected = {"roads": transport["roads"], "rail": select_rail(transport["rail"], proj)}
pipeline/build/kz_infrastructure.py:187:# Stable OSM place ids from the cited Geofabrik export.  Astana is absent from
pipeline/build/kz_infrastructure.py:266:    network = build_network(grid, proj, world["owner"], source["transport"], inside)
pipeline/build/kz_infrastructure.py:269:    doc = {"version": 1, "country": "kz", "vintage": {"roads": source.get("vintage"), "rail": source.get("vintage"), "ports": "Нет данных", "airports": "Нет данных"},
pipeline/build/kz_infrastructure.py:271:           **network, "ports": [], "airports": [], "network_validation": {"max_gap_km": 5, "corridors": validation}}
pipeline/build/kz_infrastructure.py:273:    print(f"    OSM transport: {len(network['roads'])} road links, {len(network['rail'])} rail links")
pipeline/build/kz_districts.py:1:"""Kazakhstan city-district contract; BNS employment is regional, not city-level."""
pipeline/build/kz_districts.py:2:from __future__ import annotations
pipeline/build/kz_districts.py:3:import json
pipeline/build/kz_districts.py:4:from pathlib import Path
pipeline/build/kz_districts.py:5:from ..core.paths import WEB_DATA
pipeline/build/kz_districts.py:6:from ..core.store import load_interim_payload, write_web
pipeline/build/kz_districts.py:9:PRODUCES = ["districts.json"]
pipeline/build/kz_districts.py:15:    write_web("districts.json", {"version": 1, "country": "kz", "vintage": employment.get("vintage"),
pipeline/build/kz_districts.py:23:    p = Path(web_dir) / "districts.json"
pipeline/build/kz_districts.py:24:    if not p.exists(): return [("NOTE", "districts.json: не построен")]
pipeline/build/kz_districts.py:26:    except ValueError as exc: return [("FAIL", f"districts.json: неверный JSON ({exc})")]
pipeline/build/kz_districts.py:27:    if d.get("country") != "kz": return [("NOTE", "districts.json: не казахстанский файл")]
pipeline/build/kz_districts.py:29:        return [("FAIL", "districts.json: неверное региональное покрытие")]
pipeline/build/kz_districts.py:31:        return [("FAIL", "districts.json: региональная занятость выдана за городскую")]
pipeline/build/kz_districts.py:36:            return [("FAIL", "districts.json: неполный набор городских null строк")]
pipeline/build/kz_districts.py:37:    return [("PASS", "districts.json: специализация 20 регионов; городские строки оставлены null")]
pipeline/build/kz_citizens.py:2:from __future__ import annotations
pipeline/build/kz_citizens.py:3:import json
pipeline/build/kz_citizens.py:4:from pathlib import Path
pipeline/build/kz_citizens.py:5:from ..core.paths import WEB_DATA
pipeline/build/kz_citizens.py:6:from ..core.store import load_interim_payload, write_web
pipeline/build/kz_citizens.py:9:PRODUCES = ["citizens.json"]
pipeline/build/kz_citizens.py:23:    write_web("citizens.json", {
pipeline/build/kz_citizens.py:34:    p = Path(web_dir) / "citizens.json"
pipeline/build/kz_citizens.py:35:    if not p.exists(): return [("NOTE", "citizens.json: не построен")]
pipeline/build/kz_citizens.py:37:    except ValueError as exc: return [("FAIL", f"citizens.json: неверный JSON ({exc})")]
pipeline/build/kz_citizens.py:38:    if doc.get("country") != "kz": return [("NOTE", "citizens.json: не казахстанский файл")]
pipeline/build/kz_citizens.py:40:        return [("FAIL", "citizens.json: требуется региональное покрытие возраста")]
pipeline/build/kz_citizens.py:44:        return [("FAIL", "citizens.json: строки городов должны быть полными и null без городской выгрузки")]
pipeline/build/kz_citizens.py:47:        return [("FAIL", "citizens.json: возраст должен покрывать 20 регионов и четыре группы")]
pipeline/build/kz_citizens.py:48:    return [("PASS", f"citizens.json: возраст для 20 регионов; {len(ids)} городских строк оставлены null")]
pipeline/build/kz_territorial.py:1:"""Public OSM military land use as a territorial control layer."""
pipeline/build/kz_territorial.py:3:from __future__ import annotations
pipeline/build/kz_territorial.py:5:import json
pipeline/build/kz_territorial.py:6:from pathlib import Path
pipeline/build/kz_territorial.py:8:from ..core.geo import MapProjection, Shape
pipeline/build/kz_territorial.py:9:from ..core.hexgrid import HexGrid
pipeline/build/kz_territorial.py:10:from ..core.store import load_interim, load_interim_payload, write_web
pipeline/build/kz_territorial.py:11:from .kz_resources import inside_kz, join_lines, kz_shapes, locate, polygon_metrics
pipeline/build/kz_territorial.py:14:PRODUCES = ["military.json"]
pipeline/build/kz_territorial.py:28:        if feature["tags"].get("landuse") != "military": continue
pipeline/build/kz_territorial.py:52:    write_web("military.json", {"version": 1, "vintage": {"landuse": vintage}, "sources": ["kz_osm_landuse"],
pipeline/build/kz_territorial.py:53:        "rule": f"Публичные контуры OSM landuse=military площадью не менее {MIN_AREA_KM2:g} км².",
pipeline/build/kz_territorial.py:63:    path = Path(web_dir) / "military.json"
pipeline/build/kz_territorial.py:64:    if not path.exists(): return [("NOTE", "military.json не построен")]
pipeline/build/kz_territorial.py:69:    return [("FAIL", f"неверные территории: {bad[:5]}")] if bad else [("PASS", f"military.json: {len(doc.get('installations', []))} публичных контуров OSM")]
pipeline/build/kz_resources.py:3:from __future__ import annotations
pipeline/build/kz_resources.py:5:import json
pipeline/build/kz_resources.py:6:import math
pipeline/build/kz_resources.py:7:import re
pipeline/build/kz_resources.py:8:from collections import defaultdict
pipeline/build/kz_resources.py:9:from pathlib import Path
pipeline/build/kz_resources.py:11:from ..core.geo import MapProjection, Shape
pipeline/build/kz_resources.py:12:from ..core.hexgrid import HexGrid
pipeline/build/kz_resources.py:13:from ..core.store import load_interim, load_interim_payload, write_web
pipeline/build/kz_resources.py:189:        if tags.get("landuse") == "military": continue
pipeline/build/timeline.py:2:from __future__ import annotations
pipeline/build/timeline.py:4:import json
pipeline/build/timeline.py:5:from pathlib import Path
pipeline/build/timeline.py:7:from ..core.store import load_interim, write_web
pipeline/build/timeline.py:10:PRODUCES = ["timeline.json"]
pipeline/build/timeline.py:40:    write_web("timeline.json", {"version": 1, "vintage": "MacroRadar: опубликованные наблюдения с 2020 года",
pipeline/build/timeline.py:45:    path = Path(web_dir) / "timeline.json"
pipeline/build/timeline.py:46:    if not path.exists(): return [("NOTE", "timeline.json не построен")]
pipeline/build/timeline.py:48:    except Exception as exc: return [("FAIL", f"timeline.json: {exc}")]
pipeline/build/timeline.py:51:        return [("FAIL", "timeline.json: нужны salary, housing и unemployment")]
pipeline/build/timeline.py:53:    return [("FAIL", f"timeline.json: неверные метрики {bad}")] if bad else [("PASS", f"timeline.json: {len(metrics)} метрики")]
pipeline/build/bizlens.py:2:from __future__ import annotations
pipeline/build/bizlens.py:4:import json
pipeline/build/bizlens.py:5:from pathlib import Path
pipeline/build/bizlens.py:7:from ..core.store import load_interim, write_web
pipeline/build/bizlens.py:8:from ..core.kz_regions import BY_KATO
pipeline/build/bizlens.py:11:PRODUCES = ["bizlens.json"]
pipeline/build/bizlens.py:13:WEIGHTS = {"salary": 0.25, "rent": 0.20, "unemployment": 0.20, "support": 0.20, "budget_revenue": 0.15}
pipeline/build/bizlens.py:27:                  "support": _latest(rows, code, ("support.region_coverage",)),
pipeline/build/bizlens.py:33:    write_web("bizlens.json", {"version": 1, "vintage": "MacroRadar: последние опубликованные региональные наблюдения",
pipeline/build/bizlens.py:34:                                "sources": ["kz_macroradar", "kz_support_map"], "label": "Где открывать бизнес",
pipeline/build/bizlens.py:41:    path = Path(web_dir) / "bizlens.json"
pipeline/build/bizlens.py:42:    if not path.exists(): return [("NOTE", "bizlens.json не построен")]
pipeline/build/bizlens.py:44:    except Exception as exc: return [("FAIL", f"bizlens.json: {exc}")]
pipeline/build/bizlens.py:46:    if not isinstance(regions, dict) or set(regions) != set(BY_KATO): return [("FAIL", "bizlens.json: нужны 20 регионов КАТО")]
pipeline/build/bizlens.py:47:    if doc.get("disclaimer") != "Это не рекомендация.": return [("FAIL", "bizlens.json: нет оговорки")]
pipeline/build/bizlens.py:48:    return [("PASS", "bizlens.json: формула и оговорка опубликованы")]
pipeline/build/kz_world.py:3:from __future__ import annotations
pipeline/build/kz_world.py:5:import math
pipeline/build/kz_world.py:6:from collections import Counter
pipeline/build/kz_world.py:8:from ..core.country import get
pipeline/build/kz_world.py:9:from ..core.geo import MapProjection, Shape, ShapeIndex
pipeline/build/kz_world.py:10:from ..core.hexgrid import HexGrid
pipeline/build/kz_world.py:11:from ..core.store import load_interim, save_interim, write_web
pipeline/build/kz_world.py:12:from ..core.kz_regions import short_region_name
pipeline/build/kz_world.py:404:    import json
pipeline/build/kz_world.py:405:    from ..core.geo_validation import validate_geography

NEW FILE COUNT
     1	pipeline/build/bizlens.py
     2	pipeline/build/kz_citizens.py
     3	pipeline/build/kz_disasters.py
     4	pipeline/build/kz_districts.py
     5	pipeline/build/kz_infrastructure.py
     6	pipeline/build/kz_phase4.py
     7	pipeline/build/kz_places.py
     8	pipeline/build/kz_resources.py
     9	pipeline/build/kz_scaffold.py
    10	pipeline/build/kz_specialization.py
    11	pipeline/build/kz_territorial.py
    12	pipeline/build/kz_world.py
    13	pipeline/build/timeline.py
    14	pipeline/core/country.py
    15	pipeline/core/geo_validation.py
    16	pipeline/core/kz_regions.py
    17	pipeline/core/xlsx.py
    18	pipeline/sources/_kz_bns_common.py
    19	pipeline/sources/kz_bns_age.py
    20	pipeline/sources/kz_bns_higher_education.py
    21	pipeline/sources/kz_bns_housing.py
    22	pipeline/sources/kz_bns_labor.py
    23	pipeline/sources/kz_bns_migration.py
    24	pipeline/sources/kz_bns_wages.py
    25	pipeline/sources/kz_boundaries.py
    26	pipeline/sources/kz_census2021.py
    27	pipeline/sources/kz_emergency.py
    28	pipeline/sources/kz_employment.py
    29	pipeline/sources/kz_etopo.py
    30	pipeline/sources/kz_macroradar.py
    31	pipeline/sources/kz_natural_earth.py
    32	pipeline/sources/kz_osm_landuse.py
    33	pipeline/sources/kz_osm_places.py
    34	pipeline/sources/kz_osm_power.py
    35	pipeline/sources/kz_support_map.py
    36	pipeline/sources/kz_unesco.py
    37	pipeline/sources/kz_wikidata_cities.py
    38	pipeline/sources/kz_worldcover.py
    39	tests/test_geo_validation.py
    40	tests/test_kazakhstan.py
    41	tests/test_kz_bns_mechanics.py
    42	tests/test_kz_cities.py
    43	tests/test_kz_infrastructure.py
    44	tests/test_kz_osm_places.py
    45	tests/test_kz_phase4.py
    46	tests/test_kz_phase5.py
    47	tests/test_kz_regions.py
    48	tests/test_kz_resources.py
    49	tests/test_labels.py
    50	tests/test_layer_infrastructure.py
    51	tests/test_phase6.py
    52	tests/test_ui_acceptance.py
    53	web/js/ext/advisors/views/kazakhstan.js
    54	web/js/ext/bizlens/index.js
    55	web/js/ext/geo/index.js
    56	web/js/ext/support/index.js
    57	web/js/ext/timeline/index.js
    58	web/js/geo.js
    59	web/js/i18n/en.js
    60	web/js/i18n/ru.js
    61	web/js/render/declutter.js

codex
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
| `kz_wikidata_cities.py` | да | Dated/source-qualified population statements |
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
tokens used
108,252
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
| `kz_wikidata_cities.py` | да | Dated/source-qualified population statements |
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
