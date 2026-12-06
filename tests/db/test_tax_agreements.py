"""State tax agreements: the table is the reviewers', the list and the files are public.

On the owner's word of December 3, 2026, the agreements a state agency released under a records
request were kept for reviewers: one row per agreement, under the county the agreement names,
with the released file beside it. They are reference records. They make no signal and change
no score.

On the owner's word of December 6, 2026 they are public: "These are all public files. The
actual files can go online." The tests for that were written before its migration.

  Anyone reads the list of a state's agreements, each with the place of its released file.
  Anyone may open the stored file of an agreement, and no other file in the archive.
  A file marked restricted is the administrators' alone, and the list withholds its place.
  The table itself is still read by approved reviewers only, and written by no one but a job.
  An agreement adds nothing to the public counts.
"""

from __future__ import annotations

import uuid

import psycopg
import pytest

from .conftest import as_anon, as_user, make_reviewer, make_user, refused

pytestmark = pytest.mark.db

LOUDOUN = "51107"
PRINCE_WILLIAM = "51153"


def stored_document(conn: psycopg.Connection, restricted: bool = False) -> tuple[int, str]:
    """A document of a Virginia source with its file in the archive bucket."""
    source = conn.execute(
        """insert into public.sources (slug, state, name, url, method, cadence, robots_status)
           values (%s, 'VA', 'Test source', 'https://example.gov/agreements', 'manual', 'once',
                   'not_checked') returning id""",
        [f"va_test_{uuid.uuid4().hex[:8]}"],
    ).fetchone()[0]
    sha = uuid.uuid4().hex * 2
    path = f"{sha[:2]}/{sha}.pdf"
    doc = conn.execute(
        """insert into public.documents
             (source_id, url, retrieved_at, sha256, storage_path, restricted)
           values (%s, 'https://example.gov/agreements', now(), %s, %s, %s) returning id""",
        [source, sha, path, restricted],
    ).fetchone()[0]
    conn.execute("insert into storage.objects (bucket_id, name) values ('archive', %s)", [path])
    return doc, path


def agreement(
    conn: psycopg.Connection, fips: str | None = LOUDOUN, restricted: bool = False
) -> tuple[int, str]:
    """One agreement and the path of its stored file."""
    doc, path = stored_document(conn, restricted)
    row = conn.execute(
        """insert into public.tax_agreements
             (document_id, state, county_fips, program, kind, company, dated,
              capital_investment, new_jobs, performance_date, note)
           values (%s, 'VA', %s, 'sales_tax_exemption', 'Colocation', 'Example Data LLC',
                   '2024-07-01', '$150,000,000', 50, 'June 30, 2029', '')
           returning id""",
        [doc, fips],
    ).fetchone()[0]
    return row, path


def agreements_seen(conn: psycopg.Connection) -> int:
    """How many of this test's agreements the current role reads. The database may hold real
    ones too. A role with no right to the table reads 0."""
    try:
        with conn.transaction():
            return conn.execute(
                "select count(*) from public.tax_agreements where company = 'Example Data LLC'"
            ).fetchone()[0]
    except psycopg.errors.InsufficientPrivilege:
        return 0


def files_seen(conn: psycopg.Connection, path: str) -> int:
    """How many archive files of that path the current role may open."""
    try:
        with conn.transaction():
            return conn.execute(
                "select count(*) from storage.objects where bucket_id = 'archive' and name = %s",
                [path],
            ).fetchone()[0]
    except psycopg.errors.InsufficientPrivilege:
        return 0


# --- the table ----------------------------------------------------------------------------------


def test_a_visitor_reads_no_agreement(db):
    agreement(db)
    with as_anon(db):
        assert agreements_seen(db) == 0


def test_a_signed_in_account_that_is_not_a_reviewer_reads_none(db):
    agreement(db)
    with as_user(db, make_user(db, "reader", verified=True)):
        assert agreements_seen(db) == 0


@pytest.mark.parametrize("status", ["pending", "suspended"])
def test_a_reviewer_who_is_not_approved_reads_none(db, status):
    agreement(db)
    with as_user(db, make_reviewer(db, status=status)):
        assert agreements_seen(db) == 0


def test_an_approved_reviewer_reads_the_agreement_and_its_terms(db):
    row, _ = agreement(db, PRINCE_WILLIAM)
    with as_user(db, make_reviewer(db)):
        found = db.execute(
            """select county_fips, company, dated, capital_investment, new_jobs, performance_date
               from public.tax_agreements where id = %s""",
            [row],
        ).fetchone()
    assert found == (
        PRINCE_WILLIAM, "Example Data LLC", "2024-07-01", "$150,000,000", 50, "June 30, 2029",
    )  # fmt: skip


def test_an_administrator_reads_it_too(db):
    agreement(db)
    with as_user(db, make_reviewer(db, role="admin")):
        assert agreements_seen(db) == 1


def test_a_reviewer_writes_no_agreement(db):
    row, _ = agreement(db)
    doc, _ = stored_document(db)
    with as_user(db, make_reviewer(db)):
        assert refused(
            db,
            """insert into public.tax_agreements
                 (document_id, state, county_fips, program, kind, company, dated)
               values (%s, 'VA', %s, 'sales_tax_exemption', 'Colocation', 'Made up',
                       '2026-01-01')""",
            [doc, LOUDOUN],
        )
        assert refused(
            db, "update public.tax_agreements set company = 'Changed' where id = %s", [row]
        )
        assert refused(db, "delete from public.tax_agreements where id = %s", [row])


def test_a_county_of_another_state_is_refused(db):
    doc, _ = stored_document(db)
    with pytest.raises(psycopg.errors.CheckViolation):
        db.execute(
            """insert into public.tax_agreements
                 (document_id, state, county_fips, program, kind, company, dated)
               values (%s, 'VA', '48221', 'sales_tax_exemption', 'Colocation', 'x',
                       '2026-01-01')""",
            [doc],
        )


def test_an_agreement_may_name_no_county(db):
    """One agreement in the first release names no locality."""
    row, _ = agreement(db, None)
    assert row > 0


def test_a_date_may_lack_its_day_and_nothing_looser(db):
    doc, _ = stored_document(db)
    db.execute(
        """insert into public.tax_agreements
             (document_id, state, county_fips, program, kind, company, dated)
           values (%s, 'VA', %s, 'sales_tax_exemption', 'Colocation', 'x', '2013-08')""",
        [doc, LOUDOUN],
    )
    other, _ = stored_document(db)
    with pytest.raises(psycopg.errors.CheckViolation):
        db.execute(
            """insert into public.tax_agreements
                 (document_id, state, county_fips, program, kind, company, dated)
               values (%s, 'VA', %s, 'sales_tax_exemption', 'Colocation', 'x', 'May 2011')""",
            [other, LOUDOUN],
        )


def test_one_file_is_one_agreement(db):
    doc, _ = stored_document(db)
    insert = """insert into public.tax_agreements
                  (document_id, state, county_fips, program, kind, company, dated)
                values (%s, 'VA', %s, 'sales_tax_exemption', 'Colocation', 'x', '2026-01-01')"""
    db.execute(insert, [doc, LOUDOUN])
    with pytest.raises(psycopg.errors.UniqueViolation):
        db.execute(insert, [doc, LOUDOUN])


# --- the public list ----------------------------------------------------------------------------


def listed(conn: psycopg.Connection, state: str = "VA") -> list[dict]:
    """This test's agreements as the public list gives them."""
    rows = conn.execute(
        "select to_jsonb(l) from public.tax_agreement_list(%s) l where l.company = %s",
        [state, "Example Data LLC"],
    ).fetchall()
    return [r[0] for r in rows]


def test_anyone_reads_the_list_with_each_agreements_terms_and_file(db):
    row, path = agreement(db, PRINCE_WILLIAM)
    for role in (as_anon(db), as_user(db, make_user(db, "reader", verified=True))):
        with role:
            (found,) = listed(db)
            assert found == {
                "id": row, "state": "VA", "county_fips": PRINCE_WILLIAM,
                "program": "sales_tax_exemption", "kind": "Colocation",
                "company": "Example Data LLC", "dated": "2024-07-01",
                "capital_investment": "$150,000,000", "new_jobs": 50,
                "performance_date": "June 30, 2029", "note": "", "storage_path": path,
            }  # fmt: skip


def test_the_list_withholds_the_place_of_a_restricted_file(db):
    agreement(db, restricted=True)
    with as_anon(db):
        (found,) = listed(db)
        assert found["storage_path"] is None and found["company"] == "Example Data LLC"


def test_the_list_is_one_states(db):
    agreement(db)
    with as_anon(db):
        assert listed(db, "TX") == []
        assert len(listed(db, "VA")) == 1


def test_the_table_itself_is_still_the_reviewers(db):
    """The public reads through the list. It gets no right to the table or to documents."""
    agreement(db)
    with as_anon(db):
        assert agreements_seen(db) == 0
        assert refused(db, "select storage_path from public.documents limit 1")
    with as_user(db, make_reviewer(db)):
        assert agreements_seen(db) == 1


# --- the stored files ---------------------------------------------------------------------------


def test_a_reviewer_may_open_an_agreements_file(db):
    _, path = agreement(db)
    with as_user(db, make_reviewer(db)):
        assert files_seen(db, path) == 1


def test_a_reviewer_may_open_no_other_file_in_the_archive(db):
    """Every other stored file stays as it was: only the service key reads it."""
    agreement(db)
    _, other = stored_document(db)
    with as_user(db, make_reviewer(db)):
        assert files_seen(db, other) == 0


def test_an_administrator_may_open_no_other_file_either(db):
    _, other = stored_document(db)
    with as_user(db, make_reviewer(db, role="admin")):
        assert files_seen(db, other) == 0


def test_a_visitor_may_open_an_agreements_file(db):
    _, path = agreement(db)
    with as_anon(db):
        assert files_seen(db, path) == 1


def test_a_visitor_opens_no_other_file_in_the_archive(db):
    """Every other stored file stays as it was: only the service key reads it."""
    agreement(db)
    _, other = stored_document(db)
    with as_anon(db):
        assert files_seen(db, other) == 0
    with as_user(db, make_user(db, "reader", verified=True)):
        assert files_seen(db, other) == 0


def test_an_account_that_is_not_a_reviewer_may_open_an_agreements_file(db):
    _, path = agreement(db)
    with as_user(db, make_user(db, "reader", verified=True)):
        assert files_seen(db, path) == 1


@pytest.mark.parametrize("status", ["pending", "suspended"])
def test_a_reviewer_who_is_not_approved_opens_it_as_anyone_does(db, status):
    _, path = agreement(db)
    _, other = stored_document(db)
    with as_user(db, make_reviewer(db, status=status)):
        assert files_seen(db, path) == 1
        assert files_seen(db, other) == 0


def test_a_restricted_file_is_the_administrators_alone(db):
    _, path = agreement(db, restricted=True)
    with as_anon(db):
        assert files_seen(db, path) == 0
    with as_user(db, make_user(db, "reader", verified=True)):
        assert files_seen(db, path) == 0
    with as_user(db, make_reviewer(db)):
        assert files_seen(db, path) == 0
    with as_user(db, make_reviewer(db, role="admin")):
        assert files_seen(db, path) == 1


def test_a_visitor_changes_and_removes_no_file(db):
    _, path = agreement(db)
    with as_anon(db):
        assert refused(db, "delete from storage.objects where name = %s", [path])
        assert refused(
            db, "update storage.objects set name = 'aa/moved.pdf' where name = %s", [path]
        )
        assert refused(
            db, "insert into storage.objects (bucket_id, name) values ('archive', 'aa/new.pdf')"
        )


def test_a_reviewer_changes_and_removes_no_file(db):
    _, path = agreement(db)
    with as_user(db, make_reviewer(db)):
        assert refused(db, "delete from storage.objects where name = %s", [path])
        assert refused(
            db, "update storage.objects set name = 'aa/moved.pdf' where name = %s", [path]
        )
        assert refused(
            db, "insert into storage.objects (bucket_id, name) values ('archive', 'aa/new.pdf')"
        )


# --- the public counts --------------------------------------------------------------------------


def test_an_agreement_adds_nothing_to_the_public_counts(db):
    with as_anon(db):
        before = db.execute("select * from public.county_record_counts()").fetchall()
    agreement(db)
    agreement(db, PRINCE_WILLIAM)
    with as_anon(db):
        after = db.execute("select * from public.county_record_counts()").fetchall()
    assert after == before


def test_an_agreement_adds_nothing_to_the_reviewers_counts_either(db):
    """It is a reference record. It makes no signal and no site."""
    reviewer = make_reviewer(db)
    with as_user(db, reviewer):
        before = db.execute("select * from public.review_county_record_counts()").fetchall()
    agreement(db)
    with as_user(db, reviewer):
        after = db.execute("select * from public.review_county_record_counts()").fetchall()
    assert after == before


def test_a_visitor_still_has_no_right_to_the_private_schema(db):
    """Several functions there keep the default right to run. The public file policy calls a
    check in the public schema, so a visitor is given no way in."""
    assert db.execute("select has_schema_privilege('anon', 'private', 'usage')").fetchone() == (
        False,
    )
