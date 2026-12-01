"""The QPQ Tracker's money figures for each state, as anyone may read them. Written first.

On the owner's word, December 1, 2026: connect the radar to the study at purchasingpolicy.org.
The study's feed gives, for a state, what data center payers gave in its filings, the largest
recipients, who are officeholders and candidates, and the state's data center measures. All of
it is already public on the study's own pages.

  public.study_state_money   written by the pipeline only. No one reads the table directly.
  public.study_money(state)  anyone. The newest figures for one state, with the address and
                             retrieval time of the stored copy they came from.
"""

from __future__ import annotations

import uuid

import psycopg
import pytest
from psycopg.types.json import Jsonb

from .conftest import as_anon, as_user, make_user, refused

pytestmark = pytest.mark.db

FEED = "https://www.purchasingpolicy.org/api/v1/data-centers/feed?state=TX"


def stored_copy(conn: psycopg.Connection) -> int:
    source = conn.execute(
        """insert into public.sources (slug, state, name, url, method, cadence, robots_status)
           values (%s, 'US', 'Feed', %s, 'manual', 'weekly', 'not_checked') returning id""",
        [f"us_feed_{uuid.uuid4().hex[:8]}", FEED],
    ).fetchone()[0]
    return conn.execute(
        """insert into public.documents (source_id, url, retrieved_at, sha256, text)
           values (%s, %s, '2026-12-01T10:00:00Z', %s, '') returning id""",
        [source, FEED, uuid.uuid4().hex * 2],
    ).fetchone()[0]


def put(conn: psycopg.Connection, state: str = "TX") -> int:
    doc = stored_copy(conn)
    conn.execute(
        """insert into public.study_state_money (state, document_id, payload)
           values (%s, %s, %s)
           on conflict (state) do update set document_id = excluded.document_id,
                                             payload = excluded.payload""",
        [state, doc, Jsonb({"state": {"code": state, "amount": 6178562.35}, "recipients": []})],
    )
    return doc


def test_anyone_can_read_a_states_figures_with_where_they_came_from(db):
    put(db)
    with as_anon(db):
        row = db.execute("select * from public.study_money('TX')").fetchone()
        names = [c.name for c in db.execute("select * from public.study_money('TX')").description]
    assert names == ["state", "payload", "url", "retrieved_at"]
    assert row[0] == "TX"
    assert row[1]["state"]["amount"] == 6178562.35
    assert row[2] == FEED
    assert row[3].isoformat().startswith("2026-12-01T10:00")


def test_a_state_with_no_figures_gives_nothing(db):
    with as_anon(db):
        assert db.execute("select * from public.study_money('ZZ')").fetchall() == []


def test_one_row_per_state(db):
    put(db)
    put(db)
    assert (
        db.execute("select count(*) from public.study_state_money where state = 'TX'").fetchone()[0]
        == 1
    )


def test_no_one_reads_or_writes_the_table_directly(db):
    put(db)
    user = make_user(db, "money")
    with as_anon(db):
        assert refused(db, "select * from public.study_state_money")
    with as_user(db, user):
        assert refused(db, "select * from public.study_state_money")
        assert refused(
            db,
            "insert into public.study_state_money (state, document_id, payload) "
            "values ('MI', 1, '{}')",
        )


def test_a_state_must_be_two_capital_letters(db):
    doc = stored_copy(db)
    with pytest.raises(psycopg.errors.CheckViolation):
        db.execute(
            "insert into public.study_state_money (state, document_id, payload) "
            "values ('texas', %s, '{}')",
            [doc],
        )
