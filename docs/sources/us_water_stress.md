# Water stress and water supply

- Source id: `us_water_stress`
- Pages: https://www.wri.org/data/aqueduct-global-maps-40-data, https://www.twdb.texas.gov/mapping/gisdata.asp and https://www.twdb.texas.gov/waterplanning/data/rwp-database/index.asp
- Checked: December 1, 2026
- Result: **allowed** for WRI Aqueduct and the Texas Water Development Board files. **Manual** for Michigan's Water Withdrawal Assessment Tool.
- Layer: context

## What was verified

**WRI Aqueduct 4.0, both states.**

- **License.** The dataset page lists "License: Creative Commons" with no version. WRI's Open Data Commitment says WRI "adopted the Creative Commons Attribution 4.0 International License as our standard license for publications and data". The Aqueduct 4.0 README on GitHub (`wri/Aqueduct40`) says the dataset is licensed CC BY 4.0. CC BY 4.0 allows redistribution and derived files with credit.
- **Attribution.** The README's suggested citation: Kuzma, S., M.F.P. Bierkens, S. Lakshman, T. Luo, L. Saccoccia, E. H. Sutanudjaja, and R. Van Beek. 2023. "Aqueduct 4.0: Updated decision-relevant global water risk indicators." Technical Note. Washington, DC: World Resources Institute. doi.org/10.46830/writn.23.00061. Short credit for the map: "Water stress: WRI Aqueduct 4.0, CC BY 4.0."
- **Robots.** `https://www.wri.org/robots.txt` closes admin, login and module paths only.
- **The download.** The page offers a form asking for email, name, organization and country, then says "Or download the dataset directly here." The direct link is https://files.wri.org/aqueduct/aqueduct-4-0-water-risk-data.zip. A header check gave 261,527,511 bytes, last modified August 7, 2023. **Over our 50 MB limit. Not downloaded.**
- **Format.** Global polygons of sub-basins, with 13 baseline indicators and future projections. That is from the page text. The zip's contents were not listed.
- **Updates.** None since August 2023. Aqueduct 4.0 is a fixed release.

**Texas Water Development Board.**

- **Terms.** Site policies say the board "freely grants permission to copy and distribute its materials" and would appreciate acknowledgment. Read November 20, 2026 for [tx_twdb_well_reports.md](tx_twdb_well_reports.md). `https://www.twdb.texas.gov/robots.txt` closes only `/calendar/`. Read again December 1, 2026.
- **Regional water planning areas.** https://www.twdb.texas.gov/mapping/gisdata/doc/RWPA_Shapefile.zip, 2,634,969 bytes, SHA-256 `cef7b9003ec4a0e5eb75ad792a79155b659039625d852a5926db903d888fff67`. A shapefile, `TWDB_RWPAs_2014`, with 16 areas, last changed October 29, 2014. Its metadata gives use constraints "none" and says it was drawn on StratMap county lines.
- **Projected water needs by county.** The 2027 State Water Plan data summary workbook, https://www.twdb.texas.gov/waterplanning/data/rwp-database/doc/2027StateWaterPlanDataSummaryWorkbook_v1.zip, 9,257,304 bytes, SHA-256 `4d84386cadea90c41c957f126d504ede4db8304b9f56543726654be823617faf`. The page says it was last updated January 7, 2026. It is based on the 2026 regional water plans adopted by the board.
- **What the workbook holds.** Tab "WUG Surplus & Need" lists each water user group by county and region, with projected demand, existing supply and need for 2030 through 2080 in acre-feet per year. Types are municipal, manufacturing, mining, irrigation, livestock and steam electric power. All 254 counties appear.
- **A first read.** Summing negative values by county, 199 counties show a need in 2030 and 208 in 2050. These are my sums, not the board's. Check them against the plan's own tables before showing any.
- **The workbook's disclaimer.** The board makes no warranty for the data and says it "is subject to change as SWP amendments are approved".
- **Updates.** A new state water plan every five years. Amendments in between change the workbook version.

**Michigan Water Withdrawal Assessment Tool.**

- The tool is at https://www.egle.state.mi.us/wwat/, an EGLE host. It was not fetched. State of Michigan hosts are treated as closed to automation. See [mi_state_of_michigan_terms.md](mi_state_of_michigan_terms.md).
- An item titled "Michigan's Water Withdrawal Assessment Tool" exists on ArcGIS Online. The State's open data portal is on Esri's platform, `gis-michigan.opendata.arcgis.com`. Neither was opened. Its about page, read once at `mcgi.state.mi.us`, links back to the Michigan.gov policies page.
- **Manual.** A person can look up the tool's results by hand.

**USGS, not verified.**

- The USGS National Water Availability Assessment Data Companion, https://water.usgs.gov/nwaa-data/, gives a surface water supply and use index for each HUC12 watershed, monthly, across the lower 48 states. USGS data is public domain as a rule.
- Its pages are built in the browser. The download format and size were not found. `water.usgs.gov/robots.txt` does not close `/nwaa-data/`.

## What it would show on the map

- **Both states:** counties shaded by Aqueduct's baseline water stress, the share of available water already withdrawn. Five classes, from low to extremely high.
- **Texas only:** regional water planning area outlines, and a county toggle for projected water need in 2030 and 2050.
- A data center's cooling water draw matters most where stress or need is already high. The layer shows that ground. It does not show any site's water use.

## How the site would build it

1. **Aqueduct.** The zip is over 50 MB. The owner decides whether the build may fetch it or a person downloads it once by hand. Then a script clips the sub-basins to Texas and Michigan and writes an area-weighted baseline water stress score per county onto the 337 county outlines. Output: about 337 numbers, a few KB.
2. **RWPA outlines.** Read the TWDB shapefile, simplify to about 300 meters and write `web/public/geo/rwpa.json`. Use the board's file, not a dissolve of county outlines: the workbook places parts of eight counties in two regions (Smith, Henderson, Hays, Williamson, Young, Wharton, Trinity and Polk).
3. **Water needs.** Read the workbook's "WUG Surplus & Need" tab, sum need by county for 2030 and 2050 and join to the county outlines. Rerun when the board posts a new version.

Credit lines: "Water stress: WRI Aqueduct 4.0, CC BY 4.0." and "Planning areas and projected needs: Texas Water Development Board, 2027 State Water Plan data."

## What was not verified

- The contents of the Aqueduct zip and the size of a Texas and Michigan cut.
- Whether the Aqueduct page's bare "Creative Commons" label means CC BY 4.0 for this file. The README and WRI's commitment both say so.
- Whether the RWPA shapefile from 2014 matches the current regions. The board may have moved counties since.
- The USGS data companion's files, license statement and update schedule.
- Whether Michigan publishes the withdrawal tool's stream data as a download.

## Requests made

- wri.org: robots, the dataset page, the Open Data Commitment and Legal Notices. files.wri.org: one header check. raw.githubusercontent.com: the README.
- twdb.texas.gov: robots, the GIS data page, the planning database page, the dashboard page, two header checks and two downloads of 2.6 MB and 9.3 MB.
- mcgi.state.mi.us: robots (404) and the about page. water.usgs.gov: robots and one page.
