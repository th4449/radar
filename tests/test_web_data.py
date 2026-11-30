"""The site's copy of the places and sources matches config/."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location(
    "export_web_data", REPO / "scripts/export_web_data.py"
)
export = importlib.util.module_from_spec(spec)
spec.loader.exec_module(export)


def test_the_sites_copy_is_current():
    assert json.loads(export.OUT.read_text(encoding="utf-8")) == export.build(), (
        "run: uv run python scripts/export_web_data.py"
    )


def test_every_county_has_its_own_page_address():
    data = export.build()
    assert [len(s["counties"]) for s in data["states"]] == [30, 83]
    for state in data["states"]:
        slugs = [c["slug"] for c in state["counties"]]
        assert len(set(slugs)) == len(slugs)
        assert all(s and s == s.lower() and " " not in s for s in slugs)
    assert export.slug("St. Clair") == "st-clair"
    assert export.slug("Tom Green") == "tom-green"


def test_the_site_never_lists_a_source_as_read_that_may_not_be_fetched():
    data = export.build()
    read = {s["name"] for s in data["sources"] if s["read"]}
    assert "TCEQ pending air permit lists on the older site" in read
    assert "Texas newspaper public notices, including 30 day tax abatement notices" not in read
    # Michigan's two agenda sources have been read since November 30, 2026. Its state
    # sources are not: their terms bar a program.
    assert {s["name"] for s in data["sources"] if s["state"] == "MI" and s["read"]} == {
        "Meeting agendas of Michigan governments that use Legistar",
        "Meeting agendas that Michigan governments post as files on their own websites",
    }


def test_a_page_a_person_saves_is_listed_as_read_and_said_to_be_saved_by_hand():
    data = export.build()
    (lists,) = [s for s in data["sources"] if s["name"] == "Comptroller registered data centers"]
    assert lists["read"] and lists["by_hand"]
    assert [s["name"] for s in data["sources"] if s["by_hand"]] == [lists["name"]]


def test_the_site_gets_the_scoring_numbers_its_key_explains():
    """The reviewer's page explains points, confidence, decay and the bonus from these."""
    from pipeline.config import load_scoring

    scoring = export.build()["scoring"]
    real = load_scoring()
    assert scoring["placeholder"] is real.placeholder
    assert scoring["points"] == {k: v.points for k, v in real.signal_types.items()}
    assert scoring["half_life_days"] == {k: v.half_life_days for k, v in real.signal_types.items()}
    assert scoring["confidence"] == real.confidence
    assert scoring["bonus"] == {
        "min_signal_types": real.multi_signal_bonus.min_signal_types,
        "window_days": real.multi_signal_bonus.window_days,
        "points": real.multi_signal_bonus.points,
    }
    assert scoring["review_threshold"] == real.thresholds.review_threshold
    # How signals are joined into sites is not part of the key, and stays out of the copy.
    assert "clustering" not in scoring


def test_the_site_is_told_which_counties_a_read_source_reaches():
    """Texas' statewide sources reach all 30 of its counties. Michigan's only read sources are
    local agendas, in six counties of 83. The site must not say it reads all of Michigan."""
    states = {s["code"]: s for s in export.build()["states"]}
    assert len(states["TX"]["read_counties"]) == 30
    assert states["MI"]["read_counties"] == [
        "Allegan", "Kalamazoo", "Monroe", "Oakland", "Washtenaw", "Wayne",
    ]  # fmt: skip
    assert len(states["MI"]["counties"]) == 83
