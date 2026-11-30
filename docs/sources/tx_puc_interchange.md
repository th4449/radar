# PUC Interchange filings

- Source id: `tx_puc_interchange`
- Site: https://interchange.puc.texas.gov
- Checked: November 19, 2026
- Result: **cleared by the commission, November 30, 2026, with one condition: throttle.** No collector is written yet. The source stays `manual` until one is, and runs on the owner's word. Earlier: held as restricted while the commission's answer to a permission request was awaited.

## The commission's answer, November 30, 2026

The owner asked on November 23, 2026, whether the commission objects to a daily read of the filings search and the transmission certificate dockets, a copy of each filing with its address, time and hash, and a short factual summary with a link back. The request said one request every five seconds or slower, a named collector and a contact address. The commission's agency counsel answered on November 30, 2026, by email to the owner. The owner keeps the email. What it says, in substance:

- **Public filings are for public access and use.** Beyond general law, such as defamation, the commission puts no further limit on using them.
- **Throttle.** Automated tools that download at a high rate may be read by the commission's systems as malicious and blocked. Downloads should be throttled or metered.

The answer did not take up the two other questions: whether a method is preferred, such as the Filing Notification System, and limits on rate and hours. So the collector keeps the pace it promised, one request every five seconds or slower, reads once a day, and stops at the first refusal, as every collector does.

## What was verified

- **Robots rules.** `interchange.puc.texas.gov` has no robots file (404). `www.puc.texas.gov/robots.txt` allows everything for ordinary agents. No crawl delay on either.
- **Privacy policy.** It covers pages on both hosts. It says filings are public through the Interchange and may show up in search engines. It says traffic is monitored for attempts to upload, change or damage. It has nothing on robots, crawlers or scraping.
- **Link policy,** https://www.puc.texas.gov/agency/about/policies/linkpolicy/. It says all commission content is protected by copyright, and that site owners "should contact the PUCT to request permission to use or copy content". It also warns against placing a download burden on the commission's servers. Read twice.
- **What the site offers.** No login and no captcha on the home or search pages. Filing search is a plain form with control number, utility type, filing party, document type, dates and description. A daily filings search takes a date range. An example PDF answered a header-only request with no login.
- **Official alerts.** The commission runs a Filing Notification System that needs registration, and a page of control numbers issued in the last 15 days.

## Why this is held

The link policy is written for sites that link to the commission. It is a request, not a ban on access. Whether it reaches filings that utilities and other parties put on the public docket is not stated. We store a copy of each document so every alert traces to the exact record, which is the kind of copying the policy asks about. One email to the commission would settle it.

## Options for the owner

1. Ask the commission whether a nonprofit may archive public filings from the Interchange with attribution. Recommended.
2. Decide that public docket filings are outside that policy and mark the source allowed.
3. Register a reviewer for the Filing Notification System and treat this feed as manual.

## Not verified

- Search result pages: layout, paging and whether they need JavaScript. No search was submitted.
- The Interchange retrieval FAQ.
- The Filing Notification System's sign-up terms.
