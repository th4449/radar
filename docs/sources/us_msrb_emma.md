# MSRB EMMA municipal bond disclosures

- Source id: `us_msrb_emma`
- Page: https://emma.msrb.org/
- Checked: December 1, 2026
- Result: **restricted.** The robots file refused our request and the terms bar crawling, scraping and systematic downloading of EMMA without the MSRB's permission.
- Layer: signal, if it were open. Each filing names one issuer and one bond issue.

## What was verified

- **Robots rules.** `https://emma.msrb.org/robots.txt` answered our plain request, sent with the radar's user agent, with 403 Forbidden. It was asked once. It was not retried and no other way in was tried.
- **Terms.** The MSRB's website terms of use, at https://www.msrb.org/Municipal-Securities-Rulemaking-Boards-Website-Terms-Use, last updated January 2, 2026, read with a web reading tool (firecrawl). They cover msrb.org, "its subdomain emma.msrb.org" and EMMA Labs.
- **What the terms bar.** Users may not use "any data mining, crawling, 'scraping', robot or similar automated or data gathering or extraction method". The same sentence also bars "any manual process" used to monitor or copy the site, or to "systematically download or store Content", unless the MSRB authorizes it. A separate clause bars programmatic collection of links.
- **Permission.** The terms say to write to the MSRB's External Relations office or to MSRBSupport@msrb.org to ask for other uses.
- **Paid feeds.** The terms say some data is available "by subscription, for a fee". The MSRB publishes specifications for a primary market subscription service. Its price and terms were not read.
- **Third-party data.** The terms carry separate limits for ratings and pricing data from Moody's, S&P and IHS Markit shown on EMMA. Those limits are stricter than the MSRB's own.

## What it could tell the radar

- **Official statements.** Every new municipal bond issue in both states is filed here, including water district, municipal utility district and industrial development corporation bonds. A district's official statement often names its developer and its largest taxpayers. A data center campus inside a new district would show up there by name.
- **Continuing disclosures.** Annual reports and event notices for bonds already sold. A new large taxpayer or a change in a utility's load can appear in these.
- **Ties to a county.** Each issuer has a state and a name. The county is in the documents, not in a field that was confirmed.
- **What it cannot show.** Debt that is not a public bond, such as a bank loan to a developer. Projects that are financed without any public issuer.

## What was not verified

- Whether EMMA shows a captcha or a click-through on first visit. The site was not opened.
- The price of the subscription feeds and whether their license would allow a public project to republish what it finds.
- Whether the MSRB grants permission for low-volume monitoring by a public-interest project. Not asked.
- Whether a person reading a few filings by hand for a specific lead counts as the "manual process" the terms bar. The terms aim at systematic copying. Ask the MSRB before building any routine around it.
