# Comptroller "Active Franchise Taxpayers" file as a list of new companies

- Source id: `tx_active_franchise_taxpayers`
- Page: https://data.texas.gov/d/9cir-efmm
- Checked: December 1, 2026
- Result: **allowed.** The state open data portal's robots rules leave the dataset and its API open, and the Comptroller marks the file public domain.
- Layer: company. It names new companies and a mailing county, not a site.

This note builds on [tx_comptroller_entity_lookup.md](tx_comptroller_entity_lookup.md), which named the same file as a way to look up one company. This note is about reading it as a weekly list of new companies. The Secretary of State's own new-filings file is paid and needs a login. See [tx_sos_business_filings.md](tx_sos_business_filings.md).

## What was verified

- **Robots rules.** `https://data.texas.gov/robots.txt`, read with curl: `User-agent: *`, `Crawl-delay: 1`, then `Disallow` lines for `/browse` and `/page` addresses with search or filter parameters. Neither `/resource/` nor `/api/views/` is closed.
- **License.** The dataset's own metadata, read with curl from `/api/views/9cir-efmm.json`, gives the license as "Public Domain" and the attribution as the Texas Comptroller of Public Accounts. The earlier note found the license field empty. It is filled now.
- **Terms.** The portal's footer links "Terms of Service" to `http://www.socrata.com/terms-of-service`. The web reading tool got an empty page there, and Tyler Technologies' terms page answered 403. **The portal's terms were not read.** The Comptroller's privacy and security policy calls information on its sites public domain. See [tx_comptroller_data_centers.md](tx_comptroller_data_centers.md).
- **Freshness.** The metadata says the rows were last updated November 25, 2026. The earlier note saw November 14. That fits a weekly or near-weekly rebuild. The schedule is not stated.
- **Size.** 3,553,590 rows, from one count query.
- **Columns.** Taxpayer number, name, mailing address, city, state, ZIP, county code, organization type, record type, date liable for franchise tax, Secretary of State file number, charter date, status date and code, right to transact business, exemption code and date, and NAICS code.
- **Two test queries,** run with curl through the portal's API, four seconds apart. Six requests to the portal in all, one of them a query refused for a date in the wrong form.
  - Names with "DATA CENTER", "DATACENTER" or "DIGITAL INFRA" chartered since June 1, 2026: **39 companies statewide.** Examples: "Vantage Data Centers TX51, LLC", Austin address, chartered September 18, 2026. "Three Forks Data Center, LLC", Weatherford address, chartered June 16, 2026.
  - Most were advisers, builders and service firms, not site companies. Some were out of state, with county code 0.
- **NAICS is mostly empty** for new companies. 4 of the 39 had a code.

## What it could tell the radar

- A new company whose name pairs "data center" or a project code with a town or county in the watch list. "Lubbock Digital Infrastructure LLC" was chartered November 6, 2026 with an out-of-state address. That is the kind of name a reviewer would check.
- A numbered project company from a known operator, such as a new "TX" number in a Vantage series.
- The charter date dates a company that later shows up in a permit, an agenda or an abatement.
- The Secretary of State file number joins this file to SOS records and to the Comptroller's detail lookup.

## How the county tie works, and where it fails

- The county code belongs to the mailing address. For a project company that is often a lawyer, a registered agent or a head office in Dallas or Austin. **It is not the site's county.**
- The codes matched the cities in the test: 57 for Dallas, 101 for Houston, 227 for Austin, 184 for Weatherford. They appear to be the state's alphabetical county numbers. The record layout was not read to confirm it.
- The useful county tie is the name. A collector should match the 30 Texas county names and their towns inside the company name, as well as the mailing county.

## How a collector would work

1. Once a week, one query through `https://data.texas.gov/resource/9cir-efmm.json` for rows with a charter date in the last 14 days. One request, or a few pages of results.
2. Keep rows whose name holds a keyword from the build plan's list, a known operator's name or a county or town name from the watch list.
3. Store each query's result with its address, time and hash.
4. Keep one request per second at most, as the robots file asks. Three seconds is safer.
5. A full download is 3.5 million rows. It is not needed.

## Privacy

- Some taxpayers are partnerships or companies named for a person. A row whose name looks like a person's name is held back, as in other sources.
- The file has no officers. The detail lookup does, and is covered in the earlier note.

## What was not verified

- The portal's terms of service.
- The record layout for the county, organization and status codes.
- Why the newest charter date in the file is February 1, 2027. It may be a typing error or a set future date.
- How soon a new company appears. A company enters this file when it is set up for franchise tax, which may lag the charter by days or weeks.
- Whether the API sets a request limit without an app token.

## Requests on December 1, 2026, experiment

Made for [the debt and business filings experiment](../experiments/2026-12-01-debt-and-business-filings.md), with the radar's user agent, to `data.texas.gov`. Times are UTC. All answered 200. None was refused, challenged or rate limited.

- 16:56:27: metadata for `9cir-efmm`. Rows last updated November 25, 2026.
- 17:00:08: companies chartered since January 1, 2026 with a data center or computing term in the name. 1,436 rows, 128 with a strong term.
- 17:01:17: companies chartered since January 1, 2025 whose name starts with a name in `config/entities.yaml` or `config/study_payers.yaml`. 227 rows.
- 17:02:57: 35 owner names from the radar's saved copy of the Comptroller's registered data center list. 68 rows.

Two facts learned for the collector: the county code is strict alphabetical, so Matagorda is 158 and 161 is McLennan. Rows seem to arrive over several weeks, so a weekly query should look back 30 days.

## The collector, December 1, 2026

On the owner's word. See `collectors/tx/franchise_taxpayers.py` and `new_companies` in `pipeline/context.py`.

- One query a week, Tuesdays at 09:25 UTC: companies chartered in the last 30 days whose names hold a strong term. "Digital", "compute", "GPU" and "HPC" alone are left out. The query by known operator names the experiment suggested is not built: 226 of its 227 rows were noise.
- Each answer is stored as it came. Processing keeps companies formed in the past year, leaves out groups such as "Parker County Data Center Watch" and trade associations, and ties a company to a watched county only by a watched town or "<name> County" in its name, or a mailing address in a rural watched county. Travis, Harris, Dallas, Bexar, Lubbock, Potter, Taylor, Tom Green and Bowie addresses tie nothing: lawyers and head offices sit there.
- The county code follows TEA's order, alphabetical with spaces ignored. On December 1, 2026 every code in the experiment's rows matched it, including Ellis 70, El Paso 71 and Matagorda 158. The note's earlier rule, (FIPS + 1) / 2, was wrong for counties from McCulloch to Maverick and is not used.
- Makes no signal. The list shows on the Texas page and on county pages.
