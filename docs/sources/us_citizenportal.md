# Citizen Portal: government meeting transcripts and summaries

- Source id: `us_citizenportal`
- Pages: https://citizenportal.ai/robots.txt, https://citizenportal.ai/ (refused), https://citizenportal.ai/terms (not read), https://citizenportal.ai/privacy (not read), https://citizenportal.ai/memberships (not read)
- Checked: December 2, 2026
- Result: **restricted.** The robots file allows an unnamed agent. The site's bot challenge refused the radar's identified agent on the first page request, with 403. The check stopped there, as the rules for it set out. The terms were not read on their site. A plain link from a radar page asks nothing of their servers and is the one way open today.
- Layer: none. It is an outside service a reader could be sent to, not a record the radar holds.

The owner asked for Citizen Portal's functions to be built into the radar's site. This note is the reading that has to come first. It is short on verified facts because the site turned the collector away after one file.

## What was verified

Two requests reached citizenportal.ai, 12 seconds apart, each with the radar's user agent and contact address.

- **Robots file.** `https://citizenportal.ai/robots.txt` answered 200. The group for unnamed agents reads, in full:
  - `User-agent: *`
  - `Allow: /`
  - `Disallow: /auth/`
  - `Disallow: /signup`
  - `Disallow: /free/signup`
  - `Disallow: /go?`
  - `Disallow: /*?*fromTopic=`
- **No crawl delay for an unnamed agent.** Named agents get one. `ClaudeBot` gets `Crawl-delay: 10`. Applebot, anthropic-ai, PerplexityBot, Bingbot, GPTBot, ChatGPT-User, meta-externalagent, meta-webindexer, facebookexternalhit, Amazonbot and MJ12bot get `Crawl-delay: 3`. Each of them carries the same five disallow lines.
- **Extra limits on two named agents.** Bingbot also gets `Disallow: /search`. MJ12bot also gets `Disallow: /answer/` and `Disallow: /search`. So the site has a `/search` path and an `/answer/` path.
- **One agent is shut out.** `User-agent: AhrefsBot` gets `Disallow: /`.
- **Sitemap.** The file ends `Sitemap: https://citizenportal.ai/sitemap.xml`. It was not fetched.
- **No API path, feed path or embed path is named** in the robots file.
- **The home page refused the collector.** `https://citizenportal.ai/` answered 403 with the header `cf-mitigated: challenge` and a page titled "Just a moment...". That is Cloudflare's challenge page. It asks a browser to run a script before the site answers. The radar's collector does not run scripts and may not get around a bot check. **No further request was made.**
- **Framing headers, on the challenge page only.** The 403 answer carried `x-frame-options: SAMEORIGIN` and `cross-origin-resource-policy: same-origin`. Its `content-security-policy` held no `frame-ancestors` rule. These headers belong to Cloudflare's challenge page. They do not show what the site's own pages send.

## What a search index shows, not read on their site

Fourteen web searches were run through a search tool. They touch the tool's index, not citizenportal.ai. Nothing below was read on Citizen Portal's own pages, so nothing below is quoted or verified. Each item is a lead for the owner to check in a browser.

**What it is.** A service that turns recordings of public meetings into transcripts, summaries and short articles written by AI. It covers federal, state, county, city and school district bodies. Its pages offer topic pages, a search, email alerts and a question box.

**Who runs it.** The terms name Citizen Portal.com, Inc. The privacy policy names Citizen Portal, Inc. Which is the legal name was not settled.

**Terms.** The index holds part of a page titled Terms of Service at `/terms`: sections 4, 5, 6, 8 and 18. The other sections were not seen.

- Section 6 lists what a user may not do. The list includes renting, selling, sublicensing or making derivative works of the services. It includes distributing the services or offering them over a network to many devices. It includes removing a copyright notice, overloading the services, building a competing product and copying any feature or function.
- Section 8 reserves every right not granted and calls Citizen Portal's material confidential.
- **The part seen does not name scraping, robots, automated access, an API, linking or attribution.** Those may sit in a section that was not seen. The license grant itself was not seen.

**Privacy policy.** A page exists at `/privacy`. Only its opening paragraph was in the index.

**Paid plans,** from the index copy of `/memberships`:

- Free: some articles. Several article pages in the index end with a prompt to sign up to keep reading.
- Citizen Pro, $15 a month: unlimited articles and transcripts, meeting breakdowns, topic and speaker search and topic alerts.
- Founding Member, $299 once: the same, for life.
- Enterprise: a contact form or contact person. No price and no feature list were seen.

**Addresses seen in the index.** None was fetched.

| What | Pattern | Example seen |
|---|---|---|
| One article | `/articles/{id}/{state}/{county}/{slug}` or `/articles/{id}/{state}/{county}/{city}/{slug}` | `/articles/7426852/texas/hood-county/...` |
| One place | `/feed/{id}/{place-slug}` | `/feed/2833/washtenaw-county` |
| One topic tag | `/topics/{slug}` | `/topics/data-centers`, `/topics/data-center-moratorium` |
| One national topic | `/{slug}` | `/data-center-development`, with a heat map and an alerts button |
| One meeting source | `/source/{id}` and `/source/{id}/{slug}` | `/source/9578655/recorded-meeting-url` |
| An older clip viewer | `/Search/View?dp=1&key={key}&start={n}&end={n}` on `www.citizenportal.ai` | carries a start and an end |
| Search | `/search` | named in the robots file. Its parameters were not seen |

**The six test places.** Articles on data centers sit under a path for every one of them.

| Place | Article path seen | Place page seen |
|---|---|---|
| Loudoun County, Virginia | `/virginia/loudoun-county/` | none found |
| Prince William County, Virginia | `/virginia/prince-william-county/` | none found |
| Hood County, Texas | `/texas/hood-county/` | none found |
| Ellis County, Texas | `/texas/ellis-county/` | none found |
| Harris County, Texas | `/texas/harris-county/` | none found |
| Washtenaw County, Michigan | `/michigan/washtenaw-county/` | `/feed/2833/washtenaw-county` |

The place page takes a number that cannot be guessed. Five of the six numbers were not found.

**Alerts.** Topic pages carry a prompt to get email alerts on that topic. The plans list puts topic alerts in the paid plan. No alert by topic and place together was seen.

**API, widget, RSS.** No developer page, API page, embed code, widget or RSS feed turned up in any search.

**Partners.** Ballotpedia's pages for school districts list Citizen Portal articles and link to them with a partner tag in the address. Ballotpedia's site carries a press release on the partnership dated September 30, 2025. Citizen Portal's About page says it partners with news and civic organizations. So an arrangement with other sites exists. Its terms were not seen.

**Where the video comes from.** Many article thumbnails in the index are YouTube stills. The meeting video looks to be the government's own posting.

## What it could give the radar

- **A pointer for readers.** A radar county page could send a reader to Citizen Portal's coverage of that county's meetings. The reader gets a searchable account of what was said about a data center. The radar holds none of it.
- **A lead for a reviewer, by hand.** A person reading a Citizen Portal article learns the body, the date and the item. The radar then cites the government's own agenda, minutes or video. See [tx_local_agendas.md](tx_local_agendas.md) and [mi_agendas_own_sites.md](mi_agendas_own_sites.md).
- **Not a signal source.** Its articles are AI summaries of a record. They are not the record. Section 12 of the build plan keeps the radar to public records. A summary can be wrong about who said what, and the radar may not state that a data center is planned unless a source says so.

## Ways to connect it

Ranked by what the terms and the site allow today. The terms were seen only in part and only in a search index, so the owner should read `/terms` in a browser before any of these ships.

1. **(a) Plain links from each radar county page. Open now.** A link is an address in the radar's own page. The radar's machines send nothing to Citizen Portal. Nothing seen in the terms bars linking. It needs no account, no key and no acceptance of terms.
   - Link to the place page, `/feed/{id}/{place-slug}`, where the number is known. Only Washtenaw County's is known. The owner or a reviewer finds the others by opening the site in a browser, and they go in a config file by hand.
   - Until then, link every county to `/data-center-development` or `/topics/data-centers`.
   - A link to a search for "data center" in one county cannot be built yet. The search address and its parameters were not seen.
   - Label the link as an outside service that writes its summaries with AI, and say a reader may be asked to sign up.
   - No link checker may request these addresses. The site would answer it with the challenge.
2. **(c) Their API or a partner feed. Needs the owner to contact them.** None is published that this check could find. An Enterprise plan and a partner arrangement with Ballotpedia exist. The owner would write to them and ask for a feed or an API and its terms. A key would be the owner's to obtain and to add as a secret. A paid plan and the handling of a secret are both stop-and-ask items in section 11 of the build plan. Accepting their terms is the owner's act.
3. **(b) An embedded widget or iframe. Needs the owner to contact them.** They offer none that this check could find. Framing their pages without their word is out: section 6 as seen bars offering the services over a network and copying features, and the challenge page the collector met refuses framing by another site. Whether their own pages send `X-Frame-Options` or a `frame-ancestors` rule was not verified. If they supply an embed code, the owner accepts its terms.
4. **(d) The radar reading their pages by program. Not allowed.** The robots file permits it. The site's bot check refused the identified collector with 403, and the radar does not get around a bot check. The part of the terms seen bars derivative works and reserves all rights. Section 11 of the build plan stops automation of a restricted source. Only written permission from Citizen Portal would change this. Even then the radar would use it to find the government's own record, not as the record.

## What was not verified

- **The terms, the privacy policy and the plans page, on their own site.** All three were seen only in a search index and only in part.
- **Any sentence on automated access, scraping, reuse, republishing, attribution, linking or commercial use.** None was read. The sections of the terms that would hold them were not seen.
- Whether an API, a developer page, an embed code, a widget or an RSS feed exists. None was found. That is not proof there is none.
- What the Enterprise plan includes and what it costs.
- The terms of the Ballotpedia arrangement, and whether a like arrangement is open to a small public-records project.
- The address of a search for a phrase in one county.
- The place-page numbers for Loudoun, Prince William, Hood, Ellis and Harris counties.
- Whether a place page, an article or a meeting page loads for a person without signing in. The index suggests some articles stop at a sign-up prompt.
- Whether a link can open a meeting at a given moment. The older clip viewer's address carries a start and an end. The current pages were not seen.
- What framing headers the site's own pages send. No HEAD request was made after the 403.
- Whether the challenge meets every visitor or only clients it takes for bots. A person's browser most likely passes it. That was not tested.
- Whether the 403 was set off by the user agent, the network address or the lack of a browser.
- The sitemap.
- The company's legal name and where it is based.

## Requests made

citizenportal.ai, December 2, 2026. Two requests of the 30 allowed. Both carried the radar's user agent with the contact address.

| Time (UTC) | Request | Answer |
|---|---|---|
| 20:50:34 | `GET https://citizenportal.ai/robots.txt` | 200, plain text |
| 20:50:46 | `GET https://citizenportal.ai/` | **403**, Cloudflare challenge page. Stopped here. |

Nothing under `/auth/`, `/signup`, `/free/signup` or `/go?` was requested. No address with `fromTopic=` was requested. No account was made, no form was sent and no terms were accepted. No other tool was pointed at their site after the 403.

Web searches, through a search tool's index: 14. They asked for the terms, the privacy policy, API and embed pages, the plans page, topic pages, the Ballotpedia partnership and the six test counties by name. No page was opened from the results.
