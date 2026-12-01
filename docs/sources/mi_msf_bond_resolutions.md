# Michigan Strategic Fund bond resolutions

- Source id: `mi_msf_bond_resolutions`
- Page: https://www.michiganbusiness.org/about-medc/michigan-strategic-fund/michigan-strategic-fund-board-packets/
- Checked: December 1, 2026
- Result: **manual.** The robots file allows the page, but the page answered our request with a browser challenge. We did not try again.
- Layer: signal. A resolution names one company, one project and a dollar cap.

## What was verified

- **Robots rules.** `https://www.michiganbusiness.org/robots.txt` closes `/EPiServer/CMS/`, `/Util/`, `/rss/` and `/find_v2/`. The board packets page is not closed.
- **The block.** One request for the board packets page, with the radar's user agent, got 403 and a page reading "Just a moment... Enable JavaScript and cookies to continue". That is a bot screen. It was not retried and no other way in was tried.
- **Terms.** The site's terms and conditions, read with a web reading tool (firecrawl). They say nothing about robots, crawlers or scraping. They allow copying MEDC materials "for personal, noncommercial, informational purposes only", kept intact with the MEDC's copyright notice. Commercial reuse needs written permission. They do not adopt the Michigan.gov policies.
- **The fund is a conduit issuer.** The MEDC's fact sheet on the private activity bond program, seen in search results, says the fund issues private activity bonds. The board first adopts an inducement resolution at a public meeting, then an authorizing resolution.
- **Bond items are in the packets.** A search result showed the April 28, 2026 packet. It holds Resolution 2026-046, authorizing up to $150 million of limited obligation tax capture revenue bonds for a Detroit brownfield project. The packet itself was not fetched.
- **Meeting dates.** The fund's page, as shown in search results, lists 2026 meetings through November 30, 2026, with minutes linked as PDFs.

## What it could tell the radar

- **Inducement resolutions.** A company planning a plant can ask the fund to issue tax-exempt bonds on its behalf. The inducement resolution names the company, the project, its city and a cap, months before the bonds close.
- **Brownfield and tax capture bonds.** Large redevelopment projects can be financed this way. A data center on a former industrial or power plant site could be.
- **Ties to a county.** Each resolution names a city or township. Placing it in a county is a lookup.
- **What it cannot show.** Data centers are not an exempt facility under federal tax law, so a campus would most likely appear through a brownfield plan or its utilities, not as a private activity bond. Whether any data center has come before the fund for bonds was not checked.

## What was not verified

- Any packet's full contents. None was fetched.
- Whether the PDF files under `/globalassets/documents/msf-board/` get the same browser challenge. Not tried.
- Whether the MEDC offers an email list or feed for board packets.

## Options for the owner

1. A person downloads each month's packet by hand after the meeting and files it.
2. Ask the MEDC whether the radar's agent can be let through, or whether packets can be sent on a schedule. Not asked.
