# EIA power plants (Form EIA-860M)

- Source id: `us_eia_power_plants`
- Page: https://www.eia.gov/electricity/data/eia860m/
- Checked: December 1, 2026
- Result: **allowed, collected monthly from December 2026.** EIA data is public domain and the monthly file is a plain download that robots rules leave open.
- Layer: context

## What was verified

- **License.** EIA's Copyrights and Reuse page says U.S. government publications "are in the public domain and are not subject to copyright protection". Anyone may "use and/or distribute any of our data, files, databases". Photos and the EIA logo are excluded. Neither is used.
- **Attribution.** The same page asks for an acknowledgment with the publication date, in the form "Source: U.S. Energy Information Administration (Oct 2008)." For this layer: "Source: U.S. Energy Information Administration, Form EIA-860M (October 2026)."
- **Robots rules.** `https://www.eia.gov/robots.txt` allows `/` and closes a list of folders, among them `/archive/`, `/reports/`, `/survey` and `/global/`. It does not close `/electricity/data/`. No crawl delay.
- **The file.** "Preliminary Monthly Electric Generator Inventory", released November 24, 2026. Next release December 23, 2026. The current file is https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx: 14,033,583 bytes, SHA-256 `18b37ac0aeb9e78da6fb0733dc857df2ed5c8f33dc506872fac7cdd61ab98a2c`. Its first sheet is titled "Inventory of Operating Generators as of October 2026".
- **A trap in the file name.** The page also links `december_generator2026.xlsx`. That link redirects to a general page, not a file. The newest real file is named for its data month, which runs about two months behind the release. A build must read the link from the page, not guess it.
- **Sheets.** Operating, Planned, Retired and "Canceled or Postponed", plus three sheets for Puerto Rico. One row per generator. Each row has the plant ID, name, state, county, balancing authority, technology, nameplate MW, operating or planned year and month, status, latitude and longitude.
- **Texas and Michigan counts,** from the October 2026 file:

| Sheet | Texas plants | Texas MW | Michigan plants | Michigan MW |
|---|---|---|---|---|
| Operating | 1,116 | 207,923 | 294 | 36,194 |
| Planned | 323 | 91,527 | 35 | 6,035 |
| Retired | 185 | 32,195 | 98 | 8,564 |
| Canceled or postponed | 154 | 45,477 | 6 | 426 |

MW is nameplate capacity summed over generators. A plant counts once per sheet.

- **Stated limit.** The notes on each sheet say plants with less than 1 MW in total are left out, which "may represent a significant portion of capacity" for small solar.
- **The annual file.** The final Form EIA-860 for 2025, released September 10, 2026, is https://www.eia.gov/electricity/data/eia860/xls/eia8602025.zip, 23,622,347 bytes. Not downloaded. The monthly file holds what the map needs.
- **The Energy Atlas copy.** EIA also shows power plants on its U.S. Energy Atlas at https://atlas.eia.gov/datasets/eia::power-plants/about, built from the same forms. The atlas sets a 60-second crawl delay and serves data through Esri's platform. The direct file from eia.gov is simpler and carries no third-party terms.

## What it would show on the map

A dot for each operating plant, sized by MW and colored by fuel. A second, hollow dot for planned plants with their planned year. Planned gas plants near a cluster of signals are worth a look. The point is where power is made and where new power is coming. It is context, not a signal.

## How the radar builds it

On the owner's word, December 1, 2026. See `collectors/us/eia_power_plants.py` and `pipeline/context.py`.

1. Once a month, on the 27th, read the EIA-860M page. Remove HTML comments, then take the newest month it links. On December 1, 2026 the links for November and December sat inside a comment.
2. Download that workbook. Read the Operating and Planned sheets and keep rows for Texas and Michigan.
3. Roll generators up to one row per plant and status: total MW, main technology, owner, county, coordinates to four places, and for planned plants the earliest planned year and the stage in plain words.
4. Store that list in place of the workbook, with the workbook's address, size and hash. The workbook is not kept.
5. Processing writes the newest list to `public.context_sets` as `power_plants`. The map fetches it only when a reader turns the layer on, and draws plants of 20 MW or more.

Run by hand on the October 2026 workbook, the reader gave the counts in the table above: 1,768 rows in all, about 420 KB as JSON.

## What was not verified

- Coordinates were not checked against any other source. EIA marks some as approximate.
- Whether Planned rows ever name a data center as the buyer. They name the plant's owner, not its customer.
- Atlas layer license and fields. Not read, because the eia.gov file is used instead.

## Requests made

- eia.gov: robots, the old maps page (a redirect), Copyrights and Reuse, the EIA-860M and EIA-860 pages, three header checks and one download of 14 MB. All at least 3 seconds apart.
- On December 1, 2026, after the first check: the EIA-860M page once and the October workbook once, for the test fixtures. The workbook's hash matched the one above.
