# Michigan LARA business entity records (MiBusiness Registry)

- Source id: `mi_lara_business_entities`
- Page: https://mibusinessregistry.lara.state.mi.us/
- Checked: December 1, 2026
- Result: **manual.** The registry answered the radar's request with a Cloudflare challenge.
- Layer: company.

## What was verified

- **The system changed.** LARA's news release of June 30, 2025, seen in search results, says the MiBusiness Registry Portal replaced the old COFS system. The old search host, `cofs.lara.state.mi.us`, did not answer a request for its robots file.
- **Robots rules.** `https://mibusinessregistry.lara.state.mi.us/robots.txt`, read with curl, answered 200. It is Cloudflare's managed file.
  - For every agent: `Allow: /` with `Content-Signal: search=yes,ai-train=no,use=reference`.
  - The file's preamble says that accessing the site means agreeing to those signals.
  - 60 named crawlers and agents are closed out with `Disallow: /`. Among them are ClaudeBot, Claude-User, Claude-SearchBot, FireCrawl, FirecrawlAgent, GPTBot and ChatGPT-User.
  - The radar's agent is not named, so robots alone would allow it.
- **The site refused.** One request for the home page with the radar's user agent answered 403 with the header `cf-mitigated: challenge` and a page titled "MiBusiness Registry Portal - Error Page". Nothing else was tried. The search pages were not reached.
- **Web reading tools were not used** on this host. Its robots file closes the agents those tools identify as.
- **Terms.** The registry's own terms could not be read behind the challenge. LARA is a State of Michigan department. The Michigan.gov policies bar automated access without a written agreement. See [mi_state_of_michigan_terms.md](mi_state_of_michigan_terms.md). Whether those policies cover this host was not confirmed.
- **No official bulk file was found.** Search results showed LARA's monthly counts of new corporations and LLCs by fiscal year, and a table of total entities as of October 1, 2026. Both are counts on Michigan.gov, not lists. Third parties sell Michigan entity data. That is not a state release and was not considered.

## What it could tell the radar

- A new Michigan LLC with a project code name or "data center" in its name, its filing date and its resident agent. That would be an early company-level sign.
- Michigan records give a registered office address, which ties loosely to a county.

## Why it is manual

- The challenge is a block. The radar does not work around a block.
- A person can search the registry in a browser when a reviewer needs one company's record.

## Options for the owner

1. **Keep it manual.** A reviewer looks up a company by hand when a lead names it.
2. **Ask LARA's Corporations Division** whether it sells or sends a periodic list of new entities. Not asked.
3. Rely on local records first. A township agenda or a rezoning request may name the project company.

## What was not verified

- The registry's search pages, their fields and any terms shown there.
- Whether LARA offers bulk data or a new-filings list on request.
- Whether the challenge applies to every program or only to some connections.
