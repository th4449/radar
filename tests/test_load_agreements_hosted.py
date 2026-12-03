"""The command that loads a records release into the hosted project. Written with the command.

`pipeline.agreements` needs the hosted database's address and the archive's key. The command
puts them together in memory, the way scripts/store_by_hand_hosted.py does: the database
password from a prompt that shows nothing, the key from Supabase's own tool.

No test here touches a database, Supabase's tool or the network. Every value is made up.
"""

from __future__ import annotations

import importlib.util
import os
from pathlib import Path

import pytest

from .test_agreements import COLUMNS, PDF, row, table
from .test_store_by_hand_hosted import KEY, LISTING, PASSWORD, POOLER, REF, SETTINGS, linked

REPO = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("load", REPO / "scripts/load_agreements_hosted.py")
command = importlib.util.module_from_spec(spec)
spec.loader.exec_module(command)

SOURCE = "va_vedp_exemption_agreements"
RECEIVED = "2026-12-03T14:59:00-05:00"


def release(tmp_path: Path, **changes) -> tuple[Path, Path]:
    """A table of one agreement and the folder that holds its file."""
    folder = tmp_path / "files"
    folder.mkdir()
    (folder / "Example MOU_Redacted.pdf").write_bytes(PDF)
    return table(tmp_path, [row(**changes)], COLUMNS), folder


class Calls:
    """Stands in for the prompt, Supabase's tool, the database and the loading command."""

    def __init__(self, *, password: str = PASSWORD, refusal: str | None = None, code: int = 0):
        self.password, self.refusal, self.code = password, refusal, code
        self.asked = 0
        self.connected: list[str] = []
        self.keys_for: list[str] = []
        self.loaded: list[tuple[list[str], dict[str, str | None]]] = []

    def ask(self, prompt: str) -> str:
        self.asked += 1
        return self.password

    def keys(self, ref: str) -> str:
        self.keys_for.append(ref)
        return LISTING

    def connect(self, url: str) -> str | None:
        self.connected.append(url)
        return self.refusal

    def load(self, argv: list[str]) -> int:
        names = (*SETTINGS, "RADAR_ARCHIVE_DIR")
        self.loaded.append((argv, {name: os.environ.get(name) for name in names}))
        return self.code

    def run(self, tmp_path: Path, argv: list[str]) -> int:
        return command.main(
            argv,
            ask=self.ask,
            keys=self.keys,
            connect=self.connect,
            load=self.load,
            temp=linked(tmp_path),
        )


def test_a_release_is_loaded_with_the_settings_held_in_memory_only(tmp_path, monkeypatch, capsys):
    for name in SETTINGS:
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("RADAR_ARCHIVE_DIR", "/a/local/folder")
    calls = Calls()
    csv, folder = release(tmp_path)

    code = calls.run(tmp_path, [SOURCE, str(csv), str(folder), "--received-at", RECEIVED])

    assert code == 0
    ((argv, during),) = calls.loaded
    assert argv == [SOURCE, str(csv), str(folder), "--received-at", RECEIVED]
    assert during["DATABASE_URL"] == command.hosted.database_url(POOLER, PASSWORD)
    assert during["RADAR_ARCHIVE_URL"] == f"https://{REF}.supabase.co"
    assert during["RADAR_ARCHIVE_KEY"] == KEY
    assert during["RADAR_ARCHIVE_DIR"] is None  # a local folder would make two archives
    assert calls.keys_for == [REF]
    # afterwards the shell's settings are as they were
    assert [os.environ.get(name) for name in SETTINGS] == [None, None, None]
    assert os.environ["RADAR_ARCHIVE_DIR"] == "/a/local/folder"
    said = capsys.readouterr()
    assert "its 1 files are in order" in said.out
    for secret in (PASSWORD, KEY, REF):
        assert secret not in said.out + said.err


@pytest.mark.parametrize(
    "changes, why",
    [
        ({"county": "Fairfax"}, "not one of the state's counties"),
        ({"sha256": "0" * 64}, "its hash differs"),
        ({"dated": "May 2011"}, "is not a date"),
    ],
)
def test_a_release_that_is_refused_stops_before_any_secret_is_asked_for(
    tmp_path, capsys, changes, why
):
    calls = Calls()
    csv, folder = release(tmp_path, **changes)

    code = calls.run(tmp_path, [SOURCE, str(csv), str(folder), "--received-at", RECEIVED])

    assert code == 1
    assert (calls.asked, calls.keys_for, calls.connected, calls.loaded) == (0, [], [], [])
    assert why in capsys.readouterr().err


@pytest.mark.parametrize("time", ["yesterday", "2026-12-03T14:59:00"])
def test_a_time_that_is_not_a_time_with_a_zone_stops_it_too(tmp_path, capsys, time):
    calls = Calls()
    csv, folder = release(tmp_path)

    code = calls.run(tmp_path, [SOURCE, str(csv), str(folder), "--received-at", time])

    assert code == 1
    assert (calls.asked, calls.loaded) == (0, [])
    assert "not loaded" in capsys.readouterr().err


def test_a_source_that_is_not_a_release_takes_none(tmp_path, capsys):
    calls = Calls()
    csv, folder = release(tmp_path)

    code = calls.run(
        tmp_path, ["va_loudoun_applications", str(csv), str(folder), "--received-at", RECEIVED]
    )

    assert code == 1
    assert (calls.asked, calls.loaded) == (0, [])
    assert "not marked released" in capsys.readouterr().err


def test_a_refused_password_loads_nothing_and_is_never_printed(tmp_path, capsys):
    calls = Calls(refusal=f"password authentication failed for {PASSWORD} at {REF}")
    csv, folder = release(tmp_path)

    code = calls.run(tmp_path, [SOURCE, str(csv), str(folder), "--received-at", RECEIVED])

    assert code == 2
    assert calls.loaded == []
    said = capsys.readouterr()
    assert "Nothing was loaded" in said.out
    for secret in (PASSWORD, REF):
        assert secret not in said.out + said.err


def test_the_settings_are_put_back_even_when_the_load_fails(tmp_path, monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "postgresql://the-local-one")
    calls = Calls()
    csv, folder = release(tmp_path)

    def fails(argv):
        raise RuntimeError("the storage service failed")

    with pytest.raises(RuntimeError):
        command.main(
            [SOURCE, str(csv), str(folder), "--received-at", RECEIVED],
            ask=calls.ask,
            keys=calls.keys,
            connect=calls.connect,
            load=fails,
            temp=linked(tmp_path),
        )

    assert os.environ["DATABASE_URL"] == "postgresql://the-local-one"
    assert "RADAR_ARCHIVE_KEY" not in os.environ
