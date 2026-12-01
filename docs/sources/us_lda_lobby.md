# Federal Lobbying Disclosure Act filings

- Source id: `us_lda_lobby`
- Page: https://lda.gov/api/tos/ (formerly lda.senate.gov)
- Checked: December 1, 2026
- Result: **allowed by its rules, not tested.** The robots file on lda.gov opens the API with a 4-second crawl delay, and its terms set rate limits but no controls on use. The owner asked for a note only. No filing and no API endpoint was requested.
- Layer: company. A filing names a client and an issue, not a site.

## What was verified

- **The old host is gone.** `https://lda.senate.gov/robots.txt` answered with a page titled "U.S. Senate: Site Under Maintenance" instead of a robots file. One request, not retried. A prior check had recorded 503 answers there. Web search snippets of the old terms page say the site would no longer be available after June 30, 2026, and point API users to LDA.gov. The old page itself was not read.
- **Robots rules for lda.gov.** Read with curl, one request: `User-agent: *`, `Allow: /`. A comment says requests are throttled: 120 a minute with a registered API key and 15 a minute without one. Then a second group: `Allow: /api/v1/` and `Crawl-delay: 4`.
- **Terms.** https://lda.gov/api/tos/, read with WebFetch. Anonymous use needs no authentication. Limits are 120 requests a minute with a key and 15 without. A user who tries to exceed or evade them may be blocked. "Data accessed through LDA.gov do not, and should not, include controls over its end use." Users may not alter content and still cite LDA.gov. They should cite the date the data were retrieved and state that the Senate Office of Public Records cannot vouch for analyses built on it.
- **lda.gov is the official successor,** not a way around the old host's refusal. That rests on the search snippets of the old terms page and on the new terms page.

## What it could tell the radar

- Federal lobbying by data center companies, hyperscalers and their trade group, by quarter. The LD-2 report form has a general issue code, such as energy or taxation, and a free-text field for specific issues, where filers often name bills. That is from the form, not checked in live filings here.
- Client names can be matched to the study's payers through `pipeline/study.py`.
- **It is national.** A federal filing almost never names a county. It is context for a company, not a signal for a site.

## How a collector would work

Not to be written yet. If the owner wants one: anonymous calls to `/api/v1/` at one every 4 seconds or slower, a search by client name for a short list of companies, once a quarter after the filing deadlines. Keep the client, registrant firm, quarter, issue codes and issue text. Drop the names of individual lobbyists.

## What was not verified

- Any API answer from lda.gov. None was requested.
- Whether lda.gov answers scripts from GitHub's servers.
- The old host's terms page, read only in search snippets.
- How often filings name bills or places.

## Requests on December 1, 2026, experiment

65 anonymous requests to `lda.gov/api/v1/filings/`, 17:00:38 to 17:09:21 UTC, at least 6 seconds apart, with the radar's user agent. **All answered 200. No 503, 403 or 429.** The robots rules recorded above were not fetched again.

- One test query that joined "data center" and "Texas". It found nothing.
- One page-size test. Pages hold 25 rows at most.
- 51 pages of `filing_specific_lobbying_issues=data center` for 2024, 2025 and 2026.
- 12 `client_name` queries, one page each.

Without an `ordering` parameter, pages repeat rows: the API reported 1,244 filings and the pages gave 992 distinct ones. `filing_year__gte` seems to be ignored. Client name search matches parts of names ("Pacifico" returns PacifiCorp). Findings are in [the experiment](../experiments/2026-12-01-lobbying.md).
