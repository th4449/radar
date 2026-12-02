"""County record counts for the public heat map, and ZIP sign-ups. Written before the migration.

On the owner's word, November 30, 2026, the public map shades each county by how many records
the radar gathered there in the past year, reviewed or not. It shows counts only: no record, no
place inside the county, no summary and no site.

  The counts       anyone, through public.county_record_counts(). Records in the last 365
                   days with a county, not on a site reviewers rejected.
  A ZIP sign-up    the subscriber gives a ZIP and how many miles beyond it. The page works out
                   the counties. The row must name at least one, and the miles must be one of
                   the choices the page offers.
"""

from __future__ import annotations

import psycopg
import pytest

from .conftest import as_anon, as_user, make_site, make_user, refused

pytestmark = pytest.mark.db

HOOD = "48221"  # the county make_site uses


def scalar(conn: psycopg.Connection, sql: str, params: list | None = None):
    return conn.execute(sql, params).fetchone()[0]


def counts(conn: psycopg.Connection) -> dict[str, int]:
    with as_anon(conn):
        rows = conn.execute("select * from public.county_record_counts()").fetchall()
    return {fips: n for fips, _state, n in rows}


def test_anyone_can_read_the_count_for_each_county(db):
    before = counts(db).get(HOOD, 0)
    make_site(db, "Counted tract")
    assert counts(db)[HOOD] == before + 1


def test_the_counts_give_a_county_its_state_and_a_number_and_nothing_else(db):
    make_site(db, "Counted tract")
    with as_anon(db):
        cur = db.execute("select * from public.county_record_counts()")
        names = [c.name for c in cur.description]
        rows = cur.fetchall()
    assert names == ["county_fips", "state", "records"]
    assert (HOOD, "TX") in {(fips, state) for fips, state, _ in rows}


def test_a_record_older_than_a_year_is_not_counted(db):
    before = counts(db).get(HOOD, 0)
    site = make_site(db, "Old tract")
    db.execute(
        "update public.signals set event_date = current_date - 400 where site_id = %s", [site]
    )
    assert counts(db).get(HOOD, 0) == before


def test_a_record_dated_after_today_is_not_counted_in_the_past_year(db):
    # An agenda for a meeting still to come is dated ahead. It is not a record of the past
    # year. December 2, 2026.
    before = counts(db).get(HOOD, 0)
    site = make_site(db, "Future tract")
    db.execute(
        "update public.signals set event_date = current_date + 20 where site_id = %s", [site]
    )
    assert counts(db).get(HOOD, 0) == before


def test_a_record_on_a_site_reviewers_rejected_is_not_counted(db):
    before = counts(db).get(HOOD, 0)
    site = make_site(db, "Rejected tract")
    db.execute("update public.sites set status = 'rejected' where id = %s", [site])
    assert counts(db).get(HOOD, 0) == before


def test_the_anonymous_key_still_cannot_read_records(db):
    make_site(db, "Hidden tract")
    with as_anon(db):
        assert refused(db, "select summary from public.signals")


# --- ZIP sign-ups -------------------------------------------------------------------------------


def test_a_subscriber_can_sign_up_by_zip_and_miles(db):
    user = make_user(db, "zip")
    with as_user(db, user):
        db.execute(
            """insert into public.subscribers (user_id, states, county_fips, zip, radius_miles)
               values (%s, '{TX}', '{48221,48251}', '76048', 25)""",
            [user],
        )
        row = db.execute("select zip, radius_miles, county_fips from public.subscribers").fetchone()
        assert row == ("76048", 25, ["48221", "48251"])
        db.execute("update public.subscribers set radius_miles = 50, county_fips = '{48221}'")
    assert (
        scalar(db, "select radius_miles from public.subscribers where user_id = %s", [user]) == 50
    )


@pytest.mark.parametrize(
    "zip_code, miles, counties",
    [
        ("7604", 25, "{48221}"),  # not five digits
        ("76048x", 25, "{48221}"),
        ("76048", 30, "{48221}"),  # not a choice the page offers
        ("76048", None, "{48221}"),  # a ZIP needs its miles
        ("76048", 25, None),  # a ZIP needs the counties it reaches
        ("76048", 25, "{}"),
    ],
)
def test_a_zip_sign_up_must_be_whole(db, zip_code, miles, counties):
    user = make_user(db, "zip")
    with as_user(db, user):
        assert refused(
            db,
            """insert into public.subscribers (user_id, states, county_fips, zip, radius_miles)
               values (%s, '{TX}', %s, %s, %s)""",
            [user, counties, zip_code, miles],
        )


def test_a_sign_up_without_a_zip_still_works(db):
    user = make_user(db, "nozip")
    with as_user(db, user):
        db.execute("insert into public.subscribers (user_id, states) values (%s, '{MI}')", [user])
        assert db.execute("select zip, radius_miles from public.subscribers").fetchone() == (
            None,
            None,
        )
