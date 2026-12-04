"""A state read for reviewers only, and Virginia made public. Written before each migration.

On the owner's word of December 2, 2026, a colleague saw Virginia through the reviewer desk
before the public did. So a state can be read and held:

  Its records are in the database and its sites reach the review queue.
  The public count functions leave it out.
  An approved reviewer, and nobody else, gets its counts from a separate function.
  No alert in it can be published, by anyone, until the state is made public.

On the owner's word of December 4, 2026, Virginia is public: its counties are in the public
counts and an accepted site's alert there can be published. No state is held now. The tests of
holding put Virginia back on hold inside their own transaction, which is rolled back.
"""

from __future__ import annotations

import psycopg
import pytest

from .conftest import as_anon, as_user, confirm, make_reviewer, make_site, make_user, refused
from .test_virginia import LOUDOUN, virginia_site

pytestmark = pytest.mark.db

HOOD = "48221"


@pytest.fixture
def held(db):
    """Virginia read for reviewers only, as it was until December 4, 2026."""
    db.execute(
        """create or replace function private.state_is_public(p_state text) returns boolean
             language sql immutable set search_path = ''
           as $$ select coalesce(p_state in ('TX', 'MI'), false); $$"""
    )


def test_texas_michigan_and_virginia_are_public(db):
    got = db.execute(
        "select private.state_is_public('TX'), private.state_is_public('MI'), "
        "private.state_is_public('VA'), private.state_is_public('OH'), "
        "private.state_is_public(null)"
    ).fetchone()
    assert got[:3] == (True, True, True)
    assert not got[3] and not got[4]


def test_the_public_counts_hold_virginia(db):
    virginia_site(db)
    with as_anon(db):
        rows = db.execute("select county_fips, state from public.county_record_counts()").fetchall()
        months = db.execute(
            "select county_fips from public.county_record_counts_by_month()"
        ).fetchall()
    assert (LOUDOUN, "VA") in rows
    assert (LOUDOUN,) in months


def test_an_accepted_virginia_sites_alert_is_published_and_public(db):
    admin = make_reviewer(db, role="admin")
    reviewer = make_reviewer(db)
    site = virginia_site(db)
    confirm(db, reviewer, site)
    with as_user(db, admin):
        db.execute(
            """insert into public.alerts (site_id, headline, body, published_at)
               values (%s, 'Records in Loudoun County', 'Body', now())""",
            [site],
        )
    with as_anon(db):
        seen = db.execute(
            "select count(*) from public.public_alerts where site_id = %s", [site]
        ).fetchone()[0]
    assert seen == 1
    assert db.execute("select status from public.sites where id = %s", [site]).fetchone()[0] == (
        "confirmed"
    )


def test_a_virginia_alert_still_needs_an_acceptance(db):
    """Opening the state changes nothing about review."""
    admin = make_reviewer(db, role="admin")
    site = virginia_site(db)
    with (
        as_user(db, admin),
        pytest.raises(psycopg.errors.CheckViolation, match="confirmations"),
        db.transaction(),
    ):
        db.execute(
            """insert into public.alerts (site_id, headline, body, published_at)
               values (%s, 'Records in Loudoun County', 'Body', now())""",
            [site],
        )


def test_the_public_meetings_list_holds_virginia(db):
    site = virginia_site(db)
    db.execute(
        """update public.signals
              set signal_type = 'agenda_keyword', event_date = current_date + 7,
                  extracted = '{"meeting": "Board of Supervisors",
                                "reasons": [{"term": "data center"}]}'
            where site_id = %s""",
        [site],
    )
    with as_anon(db):
        rows = db.execute("select county_fips from public.upcoming_meetings()").fetchall()
    assert (LOUDOUN,) in rows


# --- holding a state, which no state is under now ----------------------------------------------


def test_the_public_counts_leave_a_held_state_out(db, held):
    virginia_site(db)
    make_site(db, "A Texas tract")
    with as_anon(db):
        rows = db.execute("select county_fips, state from public.county_record_counts()").fetchall()
        months = db.execute(
            "select county_fips from public.county_record_counts_by_month()"
        ).fetchall()
    assert (HOOD, "TX") in rows
    assert not any(state == "VA" for _fips, state in rows)
    assert (HOOD,) in months and (LOUDOUN,) not in months


def test_a_signed_in_reader_who_is_no_reviewer_sees_the_same_as_the_public(db, held):
    virginia_site(db)
    reader = make_user(db, "reader", verified=True)
    with as_user(db, reader):
        rows = db.execute("select state from public.county_record_counts()").fetchall()
    assert ("VA",) not in rows


def test_an_approved_reviewer_gets_every_states_counts(db):
    virginia_site(db)
    make_site(db, "A Texas tract")
    reviewer = make_reviewer(db)
    with as_user(db, reviewer):
        rows = db.execute("select * from public.review_county_record_counts()").fetchall()
    found = {fips: (state, n) for fips, state, n in rows}
    assert found[LOUDOUN] == ("VA", 1)
    assert found[HOOD][0] == "TX"


def test_an_administrator_gets_them_too(db):
    virginia_site(db)
    admin = make_reviewer(db, role="admin")
    with as_user(db, admin):
        rows = db.execute("select county_fips from public.review_county_record_counts()").fetchall()
    assert (LOUDOUN,) in rows


@pytest.mark.parametrize("status", ["pending", "suspended"])
def test_a_reviewer_who_is_not_approved_gets_nothing(db, status):
    virginia_site(db)
    make_site(db, "A Texas tract")
    person = make_reviewer(db, status=status)
    with as_user(db, person):
        rows = db.execute("select * from public.review_county_record_counts()").fetchall()
    assert rows == []


def test_a_reader_with_an_account_gets_nothing_from_the_reviewers_counts(db):
    virginia_site(db)
    reader = make_user(db, "reader", verified=True)
    with as_user(db, reader):
        rows = db.execute("select * from public.review_county_record_counts()").fetchall()
    assert rows == []


def test_the_public_cannot_call_the_reviewers_counts(db):
    virginia_site(db)
    with as_anon(db):
        assert refused(db, "select * from public.review_county_record_counts()")


def test_no_alert_in_a_held_state_can_be_published(db, held):
    """Not by an administrator, and not with every reviewer's acceptance."""
    admin = make_reviewer(db, role="admin")
    reviewer = make_reviewer(db)
    site = virginia_site(db)
    confirm(db, reviewer, site)
    with as_user(db, admin):
        with (
            pytest.raises(psycopg.errors.CheckViolation, match="reviewers only"),
            db.transaction(),
        ):
            db.execute(
                """insert into public.alerts (site_id, headline, body, published_at)
                       values (%s, 'Records in Loudoun County', 'Body', now())""",
                [site],
            )
        # A draft may be written and kept. Publishing it is what is refused.
        draft = db.execute(
            "insert into public.alerts (site_id, headline, body) values (%s, 'Draft', 'Body') "
            "returning id",
            [site],
        ).fetchone()[0]
        with (
            pytest.raises(psycopg.errors.CheckViolation, match="reviewers only"),
            db.transaction(),
        ):
            db.execute("update public.alerts set published_at = now() where id = %s", [draft])
    with as_anon(db):
        seen = db.execute(
            "select count(*) from public.public_alerts where site_id = %s", [site]
        ).fetchone()[0]
    assert seen == 0
    assert db.execute("select status from public.sites where id = %s", [site]).fetchone()[0] != (
        "confirmed"
    )


def test_an_alert_in_a_public_state_still_publishes(db):
    admin = make_reviewer(db, role="admin")
    reviewer = make_reviewer(db)
    site = make_site(db, "A Texas tract")
    confirm(db, reviewer, site)
    with as_user(db, admin):
        db.execute(
            """insert into public.alerts (site_id, headline, body, published_at)
               values (%s, 'Records in Hood County', 'Body', now())""",
            [site],
        )
    with as_anon(db):
        seen = db.execute(
            "select count(*) from public.public_alerts where site_id = %s", [site]
        ).fetchone()[0]
    assert seen == 1


def test_a_reviewer_reads_a_held_states_sites_like_any_other(db):
    site = virginia_site(db)
    reviewer = make_reviewer(db)
    with as_user(db, reviewer):
        got = db.execute("select state from public.sites where id = %s", [site]).fetchone()
    assert got == ("VA",)
    with as_anon(db):
        assert refused(db, "select state from public.sites")


def test_the_public_meetings_list_leaves_a_held_state_out(db, held):
    site = virginia_site(db)
    db.execute(
        """update public.signals
              set signal_type = 'agenda_keyword', event_date = current_date + 7,
                  extracted = '{"meeting": "Board of Supervisors",
                                "reasons": [{"term": "data center"}]}'
            where site_id = %s""",
        [site],
    )
    with as_anon(db):
        rows = db.execute("select county_fips from public.upcoming_meetings()").fetchall()
    assert (LOUDOUN,) not in rows


def test_the_site_and_the_database_hold_the_same_states(db):
    """scripts/export_web_data.py keeps a held state off the public pages. The database keeps it
    out of the public counts. One list must not move without the other."""
    import sys
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).parents[2] / "scripts"))
    import export_web_data as export

    for code, _name in export.STATES:
        public = db.execute("select private.state_is_public(%s)", [code]).fetchone()[0]
        assert public == (code not in export.HELD), code
