"""The archive in the hosted project. See BUILD_PLAN.md section 3 and docs/launch_checklist.md.

Every stored file lives in one private bucket of the project's storage, under the same path a
folder on disk gives it: the first two characters of its hash, then the hash and a suffix. So
a document's storage path means the same whichever store holds the file.

- **A stored file is never written over.** A second upload of the same bytes is refused by the
  service as a duplicate, and that is fine: the name is the hash.
- **A file already there is not sent again.** The service is asked first whether it holds a
  file of that name and size. That question is a shortcut and nothing more: any answer but a
  plain yes sends the file, and the service then decides as before.
- **An upload that gets no answer is tried again,** three times in all. A refusal is not.
  Before each try the service is asked again, because a file can be stored while its answer
  is lost. That happened on December 3, 2026, when the machine slept in the middle of a load.
- **A file read back is checked against its name.** Bytes that do not match their hash are
  refused, not returned.
- The bucket is private. Only the service key writes it. It has one policy: a reviewer may
  open the released file of a tax agreement. The service key alone reads every other file.
  See db/migrations/20261203000003_tax_agreements.sql.

Which store a job uses comes from its settings:

    RADAR_ARCHIVE_DIR                       a folder on this machine
    RADAR_ARCHIVE_URL, RADAR_ARCHIVE_KEY    the hosted project and its service key

The key is a secret. It is never written into the repository, a log or an error.

The answers this is written to are the ones the storage service gave when its local copy was
asked on November 23, 2026, and for the question before an upload on December 3, 2026. The
hosted project has stored and returned files since November 26, 2026. **The question before
an upload has not been asked of the hosted project.** If it answers another way there, every
file is sent as it was before.
"""

from __future__ import annotations

import os
import time
from collections.abc import Callable, Mapping
from pathlib import Path

import httpx

from collectors.base import ArchiveStore, LocalArchive, sha256_hex

BUCKET = "archive"
TRIES = 3  # uploads of one file before the archive is said not to answer
PAUSE = 10.0  # seconds before the second try, twice that before the third
ASK_TIMEOUT = 30.0  # seconds to wait when asking whether a file is there
CONTENT_TYPES = {
    "html": "text/html",
    "pdf": "application/pdf",
    "txt": "text/plain",
    "json": "application/json",
    "xml": "application/xml",
    "csv": "text/csv",
    "docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "pptx": "application/vnd.openxmlformats-officedocument.presentationml.presentation",
    "xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    "zip": "application/zip",
}


class NotConfigured(Exception):
    """The settings do not say where the archive is."""


class ArchiveError(OSError):
    """The storage service refused or failed. A run counts it as an error and goes on."""


def _problem(response: httpx.Response) -> tuple[str, str]:
    """The status and code of an answer that is not a success.

    The service has answered 400 with the real status in the body. Both forms are read.
    """
    status, code = str(response.status_code), ""
    try:
        body = response.json()
    except ValueError:
        body = None
    if isinstance(body, dict):
        status = str(body.get("statusCode") or status)
        code = str(body.get("code") or body.get("error") or "")
    return status, code


class SupabaseArchive:
    """One private bucket in the hosted project's storage."""

    def __init__(
        self,
        url: str,
        key: str,
        *,
        bucket: str = BUCKET,
        transport: httpx.BaseTransport | None = None,
        timeout: float = 120.0,
        sleep: Callable[[float], None] = time.sleep,
    ) -> None:
        self._sleep = sleep
        self._where = f"{url.rstrip('/')}/storage/v1/object/{bucket}"
        self._client = httpx.Client(
            headers={"Authorization": f"Bearer {key}", "apikey": key},
            transport=transport,
            timeout=timeout,
        )

    def __repr__(self) -> str:
        return f"SupabaseArchive({self._where})"

    def put(self, sha256: str, body: bytes, suffix: str) -> str:
        if sha256_hex(body) != sha256:
            raise ValueError("sha256 does not match the body")
        storage_path = f"{sha256[:2]}/{sha256}.{suffix}"
        content_type = CONTENT_TYPES.get(suffix, "application/octet-stream")
        unheard = ""
        for attempt in range(1, TRIES + 1):
            if self._holds(storage_path, len(body)):
                return storage_path
            try:
                response = self._client.post(
                    f"{self._where}/{storage_path}",
                    content=body,
                    headers={"Content-Type": content_type},
                )
            except httpx.TransportError as exc:  # no answer: a timeout or a dropped connection
                unheard = type(exc).__name__
                if attempt < TRIES:
                    self._sleep(PAUSE * attempt)
                continue
            if response.is_success:
                return storage_path
            status, code = _problem(response)
            if status == "409":
                return storage_path  # the same bytes are already there
            raise ArchiveError(f"the archive refused {storage_path}: {status} {code}".rstrip())
        raise ArchiveError(
            f"the archive did not answer for {storage_path}: {unheard}, tried {TRIES} times"
        )

    def _holds(self, storage_path: str, size: int) -> bool:
        """True only when the service says it holds a file of that name and that size."""
        try:
            response = self._client.head(f"{self._where}/{storage_path}", timeout=ASK_TIMEOUT)
        except httpx.TransportError:
            return False
        return response.status_code == 200 and response.headers.get("content-length") == str(size)

    def get(self, storage_path: str) -> bytes:
        response = self._client.get(f"{self._where}/{storage_path}")
        if not response.is_success:
            status, code = _problem(response)
            if status == "404":
                raise ArchiveError(f"{storage_path} is not in the archive")
            raise ArchiveError(f"the archive refused {storage_path}: {status} {code}".rstrip())
        body = response.content
        named = Path(storage_path).stem
        if sha256_hex(body) != named:
            raise ArchiveError(f"{storage_path} does not match its hash")
        return body


def archive_from_env(env: Mapping[str, str] | None = None) -> ArchiveStore:
    """The store the settings name. Raises NotConfigured when they name none, or two."""
    env = os.environ if env is None else env
    folder = (env.get("RADAR_ARCHIVE_DIR") or "").strip()
    url = (env.get("RADAR_ARCHIVE_URL") or "").strip()
    key = (env.get("RADAR_ARCHIVE_KEY") or "").strip()
    if folder and url:
        raise NotConfigured("both RADAR_ARCHIVE_DIR and RADAR_ARCHIVE_URL are set. Set one.")
    if folder:
        return LocalArchive(Path(folder))
    if url:
        if not key:
            raise NotConfigured("RADAR_ARCHIVE_URL is set and RADAR_ARCHIVE_KEY is not")
        if not url.startswith("https://") and not url.startswith("http://127.0.0.1"):
            raise NotConfigured("RADAR_ARCHIVE_URL must be an https address")
        bucket = (env.get("RADAR_ARCHIVE_BUCKET") or BUCKET).strip()
        return SupabaseArchive(url, key, bucket=bucket)
    raise NotConfigured(
        "set RADAR_ARCHIVE_DIR for a folder, or RADAR_ARCHIVE_URL and RADAR_ARCHIVE_KEY for "
        "the hosted project"
    )
