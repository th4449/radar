"""Who the administrators' notice tells, and what it records. Written before the code.

A person who applies to review is told to the administrators once. Run against the local
database only. Every address is made up.
"""

from __future__ import annotations

import pytest

from pipeline import admin_notice
from pipeline.admin_notice import NotSent
from pipeline.config import load_email

from .conftest import as_anon, as_user, make_reviewer, make_user, refused

SETTINGS = load_email().model_copy(
    update={"site_url": "https://radar.example.org", "from_address": "alerts@radar.example.org"}
)


class Outbox:
    def __init__(self, fail: bool = False) -> None:
        self.sent: list[tuple[list[str], str, str, str]] = []
        self.fail = fail

    def send(self, admins, subject, text, key) -> None:
        if not admins:
            raise NotSent("no administrator with a verified address to tell")
        if self.fail:
            raise NotSent("the provider refused the batch: 500")
        self.sent.append(([a.email for a in admins], subject, text, key))


def applicant(conn, verified: bool = True):
    uid = make_user(conn, "applicant", verified=verified)
    conn.execute(
        """insert into public.reviewers (user_id, display_name, agreed_terms_at)
           values (%s, 'An applicant', now())""",
        [uid],
    )
    return uid


def admin(conn, verified: bool = True, status: str = "approved"):
    uid = make_reviewer(conn, status=status, role="admin")
    if verified:
        conn.execute("update auth.users set email_confirmed_at = now() where id = %s", [uid])
    return uid


def addresses(conn, *uids):
    return sorted(
        r[0] for r in conn.execute("select email from auth.users where id = any(%s)", [list(uids)])
    )


def only_ours(conn, uids):
    """The local database may hold reviewers of other tests' making. Look at ours alone."""
    return [u for u in admin_notice.due(conn) if u in uids]


def test_an_application_is_due_until_it_has_been_told_and_then_never_again(db):
    boss = admin(db)
    person = applicant(db)
    assert only_ours(db, {person}) == [person]
    outbox = Outbox()
    report = admin_notice.run(db, SETTINGS, outbox, only=[person])
    assert (report.due, report.sent) == (1, True)
    (to, subject, text, key) = outbox.sent[0]
    assert addresses(db, boss)[0] in to
    assert subject == "A person applied to review for the radar"
    assert key.startswith("radar-admin-notice-")
    assert only_ours(db, {person}) == []
    again = admin_notice.run(db, SETTINGS, outbox, only=[person])
    assert (again.due, again.sent, len(outbox.sent)) == (0, False, 1)


def test_a_dry_run_counts_and_records_nothing(db):
    admin(db)
    person = applicant(db)
    report = admin_notice.run(db, SETTINGS, None, only=[person])
    assert (report.due, report.sent, report.dry_run) == (1, False, True)
    assert only_ours(db, {person}) == [person]


def test_a_provider_failure_records_nothing_so_the_next_run_tries_again(db):
    admin(db)
    person = applicant(db)
    with pytest.raises(NotSent):
        admin_notice.run(db, SETTINGS, Outbox(fail=True), only=[person])
    assert only_ours(db, {person}) == [person]


def test_only_a_pending_application_is_due(db):
    approved = make_reviewer(db, status="approved")
    suspended = make_reviewer(db, status="suspended")
    signed_in_only = make_user(db, "never-applied", verified=True)
    assert only_ours(db, {approved, suspended, signed_in_only}) == []


def test_only_approved_administrators_with_a_verified_address_are_told(db):
    told = admin(db)
    unverified = admin(db, verified=False)
    suspended = admin(db, status="suspended")
    plain_reviewer = make_reviewer(db, status="approved")
    db.execute("update auth.users set email_confirmed_at = now() where id = %s", [plain_reviewer])
    ids = {a.user_id for a in admin_notice.admins(db)}
    assert told in ids
    assert not ids & {unverified, suspended, plain_reviewer}


def test_nobody_reads_the_record_of_what_was_told_but_the_owner(db):
    person = applicant(db)
    db.execute(
        "insert into private.reviewer_notices (user_id) values (%s) on conflict do nothing",
        [person],
    )
    with as_anon(db):
        assert refused(db, "select * from private.reviewer_notices")
    with as_user(db, person):
        assert refused(db, "select * from private.reviewer_notices")
        assert refused(db, "insert into private.reviewer_notices (user_id) values (%s)", [person])
