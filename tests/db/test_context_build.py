"""pipeline/context.py builds each set from the newest stored copies, read from saved fixtures."""

from __future__ import annotations

import datetime as dt
import json
from pathlib import Path

import psycopg
import pytest

from collectors.base import LocalArchive, sha256_hex
from collectors.tx.comptroller_jeti import AGREEMENTS, detail_url, parse_detail
from collectors.us.drought_monitor import stats_url
from collectors.us.eia_power_plants import read_workbook
from pipeline import context

from .conftest import as_anon

pytestmark = pytest.mark.db

FIXTURES = Path(__file__).parents[1] / "fixtures"
WORKBOOK = "https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx"


def source(conn: psycopg.Connection, slug: str) -> int:
    row = conn.execute("select id from public.sources where slug = %s", [slug]).fetchone()
    if row:
        return row[0]
    return conn.execute(
        """insert into public.sources (slug, state, name, url, method, cadence, robots_status)
           values (%s, 'US', %s, 'https://example.gov', 'manual', 'monthly', 'not_checked')
           returning id""",
        [slug, slug],
    ).fetchone()[0]


def store_copy(conn, archive, slug: str, url: str, body: bytes, when: str, meta=None) -> int:
    digest = sha256_hex(body)
    path = archive.put(digest, body, "bin")
    return conn.execute(
        """insert into public.documents (source_id, url, retrieved_at, sha256, storage_path, text,
                                         raw_meta)
           values (%s, %s, %s, %s, %s, '', %s::jsonb) returning id""",
        [source(conn, slug), url, when, digest, path, json.dumps(meta or {})],
    ).fetchone()[0]


def test_power_plants_come_from_the_newest_stored_month(db, tmp_path):
    archive = LocalArchive(tmp_path)
    kept = read_workbook((FIXTURES / "us_eia_power_plants/october_generator2026-cut.xlsx")
                         .read_bytes(), WORKBOOK)  # fmt: skip
    older = dict(kept, data_month="September 2026", plants=kept["plants"][:1])
    url_sep = WORKBOOK.replace("october", "september")
    store_copy(db, archive, "us_eia_power_plants", url_sep, json.dumps(older).encode(),
               "2026-10-27T09:10:00Z")  # fmt: skip
    doc = store_copy(db, archive, "us_eia_power_plants", WORKBOOK, json.dumps(kept).encode(),
                     "2026-11-27T09:10:00Z", {"original_sha256": "b" * 64})  # fmt: skip
    built = context.power_plants(db, archive)
    assert built["data_month"] == "October 2026"
    assert len(built["plants"]) == 5
    assert built["credit"].endswith("Form EIA-860M (October 2026).")
    assert built["sources"][0]["document_id"] == doc
    assert built["sources"][0]["original_sha256"] == "b" * 64


def test_drought_keeps_each_states_newest_week_with_the_worst_class(db, tmp_path):
    archive = LocalArchive(tmp_path)
    day = dt.date(2026, 12, 1)
    for state in ("TX", "MI"):
        body = (FIXTURES / f"us_drought_monitor/{state}-2026-11-17-to-12-01.csv").read_bytes()
        store_copy(db, archive, "us_drought_monitor", stats_url(state, day), body,
                   "2026-12-01T09:20:00Z")  # fmt: skip
    built = context.drought(db, archive)
    assert built["credit"] == "Data courtesy of NDMC."
    assert set(built["states"]) == {"MI", "TX"}
    tx = built["states"]["TX"]
    assert tx["map_date"] == "2026-11-24"
    tarrant = next(c for c in tx["counties"] if c["fips"] == "48439")
    assert tarrant["worst"] == "D0"
    assert len(built["sources"]) == 2


def test_tax_breaks_join_each_application_to_its_terms_and_county(db, tmp_path):
    archive = LocalArchive(tmp_path)
    jeti = FIXTURES / "tx_comptroller_jeti"
    store_copy(db, archive, "tx_comptroller_jeti", AGREEMENTS,
               (jeti / "current-agreements.html").read_bytes(), "2026-12-03T09:05:00Z")  # fmt: skip
    for n, name in ((1, "J0001.html"), (12, "J0012.html"), (50, "J0050.html"), (99, "J0099.html")):
        store_copy(db, archive, "tx_comptroller_jeti", detail_url(n), (jeti / name).read_bytes(),
                   "2026-12-03T09:06:00Z")  # fmt: skip
    built = context.tax_breaks(db, archive)
    apps = {a["number"]: a for a in built["applications"]}
    assert set(apps) == {"J0001", "J0012", "J0050"}  # the empty number is left out
    j1 = apps["J0001"]
    assert (j1["county_fips"], j1["county"]) == ("48201", "Harris")
    assert j1["agreement"]["investment"] == "$1.7 billion"
    assert j1["agreement"]["applicant"] == "Summit Next Gen, LLC"
    assert j1["agreement"]["investment_dollars"] == 1.7e9
    assert j1["first_posted"] == "2024-02-16"
    assert j1["page"] == detail_url(1)
    assert apps["J0012"]["agreement"]["jobs"] == "N/A"
    assert apps["J0050"]["agreement"] is None  # applied, nothing signed yet
    assert apps["J0050"]["county_fips"] == "48157"
    assert built["unmatched_districts"] == []
    assert len(built["sources"]) == 4  # the table and the three pages that hold an application


def test_update_writes_every_set_anyone_can_then_read(db, tmp_path):
    archive = LocalArchive(tmp_path)
    body = (FIXTURES / "us_drought_monitor/TX-2026-11-17-to-12-01.csv").read_bytes()
    store_copy(db, archive, "us_drought_monitor", stats_url("TX", dt.date(2026, 12, 1)), body,
               "2026-12-01T09:20:00Z")  # fmt: skip
    out = context.update(db, archive)
    assert out["drought"] == "built from 1 stored copies"
    assert out["power_plants"] == "no copy stored"
    with as_anon(db):
        got = db.execute("select public.context_set('drought')").fetchone()[0]
    assert got["states"]["TX"]["map_date"] == "2026-11-24"


def test_a_copy_that_cannot_be_read_leaves_the_set_as_it_was(db, tmp_path):
    archive = LocalArchive(tmp_path)
    store_copy(db, archive, "us_drought_monitor", stats_url("TX", dt.date(2026, 12, 1)),
               b"<html>maintenance</html>", "2026-12-01T09:20:00Z")  # fmt: skip
    out = context.update(db, archive)
    assert out["drought"].startswith("error:")
    assert db.execute("select count(*) from public.context_sets").fetchone()[0] == 0


def test_a_tax_break_page_never_names_its_held_documents_as_fetched():
    app = parse_detail((FIXTURES / "tx_comptroller_jeti/J0001.html").read_bytes())
    # The documents are linked for readers. The radar itself never fetches them.
    assert all(
        d["url"].startswith("https://assets.comptroller.texas.gov/") for d in app["documents"]
    )
