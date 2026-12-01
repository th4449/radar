# Michigan Secretary of State lobby registrations

- Source id: `mi_sos_lobby`
- Page: https://www.michigan.gov/sos/elections/disclosure/lobby
- Checked: December 1, 2026
- Result: **manual.** Michigan.gov refused both the radar's request and a web reading tool, and the State's terms bar access "through any automated means".
- Layer: company. A registration names an employer, not a site.

## What was verified

- **Robots rules.** `https://www.michigan.gov/robots.txt` answered 403 "Access Denied" to curl with the radar's user agent on December 1, 2026. The same answer was recorded on November 19, 2026 in [mi_state_of_michigan_terms.md](mi_state_of_michigan_terms.md). Not retried.
- **The lobby page.** WebFetch got 403 Forbidden for the page above. Not retried, and no other tool was tried.
- **Terms.** The Michigan.gov policies forbid access "through any automated means", allow an exception only by "a separate, written agreement with the State of Michigan" and tell users to follow robots.txt. They were read on November 19, 2026. See [mi_state_of_michigan_terms.md](mi_state_of_michigan_terms.md). The State refused a written agreement for the Public Service Commission's dockets on November 20, 2026.
- **Where the records live.** Web search snippets of the lobby page say lobby filings are kept in the Michigan Transparency Network (MiTN). They say MiTN's public search shows "lobby registrations, financial reports, and itemized expenditure disclosures" and needs no MiLogin account. A state status page lists a spreadsheet export of reported disclosures under "What's coming". These were read only in search snippets, not on the pages.
- **The contractor.** News reports and state releases found by search say MiTN is built by Tyler Technologies and replaced the old campaign finance and lobby systems in 2025. They report long delays and defects.

## What it could tell the radar

If a person reads it by hand:

- Which data center companies, utilities and hyperscalers register as lobbyist employers in Lansing, and when.
- A check of employer names against the study's payers. Michigan payers in `config/study_payers.yaml` include DTE Energy (DTE Electric Company, DTE Gas Company), CMS / Consumers Energy, ITC Holdings (International Transmission Company, Michigan Electric Transmission Company, LLC), Indiana Michigan Power Company under AEP, Oracle (Green Chile Ventures LLC) and Walbridge (Walbridge Aldinger LLC).
- A count of new data center employers per year, side by side with Texas.

## How a collector would work

None. The source is manual.

## What was not verified

- The address of MiTN's public search. It was not found in search results, and the Michigan.gov pages that link to it refused the request.
- Whether MiTN sits on a host other than michigan.gov, and that host's robots rules and terms. If it does, the State's terms most likely still apply, because it is a State system.
- Whether Michigan filings name subject matter or bills. Not read.
- Whether a bulk export exists today.
- The old lobby search on the former campaign finance host. Not checked.
