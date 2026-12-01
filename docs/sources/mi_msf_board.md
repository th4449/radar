# Michigan Strategic Fund board agendas, packets and minutes

- Source id: `mi_msf_board` (already in `config/sources.yaml`)
- Page: https://www.michiganbusiness.org/ (board files under `/globalassets/documents/msf-board/`)
- Checked: December 1, 2026
- Result: **manual.** The robots file allows the site, but the site answered the radar's request with a Cloudflare challenge.
- Layer: signal.

The data center tax exemption on the same site is covered separately in [mi_msf_data_center_exemption.md](mi_msf_data_center_exemption.md).

## What was verified

- **Robots rules.** `https://www.michiganbusiness.org/robots.txt`, read with curl: `User-agent: *` with `Disallow` for `/EPiServer/CMS/`, `/Util/`, `/rss/` and `/find_v2/`, and a sitemap. The board files are under none of those.
- **The site refused.** One request for `/services/data-center/` with the radar's user agent answered 403, `cf-mitigated: challenge`, "Just a moment... Enable JavaScript and cookies to continue". The web reading tool got 403 on the site's terms page too. Nothing else was tried on this host.
- **Terms.** The MEDC's terms and conditions on its sister site, `https://www.miplace.org/about-us/terms-and-conditions/`, read with a web reading tool, have no sentence about automated access, robots or scraping. They allow copying "for personal, noncommercial, informational purposes only" and bar reproduction for commercial purposes. The privacy section covers "the MEDC websites" and points to michiganbusiness.org. Whether michiganbusiness.org has its own terms was not confirmed.
- **What the board posts,** from search results only. No file was opened.
  - Monthly agendas for 2026, February through August, under `/globalassets/documents/msf-board/meeting-agendas/`.
  - Monthly board packets, January through June 2026 and October and November 2025, under `/msf-board/msf-board-packets/`.
  - Approved minutes, such as January 27, February 24, April 28 and May 19, 2026, under `/msf-board/meeting-minutes/`.
  - A public comment policy dated March 26, 2026.
  - All are PDFs with names chosen by hand, such as `june-2026-msf-board-packet_web-upload.pdf`. No pattern can be guessed.

## What it could tell the radar

- The board approves Renaissance Zones, brownfield plans that capture state school taxes, business development grants and site readiness grants. A data center project seeking any of these would be named in a packet, often with its township, county, investment and jobs.
- Switch's Grand Rapids campus got a Renaissance Zone from the board, by press accounts. That is the kind of item a packet holds.
- **Data center tax exemption certificates are not board items.** The statute lets staff issue them and bars disclosure. See the exemption note.
- For a tax break tracker, a packet's briefing memo gives amounts, years and promised jobs. That was not checked in a real packet.

## Why it is manual

- The challenge is a block. The radar does not work around it.
- A person can open the board page in a browser once a month and save the new agenda and packet.

## Options for the owner

1. **Save by hand once a month.** The board meets about monthly. One agenda and one packet a month.
2. **Ask the MEDC** whether the radar's agent can be let through, or whether it offers an email list for new board materials. Not asked.

## What was not verified

- The board packets page itself. A parallel note, [mi_msf_bond_resolutions.md](mi_msf_bond_resolutions.md), gives its address as `/about-medc/michigan-strategic-fund/michigan-strategic-fund-board-packets/` and found the same challenge there.
- The contents of any packet, and whether packets name data center projects.
- Whether Michigan.gov's ban on automated access applies here. The MEDC is a public body with its own site, so it may not.
- Agendas after August 2026. Search results showed none.
