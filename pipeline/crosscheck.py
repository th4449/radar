"""Check what an alert says against the records it rests on.

    uv run python -m pipeline.crosscheck --published
    uv run python -m pipeline.crosscheck --alert 12
    uv run python -m pipeline.crosscheck --site 40 --draft draft.txt
    uv run python -m pipeline.crosscheck --published --archive

needs DATABASE_URL. It reads and writes nothing else, sends nothing and asks no site. With
--archive it also reads each stored copy from the archive the settings name. The exit code is 0
when every check passes, 1 when one does not and 2 when it could not start.

An alert's headline and body are written by a person. Every fact in them that a program can
check must be found in at least one record behind the alert, as the radar stored it:

- amounts of money, acres and megawatts, matched by value, so "$1.2 billion" meets
  "$1,200,000,000";
- dates, matched by day, whichever way each writes them;
- companies written with a legal form, matched by name without the form;
- project code names: "Project" and a capitalized word;
- counties: a county the alert names must be the site's own or be named in a record;
- other numbers of three digits or more, such as a permit or docket number;
- words that claim more than a signal: planned, approved, announced and the like. Each must be
  in a record too, so the alert never says a data center is planned unless a source does.

Two checks on the records themselves:

- **No record on a published alert was read after the alert was published.** The alert says a
  reviewer checked each record. A record read later was never checked. (Since December 2,
  2026, pipeline/sites.py keeps new records off an accepted site. This finds any from before.)
- With --archive, **each stored copy still has its fingerprint.** A copy that is missing or
  changed is no longer the record the reviewer read.

A claim that is not found is not proof of an error. The record may write it in a way this
module does not read. A person looks, and either corrects the alert or notes why it stands.
A record that names people is read here like any other and never leaves this machine.
"""

from __future__ import annotations

import argparse
import datetime as dt
import os
import re
import sys
import unicodedata
from collections.abc import Sequence
from dataclasses import dataclass, field
from pathlib import Path

import psycopg

from collectors.base import ArchiveStore, sha256_hex
from collectors.tx.agenda_pages import dates_in
from pipeline.config import load_all_counties
from pipeline.entities import find_companies, match_key
from pipeline.quantities import find_quantities

# Words that say more than a signal can. Each must be found in a record.
STRONG_WORDS = (
    "planned",
    "plans to build",
    "will build",
    "will be built",
    "is building",
    "under construction",
    "approved",
    "announced",
    "confirmed",
)
_STRONG = re.compile(r"\b(" + "|".join(re.escape(w) for w in STRONG_WORDS) + r")\b", re.I)
_CODE_NAME = re.compile(r"\bProject\s+[A-Z][A-Za-z]+\b|\bPROJECT\s+[A-Z]{2,}\b")
_COUNTY = re.compile(r"\b((?:[A-Z][a-z]+\s){0,2}[A-Z][a-z]+)\s+County\b")
# Three digits or more. A comma or point counts as part of a number only between digits, so
# "permit 990011," is read and "1,200" is one number.
_LONG_NUMBER = re.compile(r"(?<![\d$])(?<!\d[.,])(?:\d{1,3}(?:,\d{3})+|\d{3,})(?!\d|[.,]\d)")
_YEAR = re.compile(r"^(?:19|20)\d\d$")
_TOLERANCE = 0.005  # half a percent: "$1.2 billion" for $1,204,000,000 is the same amount


@dataclass(frozen=True)
class Claim:
    kind: str  # money, acres, megawatts, date, company, code_name, county, number, word
    text: str  # as the alert writes it
    found: bool


@dataclass
class Report:
    alert: str  # "alert 12" or "draft for site 40"
    claims: list[Claim] = field(default_factory=list)
    problems: list[str] = field(default_factory=list)

    @property
    def unsupported(self) -> list[Claim]:
        return [c for c in self.claims if not c.found]

    @property
    def passed(self) -> bool:
        return not self.unsupported and not self.problems


# --- reading texts ------------------------------------------------------------------------------


def _plain(text: str) -> str:
    """Lowercase, one kind of dash and quote, a word broken at a line end joined again."""
    text = unicodedata.normalize("NFKC", text)
    text = text.replace("’", "'").replace("‘", "'").replace("“", '"')
    text = text.replace("”", '"')
    text = re.sub(r"[‐-―]", "-", text)
    text = re.sub(r"(\w)-\s*\n\s*(\w)", r"\1\2", text)
    return re.sub(r"\s+", " ", text).lower()


def _squash(text: str) -> str:
    return re.sub(r"[^a-z0-9]", "", _plain(text))


class Sources:
    """The records behind one alert, read once for every claim."""

    def __init__(self, texts: Sequence[str], today: dt.date) -> None:
        joined = "\n\n".join(t for t in texts if t)
        self.plain = _plain(joined)
        self.squashed = _squash(joined)
        self.digits = self.plain.replace(",", "")
        self.amounts: dict[str, list[float]] = {"dollars": [], "acres": [], "megawatts": []}
        for text in texts:
            for q in find_quantities(text or ""):
                self.amounts[q.kind].append(q.value)
                if q.low is not None:
                    self.amounts[q.kind].append(q.low)
        self.dates = {d for text in texts for d in dates_in(text or "", today)}

    def has_amount(self, kind: str, value: float) -> bool:
        return any(abs(v - value) <= _TOLERANCE * max(abs(v), 1.0) for v in self.amounts[kind])

    def has_words(self, words: str) -> bool:
        return _plain(words) in self.plain

    def has_name(self, name: str) -> bool:
        key = _squash(match_key(name))
        return bool(key) and key in self.squashed

    def has_number(self, number: str) -> bool:
        digits = number.replace(",", "")
        return re.search(rf"(?<!\d){digits}(?!\d)", self.digits) is not None


# --- the claims ---------------------------------------------------------------------------------


_KIND = {"dollars": "money", "acres": "acres", "megawatts": "megawatts"}


def check_text(
    text: str, records: Sequence[str], county: str | None, today: dt.date | None = None
) -> list[Claim]:
    """Every checkable claim in an alert's text, each marked found or not in the records.

    `county` is the site's own county, as "Hood". A county the alert names is found when it is
    that county or a record names it.
    """
    today = today or dt.date.today()
    sources = Sources(records, today)
    claims: list[Claim] = []
    taken: list[tuple[int, int]] = []  # characters a claim already holds

    def take(start: int, end: int) -> bool:
        if any(start < e and s < end for s, e in taken):
            return False
        taken.append((start, end))
        return True

    for q in find_quantities(text):
        if take(q.start, q.end):
            claims.append(Claim(_KIND[q.kind], q.text, sources.has_amount(q.kind, q.value)))
    for pattern, _parts in _date_patterns():
        for m in pattern.finditer(text):
            if not take(m.start(), m.end()):
                continue
            days = dates_in(m.group(0), today)
            claims.append(Claim("date", m.group(0), bool(days) and days[0] in sources.dates))
    for name in find_companies(text):
        claims.append(Claim("company", name, sources.has_name(name)))
    for m in _CODE_NAME.finditer(text):
        claims.append(Claim("code_name", m.group(0), sources.has_words(m.group(0))))
    for m in _COUNTY.finditer(text):
        named = m.group(1)
        same = county is not None and _plain(named) == _plain(county)
        claims.append(Claim("county", m.group(0), same or sources.has_words(m.group(0))))
    for m in _LONG_NUMBER.finditer(text):
        if _YEAR.match(m.group(0)) or not take(m.start(), m.end()):
            continue
        claims.append(Claim("number", m.group(0), sources.has_number(m.group(0))))
    for m in _STRONG.finditer(text):
        claims.append(Claim("word", m.group(0), sources.has_words(m.group(0))))
    return claims


def _date_patterns():
    """The date patterns the agenda reader uses, so both sides read a date the same way."""
    from collectors.tx.agenda_pages import _DATES

    return _DATES


# --- the database -------------------------------------------------------------------------------


def county_names() -> dict[str, str]:
    names: dict[str, str] = {}
    for state in ("TX", "MI"):
        for c in load_all_counties(state).counties:
            names[c.fips] = c.name
    return names


def check_alert(
    conn: psycopg.Connection,
    alert_id: int,
    *,
    draft: str | None = None,
    site_id: int | None = None,
    store: ArchiveStore | None = None,
    today: dt.date | None = None,
) -> Report:
    """Check one stored alert, or a draft for a site that has no alert yet."""
    if draft is None:
        row = conn.execute(
            """select a.headline, a.body, a.published_at, s.id, s.county_fips
               from public.alerts a join public.sites s on s.id = a.site_id
               where a.id = %s""",
            [alert_id],
        ).fetchone()
        if row is None:
            return Report(f"alert {alert_id}", problems=["no such alert"])
        headline, body, published_at, site, fips = row
        report = Report(f"alert {alert_id}")
        text = f"{headline}\n\n{body}"
    else:
        row = conn.execute(
            "select id, county_fips from public.sites where id = %s", [site_id]
        ).fetchone()
        if row is None:
            return Report(f"draft for site {site_id}", problems=["no such site"])
        site, fips = row
        published_at = None
        report = Report(f"draft for site {site_id}")
        text = draft

    records = conn.execute(
        """select distinct d.id, d.url, d.retrieved_at, d.sha256, d.storage_path,
                  coalesce(d.text, '')
           from public.signals sg join public.documents d on d.id = sg.document_id
           where sg.site_id = %s
           order by d.id""",
        [site],
    ).fetchall()
    if not records:
        report.problems.append("the site holds no record")
    names = county_names()
    report.claims = check_text(text, [r[5] for r in records], names.get(fips or ""), today)

    for doc_id, url, retrieved_at, sha256, storage_path, _ in records:
        if published_at is not None and retrieved_at > published_at:
            report.problems.append(
                f"document {doc_id} was read {retrieved_at:%Y-%m-%d %H:%M} UTC, after the alert "
                f"was published: no reviewer checked it ({url})"
            )
        if store is not None:
            if not storage_path:
                report.problems.append(f"document {doc_id} has no stored copy ({url})")
                continue
            try:
                body = store.get(storage_path)
            except Exception as exc:  # noqa: BLE001 - any failure: the copy cannot be shown
                report.problems.append(
                    f"document {doc_id}: the stored copy could not be read: {exc}"
                )
                continue
            if sha256_hex(body) != sha256:
                report.problems.append(
                    f"document {doc_id}: the stored copy no longer has its fingerprint ({url})"
                )
    return report


def published_alerts(conn: psycopg.Connection) -> list[int]:
    rows = conn.execute(
        "select id from public.alerts where published_at is not null order by id"
    ).fetchall()
    return [r[0] for r in rows]


def describe(reports: Sequence[Report]) -> str:
    """What a person reads. Claims are quoted as the alert writes them."""
    lines: list[str] = []
    failed = [r for r in reports if not r.passed]
    lines.append(f"{len(reports) - len(failed)} of {len(reports)} checked alerts pass.")
    for r in reports:
        found = sum(c.found for c in r.claims)
        status = "passes" if r.passed else "NEEDS A PERSON"
        lines.append("")
        lines.append(
            f"{r.alert}: {status}. {found} of {len(r.claims)} claims found in its records."
        )
        for c in r.unsupported:
            lines.append(f"  not found in any record ({c.kind}): {c.text}")
        for p in r.problems:
            lines.append(f"  {p}")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check alerts against the records they rest on.")
    which = parser.add_mutually_exclusive_group(required=True)
    which.add_argument("--published", action="store_true", help="every published alert")
    which.add_argument("--alert", type=int, help="one alert by its number")
    which.add_argument("--site", type=int, help="a site, with --draft")
    parser.add_argument("--draft", type=Path, help="a file holding a draft headline and body")
    parser.add_argument("--archive", action="store_true", help="also check each stored copy")
    args = parser.parse_args(argv)
    if args.site is not None and args.draft is None:
        parser.error("--site needs --draft")
    database_url = os.environ.get("DATABASE_URL")
    if not database_url:
        print("not started: set DATABASE_URL", file=sys.stderr)
        return 2
    store = None
    if args.archive:
        from collectors.hosted_archive import NotConfigured, archive_from_env

        try:
            store = archive_from_env()
        except NotConfigured as exc:
            print(f"not started: {exc}", file=sys.stderr)
            return 2
    with psycopg.connect(database_url) as conn:
        conn.read_only = True
        if args.site is not None:
            draft = args.draft.read_text()
            reports = [check_alert(conn, 0, draft=draft, site_id=args.site, store=store)]
        else:
            ids = published_alerts(conn) if args.published else [args.alert]
            reports = [check_alert(conn, i, store=store) for i in ids]
    print(describe(reports))
    return 0 if all(r.passed for r in reports) else 1


if __name__ == "__main__":
    raise SystemExit(main())
