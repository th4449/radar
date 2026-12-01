"""The QPQ Tracker's money figures for each state, rebuilt from the newest stored feed.

See collectors/us/qpq_data_center_feed.py. One row per state in public.study_state_money. Like
the study's payers, the rows hold no decision a person made, so each run rebuilds them. A copy
that cannot be read leaves the state's row as it was and says why.
"""

from __future__ import annotations

import psycopg
from psycopg.types.json import Jsonb

from collectors.base import ArchiveStore, LayoutChanged
from collectors.us.qpq_data_center_feed import STATES, feed_url, parse

SOURCE_ID = "us_qpq_data_center_feed"


def update(conn: psycopg.Connection, store: ArchiveStore) -> dict:
    out: dict = {}
    for state in STATES:
        row = conn.execute(
            """select d.id, d.storage_path, d.retrieved_at
               from public.documents d join public.sources s on s.id = d.source_id
               where s.slug = %s and d.url = %s
               order by d.retrieved_at desc, d.id desc
               limit 1""",
            [SOURCE_ID, feed_url(state)],
        ).fetchone()
        if row is None:
            out[state] = "no copy stored"
            continue
        document_id, storage_path, retrieved_at = row
        try:
            kept = parse(store.get(storage_path), state)
        except (LayoutChanged, OSError, ValueError) as exc:
            out[state] = f"error: document {document_id}: {exc}"
            continue
        conn.execute(
            """insert into public.study_state_money (state, document_id, payload)
               values (%s, %s, %s)
               on conflict (state) do update set document_id = excluded.document_id,
                                                 payload = excluded.payload""",
            [state, document_id, Jsonb(kept)],
        )
        out[state] = f"read {retrieved_at.date().isoformat()} (document {document_id})"
    return out
