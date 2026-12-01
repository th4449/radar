"""Context for the maps and pages, rebuilt from the newest stored copies of three sources.

    power_plants  EIA's generator inventory: Texas and Michigan plants, operating and planned.
    drought       the Drought Monitor's newest week for each state's counties.
    tax_breaks    Texas JETI applications, each with its documents, its county and, once signed,
                  the terms in the current agreements table.

Each set lists the stored copies it was built from with their address, retrieval time and
hash, so every figure on the site leads back to a document. Like the study's figures, the sets
hold no decision a person made, so each run rebuilds them. A copy that cannot be read leaves
the set as it was and says why. See tests/db/test_context_sets.py for who may read them.
"""

from __future__ import annotations

import json

import psycopg
from psycopg.types.json import Jsonb

from collectors.base import ArchiveStore, LayoutChanged
from collectors.tx import comptroller_jeti as jeti
from collectors.us import drought_monitor, eia_power_plants
from pipeline.districts import district_home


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


BUILDERS = {"power_plants": power_plants, "drought": drought, "tax_breaks": tax_breaks}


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
