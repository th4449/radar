"""The claims of an alert are checked against the text of its records. December 2, 2026."""

from __future__ import annotations

import datetime as dt

from pipeline.crosscheck import Report, check_text, describe

TODAY = dt.date(2026, 12, 2)
RECORD = (
    "AGENDA. Hood County Commissioners Court, November 17, 2026. Item 5: development "
    "agreement with Example Bosque, L.L.C. for an investment of $1,204,000,000 on 300 acres "
    "and 250 MW, known as Project Falcon. Permit 177301."
)


def found(text: str, county: str = "Hood") -> dict[str, bool]:
    return {c.text: c.found for c in check_text(text, [RECORD], county, TODAY)}


def test_what_the_record_says_is_found_however_the_alert_writes_it():
    claims = found(
        "Example Bosque LLC in Hood County: the November 17, 2026 agenda lists a $1.2 billion "
        "agreement on 300 acres for 250 MW, Project Falcon, permit 177301."
    )
    assert claims == {
        "$1.2 billion": True,
        "300 acres": True,
        "250 MW": True,
        "November 17, 2026": True,
        "Example Bosque LLC": True,
        "Project Falcon": True,
        "Hood County": True,
        "177301": True,
    }


def test_anything_the_record_does_not_say_is_not_found():
    claims = found(
        "The project for 400 MW is planned in Bosque County. It was approved on December 1, 2026 "
        "by Other Power LLC under Project Raven, permit 990011, for $3 billion on 500 acres."
    )
    assert not any(claims.values()), claims
    assert set(claims) == {
        "400 MW",
        "planned",
        "Bosque County",
        "approved",
        "December 1, 2026",
        "Other Power LLC",
        "Project Raven",
        "990011",
        "$3 billion",
        "500 acres",
    }


def test_the_sites_own_county_needs_no_record_to_name_it():
    assert found("A signal in Hood County.", county="Hood") == {"Hood County": True}
    assert found("A signal in Erath County.", county="Hood") == {"Erath County": False}


def test_a_rounded_amount_is_the_same_amount_and_a_different_one_is_not():
    assert found("$1.20 billion")["$1.20 billion"] is True
    assert found("$1.3 billion")["$1.3 billion"] is False


def test_a_year_alone_is_no_claim():
    assert found("Records from 2026.") == {}


def test_the_report_says_what_was_not_found_and_passes_only_when_nothing_is_missing():
    claims = check_text("Planned for 400 MW.", [RECORD], "Hood", TODAY)
    report = Report("alert 1", claims=claims)
    assert not report.passed
    text = describe([report])
    assert "0 of 1 checked alerts pass." in text
    assert "not found in any record (megawatts): 400 MW" in text
    assert "not found in any record (word): Planned" in text
    assert Report("alert 2", claims=check_text("250 MW.", [RECORD], "Hood", TODAY)).passed
