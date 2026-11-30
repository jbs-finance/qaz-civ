# Data contracts: Kazakhstan output

The Python pipeline and browser agree on generated web/data files. Coordinates are Albers equal area map kilometres, top left origin and y downward. Hex arrays use row * cols + col in a pointy top odd r grid. null means unknown, unavailable or inapplicable: never write zero for it.

## Pipeline and provenance

Sources use only the Python standard library and declare SourceInfo. Cached downloads record URL, retrieval time, SHA 256 and bytes. Builders declare REQUIRES, PRODUCES and build(); the flow is source to interim to builder to web/data. catalog writes sources.json; checks report PASS, NOTE, WARN or FAIL. Missing optional output is a NOTE.

sources.json is a list of id, title, publisher, homepage, license, description, used_for, vintage and files. Every file is file, url, retrieved, sha256 and bytes. The Almanac renders each file's URL, retrieval date, SHA 256 and size, then source rules and caveats.

## Core files

world.json v2 has grid, projection, dimensions, per cell owner, county, elev, elev_max, water, relief, cover, pct, and tables, states, counties, rivers, lakes, validation. owner >= 0 indexes a region; -1 is water and -2 foreign land. The 20 states are Kazakhstan's 17 regions and three republican cities. Compatibility fields fips, abbr, geoid mean two digit KATO prefix, KZ prefix, and administrative feature id.

cities.json is population descending dated settlement data: true x, y, containing land cell, population, date, source, yield and economic fields, growth, ranks and peers. They are settlements, not metros. Missing comparable Kazakhstan fields are null; a city coordinate is never moved to a cell.

states.json follows world.states order and contains identifiers, population, available MacroRadar measures, yields, jobs, ranks, land and label. GRP uses million_kzt, never usd. nation.json has vintage, year, nation, yields, industries. lenses.json has groups and per hex values or null, metadata, source and optional caveat. Categorical lenses use integer category indices.

resources.json is core eager data with types, items, summary, coverage. In this release types and items are empty; summary and coverage explain why. Empty arrays do not claim zero sites. An alternative unavailable schema may set available false with reason, sources, types and items; readers must show the reason and treat every absent value as null.

## Eager map files

infrastructure.json has version, vintage, source ids, rules, road and rail classes, roads, rail, ports, airports and hubs. Roads and rail are Natural Earth cartography. Ports and airports remain empty until open licensed traffic statistics exist.

wonders.json has version, vintage, sources, published rules, coverage, national, wonders. Each wonder has rule, rank, true coordinates, cell, state, metrics and source. UNESCO attribution and CC BY SA terms remain with the output.

places.json is eager close zoom support only: version, vintage, source ids and OSM places with true coordinates, cell, type and optional population. It is not a city metrics dataset.

## Lazy data and explicit absence

specialization.json has version, country kz, vintage, period, sources, available, catalog, rule, national, states and cities. Regional LQ uses regional and national OKED employment shares. City rows are null because the available export is regional.

citizens.json and districts.json are lazy. They always contain version, country, sources, available, reason, maps keyed by city id, and their other documented metadata. With available false, every city value is null. This is a deliberate visible empty state, not a failed load. counties.json is lazy and absent fields are null.

Kazakhstan has no trade.json, military.json or disasters.json. The map menu shows disabled items with translated reason: no publishable interregional flow dataset, military objects excluded from the public map, and no comparable district disaster dataset.

## Browser API, language and URL

Core data (world, cities, states, nation, lenses, resources, sources) loads before start. infrastructure, wonders, places load eagerly after first frame. citizens, districts, specialization, counties load when needed. app.loadData(name) caches a promise and resolves missing optional data as null.

UI strings come only from web/js/i18n/ru.js and en.js; their keys are identical. #lang=ru or #lang=en selects language; Russian is default.

app.ui.addMapToggle accepts id, label, icon, get, set, title, default and disabled. A disabled item is visible but cannot change state or enter the layers hash. app.ui.mapToggles() returns disabled.

#at=x,y,z uses map kilometres and relative log2 zoom. z must be finite and greater than or equal to zero: negative zoom is ignored. Other core keys are lens, city, state, layers, lang.

## Validation

pipeline check validates shapes, source ids, cell ranges and null rules, then reports coverage. A contract change requires this document, a builder check and a test.
