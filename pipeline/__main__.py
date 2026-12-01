"""Command line:  uv run python -m pipeline <command> [names...]

  fetch   [source ...]   download raw files (cached; --force to re-download)
  process [source ...]   raw → data/interim/<source>.json
  build   [builder ...]  interim → web/data/*.json, in dependency order. Up-to-date
                         builders are skipped (--force rebuilds); --deps also runs
                         the upstream builders of the named ones
  check                  validate web/data/*.json and print a data-quality report
  all                    fetch + process + build everything, then check
  list                   show sources and builders
  serve                  serve web/ on http://127.0.0.1:8765
  package                build usaciv.zip: the site to upload, with the source code inside
                         as usaciv-source.zip

--offline: never touch the network. core.fetch.OFFLINE is set, so download() of a
cached file is a no-op and of a missing one (or any url_exists()) raises OfflineError,
and sources skip their discovery requests ("is there a newer year?") and use their
newest cached release instead. 'fetch' then only checks that every needed raw file
is cached, listing the sources that are incomplete, so 'all --offline' fails
before processing anything when a file is missing. (--force can't be combined.)
"""

from __future__ import annotations

import argparse
import ast
import functools
import http.server
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from types import ModuleType

from .build import BUILDERS
from .core import fetch
from .core.paths import INTERIM, WEB, WEB_DATA
from .core.store import save_interim
from .sources import BY_ID, SOURCES


@dataclass(frozen=True)
class CountryPipeline:
    """The explicit source and builder boundary for one country build."""

    sources: tuple[str, ...]
    builders: tuple[str, ...]


COUNTRY_PIPELINES = {
    "kz": CountryPipeline(
        sources=(
            "kz_boundaries", "kz_etopo", "kz_natural_earth", "kz_worldcover", "kz_bns_taldau",
            "kz_support_map", "kz_wikidata_cities", "kz_unesco", "kz_census2021", "kz_employment",
            "kz_bns_settlement_population",
            "kz_osm_places", "kz_bns_migration", "kz_bns_labor", "kz_bns_wages", "kz_bns_housing",
            "kz_bns_higher_education", "kz_bns_age", "kz_census2021_religion", "kz_osm_power",
            "kz_bns_livestock", "kz_osm_landuse", "kz_disasters",
        ),
        builders=(
            "kz_world", "kz_scaffold", "kz_places", "kz_citizens", "kz_specialization", "kz_districts",
            "kz_infrastructure", "kz_resources", "kz_territorial", "kz_disasters", "timeline", "bizlens",
            "catalog",
        ),
    ),
    "us": CountryPipeline(
        sources=(
            "acs_1yr", "acs_5yr", "bea_gdp", "bls_qcew", "cbsa_delineation", "cdc_places",
            "census_boundaries", "census_gazetteer", "dmdc_personnel", "eia_860m", "eia_coal",
            "eia_shale_plays", "etopo", "faa_airports", "faf5", "fema_declarations", "herd", "ipeds",
            "mirta", "msha_mines", "natural_earth", "natural_earth_roads", "nhl_landmarks", "nlcd",
            "noaa_billions", "nps_boundaries", "nps_visits", "oldcc_spending", "pep_population",
            "usace_ports", "usrc_2020",
        ),
        builders=(
            "world", "cities", "citizens", "counties", "disasters", "districts", "infrastructure",
            "resources", "states", "lenses", "military", "trade", "wonders", "catalog",
        ),
    ),
}


def country_registries(country_id: str) -> tuple[dict, dict]:
    """Return discovered registries restricted to the country's explicit plan.

    Discovery still supplies modules and dependency ordering.  The explicit plan
    prevents a Kazakhstan command from accidentally selecting a US adapter (or
    vice versa) merely because its module happens to be importable.
    """

    plan = COUNTRY_PIPELINES[country_id]
    missing_sources = [name for name in plan.sources if name not in BY_ID]
    missing_builders = [name for name in plan.builders if name not in BUILDERS]
    declared_sources = {name for item in COUNTRY_PIPELINES.values() for name in item.sources}
    # Keep the small injected registries used by embedders and unit tests usable.
    # A partially discovered real registry still fails loudly below.
    custom_sources = bool(BY_ID) and set(BY_ID).isdisjoint(declared_sources)
    if custom_sources:
        missing_sources = []
    if missing_sources or missing_builders:
        details = []
        if missing_sources:
            details.append(f"sources: {', '.join(missing_sources)}")
        if missing_builders:
            details.append(f"builders: {', '.join(missing_builders)}")
        raise RuntimeError(f"{country_id} pipeline registry has missing entries ({'; '.join(details)})")
    source_ids = set(BY_ID) if custom_sources else set(plan.sources)
    builder_ids = set(plan.builders)
    return ({name: BY_ID[name] for name in BY_ID if name in source_ids},
            {name: BUILDERS[name] for name in BUILDERS if name in builder_ids})


def _pick(names, registry, kind):
    if not names:
        return list(registry)
    unknown = [n for n in names if n not in registry]
    if unknown:
        sys.exit(f"unknown {kind}: {', '.join(unknown)}  (try: list)")
    return names


def cmd_fetch(names, force=False, sources=None):
    sources = BY_ID if sources is None else sources
    if fetch.OFFLINE and force:
        sys.exit("--force re-downloads, which --offline forbids")
    missing = []
    for sid in _pick(names, sources, "source"):
        print(f"[fetch] {sid}{' (--offline: checking the cache)' if fetch.OFFLINE else ''}")
        if not fetch.OFFLINE:
            sources[sid].fetch(force=force)
            continue
        try:
            sources[sid].fetch()
        except (fetch.OfflineError, FileNotFoundError) as exc:
            print(f"    ! {exc}")
            missing.append(sid)
    if missing:
        sys.exit(f"--offline: raw files missing for {', '.join(missing)} (run fetch without --offline)")


def cmd_process(names, sources=None):
    sources = BY_ID if sources is None else sources
    for sid in _pick(names, sources, "source"):
        t = time.time()
        print(f"[process] {sid}")
        data = sources[sid].process()
        # save_interim moves "_files" (raw files used) into the payload for the catalog.
        save_interim(sid, data, vintage=data.pop("vintage", None))
        print(f"    done in {time.time() - t:.1f}s")


# ---------------------------------------------------------------- build planning


def output_path(name: str) -> Path:
    """Where a REQUIRES/PRODUCES name lives: "_x" and sources → data/interim, "x.json" → web/data."""
    if name.startswith("_") or not name.endswith(".json"):
        return INTERIM / f"{name}.json"
    return WEB_DATA / name


def select_builders(names, builders: dict[str, ModuleType], with_deps: bool = False) -> list[str]:
    """Builder names to run, in the registry's dependency order.

    No names → all of them. With `with_deps`, upstream producers of the named
    builders' REQUIRES are added transitively.
    """
    chosen = set(_pick(names, builders, "builder"))
    if with_deps:
        producer = {out: n for n, m in builders.items() for out in m.PRODUCES}
        todo = list(chosen)
        while todo:
            for req in getattr(builders[todo.pop()], "REQUIRES", []):
                up = producer.get(req)
                if up and up not in chosen:
                    chosen.add(up)
                    todo.append(up)
    return [n for n in builders if n in chosen]


def helper_files(module_file: Path, seen: set[Path] | None = None) -> set[Path]:
    """The module file plus sibling modules it imports relatively (e.g. build/yields.py), transitively."""
    module_file = Path(module_file)
    seen = set() if seen is None else seen
    if module_file in seen or not module_file.exists():
        return seen
    seen.add(module_file)
    for node in ast.walk(ast.parse(module_file.read_text())):
        if isinstance(node, ast.ImportFrom) and node.level == 1:
            names = [node.module] if node.module else [a.name for a in node.names]
            for n in names:
                helper_files(module_file.parent / f"{n.split('.')[0]}.py", seen)
    return seen


def is_stale(mod: ModuleType) -> bool:
    """True unless every PRODUCES output exists and is newer than all REQUIRES interims and the code."""
    outs = [output_path(p) for p in mod.PRODUCES]
    if not outs or not all(p.exists() for p in outs):
        return True
    inputs = [output_path(r) for r in getattr(mod, "REQUIRES", [])]
    if not all(p.exists() for p in inputs):
        return True  # let build() fail with its own clear message
    inputs += helper_files(Path(mod.__file__))
    return max((p.stat().st_mtime for p in inputs), default=0) >= min(p.stat().st_mtime for p in outs)


def cmd_build(names, force=False, with_deps=False, builders=None, *, country_id=None, source_ids=None):
    builders = BUILDERS if builders is None else builders
    for name in select_builders(names, builders, with_deps):
        mod = builders[name]
        if not (force or getattr(mod, "RUN_LAST", False) or is_stale(mod)):
            print(f"[build] {name}: up to date (--force to rebuild)")
            continue
        t = time.time()
        print(f"[build] {name}")
        if name == "catalog" and country_id is not None:
            mod.build(country_id=country_id, source_ids=source_ids)
        else:
            mod.build()
        print(f"    done in {time.time() - t:.1f}s")


def cmd_check(country_id=None) -> int:
    from . import check

    return check.main(country_id=country_id)


def cmd_list(sources=None, builders=None):
    sources = {s.id: s for s in SOURCES} if sources is None else sources
    builders = BUILDERS if builders is None else builders
    print("sources:")
    for s in sources.values():
        print(f"  {s.id:20} {s.info.title}")
    print("builders (in order):")
    for name, mod in builders.items():
        print(f"  {name:20} needs {', '.join(mod.REQUIRES) or '-'}")


def cmd_serve(port=8765):
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(WEB))
    with http.server.ThreadingHTTPServer(("127.0.0.1", port), handler) as srv:
        print(f"serving web/ at http://127.0.0.1:{port}")
        srv.serve_forever()


def main(argv=None):
    p = argparse.ArgumentParser(prog="pipeline", description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    p.add_argument("command", choices=["fetch", "process", "build", "check", "all", "list", "serve", "package"])
    p.add_argument("names", nargs="*")
    p.add_argument("--force", action="store_true", help="fetch: re-download even if cached; build: rebuild even if up to date")
    p.add_argument("--deps", action="store_true", help="build: also run upstream builders of the named ones")
    p.add_argument("--offline", action="store_true", help="use cached downloads only; never touch the network")
    p.add_argument("--port", type=int, default=8765)
    p.add_argument("--country", choices=["kz", "us"], default="kz", help="country pipeline to run (default: kz)")
    a = p.parse_args(argv)
    sources, builders = country_registries(a.country)
    default_sources = list(sources)
    default_builders = list(builders)
    source_names = a.names or default_sources
    builder_names = a.names or default_builders
    fetch.OFFLINE = a.offline
    if a.command == "fetch":
        cmd_fetch(source_names, a.force, sources)
    elif a.command == "process":
        cmd_process(source_names, sources)
    elif a.command == "build":
        cmd_build(builder_names, a.force, a.deps, builders, country_id=a.country, source_ids=default_sources)
    elif a.command == "check":
        sys.exit(cmd_check(a.country))
    elif a.command == "all":
        cmd_fetch(default_sources, a.force, sources)
        cmd_process(default_sources, sources)
        cmd_build(default_builders, a.force, builders=builders, country_id=a.country, source_ids=default_sources)
        if cmd_check(a.country):  # WARNs are reported but don't fail the run; FAILs do
            sys.exit(1)
    elif a.command == "list":
        cmd_list(sources, builders)
    elif a.command == "serve":
        cmd_serve(a.port)
    elif a.command == "package":
        from .package import cmd_package

        cmd_package()


if __name__ == "__main__":
    main()
