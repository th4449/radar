# Texas Secretary of State business filings

- Source id: `tx_sos_business_filings`
- Page: https://www.sos.state.tx.us/corp/sosda/index.shtml and https://www.sos.state.tx.us/corp/bulk-order.shtml
- Checked: December 1, 2026
- Result: **manual.** Every search costs $1 and the bulk files are sold through an account on the SOS portal.
- Layer: company.

## What was verified

- **Robots rules.** `https://www.sos.state.tx.us/robots.txt` answered 200 with an empty file, so no rules are published there. `https://direct.sos.state.tx.us/robots.txt` closes the whole host to nine named crawlers, among them Googlebot, bingbot, GPTBot and ChatGPT-User. It sets no rule for other agents. Both read with curl.
- **Search.** The SOSDirect page, read with a web reading tool, says each search carries a $1.00 fee set by statute. Its entry button leads to a terms page. The page offers no free search.
- **Terms.** The portal's terms page, `https://webservices.sos.state.tx.us/termsandconditions/tac.html`, read with a web reading tool, says nothing about automated access, scraping, resale or redistribution. It says the system is monitored and that improper use can bring penalties. Clicking through means accepting its rules of use.
- **Bulk orders,** from the bulk order page, read with a web reading tool:
  - Master unload of the whole database: $1,350.
  - Weekly filing update, new formation filings for one Sunday to Saturday week: $20 a week, for any of the past 8 weeks.
  - Daily filing update, all filings for one day: $60 a day, for any of the past 30 days.
  - Files are JSON, ordered and downloaded in the SOS portal, and kept there 90 days. An account and payment are required.
- **The file layout.** The record layout, `bf-bulk-border-json-spec-v1.2.pdf`, was read in a saved copy. It covers the daily, weekly and master files. Records include the entity's name, file number, type, status and formation date, its address, its registered agent as a business or a person with city and ZIP, its officers as businesses or persons, assumed names with counties, and filing history.

## What it could tell the radar

- New LLCs each week with their registered agent and officers. An agent or officer that recurs across known data center companies would link a new company to a developer.
- The registered agent's and the entity's ZIP codes, which tie loosely to a county.

## Why it is manual

- A search costs money and runs through a portal account. Buying files and holding an account are the owner's decisions.
- No collector should be written for SOSDirect or the portal.

## Options for the owner

1. **Use the free Comptroller file first.** [tx_active_franchise_taxpayers.md](tx_active_franchise_taxpayers.md) gives new companies with their SOS file number and charter date, weekly, at no cost. It lacks agents and organizers.
2. **Buy a weekly file when a lead needs it.** $20 covers one week of new formations statewide. A person orders and downloads it by hand.
3. **Look up one company by hand** for $1 when a reviewer needs its agent or officers.

## What was not verified

- The terms shown inside the portal after sign-in, and any license on bulk files.
- Whether the weekly file names the organizer, or only the registered agent and officers.
- Whether the SOS sells a standing weekly subscription. An older help page names a weekly filing update. The current page lists single-week purchases.
- Personal names. Registered agents and officers are often people. Rows naming people are held back, as in other sources.
