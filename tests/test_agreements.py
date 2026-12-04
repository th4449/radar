"""The table of a records release, checked before anything is stored. See pipeline/agreements.py."""

from __future__ import annotations

import csv
import hashlib
from pathlib import Path

import pytest

from pipeline.agreements import COLUMNS, NO_COUNTY, Refused, check_files, prepare, read_table

COUNTIES = {"Loudoun": "51107", "Prince William": "51153"}
PDF = b"%PDF-1.7\nan agreement\n"


def row(body: bytes = PDF, **changes: str) -> dict[str, str]:
    base = {
        "file": "Example MOU_Redacted.pdf",
        "kind": "Colocation",
        "company_as_named": "Example Data LLC",
        "county": "Loudoun",
        "dated": "2024-07-01",
        "capital_investment_at_least": "$150,000,000",
        "new_jobs_at_least": "50",
        "performance_date": "June 30, 2029",
        "pages": "24",
        "note": "",
        "sha256": hashlib.sha256(body).hexdigest(),
    }
    return {**base, **changes}


def table(tmp_path: Path, rows: list[dict[str, str]], columns: tuple[str, ...] = COLUMNS) -> Path:
    path = tmp_path / "table.csv"
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)
    return path


def test_a_row_is_read_as_the_agreement_says_it(tmp_path):
    (a,) = read_table(table(tmp_path, [row()]), COUNTIES)
    assert (a.company, a.county_fips, a.dated, a.new_jobs, a.pages) == (
        "Example Data LLC", "51107", "2024-07-01", 50, 24,
    )  # fmt: skip
    assert a.program == "sales_tax_exemption"


def test_an_agreement_that_names_no_county_has_none(tmp_path):
    (a,) = read_table(table(tmp_path, [row(county=NO_COUNTY)]), COUNTIES)
    assert a.county_fips is None


def test_the_income_tax_form_is_its_own_program(tmp_path):
    (a,) = read_table(
        table(tmp_path, [row(kind="Single sales factor", new_jobs_at_least="")]), COUNTIES
    )
    assert (a.program, a.new_jobs) == ("single_sales_factor", None)


def test_a_date_may_lack_its_day(tmp_path):
    (a,) = read_table(table(tmp_path, [row(dated="2013-08")]), COUNTIES)
    assert a.dated == "2013-08"


@pytest.mark.parametrize(
    "changes",
    [
        {"county": "Fairfax"},
        {"county": ""},
        {"dated": "May 2011"},
        {"dated": ""},
        {"sha256": "abc"},
        {"file": "../elsewhere.pdf"},
        {"file": ""},
        {"company_as_named": " "},
        {"kind": ""},
        {"new_jobs_at_least": "fifty"},
    ],
)
def test_a_row_that_is_not_right_refuses_the_whole_table(tmp_path, changes):
    good = row()
    bad = row(b"%PDF-1.7\nanother\n", **{"file": "Other.pdf", **changes})
    with pytest.raises(Refused, match="line 3"):
        read_table(table(tmp_path, [good, bad]), COUNTIES)


def test_the_same_file_twice_is_refused(tmp_path):
    with pytest.raises(Refused, match="twice"):
        read_table(table(tmp_path, [row(), row(file="Copy.pdf")]), COUNTIES)


def test_a_table_with_other_columns_is_refused(tmp_path):
    with pytest.raises(Refused, match="columns"):
        read_table(table(tmp_path, [{"file": "x.pdf"}], columns=("file",)), COUNTIES)


def test_an_empty_table_is_refused(tmp_path):
    with pytest.raises(Refused, match="no rows"):
        read_table(table(tmp_path, []), COUNTIES)


def test_each_file_must_be_there_and_be_the_file_the_table_describes(tmp_path):
    agreements = read_table(table(tmp_path, [row()]), COUNTIES)
    folder = tmp_path / "files"
    folder.mkdir()
    with pytest.raises(Refused, match="no file named"):
        check_files(agreements, folder)
    (folder / "Example MOU_Redacted.pdf").write_bytes(PDF + b"changed")
    with pytest.raises(Refused, match="hash differs"):
        check_files(agreements, folder)
    (folder / "Example MOU_Redacted.pdf").write_bytes(PDF)
    assert check_files(agreements, folder) == {agreements[0].sha256: PDF}


def test_a_file_that_is_not_a_pdf_is_refused(tmp_path):
    body = b"<html>a sign-in page</html>"
    agreements = read_table(table(tmp_path, [row(body)]), COUNTIES)
    folder = tmp_path / "files"
    folder.mkdir()
    (folder / "Example MOU_Redacted.pdf").write_bytes(body)
    with pytest.raises(Refused, match="not a PDF"):
        check_files(agreements, folder)


def test_only_a_source_the_owner_marked_takes_a_release(tmp_path):
    with pytest.raises(Refused, match="not marked released"):
        prepare("va_loudoun_applications", tmp_path / "t.csv", tmp_path)
    with pytest.raises(Refused, match="no source"):
        prepare("va_nothing_here", tmp_path / "t.csv", tmp_path)


def test_the_release_source_is_marked_and_is_virginias():
    """The one source a release is loaded under today. Its counties are the table's."""
    folder = Path(__file__).parent  # any folder: the table is refused first
    with pytest.raises(Refused, match="no table"):
        prepare("va_vedp_exemption_agreements", folder / "missing.csv", folder)


# --- the command --------------------------------------------------------------------------------


def test_the_command_needs_a_database_and_an_archive(tmp_path, monkeypatch, capsys):
    from pipeline import agreements

    argv = ["va_vedp_exemption_agreements", "t.csv", str(tmp_path), "--received-at",
            "2026-12-03T14:59:00-05:00"]  # fmt: skip
    for name in ("DATABASE_URL", "RADAR_ARCHIVE_DIR", "RADAR_ARCHIVE_URL", "RADAR_ARCHIVE_KEY"):
        monkeypatch.delenv(name, raising=False)
    assert agreements.main(argv) == 2
    monkeypatch.setenv("DATABASE_URL", "postgresql://nowhere.invalid/none")
    assert agreements.main(argv) == 2
    assert capsys.readouterr().err.count("not started") == 2


@pytest.mark.parametrize(
    "time, why",
    [("2026-12-03T14:59:00", "needs a time zone"), ("2999-01-01T00:00:00+00:00", "in the future")],
)
def test_the_command_refuses_a_time_it_cannot_keep(tmp_path, monkeypatch, capsys, time, why):
    from pipeline import agreements

    monkeypatch.setenv("DATABASE_URL", "postgresql://nowhere.invalid/none")
    monkeypatch.setenv("RADAR_ARCHIVE_DIR", str(tmp_path / "archive"))
    monkeypatch.delenv("RADAR_ARCHIVE_URL", raising=False)
    code = agreements.main(
        ["va_vedp_exemption_agreements", "t.csv", str(tmp_path), "--received-at", time]
    )
    assert code == 1
    assert why in capsys.readouterr().err


def test_the_command_refuses_a_bad_table_before_it_opens_the_database(
    tmp_path, monkeypatch, capsys
):
    """The database address here leads nowhere. A connection would fail the test."""
    from pipeline import agreements

    monkeypatch.setenv("DATABASE_URL", "postgresql://nowhere.invalid/none")
    monkeypatch.setenv("RADAR_ARCHIVE_DIR", str(tmp_path / "archive"))
    monkeypatch.delenv("RADAR_ARCHIVE_URL", raising=False)
    path = table(tmp_path, [row(county="Harris")])
    code = agreements.main(
        ["va_vedp_exemption_agreements", str(path), str(tmp_path), "--received-at",
         "2026-12-03T14:59:00-05:00"]
    )  # fmt: skip
    assert code == 1
    assert "not one of the state's counties" in capsys.readouterr().err
    assert not (tmp_path / "archive").exists()


def test_the_command_says_plainly_when_the_archive_fails_and_writes_no_row(
    tmp_path, monkeypatch, capsys
):
    """The database address here leads nowhere. A connection would fail the test."""
    from collectors.hosted_archive import ArchiveError
    from pipeline import agreements

    class Silent:
        def put(self, sha256, body, suffix):
            raise ArchiveError("the archive did not answer for ab/abc.pdf: ReadTimeout")

    monkeypatch.setenv("DATABASE_URL", "postgresql://nowhere.invalid/none")
    monkeypatch.setattr(agreements, "archive_from_env", lambda: Silent())
    folder = tmp_path / "files"
    folder.mkdir()
    (folder / "Example MOU_Redacted.pdf").write_bytes(PDF)
    path = table(tmp_path, [row()])
    code = agreements.main(
        ["va_vedp_exemption_agreements", str(path), str(folder), "--received-at",
         "2026-12-03T14:59:00-05:00"]
    )  # fmt: skip
    assert code == 1
    said = capsys.readouterr().err
    assert "not loaded: the archive did not answer" in said
    assert "No row was written. Run it again." in said
    assert "Traceback" not in said
