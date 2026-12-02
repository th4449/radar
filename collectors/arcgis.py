"""Reading rows from a county's ArcGIS map service, as its own query pages serve them.

A layer's query address takes a filter, a list of fields and a format. The radar asks for JSON,
names only the fields it keeps and asks for no shapes. A service answers 200 even when a query
fails, with an "error" object in place of rows, and cuts a long answer short with
"exceededTransferLimit". Either one stops the reader with LayoutChanged: a short list read as a
whole one would undercount.
"""

from __future__ import annotations

import datetime as dt
import json
from urllib.parse import urlencode

from collectors.base import LayoutChanged


def query_url(layer: str, where: str, fields: tuple[str, ...]) -> str:
    return f"{layer}/query?" + urlencode(
        {
            "where": where,
            "outFields": ",".join(fields),
            "returnGeometry": "false",
            "orderByFields": "OBJECTID",
            "f": "json",
        }
    )


def text_filter(fields: tuple[str, ...], terms: tuple[str, ...]) -> str:
    """Rows where any field holds any term, whatever the capitals."""
    return " OR ".join(f"UPPER({f}) LIKE '%{t.upper()}%'" for f in fields for t in terms)


def rows(body: bytes, fields: tuple[str, ...]) -> list[dict]:
    """Each row's fields. Raises LayoutChanged on an error, a cut answer or a missing field."""
    try:
        answer = json.loads(body)
    except ValueError as exc:
        raise LayoutChanged(f"the map service's answer is not JSON: {exc}") from exc
    if not isinstance(answer, dict):
        raise LayoutChanged("the map service's answer is not an object")
    if "error" in answer:
        raise LayoutChanged(f"the map service refused the query: {str(answer['error'])[:200]}")
    if answer.get("exceededTransferLimit"):
        raise LayoutChanged("the map service cut the answer short: more rows than one page")
    features = answer.get("features")
    if not isinstance(features, list):
        raise LayoutChanged("the map service's answer has no rows")
    out = []
    for feature in features:
        row = feature.get("attributes") if isinstance(feature, dict) else None
        if not isinstance(row, dict):
            raise LayoutChanged("a row has no fields")
        missing = [f for f in fields if f not in row]
        if missing:
            raise LayoutChanged(f"a row lacks the field {missing}")
        out.append({f: row[f] for f in fields})
    return out


def day(value: object) -> str | None:
    """A date field, which the service gives in milliseconds, as YYYY-MM-DD. None if empty."""
    if value in (None, ""):
        return None
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise LayoutChanged(f"a date field is not a number: {value!r}")
    return dt.datetime.fromtimestamp(value / 1000, dt.UTC).date().isoformat()


def text(value: object) -> str | None:
    if value is None:
        return None
    cleaned = " ".join(str(value).split())
    return cleaned or None
