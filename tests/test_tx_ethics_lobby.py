"""Lobby clients from the Texas Ethics Commission, read from workbooks cut from the real lists.

The fixtures keep real client names and dates. Every lobbyist's name, address and phone was
replaced with a placeholder before the files were saved.
"""

from __future__ import annotations

import datetime as dt
from pathlib import Path

import pytest

from collectors.base import LayoutChanged
from collectors.tx.ethics_lobby import EthicsLobby, list_url, parse, year_of
from collectors.xlsx import make_workbook
from pipeline.config import load_sources
from pipeline.context import lobby_group

FIXTURES = Path(__file__).parent / "fixtures" / "tx_ethics_lobby"


def body(year: int) -> bytes:
    return (FIXTURES / f"{year}LobbyGroupByClient-cut.xlsx").read_bytes()


def test_the_collector_reads_this_year_and_last():
    assert EthicsLobby(today=dt.date(2026, 12, 1)).urls() == [list_url(2026), list_url(2025)]
    assert list_url(2026) == (
        "https://www.ethics.texas.gov/data/search/lobby/2026/2026LobbyGroupByClient.xlsx"
    )
    assert year_of(list_url(2025)) == 2025


def test_each_registration_gives_only_the_client_and_dates():
    rows = parse(body(2026))
    assert set(rows[0]) == {"client", "start", "stop"}
    prime = [r for r in rows if r["client"] == "Prime Data Centers, LLC"]
    assert prime and all(r["start"] == "2026-11-10" for r in prime)


def test_the_trailing_lobbyists_with_no_client_are_skipped():
    assert all(r["client"] for r in parse(body(2026)))


def test_no_lobbyist_reaches_what_the_parser_returns():
    text = repr(parse(body(2026)))
    assert "Lobbyist" not in text and "Example St" not in text and "555" not in text


def test_a_changed_header_stops_the_parser():
    with pytest.raises(LayoutChanged, match="columns"):
        parse(make_workbook({"Sheet": [["Client", "Start"], ["Acme", "01/01/2026"]]}))


@pytest.mark.parametrize(
    ("client", "group"),
    [
        ("Prime Data Centers, LLC", "Data center operator or developer"),
        ("Skybox Datacenters, LLC", "Data center operator or developer"),
        ("Fort Worth Power Core, LLC", "Power supplier aimed at large loads"),
        ("Anthropic, PBC", "Cloud company or AI lab"),
        ("Apple Inc.", "Cloud company or AI lab"),
        ("Data Center Coalition", "Trade group"),
        ("Apple Leisure Group", None),
        ("Vantage Point Realty", None),
        ("1-800 Contacts", None),
    ],
)
def test_a_client_falls_in_a_watch_group_by_whole_name(client, group):
    assert lobby_group(client) == group


def test_the_source_is_stored_restricted():
    src = next(s for s in load_sources().sources if s.id == "tx_ethics_lobby")
    assert src.personal_rows and src.may_fetch_automatically
