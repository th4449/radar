# PUC Interchange filings

- Source id: `tx_puc_interchange`
- Site: https://interchange.puc.texas.gov
- Checked: November 19, 2026
- Result: **cleared by the commission, November 30, 2026, with one condition: throttle.** A collector was written the same day, on the owner's word: `collectors/tx/puc_interchange.py`. Earlier: held as restricted while the commission's answer to a permission request was awaited.

## How the collector reads it

Pages read on November 30, 2026, in a browser and with the collector's own agent. Both are plain HTML. Neither needs a script, a login or a captcha.

- **The daily filing list,** `/search/dailyfilings/?DateFiledFrom=…&DateFiledTo=…&UtilityType=E`. One page a day lists every electric filing: control number, item, item type, date, utility type, filing party and description. A weekday holds about 80 to 110 rows, all on one page. It says "N filing(s)".
- **The docket search,** `/search/dockets/` with a date range and `FilingDescription`. It lists each docket with a filing in the range whose description holds the words: control number, how many filings matched, the utility and the case style. It says "N record(s) found". The site's own form sends the dates as `MM/DD/YYYY 00:00:00`. A plain ISO date returns nothing.
- **A docket's own page** can list thousands of filings: docket 59475 lists 6,681 and its page is over 1 MB. Most are comments from members of the public. The collector never asks for it. It is linked for a person to read.

A run asks for the last seven daily lists, one request every five seconds or slower. A list is kept as its rows whose description holds "data center", "datacenter" or "large load", **without the filer**, because filers are often private people. Each term found on a day leads to one docket search for that day and term, which is kept whole: it names a utility and a case style, not a filer. No filing is downloaded.

A signal is made from a docket search for each of the 30 Texas counties its case style names. The reason is the term in the filing's description. A docket whose case style names no county makes no signal, nor does one whose utility may be a person or is unclear, such as a commission office. A case style that asks for a certificate or a transmission line makes a transmission filing. Any other makes a commission docket. A docket naming more than two counties counts for half in each.

**What to expect.** Over September to November 2026 a "data center" search found seven dockets. Six were statewide reviews, rules or complaints that name no county. One, 59475, a 765-kV line from Bell County to Tom Green County, names four of the 30 counties: a resident's comment in that docket used the words. This source will make few signals. Each is a lead for a reviewer, not a site.

**Live check, November 30, 2026:** a dry run by hand read 7 daily lists and 1 docket search, status ok, no errors, nothing kept.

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

- A results page long enough to run to a second page. None seen. The parser stops with a layout error if one does.
- Whether "large load" floods the searches. It is common in ERCOT dockets. The term costs at most one search a day.
- The Interchange retrieval FAQ.
- The Filing Notification System's sign-up terms.
