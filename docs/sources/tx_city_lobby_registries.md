# City lobbyist registries in the watched Texas counties

- Source id: `tx_city_lobby_registries`
- Pages: https://data.austintexas.gov/d/7ena-g23u (Austin), https://lobbyreg.dallascityhall.com/Search.aspx (Dallas), https://webapp1.sanantonio.gov/LobbyistSearch/Search.aspx (San Antonio), https://www.houstontx.gov/citysec/lobbyist (Houston)
- Checked: December 1, 2026
- Result: **mixed.** Austin is **allowed**: open data with a public domain license and an open robots file. Dallas and San Antonio are **allowed on paper** but searchable only through forms, never tested. Houston is **manual**: no public search was found.
- Layer: company. A city registration names a client and sometimes a "municipal question", not a site.

## What was verified

### Austin (Travis County)

- **Robots rules.** `https://data.austintexas.gov/robots.txt`, read with curl: `Crawl-delay: 1` for every agent, with `Disallow` lines for browse, facet and catalog pages with query strings, `/OData.svc/`, `/api/odata/`, `/login`, `/tiles/` and a few more. `/resource/` and `/api/views/` are not closed. `services.austintexas.gov/robots.txt` redirects to the robots file of www.austintexas.gov, which closes `/search/`, `/admin/`, `/user/` paths and others, not `/cityclerk/`.
- **The data.** The City Clerk publishes lobbyist tables on the open data portal. "Lobbyist - Clients" (`7ena-g23u`) is owned by the Austin City Clerk's Office, marked "Update Frequency: Daily" and licensed "Public Domain". Its columns include the client's name fields, address, `business_desc`, a compensation category and amount, a report ID and a registrant ID. Its description says the source is "undergoing a data warehouse migration".
- **Terms.** The portal's terms page, https://data.austintexas.gov/stories/s/ranj-cccq, was read with WebFetch. Only its menus came through. The text of the terms was not captured. Search snippets of catalog records quote it: linking to the portal is free, and some datasets carry their own warnings. The austintexas.gov legal notice, a different site, grants use of its files "for only personal use". It was not read on the page.
- **One query.** A single SoQL query grouped client names that contain data center or hyperscaler words. It found Oracle (634 rows since 2017), Tesla, Samsung Austin Semiconductor, Microsoft, Google in five spellings and Amazon in four. No data center developer or operator appeared.

### Dallas (Dallas County)

- **Robots rules.** `https://lobbyreg.dallascityhall.com/robots.txt` answered 404: no rules. The city site's robots file, at `dallascityhall.com/robots.txt` after a redirect from dallas.gov, closes SharePoint system paths only.
- **The system.** The landing page, read with WebFetch, says the database holds what lobbyists and non-registrants must disclose and can be searched "according to criteria that you specify". Filers log in. The public search page needs no login and shows no captcha. Its fields are a name ("Lobbyist, client or official"), a filer type, a quarter and a year range from 2010. A separate page searches "Municipal Questions". The pages use ASP.NET postbacks. No list or export is offered.
- **Terms.** None on the system's pages. No terms page for the city site was found. One guessed address answered 404.
- **The law.** Search snippets of the city code say the city secretary must keep a public list of registered lobbyists and their clients, and that a lobbyist files a separate registration for each client.

### San Antonio (Bexar County)

- **Robots rules.** `https://webapp1.sanantonio.gov/robots.txt` answered 404: no rules. `www.sa.gov/robots.txt` closes `/Departments/*` and many other page paths.
- **The system.** The e-file landing page is a sign-in form for filers. The public search page needs no login and shows no captcha. Its fields include registrant, client name, "Municipal Question", city official, report type and dates. It links a "Registrant and Agent List" and a "Registrant and Client List". No export was mentioned.
- **Terms.** The city's "Privacy Policy & Disclaimer", https://www.sa.gov/Disclaimer, read with WebFetch, makes no warranty and says nothing about automated access or reuse.

### Houston (Harris County)

- **Robots rules.** `cityofhouston.ethicsefile.com/robots.txt` answered 404. `www.houstontx.gov/robots.txt` does not close `/citysec/`. `data.houstontx.gov/robots.txt` answered 502.
- **The system.** The City Secretary's lobbyist page, read with WebFetch, links only the filers' portal at `https://cityofhouston.ethicsefile.com/EfileLobby/login`. Search snippets say it opened on September 15, 2026. No public search was found. The open data portal lists "Registered City of Houston Lobbyists", with files dated March 2013 in search snippets. The portal was down when checked.

### Other cities

- **No registry found in one web search** for Lubbock, Amarillo, Abilene, San Angelo or Texarkana. That is not proof there is none.
- **Not checked:** Fort Worth, whose limits reach into Parker, Wise and Johnson counties, and the smaller cities in the other watched counties.
- El Paso and Corpus Christi have registries. They are not in watched counties.

## What it could tell the radar

- **Early local interest.** A data center developer that registers a lobbyist at a city often has a deal, an abatement or a zoning case coming. Dallas and San Antonio ask for the "municipal question", which can name the case.
- **Austin shows the limit.** Its clients include hyperscalers' offices and chip plants, not data center builders. A city registry fits the big cities, where few large campuses are built.
- **Matching.** Client names can be run through `pipeline/study.py` against the study's payers, as in [tx_ethics_lobby.md](tx_ethics_lobby.md).

## How a collector would work

Austin only, for now.

1. Once a week, one SoQL query on `7ena-g23u` for client names added since the last run. Keep to the robots crawl delay.
2. Keep the client name, business description and report date. Drop people's names. Some client rows are individuals, with first and last name fields.
3. Match against the study's payers and a hand list of data center companies.

Dallas and San Antonio would need a script that posts search forms. That should wait for the owner's word and a test by hand.

## What was not verified

- The text of Austin's open data terms.
- Which Austin dataset holds municipal questions.
- A search on the Dallas or San Antonio forms. None was run.
- Whether Houston publishes any current list.
- Requests from GitHub's servers.

## Requests on December 1, 2026, experiment

Two requests to data.austintexas.gov, 32 seconds apart, with the radar's user agent. Both answered 200. Dallas, San Antonio and Houston were not touched.

- 16:59:11 UTC. `/api/views/7ena-g23u.json`, the metadata (39,598 bytes). The clients table has 134,540 rows and **no date column**.
- 16:59:43 UTC. One SoQL query on `/resource/7ena-g23u.json` for client names with data center, hyperscaler, power or AI words (777,920 bytes, 3,010 rows).

Report dates can be read from the report ID, which starts `R` and eight digits that look like a date. Rows fall in January, April, July and October. That reading was not checked against a reports table. The entity code is spelled out ("ENTITY", "Individual"), so a filter on `'I'` does not work. Findings are in [the experiment](../experiments/2026-12-01-lobbying.md).
