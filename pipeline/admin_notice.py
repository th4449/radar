"""Tell administrators by email when a person applies to review.

Asked for by the owner on November 30, 2026: a person signed in to apply, and no administrator
heard of it. An application showed on the administrator's desk and nowhere else.

Each run finds the applications still pending and not yet told, emails each approved
administrator whose address is verified, and records that it did, in the same transaction. A
failure records nothing, so the next run tries again. Each application is told once.

**Sending is the owner's decision.** The job sends only when all of these are true:

1. The setting `RADAR_ADMIN_NOTICE_LIVE` is the word true. A repository variable, apart from
   the switch for subscribers' alerts, so either can be on without the other.
2. `RESEND_API_KEY` holds the provider's key. A secret.
3. `config/email.yaml` gives the site's address and the address emails are from.

Otherwise the run is a dry run: it counts and records nothing.

The email names nobody. It says how many applied and links the administrator's desk, which shows
who. Errors name the provider's answer, never an address or the key. The job connects as the
database's owner through DATABASE_URL, like the processing job.
"""

from __future__ import annotations

import argparse
import contextlib
import hashlib
import os
import sys
import uuid
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass

import httpx
import psycopg

from pipeline.config import EmailFile, load_email

BATCH_ADDRESS = "https://api.resend.com/emails/batch"
PRODUCT = "Data Center Early Warning Radar"


class NotSent(RuntimeError):
    """Nothing was handed to the provider, or the provider did not take all of it."""


@dataclass(frozen=True)
class Admin:
    user_id: object
    email: str


@dataclass(frozen=True)
class Report:
    due: int
    admins: int
    sent: bool
    dry_run: bool


# --- the words ----------------------------------------------------------------------------------


def render(count: int, settings: EmailFile) -> tuple[str, str]:
    """The subject and text. They say how many applied and where to look, and name nobody."""
    if count == 1:
        subject, who = "A person applied to review for the radar", "A person has"
    else:
        subject, who = f"{count} people applied to review for the radar", f"{count} people have"
    text = "\n".join(
        [
            f"{who} applied to review for the {PRODUCT}.",
            "",
            "Open the administrator's desk to read each application and approve or decline it:",
            f"{settings.site_url}/review/admin/",
            "",
            "This email names nobody. The desk shows who applied.",
            "",
            "-- ",
            f"You get this email because you are an administrator of the {PRODUCT}, "
            f"from {settings.organization}.",
        ]
    )
    return subject, text


# --- the provider -------------------------------------------------------------------------------


class Notifier:
    def __init__(
        self,
        api_key: str,
        settings: EmailFile,
        *,
        transport: httpx.BaseTransport | None = None,
        timeout: float = 60.0,
    ) -> None:
        missing = settings.missing()
        if missing:
            raise NotSent(f"config/email.yaml does not set: {', '.join(missing)}")
        self._from = f"{settings.organization} <{settings.from_address}>"
        self._client = httpx.Client(
            headers={"Authorization": f"Bearer {api_key}"}, transport=transport, timeout=timeout
        )

    def __repr__(self) -> str:
        return "Notifier()"

    def send(self, admins: Sequence[Admin], subject: str, text: str, key: str) -> None:
        """One email to each administrator, in one request. Raise if any was not taken."""
        if not admins:
            raise NotSent("no administrator with a verified address to tell")
        payload = [
            {"from": self._from, "to": [a.email], "subject": subject, "text": text} for a in admins
        ]
        try:
            response = self._client.post(
                BATCH_ADDRESS, json=payload, headers={"Idempotency-Key": key}
            )
        except httpx.HTTPError as exc:
            raise NotSent(f"the provider could not be reached: {type(exc).__name__}") from None
        if not response.is_success:
            name = ""
            with contextlib.suppress(ValueError, AttributeError):
                name = str(response.json().get("name") or "")
            raise NotSent(f"the provider refused the batch: {response.status_code} {name}".strip())
        try:
            taken = len(response.json()["data"])
        except (ValueError, KeyError, TypeError):
            raise NotSent("the provider's answer could not be read") from None
        if taken != len(payload):
            raise NotSent(f"the provider took {taken} of {len(payload)} emails")


def notifier_from_env(settings: EmailFile, env: Mapping[str, str] | None = None) -> Notifier:
    """A notifier, if the owner has set every lock. Raises NotSent and says which is open."""
    env = os.environ if env is None else env
    if (env.get("RADAR_ADMIN_NOTICE_LIVE") or "").strip() != "true":
        raise NotSent(
            "RADAR_ADMIN_NOTICE_LIVE is not set to true. Sending is the owner's decision."
        )
    key = (env.get("RESEND_API_KEY") or "").strip()
    if not key:
        raise NotSent("RESEND_API_KEY is not set.")
    return Notifier(key, settings)


# --- the database -------------------------------------------------------------------------------


def due(conn: psycopg.Connection) -> list[uuid.UUID]:
    """Pending applications no administrator has been told of, oldest first."""
    rows = conn.execute(
        """select r.user_id
             from public.reviewers r
             left join private.reviewer_notices n on n.user_id = r.user_id
            where r.status = 'pending' and n.user_id is null
            order by r.applied_at, r.user_id"""
    ).fetchall()
    return [row[0] for row in rows]


def admins(conn: psycopg.Connection) -> list[Admin]:
    """Approved administrators whose address the sign-in service has verified."""
    rows = conn.execute(
        """select r.user_id, u.email
             from public.reviewers r
             join auth.users u on u.id = r.user_id
            where r.role = 'admin' and r.status = 'approved'
              and u.email is not null and u.email_confirmed_at is not null
            order by r.approved_at nulls last, r.user_id"""
    ).fetchall()
    return [Admin(user_id, email) for user_id, email in rows]


def run(
    conn: psycopg.Connection,
    settings: EmailFile,
    notifier: Notifier | None,
    *,
    only: Iterable[uuid.UUID] | None = None,
) -> Report:
    """Tell the administrators of every application due. With no notifier, count only.

    `only` limits the run to some applications. The tests use it, since the local database may
    hold other tests' reviewers.
    """
    with conn.transaction():
        # Two runs at once would tell the same application twice.
        conn.execute("select pg_advisory_xact_lock(hashtext('radar.admin_notice'))")
        pending = due(conn)
        if only is not None:
            keep = set(only)
            pending = [p for p in pending if p in keep]
        if not pending:
            return Report(due=0, admins=0, sent=False, dry_run=notifier is None)
        to = admins(conn)
        if notifier is None:
            return Report(due=len(pending), admins=len(to), sent=False, dry_run=True)
        subject, text = render(len(pending), settings)
        key = (
            "radar-admin-notice-"
            + hashlib.sha256("\n".join(sorted(str(p) for p in pending)).encode()).hexdigest()
        )
        notifier.send(to, subject, text, key)
        conn.execute(
            """insert into private.reviewer_notices (user_id)
               select unnest(%s::uuid[]) on conflict do nothing""",
            [pending],
        )
    return Report(due=len(pending), admins=len(to), sent=True, dry_run=False)


def describe(report: Report) -> str:
    """What the run did, in counts. No name and no address."""
    if report.due == 0:
        return "No application waits to be told."
    told = "applications" if report.due != 1 else "application"
    if report.dry_run:
        return (
            f"Dry run: {report.due} {told} would be told to {report.admins} administrators. "
            "Nothing was sent or recorded."
        )
    return f"Told {report.admins} administrators of {report.due} {told}."


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Tell administrators of new applications.")
    parser.add_argument("--send", action="store_true", help="send, if every lock is set")
    args = parser.parse_args(argv)
    database_url = os.environ.get("DATABASE_URL")
    if not database_url:
        print("not started: set DATABASE_URL", file=sys.stderr)
        return 2
    settings = load_email()
    notifier = None
    if args.send:
        try:
            notifier = notifier_from_env(settings)
        except NotSent as exc:
            print(f"not sent: {exc}", file=sys.stderr)
            return 2
    try:
        with psycopg.connect(database_url, autocommit=True) as conn:
            report = run(conn, settings, notifier)
    except NotSent as exc:
        print(f"not sent: {exc}", file=sys.stderr)
        return 1
    print(describe(report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
