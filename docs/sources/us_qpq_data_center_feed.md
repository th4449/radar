# QPQ Tracker study of who paid for the data centers: its feed for the radar

- Source id: `us_qpq_data_center_feed`
- Feed: https://www.purchasingpolicy.org/api/v1/data-centers/feed?state=TX, `?state=MI` and, since December 6, 2026, `?state=VA`
- Checked: December 1, 2026
- Result: **allowed, and read weekly.** The feed and the robots rule that opens it to the radar went live on the study's site on December 1, 2026, and the first run stored Texas and Michigan that day. The sections below were written before that and say so where they describe the branch. See `config/sources.yaml` and `docs/progress.md` for the day it was switched on.
- Layer: baseline. Money figures for a state, not sites and not signals.
- Collector and parser: `collectors/us/qpq_data_center_feed.py`. Processing: `pipeline/study_money.py`.
- Fixtures: `tests/fixtures/us_qpq_data_center_feed/feed-TX.json` and `feed-MI.json`, one request each to a local copy of the site running the branch, December 1, 2026, reading the hosted study. `feed-VA.json` is one request to the live feed on December 6, 2026, with the radar's user agent.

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
- From it: the state's total, the largest payers, each recipient's name, office, total and page in the study, and each measure's title, type, status, date and official link. Party is not kept. Votes were not kept until December 6, 2026. See below.
- A new copy is stored only when what the radar keeps changes, not when the study's build time does.
- Links are checked: a recipient must lead to an entity page of the study and a measure to a web address.

## What was not verified

- A request to the live feed. It is not live.
- How the figures behave when the study's nightly rebuild fails.

## Virginia and votes, December 6, 2026

On the owner's word. The owner asked that a reader can click a built data center and see the political money, the tax breaks and the officials around it, and chose to use this feed now and a map of the study's money later.

- **Virginia is read,** a third request each week. The fixture gives $36.4M in 1,668 contributions from 7 payers to 231 recipients, January 2023 to October 2026, twelve largest recipients and 14 measures.
- **Votes are kept.** For each of the twelve recipients the feed lists votes on the study's measures. The radar keeps the measure's title, the position, the day and how the measure ended. A position the radar does not know stops the run. Party is still not kept.
- **Where it shows.** On the page of one built data center. The page finds the study's payer for the operator the map names: the same name, or a family that `config/company_ties.yaml` joins it to with a filing. One is listed: Amazon Web Services to Amazon, from the State Corporation Commission's 2016 order in Case PUE-2015-00103. The page then gives that payer's total in the state, the recipients among the twelve that it gave to and each one's count of yes and no votes.
- **What it is not.** These are state officials and state measures. The feed holds no county board vote and nothing about one building. The page says so, and it carries the study's caution once. A payer's giving is shown beside a data center because of a company name. It does not show the giving had to do with that data center.
- **Only the twelve largest recipients.** A payer's gifts to anyone else in the state are in its total and not in the list.
- **On the hosted database since December 6, 2026.** The run started by hand that day stored three new copies, one for each state, each with votes.

## Requests made, December 6, 2026

- www.purchasingpolicy.org: the Virginia feed once, with the radar's user agent, for the fixture. The robots file was not read again for that one request. The rule that opens this path was checked on December 1, and the collector reads the robots file itself on every run.
- December 6, 2026, the hosted run after going live: the three states' feeds once, at the radar's usual pace.
