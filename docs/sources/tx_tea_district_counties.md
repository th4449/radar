# TEA district and county list

- Source id: `tx_tea_district_counties`
- Page: https://schoolsdata2-tea-texas.opendata.arcgis.com/
- File: https://tea-texas.maps.arcgis.com/sharing/rest/content/items/87c957f2ec334c83bc2b952bf6e64344/data
- Checked: December 1, 2026
- Result: **allowed.** Public domain, and the host's robots file closes nothing. Read once by hand and kept as `config/tx_school_districts.csv`.
- Layer: lookup

## Why the radar needs it

A JETI application names a school district, not a county. See [tx_comptroller_jeti.md](tx_comptroller_jeti.md). This list gives each district its number, and the number gives its county.

## What was verified

- **Robots rules.** `https://tea-texas.maps.arcgis.com/robots.txt` answered 200 with `User-agent: *` and no Disallow line, plus a sitemap.
- **License.** The item's own record, read from `.../content/items/87c957f2ec334c83bc2b952bf6e64344?f=json`, is public, owned by TEA's GIS account, and says: "This data is in the public domain." It adds that the list is for general interest and not the product of a ground survey.
- **The file.** "DistCounty", a CSV, last changed March 2017. 1,022 districts. 46,407 bytes, SHA-256 `840a127b825f13d02b204e5461655df0a0975565a5bf3190ccaccfb231135289`. Columns: district number, district name, then every county the district touches, however slightly.
- **What is kept.** The district number and name, with the home county's name and federal code, in `config/tx_school_districts.csv`, written by `scripts/build_school_districts.py`.
- **The county.** A district number's first three digits are its home county's number. TEA numbers counties 001 to 254 in alphabetical order with spaces ignored. That is not the order of the federal codes: TEA puts El Paso before Ellis, La Salle after Lamar and the three Mc counties after Maverick, while the federal codes put McCulloch, McLennan and McMullen before Madison. A first try that turned TEA's number into a federal code by arithmetic put Palacios ISD in Marion County. It is in Matagorda. The script checks the rule two ways before it writes: for the 141 county numbers whose districts share exactly one county, that county is the one the rule gives, and each of the 1,022 districts touches the county the rule gives it. Both checks pass.
- **Names differ.** The Comptroller writes "Lamar CISD" where this list has "Lamar Cons ISD", and "Goose Creek" where it has "Goose Creek Consolidated ISD". The match treats CISD, Cons ISD and Consolidated ISD as one, and adds ISD where it is missing. A name that matches no district, or more than one, gets no county, and the pipeline reports it.
- **Requests.** Robots, the item record and the file, three seconds apart.

## Limits

- The county is the district's home county. A district can cross county lines, and a project can sit in a neighboring county. The site says so.
- The list is from 2017. A district formed or renamed since then will not match. All 26 districts named in the JETI applications of December 1, 2026 matched.
