# WorkInTexas, the Texas Workforce Commission's job bank

- Source id: `tx_twc_workintexas`
- Page: https://www.workintexas.com/vosnet/Default.aspx
- Checked: December 1, 2026
- Result: **manual.** The site's robots file closes the whole site to every agent except a list of named search engines.
- Layer: signal

## What was verified

- **Robots rules.** `https://www.workintexas.com/robots.txt`, read with curl and the radar's user agent. The first group is `User-agent: *` with `Disallow: /`. Later groups open `/vosnet/` to Googlebot, bingbot, DuckDuckBot, Slurp, Ecosia and SiteimproveBot-Crawler. Twitterbot, two Facebook agents and LinkedInBot may read `/vosnet/Default.aspx` and nothing else. The radar's agent is not named, so the whole site is closed to it.
- **Who runs it.** The landing page, read with a web reading tool (WebFetch), says the site is run by Workforce Solutions and the Texas Workforce Commission. It runs on Virtual OneStop, a product of Geographic Solutions.
- **Search without an account.** The landing page has a search box and "Find a Job" links to a guest path. Job search looks open without signing in. No search was run.
- **Terms of use.** The landing page links a terms page at `/vosnet/termsofuse.aspx`, a privacy statement and a disclaimer. The reading tool got a "Time Out" page instead of the terms. The terms text was not read. The radar did not request it with curl, because the robots file closes that path.
- **The agency's own site.** `https://www.twc.texas.gov/robots.txt` was read too. It is a standard Drupal file. It closes admin, login and search paths and nothing about jobs. Job listings are not on that host.
- **Requests.** Four in all: two robots files with curl, the landing page and the terms page with the reading tool.

## What it could tell the radar

- An employer can post here for free, and the state's job matching rules (40 Tex. Admin. Code chapter 843) govern it. A posting for a data center technician or an electrical crew in a watched town would be a lead.
- A posting names a city and often a ZIP code. The city meets a county through `config/tx_places.csv`.
- A posting is an employer's advertisement, not a public record in the usual sense. It can be edited or pulled at any time, and nothing requires the state to keep it.

## What was not verified

- The terms of use. The page would not load in the reading tool.
- Whether a search filters by county, and what fields a result shows.
- Whether WorkInTexas listings flow into the National Labor Exchange. See [us_nlx_jobs.md](us_nlx_jobs.md).
- Whether the commission offers a feed or bulk file of postings on request. A written request to the commission is the open route. No request was sent.
