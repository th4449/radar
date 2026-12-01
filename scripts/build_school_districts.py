"""Write config/tx_school_districts.csv from TEA's district and county list.

    uv run python scripts/build_school_districts.py <path to TEA's DistCounty CSV>

TEA's file gives each district's six-digit number, its name and every county it touches. A
district number's first three digits are its home county's number, and TEA numbers counties
in alphabetical order with spaces ignored, so El Paso comes before Ellis and La Salle after
Lamar. The script checks that rule two ways before writing anything:

- where all the districts of one county number touch exactly one county in common, that county
  is the one the rule gives, and
- every district touches the county the rule gives it.

See docs/sources/tx_tea_district_counties.md.
"""

from __future__ import annotations

import csv
import sys
from collections import defaultdict
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[1]
OUT = REPO / "config" / "tx_school_districts.csv"


def tea_order() -> dict[int, dict]:
    counties = yaml.safe_load((REPO / "config" / "counties_tx_all.yaml").read_text())["counties"]
    ordered = sorted(counties, key=lambda c: c["name"].upper().replace(" ", ""))
    return {i + 1: c for i, c in enumerate(ordered)}


def key(name: str) -> str:
    return name.upper().replace(" ", "")


def main(path: str) -> None:
    with open(path, newline="") as f:
        rows = list(csv.reader(f))
    if rows[0][:2] != ["District Number", "District Name"]:
        raise SystemExit(f"unexpected header: {rows[0]}")
    order = tea_order()
    touches: dict[str, set[str]] = {}
    groups: dict[int, list[set[str]]] = defaultdict(list)
    for r in rows[1:]:
        number = r[0]
        if len(number) != 6 or not number.isdigit():
            raise SystemExit(f"not a district number: {r}")
        names = {key(x) for x in r[2:] if x.strip()}
        touches[number] = names
        groups[int(number[:3])].append(names)
    for n, sets in groups.items():
        common = set.intersection(*sets)
        if len(common) == 1 and common != {key(order[n]["name"])}:
            raise SystemExit(f"county {n}: the rule gives {order[n]['name']}, the file {common}")
    for number, names in touches.items():
        if key(order[int(number[:3])]["name"]) not in names:
            raise SystemExit(f"district {number} does not touch {order[int(number[:3])]['name']}")
    with open(OUT, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["district_number", "district_name", "county", "county_fips"])
        for r in rows[1:]:
            home = order[int(r[0][:3])]
            w.writerow([r[0], r[1].strip(), home["name"], home["fips"]])
    print(f"wrote {len(rows) - 1} districts to {OUT.relative_to(REPO)}")


if __name__ == "__main__":
    main(sys.argv[1])
