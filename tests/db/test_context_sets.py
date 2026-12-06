"""Context for the maps and pages, as anyone may read it. Written first.

On the owner's word, December 1, 2026: power and water layers on the maps and a tracker of
Texas JETI applications. Each set is rebuilt by pipeline/context.py from the newest stored
copies of its sources, and each carries the address, retrieval time and hash of every copy it
was built from.

  public.context_sets        written by the pipeline only. No one reads the table directly.
  public.context_set(name)   anyone. One set: power_plants, drought, tax_breaks, new_companies,
                             lobby_clients, water_releases, existing_data_centers,
                             transmission_lines or water_service_areas.
  public.context_part(name, state)   anyone. The same set with one state's rows only.

existing_data_centers was added December 5, 2026: data centers that stand today, from the IM3
atlas. Its rows are OpenStreetMap's under the Open Database License, so the set must say so to
whoever reads it. transmission_lines and water_service_areas came the same day, from the atlas's
other layers. They are large, and a page about one state has no use for the other two, so a
reader may ask for one state's part.
"""

from __future__ import annotations

import psycopg
import pytest
from psycopg.types.json import Jsonb

from .conftest import as_anon, as_user, make_user, refused

pytestmark = pytest.mark.db

SOURCE = {
    "url": "https://usdmdataservices.unl.edu/api/CountyStatistics/x?aoi=TX",
    "retrieved_at": "2026-12-01T10:00:00+00:00",
    "sha256": "a" * 64,
}


def put(conn: psycopg.Connection, name: str = "drought", payload: dict | None = None) -> None:
    conn.execute(
        """insert into public.context_sets (name, payload) values (%s, %s)
           on conflict (name) do update set payload = excluded.payload, built_at = now()""",
        [name, Jsonb(payload or {"sources": [SOURCE], "counties": [{"fips": "48001"}]})],
    )


def test_anyone_can_read_a_set_with_where_it_came_from(db):
    put(db)
    with as_anon(db):
        got = db.execute("select public.context_set('drought')").fetchone()[0]
    assert got["counties"] == [{"fips": "48001"}]
    assert got["sources"] == [SOURCE]
    assert "built_at" in got


def test_a_set_not_built_yet_gives_nothing(db):
    with as_anon(db):
        assert db.execute("select public.context_set('power_plants')").fetchone()[0] is None


def test_only_the_named_sets_exist(db):
    with pytest.raises(psycopg.errors.CheckViolation):
        put(db, "subscribers")


@pytest.mark.parametrize("name", ["new_companies", "lobby_clients", "water_releases"])
def test_the_lists_from_the_method_experiments_can_be_stored_and_read(db, name):
    put(db, name, {"sources": [SOURCE], "rows": []})
    with as_anon(db):
        assert db.execute("select public.context_set(%s)", [name]).fetchone()[0]["rows"] == []


def test_existing_data_centers_can_be_stored_and_anyone_reads_them_with_their_license(db):
    payload = {
        "sources": [SOURCE],
        "license": "Open Database License (ODbL) 1.0",
        "credit": "© OpenStreetMap contributors",
        "places": [{"state": "VA", "lon": -77.45, "lat": 39.02}],
    }
    put(db, "existing_data_centers", payload)
    with as_anon(db):
        got = db.execute("select public.context_set('existing_data_centers')").fetchone()[0]
    assert got["license"].startswith("Open Database License")
    assert "OpenStreetMap" in got["credit"] and len(got["places"]) == 1


LINES = {
    "sources": [SOURCE],
    "license": "Open Database License (ODbL) 1.0",
    "credit": "© OpenStreetMap contributors",
    "zoom": 8,
    "states": {
        "TX": {"lines": [[138000, [217000, 420000, 3, -2]]]},
        "VA": {"lines": [[230000, [298000, 399000, -1, 4]], [0, [298100, 399100, 2, 2]]]},
    },
}


def test_one_states_part_of_a_set_can_be_read_alone_with_its_license(db):
    put(db, "transmission_lines", LINES)
    with as_anon(db):
        got = db.execute("select public.context_part('transmission_lines', 'VA')").fetchone()[0]
    assert list(got["states"]) == ["VA"]
    assert got["states"]["VA"] == LINES["states"]["VA"]
    assert got["license"].startswith("Open Database License") and got["zoom"] == 8
    assert got["sources"] == [SOURCE] and "built_at" in got
    with as_anon(db):
        whole = db.execute("select public.context_set('transmission_lines')").fetchone()[0]
    assert sorted(whole["states"]) == ["TX", "VA"]


def test_a_part_the_set_does_not_hold_gives_nothing(db):
    put(db, "transmission_lines", LINES)
    with as_anon(db):
        ask = "select public.context_part(%s, %s)"
        assert db.execute(ask, ["transmission_lines", "MI"]).fetchone()[0] is None
        assert db.execute(ask, ["water_service_areas", "VA"]).fetchone()[0] is None
        assert db.execute(ask, ["no_such_set", "VA"]).fetchone()[0] is None


def test_water_service_areas_can_be_stored_and_read_by_state(db):
    areas = {"names": ["LOUDOUN WATER"], "areas": [[0, [[298000, 399000, 5, 0, 0, 5, -5, -5]]]]}
    put(db, "water_service_areas", {"sources": [SOURCE], "states": {"VA": areas}})
    with as_anon(db):
        got = db.execute("select public.context_part('water_service_areas', 'VA')").fetchone()[0]
    assert got["states"]["VA"]["names"] == ["LOUDOUN WATER"]


def test_a_set_must_name_its_sources(db):
    with pytest.raises(psycopg.errors.CheckViolation):
        put(db, "drought", {"counties": []})


def test_a_new_build_replaces_the_old_one(db):
    put(db, payload={"sources": [SOURCE], "counties": [{"fips": "48001"}]})
    put(db, payload={"sources": [SOURCE], "counties": [{"fips": "48003"}]})
    assert db.execute("select count(*) from public.context_sets").fetchone()[0] == 1
    got = db.execute("select public.context_set('drought')").fetchone()[0]
    assert got["counties"] == [{"fips": "48003"}]


def test_no_one_reads_or_writes_the_table_directly(db):
    put(db)
    user = make_user(db, "context")
    with as_anon(db):
        assert refused(db, "select * from public.context_sets")
    with as_user(db, user):
        assert refused(db, "select * from public.context_sets")
        assert refused(
            db,
            "insert into public.context_sets (name, payload) "
            """values ('tax_breaks', '{"sources": []}')""",
        )
        assert refused(db, "delete from public.context_sets")
