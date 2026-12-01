"""Texas school districts and their home counties, from config/tx_school_districts.csv.

The file gives each district its home county and that county's federal code, worked out from
TEA's district numbers by scripts/build_school_districts.py. See
docs/sources/tx_tea_district_counties.md.

Names are written differently from list to list: "Lamar CISD", "Lamar Cons ISD", "Goose Creek
Consolidated ISD" and plain "Goose Creek". A name is matched after reducing every form of
"consolidated independent school district" to "isd". A name that matches no district, or more
than one, gives no county.
"""

from __future__ import annotations

import csv
import re
from functools import lru_cache
from pathlib import Path

from pipeline.config import CONFIG_DIR

_FORMS = [
    (re.compile(r"\bconsolidated independent school district\b"), "isd"),
    (re.compile(r"\bindependent school district\b"), "isd"),
    (re.compile(r"\bconsolidated isd\b"), "isd"),
    (re.compile(r"\bcons isd\b"), "isd"),
    (re.compile(r"\bcisd\b"), "isd"),
]


def name_key(name: str) -> str:
    key = " ".join(name.lower().replace(".", "").split())
    for pattern, short in _FORMS:
        key = pattern.sub(short, key)
    if not key.endswith(" isd"):
        key += " isd"
    return key


@lru_cache(maxsize=1)
def county_by_number(config_dir: Path | None = None) -> dict[int, dict]:
    """TEA's and the Comptroller's county numbers, 1 to 254: alphabetical with spaces ignored.

    Checked against TEA's district list by scripts/build_school_districts.py, and against the
    Comptroller's franchise taxpayer file in the experiment of December 1, 2026.
    """
    import yaml

    counties = yaml.safe_load(((config_dir or CONFIG_DIR) / "counties_tx_all.yaml").read_text())
    ordered = sorted(counties["counties"], key=lambda c: c["name"].upper().replace(" ", ""))
    return {i + 1: c for i, c in enumerate(ordered)}


@lru_cache(maxsize=1)
def _by_key(path: Path) -> dict[str, list[tuple[str, str]]]:
    out: dict[str, list[tuple[str, str]]] = {}
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            out.setdefault(name_key(row["district_name"]), []).append(
                (row["county_fips"], row["county"])
            )
    return out


def district_home(name: str, config_dir: Path | None = None) -> tuple[str, str] | None:
    """(federal code, county name) of a district's home county, or None if not one match."""
    found = _by_key((config_dir or CONFIG_DIR) / "tx_school_districts.csv").get(name_key(name))
    if not found or len(found) != 1:
        return None
    return found[0]


def district_county(name: str, config_dir: Path | None = None) -> str | None:
    """The home county's federal code for a district name, or None if not one clear match."""
    home = district_home(name, config_dir)
    return home[0] if home else None
