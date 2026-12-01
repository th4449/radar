# Job boards hosted by applicant tracking systems

- Source id: `us_ats_job_boards`
- Pages: https://docs.greenhouse.io/job-board.html, https://github.com/lever/postings-api, https://workday.com/en-us/legal/site-terms.html
- Checked: December 1, 2026
- Result: **allowed for the Greenhouse and Lever job APIs; manual for Workday and Oracle career sites.** Greenhouse and Lever publish open read APIs and nothing in their robots files or terms bars them, while Workday's terms bar data mining on its "Sites" and it is not settled whether a customer's career site is one.
- Layer: signal

Many companies post jobs through a hosted applicant tracking system. The posting sits on the vendor's host under the company's name. These pages are the company's own advertisements, not public records in the usual sense.

## What was verified

### Greenhouse

- **Robots rules.** `boards.greenhouse.io` and `boards-api.greenhouse.io` close only `/embed/` for every agent. `job-boards.greenhouse.io` has a file with every line commented out, so nothing is closed. All three read with curl.
- **The API.** Greenhouse's documentation, read with a web reading tool (WebFetch), gives `GET https://boards-api.greenhouse.io/v1/boards/{board_token}/jobs`. Only the endpoint that submits an application needs a key. Each job carries a `location` with a `name`. With `content=true` it adds the description, department and office. The page says "Requests may be rate limited for security and traffic reasons" and gives no number.
- **Terms.** The legal page at `https://www.greenhouse.com/legal` links a privacy policy, a master subscription agreement for customers and other documents. It links no terms for visitors to a job board. Nothing read bars reading a public board.

### Lever

- **Robots rules.** `https://jobs.lever.co/robots.txt` allows every agent with `Content-Signal: search=yes,ai-train=no,use=reference` and a crawl delay of 1 second. It bars a list of AI training crawlers. `https://api.lever.co/robots.txt` is `Allow: /` with a crawl delay of 1 second.
- **The API.** Lever's README on GitHub gives `https://api.lever.co/v0/postings/SITE?mode=json`. Listing needs no key. Each posting has `categories.location`, `allLocations`, `country` and `workplaceType`. The README says published postings are public and "may be scraped by third parties".
- **Terms.** Lever's Terms of Service, last updated August 25, 2023, binds customers who sign an order form or use the site. No sentence names robots, scraping or public job pages.

### Workday

- **Robots rules.** Workday hosts each customer at its own name, such as `vantagedc.wd1.myworkdayjobs.com`. `www.myworkdayjobs.com` gave no answer. Two tenants' robots files were read with curl. Each allows its career site path for every agent, closes `/refreshFacet/` and lists a sitemap for that site.
- **Terms.** Workday's Online Terms of Service, last updated August 13, 2026, read with the reading tool. It bars "any data mining, robots or similar data gathering or extraction methods designed to scrape or extract data" and bars ignoring its robots file. It defines "Sites" as workday.com and its pages, any page "that directly reference[s] these Terms", the Community and the Workday APIs. It does not name customer career sites. It says Workday's APIs need "a separate agreement with Workday".
- **The career pages need a browser.** The QTS landing page came back as a 6 KB shell with no listings and no footer links. Whether the career site points to Workday's terms could not be seen.

### Oracle

- Digital Realty's careers address redirects to `hdep.fa.us2.oraclecloud.com`, Oracle's recruiting product. That host answered 404 for `robots.txt`. Oracle's terms were not read.

### Three operators named in `config/study_payers.yaml`

| Payer | Career page | Hosted on |
|---|---|---|
| Vantage Data Centers | vantage-dc.com/careers | Workday, `vantagedc.wd1.myworkdayjobs.com/Vantage` |
| QTS Data Centers | qtsdatacenters.com/careers, which redirects to q.com/careers (footer: QTS Realty Trust, LLC) | Workday, `qtsdatacenters.wd5.myworkdayjobs.com` |
| Digital Realty | digitalrealty.com/about/careers, which redirects to careers.digitalrealty.com | Oracle Recruiting Cloud |

None of the three uses Greenhouse or Lever.

### One sitemap, read once

The QTS sitemap, `https://qtsdatacenters.wd5.myworkdayjobs.com/QTS/siteMap.xml`, was fetched once with curl. It is allowed by the tenant's robots file. It held 100 job addresses and no dates. Each address carries a location label and a title, such as `US-TX-Irving-DAL1`.

- Texas labels: 14 Irving, 1 Wilmer, 2 Turkey, 2 "West-Texas-TX" and 3 "US-TX-Remote".
- Irving and Wilmer are in Dallas County, a watched county, by `config/tx_places.csv`. Turkey is not in that file, so it is not in a watched county.
- Labels such as `US-TX-Wilmer-2-DC1` name a campus and a building.

Requests: about 22 across the four vendors and three operators, with no more than five on any one host.

## What it could tell the radar

- A first posting for a technician or a facilities engineer at a new location label is a lead. A label like `US-TX-Wilmer-2-DC1` gives a town, and the town meets a county through the places files.
- Region labels such as "West-Texas-TX" and "US-TX-Remote" tie to no county.
- A posting at a campus that was already announced is not early warning. Whether the Wilmer and Turkey sites were announced was not checked.
- Contractors who build data centers may post through Greenhouse or Lever. None was checked.

## How a collector would work

For Greenhouse and Lever only.

1. Keep a hand-made list of board names, each tied to a company and the page where the link was found. A person adds a board only after seeing it on the company's own career page.
2. Ask each board's API once a day: Greenhouse without `content=true`, Lever with `mode=json`. One request every 3 seconds or slower.
3. Keep each answer with its address, retrieval time and hash.
4. Match the location text to a place in `config/tx_places.csv` or `config/mi_places.csv`. Keep only titles that meet terms in `config/keywords.yaml`.
5. Flag a location a board has not used before.

Workday sitemaps would fit the same shape: one request per company per day, with the location read from the address. **Owner's decision, December 1, 2026: Workday's terms do not bar reading postings on an operator's own career site, such as QTS's or Vantage's.** Each tenant's robots file still applies, and the collector reads only what it allows.

## What was not verified

- Whether Workday's terms reach a customer's career site. The page would not render without a browser.
- Whether the QTS sitemap lists every opening or stops at 100. It held exactly 100.
- The Vantage sitemap. It was not fetched.
- Oracle's terms and Digital Realty's listings. The listings page loads in a browser.
- Which data center operators or builders use Greenhouse or Lever. Only three operators were checked, by the limit set for this review.

## Requests on December 1, 2026, experiment

107 requests between 16:57 and 17:05 UTC, each with the radar's user agent and at least 5.5 seconds apart on a host. No 403, 429, captcha or login. Findings: [2026-12-01-hiring-and-michigan-land.md](../experiments/2026-12-01-hiring-and-michigan-land.md).

- **Greenhouse:** the API robots file (still closes only `/embed/`), 53 board lists and 2 postings. 16 boards answered and 37 names answered 404.
- **Lever:** the API robots file (still `Allow: /`, crawl delay 1), 36 posting lists. 11 answered and 25 answered 404.
- **Workday:** robots files for QTS, Vantage, NTT Global Data Centers, Aligned Data Centers and CyrusOne. Each allows only its career site paths and closes `/refreshFacet/`. None allows `/wday/cxs/`, so no JSON endpoint was called. Six sitemaps and three Aligned job pages under the allowed path.
- **Every non-empty sitemap held exactly 100 addresses.** The QTS sitemap's 100 again. A sitemap may not list every opening.
- **A Workday job page needs no script for its facts.** The page carries the description, the town and `datePosted` as structured data. The landing page is still a shell.
- Board names came from web search results and from guesses, not from each company's career page. The collector step that has a person trace each board from the company's own page was not done.
