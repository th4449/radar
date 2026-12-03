"""Loading a records release into the database. See pipeline/agreements.py.

The database may already hold the real release, so each test reads back only its own file.
"""

from __future__ import annotations

import datetime as dt
import hashlib

import psycopg
import pytest

from collectors.base import LocalArchive
from pipeline.agreements import Agreement, load, store_files
from pipeline.config import load_sources

from .conftest import as_anon, as_user, make_reviewer

pytestmark = pytest.mark.db

SOURCE = "va_vedp_exemption_agreements"
RECEIVED = dt.datetime(2026, 12, 3, 19, 59, tzinfo=dt.UTC)


def one(body: bytes, **changes) -> Agreement:
    base = {
        "file": "Example MOU_Redacted.pdf",
        "kind": "Colocation",
        "company": "Example Data LLC",
        "county_fips": "51107",
        "dated": "2024-07-01",
        "capital_investment": "$150,000,000",
        "new_jobs": 50,
        "performance_date": "June 30, 2029",
        "pages": 24,
        "note": "",
        "sha256": hashlib.sha256(body).hexdigest(),
    }
    return Agreement(**{**base, **changes})


def run(db, tmp_path, agreements, bodies):
    said: list[str] = []
    kept = store_files(agreements, bodies, LocalArchive(tmp_path), said.append)
    assert said == [f"stored file {n} of {len(agreements)}" for n in range(1, len(agreements) + 1)]
    return load(
        db,
        source=load_sources().by_id(SOURCE),
        agreements=agreements,
        kept=kept,
        received_at=RECEIVED,
    )


def test_a_release_is_stored_and_a_reviewer_reads_it(db, tmp_path):
    body = b"%PDF-1.7\nan agreement\n"
    a = one(body)
    summary = run(db, tmp_path, [a], {a.sha256: body})
    assert (summary.status, summary.documents_seen, summary.documents_new) == ("ok", 1, 1)
    with as_user(db, make_reviewer(db)):
        found = db.execute(
            """select a.company, a.county_fips, a.program, d.sha256, d.storage_path,
                      d.retrieved_at, d.restricted, d.raw_meta ->> 'obtained',
                      d.raw_meta ->> 'file_name'
                 from public.tax_agreements a join public.documents d on d.id = a.document_id
                where d.sha256 = %s""",
            [a.sha256],
        ).fetchall()
    path = f"{a.sha256[:2]}/{a.sha256}.pdf"
    assert found == [
        ("Example Data LLC", "51107", "sales_tax_exemption", a.sha256, path, RECEIVED, False,
         "records request", "Example MOU_Redacted.pdf")
    ]  # fmt: skip
    assert (tmp_path / path).read_bytes() == body


def test_loading_the_same_release_again_changes_nothing(db, tmp_path):
    body = b"%PDF-1.7\nan agreement\n"
    a = one(body)
    run(db, tmp_path, [a], {a.sha256: body})
    again = run(db, tmp_path, [a], {a.sha256: body})
    assert again.documents_new == 0
    assert db.execute(
        "select count(*), count(distinct a.id) from public.documents d "
        "join public.sources s on s.id = d.source_id "
        "left join public.tax_agreements a on a.document_id = d.id "
        "where s.slug = %s and d.sha256 = %s",
        [SOURCE, a.sha256],
    ).fetchone() == (1, 1)


def test_a_corrected_row_replaces_what_was_stored_for_that_file(db, tmp_path):
    body = b"%PDF-1.7\nan agreement\n"
    run(db, tmp_path, [one(body, dated="2018-05-01")], {one(body).sha256: body})
    run(db, tmp_path, [one(body, dated="2018-05-15", note="Read from the page image.")],
        {one(body).sha256: body})  # fmt: skip
    assert db.execute(
        "select a.dated, a.note from public.tax_agreements a "
        "join public.documents d on d.id = a.document_id where d.sha256 = %s",
        [one(body).sha256],
    ).fetchall() == [("2018-05-15", "Read from the page image.")]


def test_a_release_makes_no_signal_and_no_site(db, tmp_path):
    before = db.execute(
        "select (select count(*) from public.signals), (select count(*) from public.sites)"
    ).fetchone()
    body = b"%PDF-1.7\nan agreement\n"
    a = one(body)
    run(db, tmp_path, [a], {a.sha256: body})
    after = db.execute(
        "select (select count(*) from public.signals), (select count(*) from public.sites)"
    ).fetchone()
    assert after == before


def test_a_visitor_reads_nothing_of_a_loaded_release(db, tmp_path):
    body = b"%PDF-1.7\nan agreement\n"
    a = one(body)
    run(db, tmp_path, [a], {a.sha256: body})
    with as_anon(db):
        with pytest.raises(psycopg.errors.InsufficientPrivilege), db.transaction():
            db.execute("select count(*) from public.documents")
        with pytest.raises(psycopg.errors.InsufficientPrivilege), db.transaction():
            db.execute("select count(*) from public.tax_agreements")
        counts = db.execute("select county_fips from public.county_record_counts()").fetchall()
    assert ("51107",) not in counts
