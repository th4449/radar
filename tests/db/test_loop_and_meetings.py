"""Counts by month for the radar loop, and upcoming meetings. Written before the migration.

On the owner's word, December 1, 2026: play the past year month by month, and list upcoming
meetings whose agendas the radar reads, so people can attend and speak.

  The months      anyone, through public.county_record_counts_by_month(). The same records as
                  public.county_record_counts(), split by the month of the record's date.
  The meetings    anyone, through public.upcoming_meetings(). Agenda records dated today or
                  later whose words include "data center" itself. Not a record whose words were
                  set aside, not one on a site reviewers rejected. Each gives the date, the
                  county, the government's own reference and page, and the words found. No
                  summary, no snippet, no site and no score.
"""

from __future__ import annotations

import datetime as dt

import psycopg
import pytest
from psycopg.types.json import Jsonb

from .conftest import as_anon, make_site

pytestmark = pytest.mark.db

HOOD = "48221"


def months(conn: psycopg.Connection) -> dict[tuple[str, dt.date], int]:
    with as_anon(conn):
        rows = conn.execute("select * from public.county_record_counts_by_month()").fetchall()
    return {(fips, month): n for fips, _state, month, n in rows}


def today(conn: psycopg.Connection) -> dt.date:
    """Today in Texas, where these tests' county is. Upcoming meetings count from the state's own
    date, not UTC's, since December 2, 2026: an evening meeting stayed listed until 6 or 7 p.m."""
    return conn.execute("select (now() at time zone 'America/Chicago')::date").fetchone()[0]


def this_month(conn: psycopg.Connection) -> dt.date:
    return today(conn).replace(day=1)


def test_anyone_can_read_counts_by_month(db):
    before = months(db).get((HOOD, this_month(db)), 0)
    make_site(db, "Counted tract")
    assert months(db)[(HOOD, this_month(db))] == before + 1


def test_the_months_give_a_county_its_state_a_month_and_a_number_and_nothing_else(db):
    make_site(db, "Counted tract")
    with as_anon(db):
        cur = db.execute("select * from public.county_record_counts_by_month()")
        names = [c.name for c in cur.description]
    assert names == ["county_fips", "state", "month", "records"]


def test_the_months_hold_the_same_records_as_the_yearly_counts(db):
    site = make_site(db, "Spread tract")
    db.execute(
        "update public.signals set event_date = current_date - 200 where site_id = %s", [site]
    )
    make_site(db, "Recent tract")
    with as_anon(db):
        yearly = dict(
            (f, n)
            for f, _s, n in db.execute("select * from public.county_record_counts()").fetchall()
        )
    by_month: dict[str, int] = {}
    for (fips, _month), n in months(db).items():
        by_month[fips] = by_month.get(fips, 0) + n
    assert by_month == yearly


def test_a_record_on_a_rejected_site_is_not_in_the_months(db):
    before = months(db).get((HOOD, this_month(db)), 0)
    site = make_site(db, "Rejected tract")
    db.execute("update public.sites set status = 'rejected' where id = %s", [site])
    assert months(db).get((HOOD, this_month(db)), 0) == before


# --- Meetings -----------------------------------------------------------------------------------


def agenda_record(
    db: psycopg.Connection,
    *,
    days_ahead: int = 7,
    extracted: dict | None = None,
    site_status: str | None = None,
) -> int:
    site = make_site(db, "Agenda tract")
    if site_status:
        db.execute("update public.sites set status = %s where id = %s", [site_status, site])
    doc = db.execute(
        "select document_id from public.signals where site_id = %s", [site]
    ).fetchone()[0]
    base = {
        "reasons": [{"rule": "direct_term", "term": "data center"}],
        "reference": "City of Granbury, agenda for the meeting of a test day",
        "page": "https://granbury.example.gov/agendas",
        "meeting": "City of Granbury, meeting of a test day",
        "snippets": ["a private passage that must stay private"],
    }
    base.update(extracted or {})
    return db.execute(
        """insert into public.signals (document_id, signal_type, event_date, summary, site_id,
                                       confidence, county_fips, extracted)
           values (%s, 'agenda_keyword', (now() at time zone 'America/Chicago')::date + %s,
                   'private summary', %s, 0.6,
                   %s, %s)
           returning id""",
        [doc, days_ahead, site, HOOD, Jsonb(base)],
    ).fetchone()[0]


def meetings(conn: psycopg.Connection) -> list[dict]:
    with as_anon(conn):
        cur = conn.execute("select * from public.upcoming_meetings()")
        names = [c.name for c in cur.description]
        return [dict(zip(names, r, strict=True)) for r in cur.fetchall()]


def mine(rows: list[dict]) -> list[dict]:
    return [r for r in rows if r["page"] == "https://granbury.example.gov/agendas"]


def test_anyone_can_read_an_upcoming_meeting_and_only_its_public_parts(db):
    agenda_record(db)
    rows = mine(meetings(db))
    assert len(rows) == 1
    row = rows[0]
    assert set(row) == {
        "meeting_date",
        "county_fips",
        "state",
        "reference",
        "page",
        "terms",
        "rule_making",
    }
    assert row["meeting_date"] == today(db) + dt.timedelta(days=7)
    assert row["county_fips"] == HOOD and row["state"] == "TX"
    assert row["terms"] == ["data center"]
    assert row["rule_making"] is False
    assert "private" not in repr(row)


def test_a_past_meeting_is_not_listed(db):
    agenda_record(db, days_ahead=-1)
    assert mine(meetings(db)) == []


def test_a_meeting_today_is_listed(db):
    agenda_record(db, days_ahead=0)
    assert len(mine(meetings(db))) == 1


def test_a_code_word_alone_is_not_a_meeting(db):
    agenda_record(
        db,
        extracted={
            "reasons": [{"rule": "project_code_name", "term": "Project Falcon"}],
            "meeting": None,
        },
    )
    assert mine(meetings(db)) == []


def test_words_that_were_set_aside_are_not_a_meeting(db):
    agenda_record(db, extracted={"set_aside": {"rule": "own_computers", "shows": "x"}})
    assert mine(meetings(db)) == []


def test_a_meeting_on_a_rejected_site_is_not_listed(db):
    agenda_record(db, site_status="rejected")
    assert mine(meetings(db)) == []


def test_a_meeting_weighing_a_rule_says_so(db):
    agenda_record(db, extracted={"rule_making": {"words": ["moratorium"]}})
    assert mine(meetings(db))[0]["rule_making"] is True


def test_one_meeting_with_two_records_is_listed_once(db):
    agenda_record(db)
    agenda_record(db)
    assert len(mine(meetings(db))) == 1


def test_another_kind_of_record_is_not_a_meeting(db):
    make_site(db, "Notice tract")  # an abatement notice dated today
    assert all(r["page"] != "https://example.gov/notices/1" for r in meetings(db))


def test_a_meeting_with_no_page_of_its_own_gives_no_link_to_a_data_service(db):
    # Legistar can leave a meeting's own page empty. The address the radar fetched answers in
    # a form made for programs, and must not be offered as the agenda. December 2, 2026.
    agenda_record(db, extracted={"page": "", "meeting": "City of Granbury, a meeting with no page"})
    rows = [r for r in meetings(db) if r["reference"] == "City of Granbury, a meeting with no page"]
    assert len(rows) == 1
    assert rows[0]["page"] is None
    assert rows[0]["terms"] == ["data center"]


def test_a_page_that_is_not_a_web_address_is_not_passed_on(db):
    agenda_record(db, extracted={"page": "javascript:alert(1)", "meeting": "City of Granbury, odd"})
    rows = [r for r in meetings(db) if r["reference"] == "City of Granbury, odd"]
    assert rows[0]["page"] is None


def test_a_meeting_still_to_come_is_not_in_the_past_years_months(db):
    agenda_record(db, days_ahead=60)  # always a later month than this one
    with as_anon(db):
        months = db.execute(
            "select max(month) from public.county_record_counts_by_month()"
        ).fetchone()[0]
    assert months is None or months <= today(db).replace(day=1)
