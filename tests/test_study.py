"""Whether a company's name is a payer's name. See pipeline/study.py.

The payers are the real list, read from the saved copy of the study's page. The other names
are the real config/study_payers.yaml.
"""

from __future__ import annotations

import dataclasses
from pathlib import Path

import pytest

from collectors.tx.comptroller_data_centers import parse as parse_texas_list
from collectors.us.qpq_data_center_payers import parse
from pipeline.config import StudyPayersFile, load_study_payers
from pipeline.study import LEGAL_FORM_ASIDE, SAME_NAME, PayerNames

FIXTURE = Path(__file__).parent / "fixtures" / "us_qpq_data_center_payers"
PAYERS = parse((FIXTURE / "data-centers-payers.html").read_bytes())
NAMES = PayerNames(PAYERS)


def met(name: str) -> tuple[str, str, str] | None:
    found = NAMES.match(name)
    return (found.payer.name, found.basis, found.matched_name) if found else None


# --- what matches -------------------------------------------------------------------------------


@pytest.mark.parametrize(
    "name,payer",
    [("Oncor", "Oncor"), ("ONCOR", "Oncor"), ("Google", "Google"), ("DTE Energy", "DTE Energy")],
)
def test_the_payers_name_as_it_stands(name, payer):
    assert met(name) == (payer, SAME_NAME, payer)


@pytest.mark.parametrize(
    "name,payer",
    [
        ("Google LLC", "Google"),
        ("Microsoft Corporation", "Microsoft"),
        ("DTE Energy Company", "DTE Energy"),
        ("Energy Transfer LP", "Energy Transfer"),
        ("CenterPoint Energy, Inc.", "CenterPoint Energy"),
        ("Skybox Datacenters, L.L.C.", "Skybox Datacenters"),
    ],
)
def test_the_payers_name_with_a_legal_form_at_the_end(name, payer):
    assert met(name) == (payer, LEGAL_FORM_ASIDE, payer)


@pytest.mark.parametrize(
    "name,payer,other",
    [
        ("Oncor Electric Delivery Company LLC", "Oncor", "Oncor Electric Delivery"),
        ("Georgia Power Company", "Southern Company / Georgia Power", "Georgia Power"),
        ("Consumers Energy Company", "CMS / Consumers Energy", "Consumers Energy"),
        ("Meta Platforms, Inc.", "Meta", "Meta Platforms"),
        ("Amazon.com Services LLC", "Amazon", "Amazon.com Services"),
        ("Amazon.com, Inc.", "Amazon", "Amazon.com"),
    ],
)
def test_another_name_the_study_gives_the_payer(name, payer, other):
    assert met(name) == (payer, LEGAL_FORM_ASIDE, other)


def test_a_listed_other_name_as_it_stands():
    assert met("Consumers Energy") == ("CMS / Consumers Energy", SAME_NAME, "Consumers Energy")


# --- companies the study's page does not name, each from a public filing ------------------------


@pytest.mark.parametrize(
    "name,payer,listed",
    [
        (
            "CenterPoint Energy Houston Electric LLC",
            "CenterPoint Energy",
            "CenterPoint Energy Houston Electric, LLC",
        ),
        ("DTE Electric Company", "DTE Energy", "DTE Electric Company"),
        ("DTE Electric Co.", "DTE Energy", "DTE Electric Company"),
        ("AEP Texas Inc.", "AEP", "AEP Texas Inc."),
        ("Indiana Michigan Power Company", "AEP", "Indiana Michigan Power Company"),
        ("Luminant Generation Company LLC", "Vistra", "Luminant Generation Company LLC"),
        ("RELIANT ENERGY RETAIL SERVICES LLC", "NRG Energy", "Reliant Energy Retail Services, LLC"),
        (
            "Michigan Electric Transmission Company, LLC",
            "ITC Holdings",
            "Michigan Electric Transmission Company, LLC",
        ),
        ("Amazon Data Services Inc.", "Amazon", "Amazon Data Services, Inc."),
        ("Oracle America Cloud Services LLC", "Oracle", "Oracle America Cloud Services, LLC"),
        ("Digital Realty Trust, L.P.", "Digital Realty", "Digital Realty Trust, L.P."),
        ("Alphabet Inc.", "Google", "Alphabet Inc."),
        ("Walbridge Aldinger LLC", "Walbridge", "Walbridge Aldinger LLC"),
    ],
)
def test_a_subsidiary_a_filing_names_meets_its_payer(name, payer, listed):
    assert met(name) == (payer, SAME_NAME, listed)


@pytest.mark.parametrize(
    "name",
    [
        "DTE Electric",
        "DTE Electric LLC",
        "Amazon Data Services LLC",
        "Luminant Generation",
        "Digital Realty Trust LLC",
        "Southern LLC",
        "Alphabet",
        "Alphabet LLC",
    ],
)
def test_a_name_listed_with_its_legal_form_meets_a_record_only_as_written(name):
    """Such a name is one company's own. Another legal form can be another company."""
    assert met(name) is None


def test_a_legal_name_on_an_ordinary_word_does_not_open_the_word():
    assert met("Switch, Ltd.") == ("Switch", SAME_NAME, "Switch, Ltd.")
    assert met("Switch, LTD") == ("Switch", SAME_NAME, "Switch, Ltd.")
    assert met("Oracle Corporation") == ("Oracle", SAME_NAME, "Oracle Corporation")
    for name in ("Switch LLC", "Switch Inc.", "Oracle LLC", "Oracle Ltd"):
        assert met(name) is None


def test_the_comptrollers_saved_list_meets_nine_payers():
    """Real names from a real list. Before the filings were read, five of the 290 matched."""
    page = Path(__file__).parent / "fixtures" / "tx_comptroller_data_centers"
    rows = parse_texas_list((page / "data-center-lists.html").read_bytes())
    companies = {n for r in rows for n in (*r.owners, *r.occupants, *r.operators)}
    assert len(companies) == 290
    matched = {name: NAMES.match(name).payer.name for name in companies if NAMES.match(name)}
    assert len(matched) == 19
    assert set(matched.values()) == {
        "Amazon", "Digital Realty", "Google", "Microsoft", "Oracle", "QTS Data Centers",
        "Switch", "Tesla", "Vantage Data Centers",
    }  # fmt: skip
    # The numbered project companies stay unmatched: no filing says whose they are.
    assert not any("TX1" in name or "Irving DC" in name for name in matched)


# --- what does not ------------------------------------------------------------------------------


@pytest.mark.parametrize(
    "name",
    [
        # A longer name that holds a payer's name. No filing was found that says whose it is.
        "Google Fiber Texas LLC",
        "Oncor Electric Delivery Administration Corp",
        "Vantage Data Centers TX11, LLC",
        "QTS Irving DC3, LLC",
        "Amazon Fulfillment Services Inc",
        # Half owned by one payer's parent, so it is not listed.
        "Electric Transmission Texas, LLC",
        # Initials are not listed.
        "CMS",
        "APS LLC",
        # Nothing to do with any payer.
        "Example Data LLC",
        "City of Granbury",
    ],
)
def test_a_longer_or_unrelated_name_meets_no_payer(name):
    assert met(name) is None


@pytest.mark.parametrize("word", ["Switch", "Meta", "Oracle", "Amazon"])
def test_an_ordinary_word_meets_its_payer_only_when_it_stands_alone(word):
    assert met(word) == (word, SAME_NAME, word)
    # Any company can take the word and a legal form. Only a legal name a filing gives is
    # listed: "Switch, Ltd." and "Oracle Corporation" are, and are tested below.
    for form in ("LLC", "LP", "PLLC", "Holdings LLC"):
        assert met(f"{word} {form}") is None


# --- the file -----------------------------------------------------------------------------------


def test_every_payer_the_file_names_is_on_the_studys_list():
    assert NAMES.unlisted == []


def test_every_name_from_a_filing_gives_the_filings_address():
    for entry in load_study_payers().other_names:
        if "label" in entry.where or "the page lists" in entry.where:
            continue  # a name the study's own page writes
        assert "https://" in entry.where, entry.payer


def test_every_ordinary_word_is_a_name_the_radar_could_meet():
    file = load_study_payers()
    usable = {p.name for p in PAYERS} | {n for e in file.other_names for n in e.names}
    assert set(file.whole_name_only) <= usable


def test_the_file_holds_no_initials_and_no_pac():
    for entry in load_study_payers().other_names:
        for name in entry.names:
            assert not (name.isupper() and len(name) <= 3), name
            assert "PAC" not in name.split() and "Committee" not in name


def file(**changes) -> StudyPayersFile:
    return StudyPayersFile.model_validate({"other_names": [], "whole_name_only": [], **changes})


def test_a_payer_the_study_no_longer_lists_is_reported_and_stops_nothing():
    names = file(other_names=[{"payer": "Gone Power", "names": ["Gone"], "where": "a test"}])
    known = PayerNames(PAYERS, names)
    assert known.unlisted == ["Gone Power"]
    assert known.match("Gone LLC") is None
    assert known.match("Oncor").payer.name == "Oncor"


def test_one_name_can_never_lead_to_two_payers():
    names = file(other_names=[{"payer": "Oncor", "names": ["Vistra"], "where": "a mistake"}])
    with pytest.raises(ValueError, match="two payers"):
        PayerNames(PAYERS, names)


def test_two_payers_with_one_name_are_refused():
    twin = dataclasses.replace(PAYERS[0], name="DOMINION ENERGY", url=PAYERS[0].url[:-1] + "0")
    with pytest.raises(ValueError, match="two payers"):
        PayerNames([*PAYERS, twin], file())


def test_a_payer_labeled_with_a_legal_form_is_kept_apart_from_its_namesake():
    twin = dataclasses.replace(PAYERS[0], name="Dominion Energy Inc", url=PAYERS[0].url[:-1] + "0")
    known = PayerNames([*PAYERS, twin], file())
    assert known.match("Dominion Energy, Inc.").payer == twin
    assert known.match("Dominion Energy").payer == PAYERS[0]
    assert known.match("Dominion Energy LLC").payer == PAYERS[0]


@pytest.mark.parametrize(
    "bad",
    [
        {
            "other_names": [
                {"payer": "A", "names": ["Same"], "where": "w"},
                {"payer": "B", "names": ["same"], "where": "w"},
            ]
        },
        {"other_names": [{"payer": "A", "names": [], "where": "w"}]},
        {"other_names": [{"payer": "A", "names": ["x"]}]},
        {"whole_name_only": ["Switch", "Switch"]},
        {"whole_name_only": [" "]},
    ],
)
def test_the_file_is_checked_when_it_is_read(bad):
    with pytest.raises(ValueError):
        file(**bad)


def test_a_list_that_could_not_be_rebuilt_counts_against_the_processing_run():
    # December 2, 2026: an unreadable study page left the payer list stale and the run said ok.
    from pipeline.process import _step_errors

    detail = {
        "study": {"error": "document 9: 'Georgia Power' would lead to two payers"},
        "study_money": {"TX": "error: document 4: no table"},
        "context": {"drought": {"rows": 3}, "power_plants": "error: no workbook"},
    }
    assert _step_errors(detail) == [
        "study: document 9: 'Georgia Power' would lead to two payers",
        "study_money TX: error: document 4: no table",
        "context power_plants: error: no workbook",
    ]
    assert _step_errors({"study": {"payers": 3}, "context": {"drought": {"rows": 3}}}) == []
