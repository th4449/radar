# Michigan parcels: county equalization and open data

- Source id: `mi_parcels`
- Pages: Oakland County's Access Oakland portal, the Washtenaw and Wayne County data pages, and the State's tax parcel link page
- Checked: December 1, 2026
- Result: **allowed for Oakland only.** Its open data terms allow download and reuse "for any lawful purpose". The other five counties are manual or not verified.
- Layer: signal (Oakland: owner name changes on a tract) and context (shapes elsewhere)

| County | What is posted | Result |
|---|---|---|
| Oakland | Tax parcel layer with owner names, live service | **allowed** |
| Washtenaw | Parcel shapes free. Assessing data sold. | **manual** |
| Wayne | One countywide shapefile "as of 2015" | **context only** |
| Kalamazoo | Parcel viewer | not verified |
| Allegan | Parcel viewer and an archive of 2021 tax maps | not verified |
| Monroe | A "Property Data Exchange" link | not verified |

## What was verified

- **No statewide parcel layer.** The State's "Tax Parcels" page lists one link per county. It was read from a search result, not fetched, because Michigan.gov's terms bar automated access. See [mi_state_of_michigan_terms.md](mi_state_of_michigan_terms.md).
- **Oakland's dataset** (firecrawl): "OC Tax Parcels (Public)", 490,819 records, on an ArcGIS Hub site. The page says use is bound by the county's terms of use.
- **Oakland's terms** (firecrawl), the Open Data Terms of Use Agreement. Clause 3: you "may retrieve, download, copy, modify, translate, adapt, distribute, sort, search, and reuse Open Data for any lawful purpose". It bars uploading, changing or damaging the portal. It says nothing on robots or rate. It holds the user to indemnify the county.
- **Oakland's service** (curl). `gisservices.oakgov.com/robots.txt` answers 404. The layer behind the dataset, `EnterpriseOpenParcelDataMapService/MapServer/1`, is named "Tax Parcel Plus" and returns up to 2,000 records a request. Fields: `KEYPIN`, `REVISIONDATE`, `PIN`, `CLASSCODE`, `NAME1`, `NAME2`, `SITEADDRESS`, `SITECITY`, `SITEZIP5`, `POSTALADDRESS`, assessed and taxable values, and a few house fields. One statistics query returned 490,819 rows and a latest `REVISIONDATE` of November 20, 2026. The service is live, though the Hub page says "Data Updated" 2020.
- **Washtenaw**, from search results only: the county's data portal offers parcel shapes free. A county price sheet "effective 2011" lists parcels with assessing data at $12,500 for the county. Whether that sheet is current was not checked.
- **Wayne** (firecrawl): the Assessment and Equalization "GIS Parcel Data" page offers one 86 MB zip and says the information "is as of 2015".
- **Kalamazoo, Allegan and Monroe**: only search results were read. Each has a parcel viewer. No download or terms page was opened.
- **Registers of deeds**: none of the six was checked.

## What it could tell the radar

- **Oakland.** A change in `NAME1` to a company name on a large parcel, seen by comparing snapshots. `REVISIONDATE` shows when a record changed. The layer has no sale date or acreage field. Area comes from the shape.
- Ties to a parcel and a county.
- Elsewhere, shapes only, for placing a signal from another source.

## Private individuals

Oakland's `NAME1`, `NAME2` and `POSTALADDRESS` name households. A collector keeps `KEYPIN`, `CLASSCODE`, `REVISIONDATE`, the parcel area and a yes or no for "owner changed". It keeps `NAME1` only when it carries a business form (LLC, LP, INC, CORP, COMPANY), and never the mailing address. Other names are dropped before storage.

## How a collector would work

Oakland only.

1. Once a week, ask the layer for parcels whose `REVISIONDATE` is in the last 14 days, 2,000 at a time, fields limited to those above, no shapes. One request every 5 seconds or slower.
2. Fetch the shape only for a parcel that passes the filter.
3. Compare each kept parcel with the last snapshot. A move to a new business name on a parcel of 20 acres or more is a candidate. The cut is a guess for the backtest.
4. Archive the filtered answer with its address, time and hash. Do not archive raw pages with household names.

## What was not verified

- How many parcels change in a typical week in Oakland.
- Whether `CLASSCODE` marks vacant and agricultural land well enough to filter on.
- Washtenaw's current prices and whether its free layer has a usable parcel number.
- Kalamazoo, Allegan and Monroe in any detail.
- The six registers of deeds. Most Michigan registers sell online access by subscription, but none was read.
- Detroit's own open data parcels, which may name owners. Not read.
- The State's GIS open data portal and its terms.

## Requests on December 1, 2026, experiment

15 requests to `gisservices.oakgov.com` between 17:00 and 17:02 UTC, each with the radar's user agent and at least 5.5 seconds apart. No 403, 429, captcha or login. The robots file was not read again. Findings: [2026-12-01-hiring-and-michigan-land.md](../experiments/2026-12-01-hiring-and-michigan-land.md).

- **`NAME1` is blank in every record of "Tax Parcel Plus."** A count of records where it is not empty returned 0, and so did `NAME1 LIKE '%LLC%'`. The owner-change plan above cannot work on this layer. No household name was downloaded.
- A filter on `Shape.area` in a query fails with a 400 inside a 200 answer. Area has to be filtered after download.
- Layer 3, "Parcel History," has `KEYPIN`, `TYPE` (retired parcel or shape change), `ACRES` and `REVISIONDATE`, and no names. It held 1,608 changes since December 1, 2025, 181 of them 20 acres or more.
- 4,740 parcels in layer 1 were revised since December 1, 2025 and 33 since November 17, 2026. Most large revised records are condominium units that share one shape.
