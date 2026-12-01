"""Context for the maps and pages, as anyone may read it. Written first.

On the owner's word, December 1, 2026: power and water layers on the maps and a tracker of
Texas JETI applications. Each set is rebuilt by pipeline/context.py from the newest stored
copies of its sources, and each carries the address, retrieval time and hash of every copy it
was built from.

  public.context_sets        written by the pipeline only. No one reads the table directly.
  public.context_set(name)   anyone. One set: power_plants, drought, tax_breaks, new_companies,
                             lobby_clients or water_releases.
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
