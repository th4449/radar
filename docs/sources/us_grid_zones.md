# ERCOT zones and MISO for large load totals

- Source id: `us_grid_zones`
- Pages: https://www.ercot.com/news/mediakit/maps and https://www.misoenergy.org/planning/large-loads---container-page/large-load-additions/
- Checked: December 1, 2026
- Result: **manual.** ERCOT's zone totals are open, but no zone boundary file is published. MISO's terms bar automated access and republication.
- Layer: context

## What was verified

**ERCOT terms.** Same host, robots rules and terms as [tx_ercot_rpg.md](tx_ercot_rpg.md). Public contents may be reused unmodified with notices kept. Raw data may be reused in compilations and analyses. Robots was read again on December 1, 2026. It closes `/static-assets/js`, `/static-assets/css`, `/content/gridinfo`, `/tmaps` and others. It does not close `/files/docs/` or `/news/`.

**ERCOT reports large loads by two kinds of zone.**

- **Load zones.** The March 2026 committee report, `March-TAC-Report.pdf`, gives approved and studied load by load zone: `LZ_WEST`, `LZ_NORTH` and "Other". Load zones are settlement zones made of grid buses. They do not follow county lines.
- **Weather zones.** The Board's Batch Zero update of September 14-15, 2026 gives 2032 base and studied load for eight weather zones: North, North Central, East, Far West, West, South Central, Coast and South. File: https://www.ercot.com/files/docs/2026/09/11/14-Batch-Zero-Update.pdf, 494,980 bytes, SHA-256 `98e37c5f1c0b46803b6af594228fb65180fee41929de3406f51c72891bd1c05b`. Slide 7 also names the top five counties for base load and for base plus studied load, such as Cameron (12,235 MW) and Dallas (7,637 MW). It gives no full county table.
- The radar already collects these decks. See [tx_ercot_large_load.md](tx_ercot_large_load.md).

**No ERCOT zone boundary file was found.**

- ERCOT's media kit maps page shows five pictures and links no data: `Weather.jpg`, `ERCOT-Maps_Load-Zone.jpg`, `Region-County-lines.jpg`, `ERCOT-Maps_Area-by-county.jpg` and `ERCOT-Maps_Interconnection-Map.jpg`, all under `/files/assets/`.
- The weather forecast dashboard draws weather zones in the browser. Its scripts sit under `/static-assets/js`, which robots closes. They were not read.
- The dashboard text says its map "does not necessarily include all counties that have participation within the ERCOT market".
- ERCOT's weather zones follow county lines on the pictures. Load zones do not.

**MISO, for Michigan.**

- **Robots.** `https://www.misoenergy.org/robots.txt` closes only `/episerver/`, `/utils/` and `/Optics/`.
- **Terms.** The Legal and Privacy page says users "agree not use any automated means, including, without limitation, agents, robots, scripts, or spiders, to access, monitor, or copy any part of this Website". It also says users may not "modify, publish, transmit ... reproduce, create derivative works of, distribute" its materials. **Restricted.** These terms were read after two script requests to MISO's robots file and its large load page. No more are made.
- **What MISO publishes on large loads.** Its large load page describes a framework before FERC, with implementation planned for Q1 2027. It links a fact sheet, a working group and workshops. No queue totals by zone or by state were found on it.
- A MISO PDF of December 6, 2024 lists announced large loads by region from news reports. It was seen in a search result only and not opened.

## What it would show on the map

Outlines of ERCOT's eight weather zones over the counties, each labeled with its MW of large load in the latest ERCOT deck. It answers one question: which part of the grid is under the most pressure. It cannot place a site. Michigan gets no zone layer.

## How the site would build it

1. A person reads ERCOT's `Weather.jpg` and writes a table of the 254 Texas counties and the weather zone of each. The table lives in the repo with a note that it was read from ERCOT's picture on a given date.
2. A script dissolves the existing county outlines in `web/public/geo/counties.json` by that table into eight zone shapes. No new download.
3. The MW per zone comes from the large load decks the radar already holds. A person enters the numbers by hand from each new deck. Slide layouts change, so automatic reading is not safe.
4. Counties outside ERCOT, such as El Paso and parts of the Panhandle and East Texas, stay unshaded and say so.

Credit line: "Large load totals: ERCOT, Board of Directors, Batch Zero Update, September 2026. Zone outlines drawn by the radar from ERCOT's weather zone map."

## What was not verified

- The county list of each weather zone. It was not read from the picture.
- Whether ERCOT publishes a county to weather zone table in a protocol or load profiling document. Not searched.
- Whether later decks keep the weather zone breakdown. The Batch Zero process was paused in August 2026.
- Whether MISO or Michigan utilities publish large load totals elsewhere, such as in Michigan Public Service Commission filings. Those sit on a host closed to automation. See [mi_state_of_michigan_terms.md](mi_state_of_michigan_terms.md).

## Requests made

- ercot.com: robots, the weather forecast dashboard, the maps page, one header check and one download of 495 KB.
- misoenergy.org: robots, the large load page and the Legal and Privacy page.
