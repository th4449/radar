"""The archive in the hosted project. Written before the code.

A stand-in answers the way the storage service answered on November 23, 2026, when its local
copy was asked: a second upload of the same file is refused as a duplicate, and a missing
file is a 400 whose body says 404. A later version may use the plain status codes, so both
are taken.

On December 3, 2026 a load of 51 large files stopped when the machine slept: the service had
stored a file and its answer never arrived. The tests from "a file already there" down are
for that. The stand-in answers a HEAD the way the local service answered one that day.
"""

from __future__ import annotations

import hashlib
import json

import httpx
import pytest

from collectors.base import LocalArchive
from collectors.hosted_archive import ArchiveError, NotConfigured, SupabaseArchive, archive_from_env

KEY = "test-service-key"
BODY = b"<html>a stored page</html>"
SHA = hashlib.sha256(BODY).hexdigest()
PATH = f"{SHA[:2]}/{SHA}.html"


class Storage:
    """The storage service, as far as the archive uses it."""

    def __init__(self, plain_statuses: bool = False) -> None:
        self.objects: dict[str, bytes] = {}
        self.requests: list[httpx.Request] = []
        self.plain = plain_statuses

    def _error(self, status: int, code: str) -> httpx.Response:
        body = {"statusCode": str(status), "error": code, "message": code, "code": code}
        return httpx.Response(status if self.plain else 400, json=body)

    def __call__(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        if request.headers.get("authorization") != f"Bearer {KEY}":
            return self._error(403, "AccessDenied")
        prefix = "/storage/v1/object/archive/"
        assert request.url.path.startswith(prefix), request.url.path
        name = request.url.path[len(prefix) :]
        if request.method == "HEAD":
            if name not in self.objects:
                return httpx.Response(404 if self.plain else 400)
            return httpx.Response(200, headers={"content-length": str(len(self.objects[name]))})
        if request.method == "POST":
            if name in self.objects:
                return self._error(409, "KeyAlreadyExists")
            self.objects[name] = request.content
            return httpx.Response(200, json={"Key": f"archive/{name}"})
        if name not in self.objects:
            return self._error(404, "NoSuchKey")
        return httpx.Response(200, content=self.objects[name])


class Unheard(Storage):
    """A service whose answer to an upload is lost on the way back, `lost` times.

    With `lands`, the file is stored all the same: only the answer is lost.
    """

    def __init__(self, lost: int, lands: bool = False) -> None:
        super().__init__()
        self.lost, self.lands = lost, lands

    def __call__(self, request: httpx.Request) -> httpx.Response:
        if request.method == "POST" and self.lost:
            self.lost -= 1
            self.requests.append(request)
            if self.lands:
                self.objects[request.url.path.split("/archive/", 1)[1]] = request.content
            raise httpx.ReadTimeout("The read operation timed out", request=request)
        return super().__call__(request)

    @property
    def methods(self) -> list[str]:
        return [r.method for r in self.requests]


def archive(storage: Storage, key: str = KEY, waits: list[float] | None = None) -> SupabaseArchive:
    return SupabaseArchive(
        "https://project.example",
        key,
        transport=httpx.MockTransport(storage),
        sleep=(waits if waits is not None else []).append,
    )


@pytest.mark.parametrize("plain", [False, True])
def test_a_file_is_stored_under_its_hash_and_read_back(plain):
    storage = Storage(plain)
    store = archive(storage)
    assert store.put(SHA, BODY, "html") == PATH
    assert storage.objects == {PATH: BODY}
    assert store.get(PATH) == BODY
    (sent,) = [r for r in storage.requests if r.method == "POST"]
    assert sent.headers["content-type"] == "text/html"
    assert "x-upsert" not in sent.headers  # a stored file is never written over


@pytest.mark.parametrize("plain", [False, True])
def test_storing_the_same_bytes_twice_is_fine(plain):
    storage = Storage(plain)
    store = archive(storage)
    assert store.put(SHA, BODY, "html") == store.put(SHA, BODY, "html") == PATH
    assert len(storage.objects) == 1


def test_a_file_already_there_is_not_sent_again():
    storage = Unheard(lost=0)
    storage.objects[PATH] = BODY
    assert archive(storage).put(SHA, BODY, "html") == PATH
    assert storage.methods == ["HEAD"]  # asked for, not uploaded


def test_a_file_of_another_size_under_the_name_is_left_to_the_service():
    # The check is a shortcut and nothing more. When it is not sure, the upload decides.
    storage = Unheard(lost=0)
    storage.objects[PATH] = BODY[:-1]
    assert archive(storage).put(SHA, BODY, "html") == PATH
    assert storage.methods == ["HEAD", "POST"]
    assert storage.objects[PATH] == BODY[:-1]  # never written over


def test_a_check_that_gets_no_answer_does_not_stop_the_upload():
    class Deaf(Unheard):
        def __call__(self, request):
            if request.method == "HEAD":
                self.requests.append(request)
                raise httpx.ConnectTimeout("timed out", request=request)
            return super().__call__(request)

    storage = Deaf(lost=0)
    assert archive(storage).put(SHA, BODY, "html") == PATH
    assert storage.objects == {PATH: BODY}


def test_an_upload_whose_answer_is_lost_is_tried_again():
    storage, waits = Unheard(lost=1), []
    assert archive(storage, waits=waits).put(SHA, BODY, "html") == PATH
    assert storage.objects == {PATH: BODY}
    assert storage.methods == ["HEAD", "POST", "HEAD", "POST"]
    assert len(waits) == 1 and waits[0] > 0


def test_a_file_that_was_stored_while_its_answer_was_lost_is_not_sent_twice():
    storage = Unheard(lost=1, lands=True)
    assert archive(storage).put(SHA, BODY, "html") == PATH
    assert storage.methods == ["HEAD", "POST", "HEAD"]


def test_an_archive_that_never_answers_is_an_error_a_run_can_catch():
    storage, waits = Unheard(lost=99), []
    with pytest.raises(OSError, match="did not answer") as caught:
        archive(storage, waits=waits).put(SHA, BODY, "html")
    assert isinstance(caught.value, ArchiveError)
    assert PATH in str(caught.value) and "ReadTimeout" in str(caught.value)
    assert KEY not in str(caught.value)
    assert storage.methods.count("POST") == 3
    assert len(waits) == 2  # it waits between tries, not after the last


def test_a_refusal_is_not_tried_again():
    storage, waits = Unheard(lost=0), []
    with pytest.raises(ArchiveError, match="AccessDenied"):
        archive(storage, key="wrong-key-value", waits=waits).put(SHA, BODY, "html")
    assert storage.methods == ["HEAD", "POST"]
    assert waits == []


def test_the_same_path_as_a_folder_on_disk_gives(tmp_path):
    # A document's storage path means the same whichever store holds the file.
    assert LocalArchive(tmp_path).put(SHA, BODY, "html") == archive(Storage()).put(
        SHA, BODY, "html"
    )


def test_a_body_that_does_not_match_its_hash_is_not_sent():
    storage = Storage()
    with pytest.raises(ValueError, match="sha256"):
        archive(storage).put("0" * 64, BODY, "html")
    assert storage.requests == []


@pytest.mark.parametrize("plain", [False, True])
def test_a_missing_file_is_an_error_a_run_can_catch(plain):
    with pytest.raises(OSError, match="not in the archive"):
        archive(Storage(plain)).get(PATH)


def test_a_file_that_comes_back_changed_is_refused():
    storage = Storage()
    storage.objects[PATH] = b"<html>something else</html>"
    with pytest.raises(ArchiveError, match="does not match its hash"):
        archive(storage).get(PATH)


def test_a_refusal_is_reported_without_the_key():
    storage = Storage()
    with pytest.raises(ArchiveError) as caught:
        archive(storage, key="wrong-key-value").put(SHA, BODY, "html")
    assert "AccessDenied" in str(caught.value)
    assert "wrong-key-value" not in str(caught.value)


def test_the_store_is_chosen_from_the_settings(tmp_path):
    local = archive_from_env({"RADAR_ARCHIVE_DIR": str(tmp_path)})
    assert isinstance(local, LocalArchive)
    hosted = archive_from_env(
        {"RADAR_ARCHIVE_URL": "https://project.example", "RADAR_ARCHIVE_KEY": KEY}
    )
    assert isinstance(hosted, SupabaseArchive)
    with pytest.raises(NotConfigured, match="RADAR_ARCHIVE_DIR"):
        archive_from_env({})
    with pytest.raises(NotConfigured, match="both"):
        archive_from_env(
            {"RADAR_ARCHIVE_DIR": str(tmp_path), "RADAR_ARCHIVE_URL": "https://project.example",
             "RADAR_ARCHIVE_KEY": KEY}
        )  # fmt: skip
    with pytest.raises(NotConfigured, match="RADAR_ARCHIVE_KEY"):
        archive_from_env({"RADAR_ARCHIVE_URL": "https://project.example"})
    with pytest.raises(NotConfigured, match="https"):
        archive_from_env({"RADAR_ARCHIVE_URL": "http://project.example", "RADAR_ARCHIVE_KEY": KEY})


def test_the_key_is_never_in_what_the_store_says_of_itself():
    assert KEY not in repr(archive(Storage()))
    assert json.dumps(str(archive(Storage()))).count(KEY) == 0
