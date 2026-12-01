# Texas Ethics Commission lobby registrations

- Source id: `tx_ethics_lobby`
- Page: https://www.ethics.texas.gov/data-reports/lobby/lobby-registration-lists/
- Checked: December 1, 2026
- Result: **allowed, for the yearly registration lists only.** The robots file on www.ethics.texas.gov closes only `/wp-admin/` and the site policies say nothing about automated access. The bulk activities file sits on another host whose robots file closes it.
- Layer: company. A registration names a client company, not a site.

## What was verified

- **The old address moved.** `https://www.ethics.state.tx.us/robots.txt` answered 404. `/search/lobby/` on that host redirects with 302 to `https://www.ethics.texas.gov/`.
- **Robots rules for www.ethics.texas.gov.** Read with curl on December 1, 2026. For every agent: `Disallow: /wp-admin/`, `Allow: /wp-admin/admin-ajax.php` and a sitemap line. Nothing else. The lists under `/data/search/lobby/` are open.
- **Robots rules for the e-file host.** The bulk activities file is at `https://prd.tecprd.ethicsefile.com/public/lobby/public/TEC_LA_CSV.zip`. That host's `/robots.txt` redirects with 302 to `/public/cf/public/robots.txt`. That file has, for every agent: `Disallow: /public/cf/`, `Disallow: /public/lobby/` and `Disallow: /public/form1295/`. It repeats the same three lines for Googlebot, Bingbot, Bytespider, meta-externalagent and ChatGPT-User. **The activities file is closed to a robot.** It is manual.
- **One request reached the closed path before its robots file was read.** A single HEAD request for the zip file answered 200: 17,343,545 bytes, last modified November 30, 2026. No body was fetched. The robots file was read next, and the zip was left alone.
- **Site policies.** https://www.ethics.texas.gov/sitepolicies/, read with WebFetch. Sections: Privacy & Security, Website Link Policy and Disclaimer. No sentence on scripts, crawlers, robots or scraping. It says information the Commission keeps is subject to the Texas Public Information Act and is "presumed public unless expressly restricted by statute or judicial decision". It says visitors use the site "as is". The footer says "All rights reserved". No reuse terms are stated.
- **The lists.** The lists page, read with WebFetch, offers files for 2020 to 2026. Each year has: registered lobbyists with client information (PDF and Excel, sorted by client or by lobbyist), registered lobbyists without clients, a subject matter list without clients and lobbyists paid from political funds. The page says: "They are updated daily for the current year."
- **A link on the page is wrong.** The 2025 subject matter links point to the 2026 files.
- **Four files fetched once each with curl,** 4 seconds apart, with the radar's user agent: the client lists for 2024, 2025 and 2026, and the subject matter list for 2026. All answered 200 as Excel files. The 2026 client list was 579,629 bytes, last modified November 30, 2026, SHA-256 `747716e587127905707be19383ea251098280100fcc2b1f68887aae7af81c86a`. The copies are in the scratchpad, not the repo.
- **What the client list holds.** One sheet, one row per lobbyist and client. Columns: client name, filer ID, lobbyist name, lobbyist address, city, state, zip, phone, start date, stop date, a payment method and a compensation code such as `LOBBCOMP02`. The 2026 file has about 9,000 rows and 4,275 client names.
- **Compensation is a range code.** The lobby overview page gives the 2026 ranges, from `LOBBCOMP01` ("Less than $22,890") to `LOBBCOMP13` ("$1,144,330 or more"). The ranges change each year.
- **What the subject matter list holds.** 84 fixed categories, such as "Utilities", "Energy", "Water" and "Economic And Industrial Development", with a free-text "Other" field. It names the lobbyist, not the client. In 2026, 408 rows had free text. Six mentioned data centers. More than 20 named artificial intelligence.
- **No bill numbers.** Neither list names a bill. The activities file has a docket table: Schedule A asks for "the docket number and the name of the state agency" of a pending administrative matter. That is where a Public Utility Commission project would appear. The file is closed by robots, so this was read only in its layout file, `LobbyLAR-ReadMe.txt`, fetched once from www.ethics.texas.gov.
- **Texas SB 6 of 2025.** Verified in law firm summaries and trade press found by web search, not in the bill text. It concerns large loads of 75 MW or more in ERCOT: interconnection rules, a study fee of at least $100,000, disclosure of duplicate requests and curtailment in emergencies. It was signed in June 2025. Summaries say the commission carries it out in several projects, one of them 58481. The project number was not checked at the commission.

## What it could tell the radar

Counted from the three client lists with a hand-made pattern. Spellings vary: Fermi America appears three ways in 2026. Counts of companies below merge spellings by eye.

| Year | Data center and compute clients | Registrations | Client names that meet a study payer | Payers met |
|---|---|---|---|---|
| 2024 | about 10 | 22 | 36 | 18 |
| 2025 | about 15 | 40 | 41 | 19 |
| 2026, to November 30 | about 25 | 77 | 46 | 22 |

- **Clients in 2026** include 5C Data Centers USA, Compass Datacenters, CyrusOne, Digital Realty Trust, Equinix, Prime Data Centers, Quality Technology Services, Rowan Digital Infrastructure, Sabey Data Center Properties, Skybox Datacenters, Stream U.S. Data Centers, Switch, Tract Holding Company 1, Vantage Data Centers, Vector Datacenters Management and Yondr. Also Core Scientific, Crusoe Energy Systems, Lancium, Fermi America, Pacifico Energy, OpenAI OpCo, Anthropic PBC and the Data Center Coalition.
- **New names by year.** Compass, Digital Realty, Equinix, Prime, Rowan, Stream, Tract, Vector and 5C appear in 2026 and not in 2024 or 2025.
- **Start dates are a timely signal.** Each row has a start date. Registrations for Prime Data Centers began November 10, 2026. Skybox added four between November 13 and 23. Pacifico Energy added three on November 18. The file changes daily.
- **The study's payers.** The client names were run, offline, through the radar's own matcher in `pipeline/study.py` with the saved study fixture and `config/study_payers.yaml`. In 2026, 46 client names met 22 payers. Some came through the names added from SEC filings: "Luminant Generation Company LLC" and "TXU Energy Retail Company LLC" met Vistra, "NRG Texas Power, LLC" met NRG Energy, "Oracle America, Inc." met Oracle and "Vantage Data Centers Management Company, LLC" met Vantage Data Centers. Some did not: "Google LLC and its Affiliates" meets no payer, because the matcher does not drop "and its Affiliates".
- **`config/entities.yaml`.** Its known names (Google, Microsoft, Meta, Amazon, Oracle, Oncor and others) appear as clients in all three years. That file only governs the hold-back rule. It is not a list to match against.
- **What it cannot say.** A registration says a company hired a lobbyist at the Capitol. It does not say where, or about what site. Subject matter is not tied to the client. Hyperscalers lobby on many things.

## How a collector would work

Only the registration lists on www.ethics.texas.gov. Never the e-file host.

1. Once a day, or once a week, fetch the current year's client list in Excel. One request. Use the ETag or Last-Modified date.
2. Keep only the client name, start date, stop date and compensation code. Drop the lobbyist's name, address, phone and filer ID before anything is stored. Lobbyists are private people.
3. Compare client names with the study's payers through `pipeline/study.py`, and with a hand list of data center companies.
4. Report a client name seen for the first time, and a new start date for a known client.
5. The yearly files for past years can be fetched once each as a baseline.

The stored file itself holds lobbyists' names. **Owner's decision, December 1, 2026: the archive keeps the whole file.** The site still shows only client names and dates, never a lobbyist's name, address or phone. When a collector is built, the source is marked `personal_rows`, so its stored files are restricted to administrators.

## What was not verified

- The activities file. It was not downloaded. Its docket and subject tables were read only in the layout file.
- The search pages for registrations and activities. They were not opened. If they live on the e-file host under `/public/lobby/`, they are closed too.
- Whether the lists name law firms. Firm names may be in the list sorted by lobbyist. It was not fetched.
- The meaning of the payment column. It held "PROSPECT" in all 72 data center rows checked.
- Whether "Prinse LLC - D.B.A. PROSPR Aligned" is a data center company. It matched the word "Aligned" only.
- Where any client's site is. Fermi America is reported to be building near Amarillo, which would be in Carson County. That was not checked here.
- A run from GitHub's servers.

## Requests on December 1, 2026, experiment

Four requests to www.ethics.texas.gov, 16:56:19 to 16:56:38 UTC, at least 6 seconds apart, with the radar's user agent. All answered 200. The robots rules recorded above were not fetched again. The e-file host was not touched.

- The lists page, to read the file links (160,303 bytes).
- `/data/search/lobby/2024/2024LobbyGroupByClient.xlsx` (894,865 bytes, last modified November 17, 2026).
- `/data/search/lobby/2025/2025LobbyGroupByClient.xlsx` (1,015,136 bytes, last modified November 17, 2026).
- `/data/search/lobby/2026/2026LobbyGroupByClient.xlsx` (579,499 bytes, last modified December 1, 2026 at 10:38 GMT, SHA-256 `a35c59b5cba1dee738a7ac0acb1f1e104dcaeb9fc30e454c034c1c3919ced7cb`).

Past years' files were regenerated on November 17, 2026, so their Last-Modified date is not the year's end. Findings are in [the experiment](../experiments/2026-12-01-lobbying.md).

## The collector, December 1, 2026

On the owner's word. See `collectors/tx/ethics_lobby.py` and `lobby_clients` in `pipeline/context.py`.

- This year's and last year's client workbooks, every day at 09:30 UTC, with conditional requests. Two requests a day; an unchanged file answers 304.
- The workbook's only sheet is named for the time it was made, so the reader takes the first sheet. The list ends with lobbyists registered with no client; those rows are skipped.
- The whole file is stored, restricted, under the owner's decision. The parser returns only client names, start dates and stop dates.
- Processing matches clients against `config/lobby_watch.yaml`, a list of data center, compute, power, cloud and trade group names from the experiment, joins one company's spellings, and marks a company absent from last year's list. Makes no signal. The list shows on the Texas page.
