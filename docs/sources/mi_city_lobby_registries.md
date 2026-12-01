# City lobbyist registries in the watched Michigan counties

- Source id: `mi_city_lobby_registries`
- Page: https://detroitmi.gov/government/city-clerk/lobbyist-registration-and-reporting-information
- Checked: December 1, 2026
- Result: **restricted.** Detroit's site says its material "may only be used with permission". No registry was found for Ann Arbor.
- Layer: company. A registration names a client, not a site.

## What was verified

### Detroit (Wayne County)

- **Robots rules.** `https://detroitmi.gov/robots.txt`, read with curl. The standard Drupal file: it closes `/core/`, `/profiles/`, `/admin/`, `/search/`, `/user/` paths and README files. It does not close `/government/` or `/sites/`.
- **The page.** Read with WebFetch. It has sections for "Active Lobbyists" and "InActive Lobbyists". Their contents did not come through. Search results show the lists are made of PDF files, one per lobbyist, under `/sites/detroitmi.localhost/files/`. Search snippets say each registration is filed per client, with a quarterly report for each client.
- **Terms.** The footer, and the city's privacy page at https://detroitmi.gov/privacy, read with WebFetch, say: "All material is the property of the City of Detroit and may only be used with permission." The privacy page also says commercial use "is prohibited without written permission". Nothing is said about scripts or crawlers. The radar is not commercial, but the first sentence covers any use.
- **Files named for people.** The PDF file names are lobbyists' names. A collector would store them.

### Ann Arbor (Washtenaw County)

- **Robots rules.** `https://www.a2gov.org/robots.txt` closes `/bin/`, `/config/`, `/install/`, `/umbraco/`, `/views/` and `/members-area/`.
- **No registry found.** Two web searches found no lobbyist ordinance or list for the city. The only hit was a federal filing that names the City of Ann Arbor as a client. That is not proof there is none.

### Other cities

Not checked: the cities in Allegan, Kalamazoo, Monroe and Oakland counties, and the rest of Wayne and Washtenaw.

## What it could tell the radar

- A data center developer, a utility such as DTE Electric Company or a builder such as Walbridge Aldinger LLC registering to lobby Detroit officials. Both names are in `config/study_payers.yaml`.
- Few data center campuses are planned inside Detroit, so the yield would be low.

## How a collector would work

None. Detroit needs the city's permission. Asking is the owner's call.

## What was not verified

- How many active Detroit registrations there are, and whether the PDFs name the matter lobbied.
- Whether Detroit's open data portal carries lobbyist data. The page links the portal but does not say.
- Whether any watched Michigan city other than Detroit keeps a registry.
