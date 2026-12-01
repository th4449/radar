"""Harris County purchases by companies, from a zip cut from the appraisal district's file.

The fixture keeps real company rows. Every person in it is invented.
"""

from __future__ import annotations

import datetime as dt
import json
from pathlib import Path

import httpx
import pytest

from collectors.base import Fetcher, LayoutChanged, LocalArchive
from collectors.tx.hcad_ownership import HcadOwnership, file_url, read_file
from pipeline.config import load_sources
from pipeline.signals import Doc, Listing, Rules, hcad_ownership_extract
from pipeline.store import MemorySink

from .helpers import CONTACT, FakeClock, Site

FIXTURE = Path(__file__).parent / "fixtures/tx_hcad_ownership/ownership-history-cut.zip"
TODAY = dt.date(2026, 12, 1)


def kept() -> dict:
    return read_file(FIXTURE.read_bytes(), TODAY, min_rows=1)


def test_only_recent_purchases_by_companies_are_kept():
    rows = kept()["purchases"]
    assert rows and all(r["purchase_date"] >= "2026-06-04" for r in rows)
    owners = {r["owner"] for r in rows}
    assert "EDGECONNEX OPERATIONS 5D LLC" in owners
    assert not any("EXAMPLE JANE" in o or "TRUST" in o or "DOE JOHN" in o for o in owners)


def test_a_purchase_keeps_its_account_date_owner_and_address():
    edge = next(r for r in kept()["purchases"] if r["owner"] == "EDGECONNEX OPERATIONS 5D LLC")
    assert edge == {
        "account": "1413580010003",
        "purchase_date": "2026-07-16",
        "owner": "EDGECONNEX OPERATIONS 5D LLC",
        "site_address": "13915 SERVICE CENTER DR",
    }


def test_a_short_table_or_a_changed_header_stops_the_reader():
    with pytest.raises(LayoutChanged, match="only"):
        read_file(FIXTURE.read_bytes(), TODAY)  # far fewer rows than the real file
    with pytest.raises(LayoutChanged, match="could not be read"):
        read_file(b"not a zip", TODAY)


def doc(body: bytes) -> Doc:
    return Doc("tx_hcad_ownership", file_url(2026), dt.datetime(2026, 12, 1, tzinfo=dt.UTC),
               "0" * 64, "", {}, body)  # fmt: skip


def test_a_purchase_makes_a_signal_only_for_the_usual_reasons():
    body = json.dumps(kept()).encode()
    plain = hcad_ownership_extract(doc(body), Rules(listings={}, known_organizations=[]))
    # "AMF DATA INC" holds no data center term. EdgeConnex is not on this list.
    assert plain.drafts == [] and plain.no_reason == plain.records
    listing = Listing("EDGECONNEX OPERATIONS 5D LLC", "owner", "Example DC", "data center")
    rules = Rules(listings={"EDGECONNEX OPERATIONS 5D LLC": [listing]}, known_organizations=[])
    (draft,) = hcad_ownership_extract(doc(body), rules).drafts
    assert draft.signal_type == "entity_land_purchase"
    assert draft.county_fips == "48201"
    assert draft.event_date == dt.date(2026, 7, 16)
    assert draft.summary == (
        "The Harris Central Appraisal District's ownership file shows EDGECONNEX OPERATIONS 5D "
        "LLC buying account 1413580010003 at 13915 SERVICE CENTER DR, Harris County, on "
        "July 16, 2026."
    )


def test_a_run_stores_the_extract_not_the_file(tmp_path):
    web = Site(
        {file_url(2026): httpx.Response(200, content=FIXTURE.read_bytes())},
        robots=404,  # the download host has no robots file
    )
    src = next(s for s in load_sources().sources if s.id == "tx_hcad_ownership")
    assert src.may_fetch_automatically and src.personal_rows
    clock, sink = FakeClock(), MemorySink()
    with Fetcher(
        src, contact=CONTACT, transport=web.transport, clock=clock, sleep=clock.sleep
    ) as f:
        summary = HcadOwnership(today=TODAY, min_rows=1).run(
            source=src, fetcher=f, store=LocalArchive(tmp_path), sink=sink, runner="test"
        )
    assert summary.status == "ok", summary.error
    (stored,) = sink.documents.values()
    assert stored.raw_meta["original_kept"] is False
    assert stored.raw_meta["original_bytes"] == FIXTURE.stat().st_size
