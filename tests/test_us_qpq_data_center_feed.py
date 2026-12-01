"""The QPQ Tracker study's feed for Texas and Michigan, read from saved copies."""

from __future__ import annotations

import datetime as dt
import json
from pathlib import Path

import pytest

from collectors.base import FetchResult, LayoutChanged
from collectors.us.qpq_data_center_feed import CAUTION, QpqDataCenterFeed, feed_url, parse

FIXTURES = Path(__file__).parent / "fixtures" / "us_qpq_data_center_feed"


def body(state: str) -> bytes:
    return (FIXTURES / f"feed-{state}.json").read_bytes()


def changed(state: str, edit) -> bytes:
    feed = json.loads(body(state))
    edit(feed)
    return json.dumps(feed).encode()


def test_texas_gives_its_total_payers_recipients_and_measures():
    kept = parse(body("TX"), "TX")
    assert kept["state"]["name"] == "Texas"
    assert kept["state"]["amount"] == 6178562.35
    assert kept["state"]["page"] == "https://www.purchasingpolicy.org/data-centers/texas"
    assert kept["state"]["top_payers"][0] == {"name": "Energy Transfer", "amount": 1491911.67}
    assert len(kept["recipients"]) == 12
    assert len(kept["measures"]) == 7
    assert any(m["title"].startswith("SB 6 (Texas, 89R)") for m in kept["measures"])
    assert kept["caution"] == CAUTION


def test_michigan_reads_too():
    kept = parse(body("MI"), "MI")
    assert kept["state"]["code"] == "MI"
    assert len(kept["measures"]) == 9


def test_every_recipient_link_leads_to_the_study():
    for state in ("TX", "MI"):
        for r in parse(body(state), state)["recipients"]:
            assert r["url"].startswith("https://www.purchasingpolicy.org/entity/")


def test_the_radar_keeps_no_party_or_vote_detail_it_does_not_show():
    r = parse(body("TX"), "TX")["recipients"][0]
    assert set(r) == {"name", "office", "amount", "url", "payers"}


def test_a_feed_for_another_state_is_refused():
    with pytest.raises(LayoutChanged, match="asked for MI"):
        parse(body("TX"), "MI")


def test_a_changed_caution_stops_the_parser():
    with pytest.raises(LayoutChanged, match="caution"):
        parse(changed("TX", lambda f: f.update(caution="Donations caused outcomes.")), "TX")


def test_a_recipient_link_that_leaves_the_study_stops_the_parser():
    def edit(f):
        f["recipients"][0]["url"] = "https://example.com/entity/x"

    with pytest.raises(LayoutChanged, match="recipient page"):
        parse(changed("TX", edit), "TX")


def test_a_measure_link_must_be_a_web_address():
    def edit(f):
        f["measures"][0]["official_url"] = "javascript:alert(1)"

    with pytest.raises(LayoutChanged, match="measure link"):
        parse(changed("TX", edit), "TX")


def test_a_figure_that_is_not_a_number_stops_the_parser():
    with pytest.raises(LayoutChanged, match="state amount"):
        parse(changed("TX", lambda f: f["state"].update(amount="$6M")), "TX")


def test_not_json_stops_the_parser():
    with pytest.raises(LayoutChanged, match="not JSON"):
        parse(b"<html>maintenance</html>", "TX")


def test_the_collector_asks_for_texas_and_michigan():
    assert QpqDataCenterFeed().urls() == [feed_url("TX"), feed_url("MI")]


def test_a_new_build_time_alone_is_not_a_new_copy():
    collector = QpqDataCenterFeed()

    def result(b: bytes) -> FetchResult:
        return FetchResult(
            url=feed_url("TX"),
            final_url=feed_url("TX"),
            status=200,
            content_type="application/json",
            etag=None,
            last_modified=None,
            body=b,
            retrieved_at=dt.datetime.now(dt.UTC),
        )

    first = collector.content_key(result(body("TX")))
    later = collector.content_key(
        result(changed("TX", lambda f: f.update(generated_at="2026-12-08T05:00:00Z")))
    )
    moved = collector.content_key(
        result(changed("TX", lambda f: f["state"].update(amount=7000000)))
    )
    assert first == later
    assert first != moved
