"""The cross-check reads a published alert and its records from the database. December 2, 2026."""

from __future__ import annotations

import pytest

from collectors.base import LocalArchive, sha256_hex
from pipeline import crosscheck

from .conftest import as_user, confirm, make_reviewer, make_site

pytestmark = pytest.mark.db


def publish(db, headline: str, body: str) -> tuple[int, int]:
    admin = make_reviewer(db, role="admin")
    site = make_site(db, "Checked tract")
    db.execute(
        "update public.documents set text = %s where id = "
        "(select document_id from public.signals where site_id = %s)",
        ["Hood County notice of a hearing on an abatement for 300 acres, permit 177301.", site],
    )
    confirm(db, admin, site)
    with as_user(db, admin):
        alert = db.execute(
            """insert into public.alerts (site_id, headline, body, published_at)
               values (%s, %s, %s, now()) returning id""",
            [site, headline, body],
        ).fetchone()[0]
    return alert, site


def test_an_alert_that_says_only_what_its_record_says_passes(db):
    alert, _ = publish(db, "Abatement hearing in Hood County", "300 acres. Permit 177301.")
    report = crosscheck.check_alert(db, alert)
    assert report.passed, crosscheck.describe([report])


def test_an_alert_that_adds_a_fact_is_held_for_a_person(db):
    alert, _ = publish(db, "Abatement hearing in Hood County", "A 500 MW data center is planned.")
    report = crosscheck.check_alert(db, alert)
    assert not report.passed
    assert {c.text for c in report.unsupported} == {"500 MW", "planned"}


def test_a_record_read_after_publication_is_named(db):
    alert, site = publish(db, "Abatement hearing in Hood County", "300 acres.")
    doc = db.execute(
        "select document_id from public.signals where site_id = %s", [site]
    ).fetchone()[0]
    db.execute(
        "update public.documents set retrieved_at = now() + interval '1 day' where id = %s", [doc]
    )
    report = crosscheck.check_alert(db, alert)
    assert any("after the alert was published" in p for p in report.problems)


def test_a_stored_copy_that_lost_its_fingerprint_is_named(db, tmp_path):
    alert, site = publish(db, "Abatement hearing in Hood County", "300 acres.")
    store = LocalArchive(tmp_path)
    good = b"the notice as it was read"
    path = store.put(sha256_hex(good), good, ".txt")
    db.execute(
        """update public.documents set storage_path = %s, sha256 = %s
           where id = (select document_id from public.signals where site_id = %s)""",
        [path, sha256_hex(good), site],
    )
    assert crosscheck.check_alert(db, alert, store=store).passed
    (tmp_path / path).write_bytes(b"something else")
    report = crosscheck.check_alert(db, alert, store=store)
    assert any("no longer has its fingerprint" in p for p in report.problems)
