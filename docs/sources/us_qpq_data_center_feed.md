# QPQ Tracker study of who paid for the data centers: its feed for the radar

- Source id: `us_qpq_data_center_feed`
- Feed: https://www.purchasingpolicy.org/api/v1/data-centers/feed?state=TX and `?state=MI`
- Checked: December 1, 2026
- Result: **allowed once the site's change is merged.** The feed and the robots rule that opens it to the radar are on the branch `feat/radar-data-feed` of the QPQ Tracker's repository. Until that branch reaches the site, the live robots file bars `/api/` and the radar's fetcher refuses the path.
- Layer: baseline. Money figures for a state, not sites and not signals.
- Collector and parser: `collectors/us/qpq_data_center_feed.py`. Processing: `pipeline/study_money.py`.
- Fixtures: `tests/fixtures/us_qpq_data_center_feed/feed-TX.json` and `feed-MI.json`, one request each to a local copy of the site running the branch, December 1, 2026, reading the hosted study.

The QPQ Tracker is a project of the same organization as the radar. On December 1, 2026 the owner asked to connect the two and said they could change the site's robots rule for any connection.

## What was built on the study's side

- **The feed** at `/api/v1/data-centers/feed`. Without `state` it lists the study's 61 payers with giving by state. With `state=TX` it gives Texas's total, its largest payers, its twelve largest recipients and its data center measures. It reads one cached row of the study, rebuilt nightly, and is cached for an hour.
- **The robots rule.** A group for the agent `DataCenterRadar` allows `/` and `/api/v1/data-centers/feed` and disallows the same expensive paths as everyone. The longer allow wins over `Disallow: /api/` under RFC 9309. Checked with the radar's own parser (Protego) against the local copy: the feed is allowed to the radar and refused to any other agent, and `/api/v1/search` stays refused to both.
- **Not yet live.** A push to the site's main branch was not made. The branch waits for the owner.

## What the feed holds

Read from the fixtures.

- **Texas:** $6.18M in 1,313 contributions from 20 payers to 264 recipients, January 2023 to September 2026. Seven measures, among them SB 6 of the 89th Legislature on large loads and two directives of the governor in 2026.
- **Michigan:** $2.14M. Nine measures, among them two commission cases on utility contracts for data centers, bills on the sales and use tax exemption and a township's rezoning decision.
- **Recipients** are officeholders and candidates, with their office where the study gives it. They are public officials, not private individuals.
- **The study's caution:** "The tracker does not assert that any donation caused any outcome." The parser stops if that sentence changes, and the site shows it with the figures.

## What the radar keeps

- A copy of each state's feed with its address, retrieval time and hash.
- From it: the state's total, the largest payers, each recipient's name, office, total and page in the study, and each measure's title, type, status, date and official link. Party and votes are not kept.
- A new copy is stored only when what the radar keeps changes, not when the study's build time does.
- Links are checked: a recipient must lead to an entity page of the study and a measure to a web address.

## What was not verified

- A request to the live feed. It is not live.
- How the figures behave when the study's nightly rebuild fails.
