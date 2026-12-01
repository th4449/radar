# Water and sewer CCN cases at the PUC

- Source id: `tx_puc_water_ccn`
- Pages: https://interchange.puc.texas.gov/search/dailyfilings/ and `/search/dockets/`, with utility type water
- Checked: December 1, 2026
- Result: **allowed.** Same site and same clearance as the electric filings: the commission's counsel said on November 30, 2026 that public filings are for public use, with throttling.
- Layer: signal (a landowner petition to leave a water utility's service area, or a change to that area, by county)

## Where CCN cases are

The task named TCEQ for water utility CCN applications. TCEQ no longer handles them. Water and sewer certificates of convenience and necessity are cases at the Public Utility Commission. The radar already reads the commission's filings for electric cases. See [tx_puc_interchange.md](tx_puc_interchange.md).

## What was verified

- **Robots and terms.** Not read again. The Interchange host has no robots file. The commission's answer covers all public filings, not only electric ones. See [tx_puc_interchange.md](tx_puc_interchange.md).
- **The daily filing list with `UtilityType=W`** (curl, one request) for November 23 to 25, 2026: 150 filings on one page. Tariffs, orders, staff filings, protests and certificate cases.
- **A docket search** (curl, one request) for water dockets with a filing from September 1 to November 30, 2026 whose description holds "expedited release": 17 dockets. Each case style reads "Petition of [landowner] to amend [utility]'s certificate of convenience and necessity in [county] by streamlined expedited release", or to decertify part of it.
- **Counties in those 17:** Montgomery 3, Travis 2, Waller 2, Fannin 2, and one each in Cooke, Blanco and Comal, Fort Bend, Williamson, Collin, Kaufman, Comal and Guadalupe. Travis is the only test county among them.
- **Petitioners include companies and people.** The case style names the landowner.

## What it could tell the radar

- **Expedited release.** A landowner asks to take a tract out of a water utility's service area, usually to be served by someone else or to develop it. A company doing this in a test county is a land signal.
- **New or amended certificates**, sales and transfers of water systems in a test county.
- Ties to a county through the case style. The filings hold maps and the tract's acreage. The collector does not read them.

## Private individuals

Case styles name the petitioning landowner, often a person. The daily list's filer column names people too. As with electric filings, the collector does not keep filers, and a docket becomes a signal only when its petitioner shows a business form or a public body.

## How a collector would work

An extension of `collectors/tx/puc_interchange.py`, not a new collector.

1. Read the daily list with `UtilityType=W` as well as `E`. Seven more requests a run.
2. Add terms: "expedited release", "decertif", "certificate of convenience and necessity". Each term found on a day leads to one docket search.
3. Make a signal from a case style that names a test county and a business petitioner.
4. Keep the pace: one request every 5 seconds or slower, once a day.

## What was not verified

- Whether "certificate of convenience and necessity" floods the water searches. It appears in many routine cases.
- How many expedited release dockets a year fall in the 30 counties.
- The size rule for expedited release. The statute is understood to require a tract of at least 25 acres. That was not read here.
- Sewer cases, which may carry another utility type code.
- Whether the commission's answer was meant to cover water filings. It spoke of public filings in general.

## Requests on December 1, 2026, experiment

Twelve requests, for [the land and water experiment](../experiments/2026-12-01-land-and-water.md), one every five seconds or slower.

- Seven daily lists with `UtilityType=W`, November 24 to 30, 2026: 154 filings in 106 dockets.
- Five docket searches for September 1 to November 30, 2026: "expedited release" 17, "decertif" 5, "certificate of convenience" 12, "data center" 0, "sale, transfer" 13. 43 dockets, 8 naming a watched county.
- The pages were deleted after the case styles were read. Filers were not kept.
- "Certificate of convenience" does not flood the search: 12 dockets in three months. It brings routine utility cases, so the experiment suggests leaving it out.

## Added to the PUC collector, December 1, 2026

On the owner's word. `collectors/tx/puc_interchange.py` now reads a week of daily water and sewer lists beside the electric ones, and searches the dockets of a day whose water filings mention "expedited release" or "decertif". A water docket makes a commission docket signal only for the radar's usual reasons, read from its case style and petitioner, and only in the county its "in ... County" phrase names. Every water petition by a company in a watched county also feeds the water petitions list on county pages (`water_releases` in `pipeline/context.py`). Petitions by people are never shown.
