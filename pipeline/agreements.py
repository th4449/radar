"""Load a release of state tax agreements. No request is made.

    uv run python -m pipeline.agreements va_vedp_exemption_agreements \\
        <the table>.csv <the folder of released files> --received-at 2026-12-03T14:59:00-05:00

A state agency released its data center tax agreements under a records request. A person read
each file and made a table of what each agreement says: docs/sources has the note. This stores
every file in the archive under its hash and writes one row per file in `tax_agreements`,
which only reviewers read. See db/migrations/20261203000003_tax_agreements.sql.

The table and the files stay outside the repository. The table's columns:

    file, kind, company_as_named, county, dated, capital_investment_at_least,
    new_jobs_at_least, performance_date, pages, note, sha256

Every row is checked before anything is stored: the file is there, its hash is the table's,
the county is one of the state's or "none named", and the date is a date. One bad row stops
the load with nothing written. The files are stored first and the rows are then written in
one transaction: all of them or none. Loading the same release again changes nothing, and a
row corrected in the table replaces what was stored for that file.

Nothing here makes a signal or changes a score.

It needs DATABASE_URL and an archive, as a run does. The exit code is 0 when the release is
loaded, 1 when the table or a file is refused and 2 when the command could not start.
"""

from __future__ import annotations

import argparse
import csv
import dataclasses
import datetime as dt
import json
import os
import re
import sys
from collections.abc import Callable
from pathlib import Path
from typing import NamedTuple

import psycopg

from collectors.base import ArchiveStore, RunSummary, sha256_hex
from collectors.hosted_archive import NotConfigured, archive_from_env
from pipeline.config import Source, load_counties, load_sources
from pipeline.store import PostgresSink

RUNNER = "by-hand"
COLUMNS = (
    "file", "kind", "company_as_named", "county", "dated", "capital_investment_at_least",
    "new_jobs_at_least", "performance_date", "pages", "note", "sha256",
)  # fmt: skip
NO_COUNTY = "none named"
# The program is read from the form's own heading.
PROGRAM = {"Single sales factor": "single_sales_factor"}
DATED = re.compile(r"^\d{4}-\d{2}(-\d{2})?$")
SHA = re.compile(r"^[0-9a-f]{64}$")


class Refused(Exception):
    """The table or a file is not what the load needs. Nothing was stored."""


@dataclasses.dataclass(frozen=True)
class Agreement:
    """One row of the table: one released file and what it says."""

    file: str
    kind: str
    company: str
    county_fips: str | None
    dated: str
    capital_investment: str
    new_jobs: int | None
    performance_date: str
    pages: int | None
    note: str
    sha256: str

    @property
    def program(self) -> str:
        return PROGRAM.get(self.kind, "sales_tax_exemption")


def read_table(path: Path, counties: dict[str, str]) -> list[Agreement]:
    """The table's rows. `counties` maps a county's name to its code. Raises Refused."""
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        if tuple(reader.fieldnames or ()) != COLUMNS:
            raise Refused(f"{path.name} does not have the table's columns: {', '.join(COLUMNS)}")
        rows = list(reader)
    if not rows:
        raise Refused(f"{path.name} holds no rows")
    found: list[Agreement] = []
    seen: set[str] = set()
    for number, row in enumerate(rows, start=2):

        def bad(why: str, line: int = number) -> Refused:
            return Refused(f"{path.name} line {line}: {why}")

        name = row["file"].strip()
        if not name or Path(name).name != name:
            raise bad("the file must be a plain file name")
        if not SHA.match(row["sha256"]):
            raise bad("the hash is not a SHA-256")
        if row["sha256"] in seen:
            raise bad("the same file is listed twice")
        seen.add(row["sha256"])
        county = row["county"].strip()
        if county != NO_COUNTY and county not in counties:
            raise bad(f"{county!r} is not one of the state's counties or {NO_COUNTY!r}")
        if not DATED.match(row["dated"]):
            raise bad(f"{row['dated']!r} is not a date such as 2024-07-01 or 2013-08")
        if not row["kind"].strip() or not row["company_as_named"].strip():
            raise bad("the kind and the company are needed")
        try:
            jobs = int(row["new_jobs_at_least"]) if row["new_jobs_at_least"].strip() else None
            pages = int(row["pages"]) if row["pages"].strip() else None
        except ValueError:
            raise bad("the jobs and the pages are whole numbers") from None
        found.append(
            Agreement(
                file=name,
                kind=row["kind"].strip(),
                company=row["company_as_named"].strip(),
                county_fips=None if county == NO_COUNTY else counties[county],
                dated=row["dated"],
                capital_investment=row["capital_investment_at_least"].strip(),
                new_jobs=jobs,
                performance_date=row["performance_date"].strip(),
                pages=pages,
                note=row["note"].strip(),
                sha256=row["sha256"],
            )
        )
    return found


def check_files(agreements: list[Agreement], folder: Path) -> dict[str, bytes]:
    """Each row's file, read once, by its hash. Raises Refused when one is missing or changed."""
    bodies: dict[str, bytes] = {}
    for a in agreements:
        path = folder / a.file
        if not path.is_file():
            raise Refused(f"no file named {a.file} in the folder")
        body = path.read_bytes()
        if sha256_hex(body) != a.sha256:
            raise Refused(f"{a.file} is not the file the table describes: its hash differs")
        if not body.startswith(b"%PDF-"):
            raise Refused(f"{a.file} is not a PDF")
        bodies[a.sha256] = body
    return bodies


class Kept(NamedTuple):
    """Where a file is in the archive and how large it is."""

    storage_path: str
    size: int


def store_files(
    agreements: list[Agreement],
    bodies: dict[str, bytes],
    store: ArchiveStore,
    said: Callable[[str], None] | None = None,
) -> dict[str, Kept]:
    """Put every file in the archive under its hash. Touches no database.

    A file already there is left as it is, so a load that stopped part way can be run again.
    """
    kept: dict[str, Kept] = {}
    for number, a in enumerate(agreements, start=1):
        body = bodies[a.sha256]
        kept[a.sha256] = Kept(store.put(a.sha256, body, "pdf"), len(body))
        if said:
            said(f"stored file {number} of {len(agreements)}")
    return kept


def load(
    conn: psycopg.Connection,
    *,
    source: Source,
    agreements: list[Agreement],
    kept: dict[str, Kept],
    received_at: dt.datetime,
) -> RunSummary:
    """Write each file's document and its row. The files are in the archive already."""
    sink = PostgresSink(conn)
    summary = RunSummary(source.id, documents_seen=len(agreements), detail={"by_hand": True})
    run_id = sink.start_run(source, RUNNER)
    try:
        source_db_id = conn.execute(
            "select id from public.sources where slug = %s", [source.id]
        ).fetchone()[0]
        for a in agreements:
            storage_path, size = kept[a.sha256]
            meta = {
                "by_hand": True,
                "obtained": "records request",
                "file_name": a.file,
                "content_type": "application/pdf",
                "bytes": size,
                "kind": "pdf",
                "pages": a.pages,
            }
            made = conn.execute(
                """insert into public.documents
                     (source_id, url, retrieved_at, sha256, storage_path, county_fips, raw_meta)
                   values (%s, %s, %s, %s, %s, %s, %s::jsonb)
                   on conflict (source_id, sha256) do nothing
                   returning id""",
                [source_db_id, str(source.url), received_at, a.sha256, storage_path,
                 a.county_fips, json.dumps(meta)],
            ).fetchone()  # fmt: skip
            summary.documents_new += int(made is not None)
            document_id = conn.execute(
                "select id from public.documents where source_id = %s and sha256 = %s",
                [source_db_id, a.sha256],
            ).fetchone()[0]
            conn.execute(
                """insert into public.tax_agreements
                     (document_id, state, county_fips, program, kind, company, dated,
                      capital_investment, new_jobs, performance_date, note)
                   values (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                   on conflict (document_id) do update set
                     county_fips = excluded.county_fips, program = excluded.program,
                     kind = excluded.kind, company = excluded.company, dated = excluded.dated,
                     capital_investment = excluded.capital_investment,
                     new_jobs = excluded.new_jobs,
                     performance_date = excluded.performance_date, note = excluded.note""",
                [document_id, source.state, a.county_fips, a.program, a.kind, a.company, a.dated,
                 a.capital_investment, a.new_jobs, a.performance_date, a.note],
            )  # fmt: skip
    except Exception:
        conn.rollback()  # nothing of a load that failed is kept, its run row included
        raise
    summary.status = "ok"
    sink.finish_run(run_id, summary)
    return summary


def prepare(
    source_id: str, table: Path, folder: Path
) -> tuple[Source, list[Agreement], dict[str, bytes]]:
    """Everything the load needs, checked. Touches no database. Raises Refused."""
    try:
        source = load_sources().by_id(source_id)
    except KeyError:
        raise Refused(f"no source with id {source_id} in config/sources.yaml") from None
    if not source.released:
        raise Refused(
            f"{source_id} is not marked released in config/sources.yaml. Only a source marked "
            "so takes a release."
        )
    if source.state == "US":
        raise Refused("a release is loaded under one state")
    if not table.is_file():
        raise Refused(f"no table at {table}")
    if not folder.is_dir():
        raise Refused(f"no folder at {folder}")
    counties = {c.name: c.fips for c in load_counties(source.state).counties}
    agreements = read_table(table, counties)
    return source, agreements, check_files(agreements, folder)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Load a release of state tax agreements.")
    parser.add_argument("source_id", help="the id in config/sources.yaml")
    parser.add_argument("table", type=Path, help="the table a person made of the release")
    parser.add_argument("folder", type=Path, help="the folder of released files")
    parser.add_argument(
        "--received-at",
        type=dt.datetime.fromisoformat,
        required=True,
        metavar="TIME",
        help="when the release was saved, with a time zone",
    )
    args = parser.parse_args(argv)

    database_url = os.environ.get("DATABASE_URL")
    if not database_url:
        print("not started: set DATABASE_URL and an archive", file=sys.stderr)
        return 2
    try:
        store = archive_from_env()
    except NotConfigured as exc:
        print(f"not started: {exc}", file=sys.stderr)
        return 2
    if args.received_at.tzinfo is None:
        print("not loaded: the time needs a time zone", file=sys.stderr)
        return 1
    if args.received_at > dt.datetime.now(dt.UTC):
        print("not loaded: the time is in the future", file=sys.stderr)
        return 1
    try:
        source, agreements, bodies = prepare(args.source_id, args.table, args.folder)
    except Refused as exc:
        print(f"not loaded: {exc}", file=sys.stderr)
        return 1
    # The files first, with no transaction open: a large release takes minutes to store.
    try:
        kept = store_files(agreements, bodies, store, lambda line: print(line, file=sys.stderr))
    except OSError as exc:
        print(f"not loaded: {exc}. No row was written. Run it again.", file=sys.stderr)
        return 1
    with psycopg.connect(database_url) as conn:  # one transaction: all rows or none
        summary = load(
            conn, source=source, agreements=agreements, kept=kept, received_at=args.received_at
        )
    print(json.dumps(dataclasses.asdict(summary), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
