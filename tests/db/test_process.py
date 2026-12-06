"""Processing against the database: documents in, signals and entities out."""

from __future__ import annotations

import datetime as dt
import json
from pathlib import Path

import psycopg
import pytest

from collectors.base import FetchResult, LocalArchive, archive
from collectors.tx import comptroller_data_centers as comptroller
from collectors.tx import tceq_air_pending_legacy as tceq
from collectors.tx import twdb_well_reports as twdb
from collectors.va import loudoun_applications as loudoun
from pipeline import process
from pipeline.config import load_counties, load_sources
from pipeline.store import PostgresSink

from ..helpers import make_pdf
from .conftest import as_service, as_user, make_reviewer

pytestmark = pytest.mark.db

FIXTURES = Path(__file__).parent.parent / "fixtures"
LIST = (FIXTURES / "tx_comptroller_data_centers" / "data-center-lists.html").read_bytes()
NSR = (FIXTURES / "tx_tceq_air_pending_legacy" / "nsr-pending-permits.html").read_bytes()
WELLS = (FIXTURES / "tx_twdb_well_reports" / "welldata-sample.txt").read_bytes()
RPG_URL = "https://www.ercot.com/files/docs/2026/07/17/6.-Status-Update_July2026_RPG.pdf"
RPG = make_pdf(["Example Cooperative\nHood County Large Load Project", "A 300 MW large load."])

SOURCES = load_sources()
DAY = dt.datetime(2026, 11, 20, 12, 0, tzinfo=dt.UTC)


def well_extract() -> bytes:
    names = frozenset(c.name for c in load_counties("TX").counties)
    lines = WELLS.decode(twdb.ENCODING).split("\r\n")
    return twdb.reduce_table(lines, names, dt.date(2024, 11, 20)).body()


class Stored:
    """A database and an archive folder with documents put in the way a collector does."""

    def __init__(self, conn: psycopg.Connection, root: Path) -> None:
        self.conn, self.store, self.sink = conn, LocalArchive(root), PostgresSink(conn)

    def add(self, source_id: str, url: str, body: bytes, content_type: str, day: int = 0) -> int:
        source = SOURCES.by_id(source_id)
        when = DAY + dt.timedelta(days=day)
        result = FetchResult(url, url, 200, content_type, None, None, body, when)
        with as_service(self.conn):
            self.sink.start_run(source)
            doc = archive(result, source, self.store)
            assert self.sink.save_document(doc)
        return self.conn.execute(
            "select id from public.documents where sha256 = %s", [doc.sha256]
        ).fetchone()[0]

    def add_everything(self) -> dict[str, int]:
        return {
            "list": self.add("tx_comptroller_data_centers", comptroller.URL, LIST, "text/html"),
            "nsr": self.add("tx_tceq_air_pending_legacy", tceq.NSR, NSR, "text/html"),
            "wells": self.add("tx_twdb_well_reports", twdb.URL, well_extract(), "text/plain"),
            "rpg": self.add("tx_ercot_rpg", RPG_URL, RPG, "application/pdf"),
        }

    def run(self, **kwargs) -> process.ProcessSummary:
        with as_service(self.conn):
            return process.run(self.conn, self.store, **kwargs)

    def signals(self, where: str = "true", params: list | None = None) -> list[tuple]:
        return self.conn.execute(
            f"""select sg.signal_type, sg.document_id, sg.county_fips, sg.summary, e.normalized_name
                from public.signals sg left join public.entities e on e.id = sg.entity_id
                where sg.fingerprint is not null and {where}
                order by sg.signal_type, sg.summary""",
            params,
        ).fetchall()


@pytest.fixture
def stored(db, tmp_path) -> Stored:
    return Stored(db, tmp_path)


def test_documents_become_signals_with_their_companies(stored):
    ids = stored.add_everything()
    summary = stored.run(runner="test")

    assert summary.status == "ok" and summary.errors == 0
    assert summary.documents == 3  # the Comptroller's list is consulted, not read for signals
    assert summary.signals_new == 6 + 3 + 1
    by_type = {}
    for signal_type, document_id, *_ in stored.signals():
        by_type.setdefault(signal_type, set()).add(document_id)
    assert by_type == {
        "air_permit": {ids["nsr"]},
        "well_report": {ids["wells"]},
        "transmission_filing": {ids["rpg"]},
    }
    companies = {row[4] for row in stored.signals("sg.signal_type = 'air_permit'")}
    assert "ALIGNED DATA CENTERS REIT LLC" in companies and None not in companies
    # A planning file names utilities, so no company is attached to its signal.
    assert stored.signals("sg.signal_type = 'transmission_filing'")[0][4] is None


def test_a_run_is_logged_with_counts_for_each_source(stored):
    stored.add_everything()
    summary = stored.run(runner="test")
    row = stored.conn.execute(
        """select status, rules_version, documents, signals_new, held_back, errors, runner,
                  finished_at is not null, detail
           from public.processing_runs order by id desc limit 1"""
    ).fetchone()
    assert row[:8] == ("ok", summary.rules_version, 3, 10, 0, 0, "test", True)
    assert row[8]["by_source"]["tx_tceq_air_pending_legacy"] == {
        "documents": 1, "new": 6, "records": 296, "signals": 6, "no_reason": 290,
        "held_back": 0, "out_of_scope": 0, "undated": 0,
    }  # fmt: skip


def test_each_document_is_marked_and_a_second_run_reads_nothing(stored):
    ids = stored.add_everything()
    first = stored.run()
    marked = dict(
        stored.conn.execute(
            "select id, processed_version from public.documents where id = any(%s)",
            [list(ids.values())],
        ).fetchall()
    )
    assert marked[ids["nsr"]] == marked[ids["wells"]] == marked[ids["rpg"]] == first.rules_version
    assert marked[ids["list"]] is None
    again = stored.run()
    assert (again.status, again.documents, again.signals_new) == ("ok", 0, 0)


def test_a_file_about_one_county_marks_its_document(stored):
    ids = stored.add_everything()
    stored.run()
    assert stored.conn.execute(
        "select county_fips from public.documents where id = %s", [ids["rpg"]]
    ).fetchone() == ("48221",)
    assert stored.signals("sg.signal_type = 'transmission_filing'")[0][2] == "48221"


def test_the_same_row_in_a_later_copy_of_a_list_makes_no_second_signal(stored):
    ids = stored.add_everything()
    stored.run()
    later = stored.add(
        "tx_tceq_air_pending_legacy", tceq.NSR, NSR + b"<!-- rebuilt -->", "text/html", day=7
    )
    summary = stored.run()
    assert (summary.documents, summary.signals_new) == (1, 0)
    owners = {row[1] for row in stored.signals("sg.signal_type = 'air_permit'")}
    assert owners == {ids["nsr"]} and later not in owners


def test_a_new_row_in_a_later_copy_belongs_to_that_copy(stored):
    stored.add_everything()
    stored.run()
    changed = NSR.replace(b"ADC PLANO", b"ADC PLANO DATA CENTER").replace(b"131651", b"999001")
    assert changed != NSR
    later = stored.add("tx_tceq_air_pending_legacy", tceq.NSR, changed, "text/html", day=7)
    summary = stored.run()
    assert summary.signals_new == 1
    ((_, document_id, _, text, _),) = stored.signals("sg.summary like %s", ["%permit 999001%"])
    assert document_id == later and "ADC PLANO DATA CENTER" in text


def test_a_record_that_may_name_a_person_leaves_no_trace_of_the_name(stored):
    stored.add("tx_comptroller_data_centers", comptroller.URL, LIST, "text/html")
    body = NSR.replace(b"CRUSOE ENERGY SYSTEMS LLC", b"INVENTED PERSON")
    stored.add("tx_tceq_air_pending_legacy", tceq.NSR, body, "text/html")
    summary = stored.run()
    assert summary.held_back == 2 and summary.signals_new == 4
    assert summary.detail["held_refs"] == [
        "TCEQ New Source Review permit 182126, GHGPSDTX263, PSDTX1688",
        "TCEQ New Source Review permit 182880, GHGPSDTX268, PSDTX1698",
    ]
    leaked = stored.conn.execute(
        """select (select count(*) from public.signals where summary like '%INVENTED%'
                      or extracted::text like '%INVENTED%')
                + (select count(*) from public.entities where name like '%INVENTED%')
                + (select count(*) from public.processing_runs where detail::text like '%INVENTED%'
                      or error like '%INVENTED%')"""
    ).fetchone()[0]
    assert leaked == 0


def test_a_document_that_cannot_be_read_is_left_for_the_next_run(stored):
    stored.add("tx_comptroller_data_centers", comptroller.URL, LIST, "text/html")
    broken = stored.add(
        "tx_tceq_air_pending_legacy", tceq.NSR, b"<html>maintenance</html>", "text/html"
    )
    stored.add("tx_twdb_well_reports", twdb.URL, well_extract(), "text/plain")
    summary = stored.run()
    assert (summary.status, summary.errors, summary.documents) == ("partial", 1, 1)
    assert summary.signals_new == 3
    assert summary.detail["errors"][0]["document_id"] == broken
    assert stored.conn.execute(
        "select processed_version from public.documents where id = %s", [broken]
    ).fetchone() == (None,)


def test_a_file_missing_from_the_archive_is_an_error_not_a_crash(stored):
    ids = stored.add_everything()
    path = stored.conn.execute(
        "select storage_path from public.documents where id = %s", [ids["rpg"]]
    ).fetchone()[0]
    (stored.store.root / path).unlink()
    summary = stored.run()
    assert (summary.status, summary.errors, summary.documents) == ("partial", 1, 2)


def test_a_new_copy_of_the_comptroller_list_makes_every_document_be_read_again(stored):
    stored.add_everything()
    first = stored.run()
    # The list is one of the things the rules consult, so a new copy is a new set of rules.
    stored.add(
        "tx_comptroller_data_centers", comptroller.URL, LIST + b"<!-- updated -->", "text/html",
        day=30,
    )  # fmt: skip
    second = stored.run()
    assert second.rules_version != first.rules_version
    assert second.documents == 3
    assert second.signals_new == 0  # reading again never stores a fact twice
    assert len(stored.signals()) == 10


def test_without_the_comptroller_list_only_the_words_count(stored):
    stored.add("tx_tceq_air_pending_legacy", tceq.NSR, NSR, "text/html")
    summary = stored.run()
    assert summary.signals_new == 4
    assert "Comptroller" in summary.detail["note"]


def test_a_limit_reads_the_oldest_documents_first(stored):
    ids = stored.add_everything()
    older = stored.add(
        "tx_tceq_air_pending_legacy", tceq.NSR, NSR + b"<!-- older -->", "text/html", day=-7
    )
    summary = stored.run(limit=1)
    assert summary.documents == 1
    assert {row[1] for row in stored.signals()} == {older}
    assert ids["nsr"] not in {row[1] for row in stored.signals()}


def test_a_reviewer_sees_the_signal_and_not_the_list_it_came_from(stored):
    ids = stored.add_everything()
    stored.run()
    reviewer = make_reviewer(stored.conn)
    with as_user(stored.conn, reviewer):
        seen = stored.conn.execute(
            "select count(*) from public.signals where document_id = %s", [ids["nsr"]]
        ).fetchone()[0]
        lists = stored.conn.execute(
            "select count(*) from public.documents where id = any(%s)",
            [[ids["nsr"], ids["wells"]]],
        ).fetchone()[0]
        open_docs = stored.conn.execute(
            "select count(*) from public.documents where id = any(%s)",
            [[ids["rpg"], ids["list"]]],
        ).fetchone()[0]
    assert (seen, lists, open_docs) == (6, 0, 2)


def test_every_stored_signal_says_which_rules_made_it(stored):
    stored.add_everything()
    summary = stored.run()
    versions = stored.conn.execute(
        "select distinct extracted->>'rules_version' from public.signals"
        " where fingerprint is not null"
    ).fetchall()
    assert versions == [(summary.rules_version,)]


# --- optional model triage ----------------------------------------------------------------------


class _Model:
    """A stand-in client. No test calls the model."""

    def __init__(self) -> None:
        import json
        from types import SimpleNamespace

        self.requests: list[dict] = []
        answer = json.dumps({"verdict": "relevant", "quote": "Large Load Project"})

        def create(**kwargs):
            self.requests.append(kwargs)
            return SimpleNamespace(
                stop_reason="end_turn",
                content=[SimpleNamespace(type="text", text=answer)],
                usage=SimpleNamespace(input_tokens=700, output_tokens=40),
            )

        self.messages = SimpleNamespace(create=create)


def test_with_triage_off_no_signal_carries_an_answer_and_nothing_is_spent(stored):
    stored.add_everything()
    stored.run()
    assert stored.conn.execute(
        "select count(*) from public.signals where extracted ? 'triage'"
    ).fetchone() == (0,)
    assert stored.conn.execute("select count(*) from public.model_usage").fetchone() == (0,)


def test_with_triage_on_only_the_weak_signal_from_an_open_record_is_asked_about(stored):
    from decimal import Decimal

    from pipeline.triage import PostgresLedger, Triager

    ids = stored.add_everything()
    model = _Model()
    with as_service(stored.conn):
        triager = Triager(model, PostgresLedger(stored.conn), Decimal("5"))
        summary = process.run(stored.conn, stored.store, triager=triager)

    assert summary.signals_new == 10  # the same signals as with triage off
    assert len(model.requests) == 1
    sent = model.requests[0]["messages"][0]["content"]
    assert "Hood County Large Load Project" in sent
    # Nothing from the two lists that name people was sent.
    assert "ALIGNED" not in sent and "CyrusOne" not in sent

    answered = stored.conn.execute(
        """select document_id, extracted->'triage'->>'verdict', extracted->'triage'->>'quote'
           from public.signals where extracted ? 'triage'"""
    ).fetchall()
    assert answered == [(ids["rpg"], "relevant", "Large Load Project")]
    usage = stored.conn.execute(
        "select model, purpose, document_id, input_tokens, output_tokens, cost_usd, outcome"
        " from public.model_usage"
    ).fetchall()
    assert usage == [
        ("claude-haiku-5-5", "triage", ids["rpg"], 700, 40, Decimal("0.000090"), "relevant")
    ]
    assert summary.detail["triage"] == {"calls": 1, "skipped_for_cap": 0, "cap_usd": "5"}


def test_spend_already_logged_this_month_counts_toward_the_cap(stored):
    from decimal import Decimal

    from pipeline.triage import PostgresLedger, Triager

    stored.add_everything()
    stored.conn.execute(
        """insert into public.model_usage (model, purpose, input_tokens, output_tokens, cost_usd,
                                           outcome)
           values ('claude-haiku-5-5', 'triage', 1, 1, 4.9999, 'relevant'),
                  ('claude-haiku-5-5', 'triage', 1, 1, 3.00, 'relevant')"""
    )
    # Last month's spend does not count.
    stored.conn.execute(
        "update public.model_usage set at = now() - interval '40 days' where cost_usd = 3.00"
    )
    model = _Model()
    with as_service(stored.conn):
        ledger = PostgresLedger(stored.conn)
        assert ledger.spent_this_month() == Decimal("4.999900")
        triager = Triager(model, ledger, Decimal("5"))
        summary = process.run(stored.conn, stored.store, triager=triager)
    assert model.requests == []
    assert summary.detail["triage"]["skipped_for_cap"] == 1
    assert summary.signals_new == 10


def test_model_usage_is_for_administrators(stored):
    stored.conn.execute(
        """insert into public.model_usage (model, purpose, input_tokens, output_tokens, cost_usd,
                                           outcome)
           values ('claude-haiku-5-5', 'triage', 1, 1, 0.01, 'relevant')"""
    )
    admin, reviewer = make_reviewer(stored.conn, role="admin"), make_reviewer(stored.conn)
    with as_user(stored.conn, admin):
        assert stored.conn.execute("select count(*) from public.model_usage").fetchone() == (1,)
    with as_user(stored.conn, reviewer):
        assert stored.conn.execute("select count(*) from public.model_usage").fetchone() == (0,)


def test_a_record_read_again_with_its_boundary_gives_the_stored_signal_its_place(stored):
    """Loudoun was first read without boundaries. The next copy brings them, and the facts
    already stored gain their place on the map instead of being stored twice."""
    shaped = (FIXTURES / "va_loudoun_applications" / "plans.json").read_bytes()
    answer = json.loads(shaped)
    for feature in answer["features"]:
        del feature["geometry"]
    url = loudoun.plans_url(dt.date(2026, 12, 2))

    first = stored.add("va_loudoun_applications", url, json.dumps(answer).encode(), "text/json")
    before = stored.run(runner="test")
    made = before.detail["by_source"]["va_loudoun_applications"]["new"]
    assert made > 20
    rows = stored.conn.execute(
        """select count(*), count(*) filter (where extracted ? 'place') from public.signals
           where county_fips = '51107'"""
    ).fetchone()
    assert rows == (made, 0)
    bare_sites, bare_placed = stored.conn.execute(
        "select count(*), count(geom) from public.sites where county_fips = '51107'"
    ).fetchone()
    assert bare_sites > 0 and bare_placed == 0

    second = stored.add("va_loudoun_applications", url, shaped, "text/json", day=7)
    after = stored.run(runner="test")
    totals = after.detail["by_source"]["va_loudoun_applications"]
    gained = totals["places_added"]
    assert totals["new"] == 0 and 20 < gained < made and "places_taken_back" not in totals
    assert after.signals_new == 0
    kept = stored.conn.execute(
        """select document_id, extracted->'place', extracted->'row'->>'number'
           from public.signals where county_fips = '51107' order by id"""
    ).fetchall()
    assert len(kept) == made
    on_stand_in = {r["number"] for r in loudoun.parse(shaped, url) if r.get("stand_in")}
    for document_id, point, number in kept:
        assert document_id == first  # the fact is still tied to the copy it was first read from
        if number in on_stand_in:  # the County draws it on its stand-in shape: no place to gain
            assert point is None
            continue
        assert point["document_id"] == second  # and the place to the copy that brought it
        assert -78.0 <= point["lon"] <= -77.3 and 38.8 <= point["lat"] <= 39.35
        assert point["from"].startswith("the center of the application's boundary")
    sites, placed = stored.conn.execute(
        "select count(*), count(geom) from public.sites where county_fips = '51107'"
    ).fetchone()
    # The same sites, now on the map, but for the ones on the County's stand-in shape.
    assert sites == bare_sites and placed == gained and made - gained == 5

    # A third copy changes nothing: a place, once stored, is not written over.
    stored.add("va_loudoun_applications", url, shaped + b" ", "text/json", day=14)
    again = stored.run(runner="test")
    assert again.detail["by_source"]["va_loudoun_applications"].get("places_added", 0) == 0
    assert (
        stored.conn.execute(
            """select count(*) from public.signals
           where county_fips = '51107' and (extracted->'place'->>'document_id')::int = %s""",
            [second],
        ).fetchone()[0]
        == gained
    )


def test_a_place_on_the_countys_stand_in_shape_is_taken_back(stored):
    """The run of December 5, 2026 stored a place for every Loudoun record, among them the ones
    the County draws on one stand-in shape in Leesburg. The next copy takes those places back,
    their sites leave the map, and every other place stays as it was."""
    shaped = (FIXTURES / "va_loudoun_applications" / "plans.json").read_bytes()
    url = loudoun.plans_url(dt.date(2026, 12, 2))
    on_stand_in = {r["number"] for r in loudoun.parse(shaped, url) if r.get("stand_in")}
    assert len(on_stand_in) == 20

    # The copy as the old reader kept it: each of those records with a boundary of its own.
    answer = json.loads(shaped)
    moved = 0
    for feature in answer["features"]:
        if feature["attributes"]["PlanNumber"] in on_stand_in:
            x, y = -77.70 + moved * 0.01, 39.20
            feature["geometry"] = {
                "rings": [[[x, y], [x, y + 0.002], [x + 0.002, y + 0.002], [x + 0.002, y], [x, y]]]
            }
            moved += 1
    first = stored.add("va_loudoun_applications", url, json.dumps(answer).encode(), "text/json")
    before = stored.run(runner="test")
    made = before.detail["by_source"]["va_loudoun_applications"]["new"]
    all_placed = stored.conn.execute(
        """select count(*) filter (where jsonb_typeof(extracted->'place') = 'object'), count(*)
           from public.signals where county_fips = '51107'"""
    ).fetchone()
    assert all_placed == (made, made)
    sites_before = stored.conn.execute(
        "select count(*), count(geom) from public.sites where county_fips = '51107'"
    ).fetchone()
    assert sites_before[0] == sites_before[1] > 0

    second = stored.add("va_loudoun_applications", url, shaped, "text/json", day=7)
    after = stored.run(runner="test")
    totals = after.detail["by_source"]["va_loudoun_applications"]
    back = totals["places_taken_back"]
    assert totals["new"] == 0 and after.signals_new == 0 and "places_added" not in totals
    assert 1 <= back <= 20

    rows = stored.conn.execute(
        """select extracted->'row'->>'number', extracted, document_id from public.signals
           where county_fips = '51107'"""
    ).fetchall()
    assert len(rows) == made
    taken = [e for number, e, _ in rows if number in on_stand_in]
    assert len(taken) == back
    for extracted in taken:
        assert extracted["place"] is None
        assert "stand-in shape" in extracted["no_place"]
        assert extracted["place_taken_back"]["document_id"] == second
        was = extracted["place_taken_back"]["was"]  # what was shown stays on the record
        assert was["lat"] > 39.19 and was["from"].startswith("the center of")
    for number, extracted, document_id in rows:
        assert document_id == first
        if number not in on_stand_in:
            assert extracted["place"]["lat"] < 39.19 and "no_place" not in extracted
    assert {"LEGI-2025-0049", "ZOAM-2025-0002"} <= {n for n, e, _ in rows if e["place"] is None}

    # Their sites are still sites and still in review. They have no position any more.
    sites, on_map = stored.conn.execute(
        "select count(*), count(geom) from public.sites where county_fips = '51107'"
    ).fetchone()
    assert sites == sites_before[0] and on_map == sites - back
    off_map = stored.conn.execute(
        """select count(*) from public.sites s where s.geom is null and s.county_fips = '51107'
             and exists (select 1 from public.signals g where g.site_id = s.id
                           and g.extracted ? 'place_taken_back')"""
    ).fetchone()[0]
    assert off_map == back

    # An older copy read again takes nothing back and puts nothing back.
    stored.conn.execute(
        "update public.documents set processed_version = null where id = %s", [first]
    )
    again = stored.run(runner="test")
    quiet = again.detail["by_source"]["va_loudoun_applications"]
    assert "places_taken_back" not in quiet
    placed_now = """select count(*) from public.signals
                    where county_fips = '51107' and jsonb_typeof(extracted->'place') = 'object'"""
    assert stored.conn.execute(placed_now).fetchone()[0] == made - back

    # A newer copy in which the County has drawn those records on land of their own does.
    stored.add(
        "va_loudoun_applications", url, json.dumps(answer).encode() + b" ", "text/json", day=14
    )
    later = stored.run(runner="test")
    assert later.detail["by_source"]["va_loudoun_applications"]["places_added"] == back
    assert stored.conn.execute(placed_now).fetchone()[0] == made


def test_a_source_read_again_takes_back_a_place_when_the_county_sent_nothing_new(
    stored, monkeypatch
):
    """December 6, 2026 on the hosted database. The newest copy of Loudoun's list was read
    before the stand-in rule existed. The County's file then did not change, so no later copy
    was stored and a plain run had nothing to read. Asked to read the source again, the run
    reads the stored copy under today's rule, says so in its log and takes the places back."""
    shaped = (FIXTURES / "va_loudoun_applications" / "plans.json").read_bytes()
    url = loudoun.plans_url(dt.date(2026, 12, 2))
    copy = stored.add("va_loudoun_applications", url, shaped, "text/json")
    other = stored.add("tx_tceq_air_pending_legacy", tceq.NSR, NSR, "text/html")

    with monkeypatch.context() as old:  # the reader as it was: every boundary is a place
        old.setattr(loudoun, "set_aside_stand_ins", lambda *args, **kwargs: 0)
        before = stored.run(runner="test")
    made = before.detail["by_source"]["va_loudoun_applications"]["new"]
    placed = """select count(*) from public.signals
                where county_fips = '51107' and jsonb_typeof(extracted->'place') = 'object'"""
    assert stored.conn.execute(placed).fetchone()[0] == made > 0

    plain = stored.run(runner="test")
    assert plain.documents == 0 and "read_again" not in plain.detail
    assert stored.conn.execute(placed).fetchone()[0] == made

    again = stored.run(runner="test", again="va_loudoun_applications")
    assert again.status == "ok" and again.documents == 1 and again.signals_new == 0
    assert again.detail["read_again"] == {"source": "va_loudoun_applications", "documents": 1}
    totals = again.detail["by_source"]["va_loudoun_applications"]
    back = totals["places_taken_back"]
    assert 1 <= back <= 20 and totals["new"] == 0
    assert stored.conn.execute(placed).fetchone()[0] == made - back
    took = stored.conn.execute(
        """select distinct (extracted->'place_taken_back'->>'document_id')::bigint
           from public.signals where extracted ? 'place_taken_back'"""
    ).fetchall()
    assert took == [(copy,)]
    # No other source's copy was touched, and the log of the run is kept.
    assert list(again.detail["by_source"]) == ["va_loudoun_applications"]
    assert stored.conn.execute(
        "select processed_version from public.documents where id = %s", [other]
    ).fetchone() == (again.rules_version,)
    logged = stored.conn.execute(
        """select detail->'read_again'->>'source' from public.processing_runs
           order by id desc limit 1"""
    ).fetchone()[0]
    assert logged == "va_loudoun_applications"


def test_reading_again_is_refused_for_a_source_processing_does_not_read(stored):
    with pytest.raises(ValueError, match="not a source processing reads"):
        stored.run(again="us_im3_transmission_lines")
    assert stored.conn.execute("select count(*) from public.processing_runs").fetchone()[0] == 0


def test_cases_drawn_side_by_side_stay_separate_sites(stored):
    """A place puts a site on the map. It never groups records the way a measured point does:
    Loudoun's cases crowd one corridor, and each keeps the site its own number gives it."""
    shaped = (FIXTURES / "va_loudoun_applications" / "plans.json").read_bytes()
    stored.add(
        "va_loudoun_applications", loudoun.plans_url(dt.date(2026, 12, 2)), shaped, "text/json"
    )
    stored.run(runner="test")
    signals, numbers, sites, placed = stored.conn.execute(
        """select count(*), count(distinct sg.extracted->'row'->>'number'),
                  count(distinct sg.site_id), count(distinct sg.site_id) filter (
                    where st.geom is not null)
           from public.signals sg join public.sites st on st.id = sg.site_id
           where sg.county_fips = '51107'"""
    ).fetchone()
    # Five of them are on the County's stand-in shape and have no position.
    assert signals > 20 and sites == numbers and placed == sites - 5
    # Some of them are within a kilometer of another, the distance at which points are grouped.
    close = stored.conn.execute(
        """select count(*) from public.sites a join public.sites b on a.id < b.id
           where a.county_fips = '51107' and b.county_fips = '51107'
             and extensions.st_distance(a.geom::extensions.geography,
                                        b.geom::extensions.geography) < 1000"""
    ).fetchone()[0]
    assert close > 0
    assert not stored.conn.execute(
        """select 1 from public.signals
           where county_fips = '51107' and extracted->>'site_link' like 'coordinates within%'"""
    ).fetchone()
