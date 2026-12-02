"""Virginia as a third state in the database. Written before the migration.

On the owner's word of December 2, 2026, the Virginia pilot comes in through the same gates as
Texas and Michigan: the same tables, the same policies, the same public functions. Only the
lists of states change.

  A source, a site and a subscriber may carry VA.
  A Virginia county code, 51xxx, is Virginia's in every function that names a state.
  A subscriber may choose Virginia counties only with Virginia among their states.
  A code of another state is still nobody's.
"""

from __future__ import annotations

import uuid

import psycopg
import pytest

from .conftest import as_anon, as_user, make_user, refused

pytestmark = pytest.mark.db

LOUDOUN = "51107"
PRINCE_WILLIAM = "51153"


def virginia_site(conn: psycopg.Connection, fips: str = LOUDOUN, day: str = "current_date") -> int:
    """A Loudoun site with one land-use application record."""
    source = conn.execute(
        """insert into public.sources (slug, state, name, url, method, cadence, robots_status)
           values (%s, 'VA', 'Test source', 'https://example.gov/cases', 'manual', 'weekly',
                   'not_checked') returning id""",
        [f"va_test_{uuid.uuid4().hex[:8]}"],
    ).fetchone()[0]
    doc = conn.execute(
        """insert into public.documents (source_id, url, retrieved_at, sha256, text, county_fips)
           values (%s, 'https://example.gov/cases/1', now(), %s, '', %s) returning id""",
        [source, uuid.uuid4().hex * 2, fips],
    ).fetchone()[0]
    site = conn.execute(
        "insert into public.sites (state, county_fips, label) values ('VA', %s, 'A case') "
        "returning id",
        [fips],
    ).fetchone()[0]
    conn.execute(
        f"""insert into public.signals (document_id, signal_type, event_date, summary, site_id,
                                        confidence, county_fips)
            values (%s, 'zoning_application', {day}, 'A land-use application', %s, 0.9, %s)""",
        [doc, site, fips],
    )
    return site


def test_a_source_and_a_site_may_be_virginias(db):
    assert virginia_site(db) > 0


def test_a_state_that_is_not_on_the_list_is_still_refused(db):
    with pytest.raises(psycopg.errors.CheckViolation):
        db.execute(
            """insert into public.sources (slug, state, name, url, method, cadence, robots_status)
               values ('oh_test', 'OH', 'x', 'https://example.gov', 'manual', 'weekly',
                       'not_checked')"""
        )


def test_the_county_counts_give_a_virginia_county_its_state(db):
    virginia_site(db)
    virginia_site(db, PRINCE_WILLIAM)
    with as_anon(db):
        rows = db.execute("select * from public.county_record_counts()").fetchall()
    found = {fips: (state, n) for fips, state, n in rows}
    assert found[LOUDOUN] == ("VA", 1)
    assert found[PRINCE_WILLIAM] == ("VA", 1)


def test_the_monthly_counts_give_a_virginia_county_its_state(db):
    virginia_site(db)
    with as_anon(db):
        rows = db.execute("select * from public.county_record_counts_by_month()").fetchall()
    assert (LOUDOUN, "VA") in {(fips, state) for fips, state, _month, _n in rows}


def test_a_county_of_another_state_is_counted_nowhere(db):
    """A code outside the three states names no state the site shows, so it has no row."""
    site = virginia_site(db)
    db.execute("update public.signals set county_fips = '39049' where site_id = %s", [site])
    db.execute("update public.sites set county_fips = '39049' where id = %s", [site])
    with as_anon(db):
        rows = db.execute("select county_fips from public.county_record_counts()").fetchall()
    assert ("39049",) not in rows


def test_a_subscriber_may_watch_virginia_and_its_counties(db):
    user = make_user(db, "va-reader", verified=True)
    with as_user(db, user):
        db.execute(
            "insert into public.subscribers (user_id, states, county_fips) values (%s, '{VA}', %s)",
            [user, [LOUDOUN, PRINCE_WILLIAM]],
        )
        assert db.execute("select states from public.subscribers").fetchone()[0] == ["VA"]


def test_a_virginia_county_needs_virginia_among_the_states(db):
    user = make_user(db, "tx-reader", verified=True)
    with as_user(db, user):
        assert refused(
            db,
            "insert into public.subscribers (user_id, states, county_fips) "
            f"values ('{user}', '{{TX}}', '{{{LOUDOUN}}}')",
        )


def test_a_made_up_state_is_refused_for_a_subscriber(db):
    user = make_user(db, "oh-reader", verified=True)
    with as_user(db, user):
        assert refused(
            db, f"insert into public.subscribers (user_id, states) values ('{user}', '{{OH}}')"
        )


def test_texas_and_michigan_read_as_before(db):
    from .conftest import make_site

    make_site(db, "A Texas tract")
    with as_anon(db):
        rows = db.execute("select county_fips, state from public.county_record_counts()").fetchall()
    assert ("48221", "TX") in rows
