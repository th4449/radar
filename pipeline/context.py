"""Context for the maps and pages, rebuilt from the newest stored copies of their sources.

    power_plants  EIA's generator inventory: Texas and Michigan plants, operating and planned.
    drought       the Drought Monitor's newest week for each state's counties.
    existing_data_centers
                  data centers that stand today in Texas, Virginia and Michigan, from the IM3
                  atlas: a point for each and the outline of each building and campus.
    transmission_lines
                  the atlas's transmission lines over the radar's states, from OpenStreetMap.
    water_service_areas
                  the atlas's water service areas over the radar's states, from the U.S.
                  Geological Survey.
    tax_breaks    Texas JETI applications, each with its documents, its county and, once signed,
                  the terms in the current agreements table.

Each set lists the stored copies it was built from with their address, retrieval time and
hash, so every figure on the site leads back to a document. Like the study's figures, the sets
hold no decision a person made, so each run rebuilds them. A copy that cannot be read leaves
the set as it was and says why. See tests/db/test_context_sets.py for who may read them.
"""

from __future__ import annotations

import csv
import datetime as dt
import hashlib
import json
import re
from functools import lru_cache

import psycopg
import yaml
from psycopg.types.json import Jsonb

from collectors.base import ArchiveStore, LayoutChanged
from collectors.tx import comptroller_jeti as jeti
from collectors.tx import ethics_lobby, franchise_taxpayers, puc_interchange
from collectors.us import drought_monitor, eia_power_plants
from collectors.us import im3_atlas_tiles as tiles
from collectors.us import im3_data_center_atlas as im3
from pipeline.config import CONFIG_DIR
from pipeline.counties import CountyIndex
from pipeline.districts import county_by_number, district_home
from pipeline.entities import classify_party, match_key


def _newest(conn: psycopg.Connection, slug: str, url_like: str) -> list[tuple]:
    """(id, url, storage_path, retrieved_at, sha256, raw_meta) of the newest copy per URL."""
    return conn.execute(
        """select distinct on (d.url) d.id, d.url, d.storage_path, d.retrieved_at, d.sha256,
                  d.raw_meta
             from public.documents d join public.sources s on s.id = d.source_id
            where s.slug = %s and d.url like %s
            order by d.url, d.retrieved_at desc, d.id desc""",
        [slug, url_like],
    ).fetchall()


def _source(row: tuple, **extra) -> dict:
    document_id, url, _path, retrieved_at, sha256, _meta = row
    return {
        "document_id": document_id,
        "url": url,
        "retrieved_at": retrieved_at.isoformat(),
        "sha256": sha256,
        **extra,
    }


def power_plants(conn: psycopg.Connection, store: ArchiveStore) -> dict | None:
    rows = _newest(conn, eia_power_plants.EiaPowerPlants.source_id, "%.xlsx")
    if not rows:
        return None
    row = max(rows, key=lambda r: (r[3], r[0]))  # the newest month stored, whatever its name
    kept = json.loads(store.get(row[2]))
    meta = row[5] or {}
    return {
        "data_month": kept["data_month"],
        "credit": f"Source: U.S. Energy Information Administration, Form EIA-860M "
        f"({kept['data_month']}).",
        "plants": kept["plants"],
        "sources": [_source(row, original_sha256=meta.get("original_sha256"))],
    }


def drought(conn: psycopg.Connection, store: ArchiveStore) -> dict | None:
    by_state: dict[str, tuple] = {}
    for row in _newest(conn, drought_monitor.DroughtMonitor.source_id, f"{drought_monitor.BASE}%"):
        state = row[1].split("aoi=", 1)[1][:2]
        if state not in by_state or (row[3], row[0]) > (by_state[state][3], by_state[state][0]):
            by_state[state] = row
    if not by_state:
        return None
    states, sources = {}, []
    for state, row in sorted(by_state.items()):
        kept = drought_monitor.parse(store.get(row[2]), state)
        states[state] = {k: kept[k] for k in ("map_date", "valid_start", "valid_end")}
        states[state]["counties"] = [
            {**c, "worst": drought_monitor.worst_class(c)} for c in kept["counties"]
        ]
        sources.append(_source(row))
    return {"credit": "Data courtesy of NDMC.", "states": states, "sources": sources}


def _built_id(state: str, kind: str, lon: float, lat: float) -> str:
    """An address for one data center, from its kind and its place."""
    digest = hashlib.sha256(f"{kind}|{lon:.5f}|{lat:.5f}".encode()).hexdigest()[:10]
    return f"{state.lower()}-{digest}"


def _box(coordinates: object) -> tuple[float, float, float, float]:
    xs: list[float] = []
    ys: list[float] = []

    def walk(part: object) -> None:
        if isinstance(part, list) and part and isinstance(part[0], (int, float)):
            xs.append(part[0])
            ys.append(part[1])
        elif isinstance(part, list):
            for inner in part:
                walk(inner)

    walk(coordinates)
    if not xs:
        raise LayoutChanged("an outline has no coordinates")
    return min(xs), min(ys), max(xs), max(ys)


def _address(places: list[dict], outlines: list[dict]) -> None:
    """Give every data center an address, in place.

    The atlas gives none. A point's address comes from its kind and its place. An outline takes
    the address of its own point: the one of the same kind, name and operator that lies inside
    the outline's box. A campus the atlas holds only as an outline gets one from the middle of
    its box. A data center a mapper moves gets a new address. See the atlas source note.

    The atlas lists a campus that crosses a county line once for each county, with the same
    outline. Those rows are one data center and share one address. Two outlines at one place
    that differ in anything but the county stop the build.
    """
    seen: set[str] = set()
    for p in places:
        p["id"] = _built_id(p["state"], p["kind"], p["lon"], p["lat"])
        if p["id"] in seen:
            raise LayoutChanged(f"two data centers share a kind and a place: {p['id']}")
        seen.add(p["id"])
    taken: set[int] = set()
    alone: dict[str, dict] = {}
    for o in outlines:
        x0, y0, x1, y1 = _box(o["coordinates"])
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        own = [
            i
            for i, p in enumerate(places)
            if i not in taken
            and (p["state"], p["kind"], p["name"], p["operator"])
            == (o["state"], o["kind"], o["name"], o["operator"])
            and x0 <= p["lon"] <= x1
            and y0 <= p["lat"] <= y1
        ]
        if own:
            best = min(
                own, key=lambda i: (places[i]["lon"] - cx) ** 2 + (places[i]["lat"] - cy) ** 2
            )
            taken.add(best)
            o["id"] = places[best]["id"]
            continue
        o["id"] = _built_id(o["state"], f"{o['kind']}-outline", cx, cy)
        first = alone.get(o["id"])
        if first is not None and all(
            first[k] == o[k] for k in ("state", "kind", "name", "operator", "coordinates")
        ):
            continue
        if o["id"] in seen:
            raise LayoutChanged(f"two outlines share a kind and a place: {o['id']}")
        seen.add(o["id"])
        alone[o["id"]] = o


def existing_data_centers(conn: psycopg.Connection, store: ArchiveStore) -> dict | None:
    """The atlas's points, and its outlines where a copy of them is stored.

    The rows are OpenStreetMap's under the Open Database License. The set says so, so every
    page that draws them can.
    """
    slug = im3.Im3DataCenterAtlas.source_id
    points = _newest(conn, slug, im3.CENTROIDS)
    if not points:
        return None
    sources = []
    kept: dict[str, list] = {"places": [], "outlines": []}
    for key, rows in (("places", points), ("outlines", _newest(conn, slug, im3.FOOTPRINTS))):
        if not rows:
            continue
        row = rows[0]
        kept[key] = json.loads(store.get(row[2]))[key]
        meta = row[5] or {}
        sources.append(
            _source(
                row,
                original_sha256=meta.get("original_sha256"),
                file_last_modified=meta.get("file_last_modified"),
            )
        )
    _address(kept["places"], kept["outlines"])
    return {
        "credit": im3.CREDIT,
        "license": im3.LICENSE,
        "license_url": im3.LICENSE_URL,
        "atlas": im3.SITE,
        **kept,
        "sources": sources,
    }


def _tile_set(conn: psycopg.Connection, store: ArchiveStore, source, kept: str, row_of):
    """One of the atlas's tile sets as a set of the site's, a state at a time.

    Each state's rows are read from the newest stored copy of every tile that touches it. A
    tile the atlas does not serve has no copy and adds nothing. A state that comes out empty
    stops the build: the tiles are there and something in them has changed.
    """
    rows = _newest(conn, source.source_id, f"{tiles.SITE}tiles/{source.layer}/%")
    by_tile = {tiles.tile_of(row[1]): row for row in rows if tiles.tile_of(row[1])}
    if not by_tile:
        return None
    states: dict[str, dict] = {}
    used: dict[tuple[int, int], tuple] = {}
    for state, wanted in tiles.TILES.items():
        found: list = []
        for tile in wanted:
            if (row := by_tile.get(tile)) is None:
                continue
            found += [row_of(item) for item in source().read(store.get(row[2]), *tile)]
            used[tile] = row
        if not found:
            raise LayoutChanged(f"the stored tiles hold no {kept} in {state}")
        states[state] = found
    sources = [
        _source(row, file_last_modified=(row[5] or {}).get("file_last_modified"))
        for _tile, row in sorted(used.items())
    ]
    return states, sources


def _tile_payload(source, states: dict, sources: list[dict], **more) -> dict:
    return {
        "credit": source.credit,
        "atlas": tiles.SITE,
        "zoom": tiles.ZOOM,
        "grid": tiles.GRID,
        **more,
        "states": states,
        "sources": sources,
    }


def transmission_lines(conn: psycopg.Connection, store: ArchiveStore) -> dict | None:
    """Each line as its voltage in volts, 0 where the map gives none, and its packed path.

    The lines are OpenStreetMap's under the Open Database License. The set says so, so every
    page that draws them can.
    """
    built = _tile_set(
        conn, store, tiles.Im3TransmissionLines, "transmission line",
        lambda line: [line[0] or 0, tiles.pack(line[1])],
    )  # fmt: skip
    if built is None:
        return None
    states, sources = built
    return _tile_payload(
        tiles.Im3TransmissionLines,
        {state: {"lines": sorted(lines)} for state, lines in states.items()},
        sources,
        license=tiles.ODBL,
        license_url=tiles.ODBL_URL,
    )


def water_service_areas(conn: psycopg.Connection, store: ArchiveStore) -> dict | None:
    """Each area as the number of its supplier's name in the state's list of names, and its
    packed rings. An area that crosses a tile's edge is in pieces, one for each tile."""
    built = _tile_set(conn, store, tiles.Im3WaterServiceAreas, "water service area", lambda a: a)
    if built is None:
        return None
    states, sources = built
    out = {}
    for state, areas in states.items():
        # A held name is left out of the set, so it reaches no page. Its area keeps its shape.
        areas = [(None if tiles.held(name) else name, rings) for name, rings in areas]
        names = sorted({name for name, _rings in areas if name})
        number = {name: i for i, name in enumerate(names)}
        out[state] = {
            "names": names,
            "areas": sorted(
                [number.get(name, -1), [tiles.pack(ring) for ring in rings]]
                for name, rings in areas
            ),
        }
    return _tile_payload(
        tiles.Im3WaterServiceAreas,
        out,
        sources,
        mapped_year=2017,
        license=tiles.Im3WaterServiceAreas.license,
        license_url=tiles.CC0_URL,
    )


TERMS = ("applicant", "project_type", "investment", "limitation", "jobs")


def tax_breaks(conn: psycopg.Connection, store: ArchiveStore) -> dict | None:
    details = _newest(conn, jeti.ComptrollerJeti.source_id, f"{jeti.DETAIL}%")
    if not details:
        return None
    agreements: dict[str, dict] = {}
    sources = []
    table = _newest(conn, jeti.ComptrollerJeti.source_id, jeti.AGREEMENTS)
    if table:
        for a in jeti.parse_agreements(store.get(table[0][2])):
            agreements[a["number"]] = a
        sources.append(_source(table[0]))
    applications, unmatched = [], []
    for row in sorted(details, key=lambda r: r[1]):
        app = jeti.parse_detail(store.get(row[2]))
        if app is None:
            continue
        home = district_home(app["district"])
        if home is None:
            unmatched.append(app["district"])
        terms = agreements.get(app["number"])
        posted = sorted(d["posted"] for d in app["documents"])
        applications.append(
            {
                **app,
                "county_fips": home[0] if home else None,
                "county": home[1] if home else None,
                "page": row[1],
                "first_posted": posted[0],
                "last_posted": posted[-1],
                "phases": sorted({d["phase"] for d in app["documents"]}),
                "agreement": (
                    {k: terms[k] for k in TERMS}
                    | {"investment_dollars": jeti.investment_dollars(terms["investment"])}
                    if terms
                    else None
                ),
            }
        )
        sources.append(_source(row))
    return {
        "applications": applications,
        "unmatched_districts": sorted(set(unmatched)),
        "sources": sources,
    }


# --- new companies --------------------------------------------------------------------------

# Words in a company name that mark a group about data centers, not a project.
_NOT_A_PROJECT = re.compile(
    r"\b(WATCH|ASSOCIATION|AWARENESS|COALITION|ALLIANCE|COUNCIL|INSTITUTE|FOUNDATION|ACADEMY|"
    r"CONSULTING|CONSULTANTS|STAFFING|SERVICES|SOLUTIONS|SUPPLY|CONSTRUCTION|HIRING)\b"
)
# Town names in the watched counties that are also ordinary words, surnames or names of
# places elsewhere. A company name holding one of these is not tied to the town.
_AMBIGUOUS_TOWNS = frozenset(
    {
        "AUSTIN", "CAMERON", "CHANDLER", "COMBINE", "COOL", "GARRETT", "IMPACT", "INDUSTRY",
        "ITALY", "LANCASTER", "LAWN", "MALONE", "MANOR", "MAUD", "MERIDIAN", "MESQUITE",
        "MORGAN", "NASH", "PARADISE", "PUTNAM", "RENO", "SANCTUARY", "SCOTLAND", "TOOL",
        "TRENT", "VENUS", "WEBSTER", "AURORA", "HOUSTON", "DALLAS", "KATY", "CONVERSE",
    }
)  # fmt: skip
# Watched counties where lawyers and head offices sit. A mailing address there says nothing.
_OFFICE_COUNTIES = frozenset(
    {"48453", "48201", "48113", "48029", "48303", "48375", "48441", "48451", "48037"}
)


@lru_cache(maxsize=1)
def _towns() -> dict[str, list[str]]:
    """Watched-county towns by name in capitals, with their counties' codes."""
    index = CountyIndex.for_state("TX")
    out: dict[str, list[str]] = {}
    with open(CONFIG_DIR / "tx_places.csv", newline="") as f:
        rows = [r for r in csv.reader(line for line in f if not line.startswith("#"))]
    for place, _fips, counties in rows[1:]:
        name = re.sub(r" (city|town|village)$", "", place).upper()
        if name in _AMBIGUOUS_TOWNS:
            continue
        codes = [m.fips for c in counties.split(";") for m in index.mentions(f"{c} County")]
        if codes:
            out[name] = codes
    return out


def company_tie(name: str, county_code: str | None) -> dict | None:
    """Why a company may belong to a watched county, or None."""
    upper = " ".join(re.sub(r"[^A-Z0-9 ]", " ", name.upper()).split())
    index = CountyIndex.for_state("TX")
    for m in index.mentions(name.title()):
        if m.in_scope:
            return {"county_fips": m.fips, "county": m.name, "how": "name", "place": None}
    for town, codes in sorted(_towns().items(), key=lambda kv: -len(kv[0])):
        if re.search(rf"\b{re.escape(town)}\b", upper):
            fips = codes[0]
            return {"county_fips": fips, "county": index.name(fips), "how": "name",
                    "place": town.title()}  # fmt: skip
    if county_code and county_code.isdigit():
        home = county_by_number().get(int(county_code))
        watched = home is not None and any(
            m.in_scope for m in index.mentions(f"{home['name']} County")
        )
        if watched and home["fips"] not in _OFFICE_COUNTIES:
            return {"county_fips": home["fips"], "county": home["name"], "how": "mailing",
                    "place": None}  # fmt: skip
    return None


def new_companies(conn: psycopg.Connection, store: ArchiveStore) -> dict | None:
    copies = conn.execute(
        """select d.id, d.url, d.storage_path, d.retrieved_at, d.sha256, d.raw_meta
             from public.documents d join public.sources s on s.id = d.source_id
            where s.slug = %s and d.url like %s
            order by d.retrieved_at, d.id""",
        [franchise_taxpayers.FranchiseTaxpayers.source_id, f"{franchise_taxpayers.BASE}%"],
    ).fetchall()
    if not copies:
        return None
    # What the stored copies cover: a year at most, and no further back than the first copy's
    # 30-day window. The page names this date, never "the past year" unless it is true.
    newest, oldest = copies[-1][3].date(), copies[0][3].date()
    since = max(
        newest - dt.timedelta(days=365),
        oldest - dt.timedelta(days=franchise_taxpayers.LOOKBACK_DAYS),
    ).isoformat()
    first: dict[str, tuple[dict, tuple]] = {}
    for row in copies:
        for company in franchise_taxpayers.parse(store.get(row[2])):
            first.setdefault(company["number"], (company, row))
    tied, by_month, groups = [], {}, 0
    for company, row in first.values():
        if not company["charter_date"] or company["charter_date"] < since:
            continue
        if _NOT_A_PROJECT.search(company["name"].upper()):
            groups += 1
            continue
        month = company["charter_date"][:7]
        by_month[month] = by_month.get(month, 0) + 1
        tie = company_tie(company["name"], company["county_code"])
        if tie is None:
            continue
        tied.append(
            {
                "number": company["number"],
                "name": company["name"],
                "charter_date": company["charter_date"],
                "city": company["city"],
                **tie,
                "url": franchise_taxpayers.row_url(company["number"]),
                "first_seen": row[3].isoformat(),
            }
        )
    tied.sort(key=lambda r: (r["charter_date"], r["name"]), reverse=True)
    return {
        "since": since,
        "companies": tied,
        "by_month": dict(sorted(by_month.items())),
        "total": sum(by_month.values()),
        "groups_left_out": groups,
        "sources": [_source(r) for r in copies[-8:]],
    }


# --- lobby clients ----------------------------------------------------------------------------


@lru_cache(maxsize=1)
def _lobby_watch() -> tuple[tuple[str, ...], list[tuple[str, str, bool, str]]]:
    """Terms, and (name key, group label, exact, company key) for every spelling listed."""
    data = yaml.safe_load((CONFIG_DIR / "lobby_watch.yaml").read_text())
    terms = tuple(t.upper() for t in data["terms"])
    names = []
    for group in data["groups"].values():
        for entry in group["names"]:
            spellings = entry if isinstance(entry, list) else [entry]
            company = match_key(spellings[0])
            for s in spellings:
                names.append((match_key(s), group["label"], bool(group.get("exact")), company))
    return terms, sorted(names, key=lambda n: -len(n[0]))


def lobby_match(client: str) -> tuple[str, str] | None:
    """(group label, company key) of a lobby client, or None. The key joins its spellings."""
    terms, names = _lobby_watch()
    key = match_key(client)
    for prefix, label, exact, company in names:
        if key == prefix or (not exact and key.startswith(prefix + " ")):
            return label, company
    upper = " ".join(re.sub(r"[^A-Z0-9 ]", " ", client.upper()).split())
    if any(re.search(rf"\b{re.escape(t)}\b", upper) for t in terms):
        return "Name says data centers", key
    return None


def lobby_group(client: str) -> str | None:
    """The watch group a lobby client belongs to, or None."""
    found = lobby_match(client)
    return found[0] if found else None


def lobby_clients(conn: psycopg.Connection, store: ArchiveStore) -> dict | None:
    rows = _newest(conn, ethics_lobby.EthicsLobby.source_id, f"{ethics_lobby.BASE}/%")
    if not rows:
        return None
    by_year = {ethics_lobby.year_of(r[1]): r for r in rows}
    year = max(by_year)
    seen_before: set[str] = set()
    if year - 1 in by_year:
        for reg in ethics_lobby.parse(store.get(by_year[year - 1][2])):
            found = lobby_match(reg["client"])
            seen_before.add(found[1] if found else match_key(reg["client"]))
    clients: dict[str, dict] = {}
    for reg in ethics_lobby.parse(store.get(by_year[year][2])):
        found = lobby_match(reg["client"])
        if found is None:
            continue
        group, company = found
        # One company, however its name is spelled: "Google LLC" and "Google Public Sector".
        c = clients.setdefault(
            company,
            {"client": reg["client"], "group": group, "registrations": 0, "starts": [],
             "company": company},
        )  # fmt: skip
        c["registrations"] += 1
        if reg["start"]:
            c["starts"].append(reg["start"])
    out = []
    for c in clients.values():
        starts = sorted(c.pop("starts"))
        c["first_start"] = starts[0] if starts else None
        c["latest_start"] = starts[-1] if starts else None
        c["new_this_year"] = c.pop("company") not in seen_before
        out.append(c)
    out.sort(key=lambda c: (c["latest_start"] or "", c["client"]), reverse=True)
    return {
        "year": year,
        "list_url": ethics_lobby.list_url(year),
        "clients": out,
        "sources": [_source(by_year[y]) for y in sorted(by_year)],
    }


# --- water service petitions ------------------------------------------------------------------


def water_releases(conn: psycopg.Connection, store: ArchiveStore) -> dict | None:
    copies = conn.execute(
        """select d.id, d.url, d.storage_path, d.retrieved_at, d.sha256, d.raw_meta
             from public.documents d join public.sources s on s.id = d.source_id
            where s.slug = %s and d.url like %s and d.url like %s
            order by d.retrieved_at, d.id""",
        ["tx_puc_interchange", f"{puc_interchange.DOCKETS}%", "%UtilityType=W%"],
    ).fetchall()
    if not copies:
        return None
    index = CountyIndex.for_state("TX")
    found: dict[str, dict] = {}
    held = 0
    sources: dict[int, dict] = {}
    for row in copies:
        searched = puc_interchange.search_of(row[1])
        if searched is None:
            continue
        day, term = searched
        for docket in puc_interchange.parse_dockets(store.get(row[2])):
            if docket.control in found:
                continue
            phrase = puc_interchange.county_phrase(docket.case_style) or ""
            counties = sorted({m.fips for m in index.mentions(phrase) if m.in_scope})
            if not counties:
                continue
            if classify_party(docket.utility).kind != "company":
                held += 1  # a person or an unclear name: never shown
                continue
            found[docket.control] = {
                "docket": docket.control,
                "petitioner": docket.utility,
                "case_style": docket.case_style,
                "counties": counties,
                "term": term,
                "filed": day.isoformat(),
                "page": puc_interchange.docket_page(docket.control),
            }
            sources[row[0]] = _source(row)
    out = sorted(found.values(), key=lambda r: (r["filed"], r["docket"]), reverse=True)
    return {"petitions": out, "held_back": held, "sources": list(sources.values())}


BUILDERS = {
    "power_plants": power_plants,
    "drought": drought,
    "existing_data_centers": existing_data_centers,
    "transmission_lines": transmission_lines,
    "water_service_areas": water_service_areas,
    "tax_breaks": tax_breaks,
    "new_companies": new_companies,
    "lobby_clients": lobby_clients,
    "water_releases": water_releases,
}


def update(conn: psycopg.Connection, store: ArchiveStore) -> dict:
    out: dict = {}
    for name, build in BUILDERS.items():
        try:
            payload = build(conn, store)
        except (LayoutChanged, OSError, ValueError, KeyError) as exc:
            out[name] = f"error: {exc}"
            continue
        if payload is None:
            out[name] = "no copy stored"
            continue
        conn.execute(
            """insert into public.context_sets (name, payload) values (%s, %s)
               on conflict (name) do update set payload = excluded.payload, built_at = now()""",
            [name, Jsonb(payload)],
        )
        out[name] = f"built from {len(payload['sources'])} stored copies"
        if payload.get("unmatched_districts"):
            out[name] += f"; no county for {', '.join(payload['unmatched_districts'])}"
    return out
