"""Run one collector.

    export RADAR_CONTACT="<the project's public contact address>"
    uv run python -m collectors.run tx_ercot_rpg --dry-run

A dry run fetches the source and reports what it found. It keeps nothing: the run log lives in
memory and the files go to a temporary folder.

A real run needs DATABASE_URL and an archive. It writes the run log and the documents to the
database and the original files to the archive: a folder named by RADAR_ARCHIVE_DIR, or the
hosted project's storage named by RADAR_ARCHIVE_URL and RADAR_ARCHIVE_KEY. See
collectors/hosted_archive.py.

A one-time run over older records, for the backtest, takes the day to start from:

    uv run python -m collectors.run tx_ercot_rpg --history-since 2023-01-01

A source runs only if config/sources.yaml clears it for automatic fetching. The exit code is 0
for a clean run, 1 for a run that was partial, failed or blocked, and 2 for a run that could
not start.
"""

from __future__ import annotations

import argparse
import dataclasses
import datetime as dt
import json
import os
import sys
import tempfile
from pathlib import Path

import httpx
import psycopg

from collectors.base import Collector, Fetcher, LocalArchive, NotPermitted, RunSummary
from collectors.hosted_archive import NotConfigured, archive_from_env
from collectors.mi.agenda_pages import MichiganAgendaPages
from collectors.mi.legistar import MichiganLegistarAgendas
from collectors.tx.agenda_pages import AgendaPages
from collectors.tx.comptroller_data_centers import ComptrollerDataCenters
from collectors.tx.comptroller_jeti import ComptrollerJeti
from collectors.tx.ercot_large_load import ErcotLargeLoad
from collectors.tx.ercot_rpg import ErcotRpg
from collectors.tx.ethics_lobby import EthicsLobby
from collectors.tx.franchise_taxpayers import FranchiseTaxpayers
from collectors.tx.hcad_ownership import HcadOwnership
from collectors.tx.legistar import LegistarAgendas
from collectors.tx.puc_interchange import PucInterchange
from collectors.tx.tceq_air_pending_legacy import TceqAirPendingLegacy
from collectors.tx.twdb_well_reports import TwdbWellReports
from collectors.us.drought_monitor import DroughtMonitor
from collectors.us.eia_power_plants import EiaPowerPlants
from collectors.us.im3_atlas_tiles import Im3TransmissionLines, Im3WaterServiceAreas
from collectors.us.im3_data_center_atlas import Im3DataCenterAtlas
from collectors.us.qpq_data_center_feed import QpqDataCenterFeed
from collectors.us.qpq_data_center_payers import QpqDataCenterPayers
from collectors.va.loudoun_applications import LoudounApplications
from collectors.va.pwc_applications import PwcApplications
from pipeline.config import Source, load_sources
from pipeline.store import MemorySink, PostgresSink

REGISTRY: dict[str, type[Collector]] = {
    c.source_id: c
    for c in (
        ComptrollerDataCenters,
        ErcotRpg,
        PucInterchange,
        ErcotLargeLoad,
        LegistarAgendas,
        AgendaPages,
        MichiganLegistarAgendas,
        MichiganAgendaPages,
        TceqAirPendingLegacy,
        TwdbWellReports,
        QpqDataCenterPayers,
        QpqDataCenterFeed,
        ComptrollerJeti,
        EiaPowerPlants,
        DroughtMonitor,
        FranchiseTaxpayers,
        EthicsLobby,
        HcadOwnership,
        LoudounApplications,
        PwcApplications,
        Im3DataCenterAtlas,
        Im3TransmissionLines,
        Im3WaterServiceAreas,
    )
}


class CannotStart(Exception):
    """The run was not attempted."""


def run_source(
    source: Source,
    *,
    dry_run: bool,
    runner: str | None = None,
    contact: str | None = None,
    transport: httpx.BaseTransport | None = None,
    history_since: dt.date | None = None,
    **fetcher_kwargs,
) -> RunSummary:
    if source.id not in REGISTRY:
        raise CannotStart(f"no collector is written for {source.id}")
    if source.hand_saved:
        raise CannotStart(
            f"{source.id} is saved by a person, not read by a job. See python -m collectors.by_hand"
        )
    if not source.may_fetch_automatically:
        raise CannotStart(f"{source.id} is marked manual in config/sources.yaml")
    if history_since is None:
        collector = REGISTRY[source.id]()
    else:
        try:
            collector = REGISTRY[source.id].history(history_since)
        except NotImplementedError as exc:
            raise CannotStart(str(exc)) from exc

    def go(store, sink) -> RunSummary:
        with Fetcher(source, contact=contact, transport=transport, **fetcher_kwargs) as fetcher:
            return collector.run(
                source=source, fetcher=fetcher, store=store, sink=sink, runner=runner
            )

    if dry_run:
        with tempfile.TemporaryDirectory(prefix="radar-dry-run-") as tmp:
            return go(LocalArchive(Path(tmp)), MemorySink())

    database_url = os.environ.get("DATABASE_URL")
    if not database_url:
        raise CannotStart("a real run needs DATABASE_URL and an archive. Or pass --dry-run.")
    try:
        store = archive_from_env()
    except NotConfigured as exc:
        raise CannotStart(f"a real run needs an archive: {exc}. Or pass --dry-run.") from exc
    with psycopg.connect(database_url, autocommit=True) as conn:
        return go(store, PostgresSink(conn))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run one collector.")
    parser.add_argument("source_id", help="the id in config/sources.yaml")
    parser.add_argument("--dry-run", action="store_true", help="fetch and report, keep nothing")
    parser.add_argument("--runner", default=os.environ.get("RADAR_RUNNER", "manual"))
    parser.add_argument(
        "--history-since",
        type=dt.date.fromisoformat,
        default=None,
        metavar="YYYY-MM-DD",
        help="a one-time run over older records, from this day on. For the backtest",
    )
    args = parser.parse_args(argv)

    try:
        source = load_sources().by_id(args.source_id)
    except KeyError:
        print(f"no source with id {args.source_id} in config/sources.yaml", file=sys.stderr)
        return 2
    try:
        summary = run_source(
            source, dry_run=args.dry_run, runner=args.runner, history_since=args.history_since
        )
    except (CannotStart, NotPermitted) as exc:
        print(f"not started: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(dataclasses.asdict(summary), indent=2))
    return 0 if summary.status == "ok" else 1


if __name__ == "__main__":
    raise SystemExit(main())
