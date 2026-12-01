# Commercial job sites: Indeed, LinkedIn and Glassdoor

- Source id: `us_commercial_job_sites`
- Pages: https://www.indeed.com/legal, https://www.linkedin.com/legal/user-agreement, https://www.glassdoor.com/about/terms.htm
- Checked: December 1, 2026
- Result: **restricted.** Indeed's and LinkedIn's terms bar scrapers and bots, and Glassdoor answered with a captcha page.
- Layer: signal

Only robots files and terms were read. No listing was fetched, as the review set out.

## What was verified

### Indeed

- **Robots rules.** `https://www.indeed.com/robots.txt`, read with curl: 605 lines. The group for unnamed agents opens `/` but closes `/viewjob` and `/m/viewjob`, the job pages, along with `/advanced_search`, alerts and job paths for many other countries. Named search and AI agents get their own groups.
- **Terms.** Indeed's Terms of Service, last updated September 29, 2026, read with a web reading tool (WebFetch) in three parts. Section 21, Site Rules, bars using "any automated system (bots, scrapers, spiders, AI or Agentic AI) to access, data-mine, or submit content to the Site". It adds that Indeed "conditionally grant[s] permission to crawl the Site solely as outlined in our robots.txt file", and then says you may not crawl, scrape or copy. It reserves the right to use technical measures against automated access. The affiliate policy bars storing job search content and passing results to third parties.

### LinkedIn

- **Robots rules.** `https://www.linkedin.com/robots.txt`, read with curl. It opens with a notice that automated access "without the express permission of LinkedIn is strictly prohibited", and points to an application by email and to crawling terms. The group for unnamed agents is `Disallow: /`.
- **Terms.** The User Agreement, effective November 3, 2025, read with the reading tool. Section 8.2 bars software, scripts or robots "to scrape or copy the Services". It bars copying or distributing information obtained from the Services. It bars bots or other unauthorized automated methods.

### Glassdoor

- **Robots rules.** `https://www.glassdoor.com/robots.txt`, read with curl. For every agent it closes `/jobview/`, some job listing forms and `/about/terms/`, among others.
- **Terms.** The reading tool got 403. One curl request with the radar's user agent got 403 and a page titled "Security | Glassdoor" with a captcha. The terms were not read. Nothing more was tried.

## What it could tell the radar

- These sites carry many postings that also sit on the employers' own career pages. The employer's page is the better source where its host allows it. See [us_ats_job_boards.md](us_ats_job_boards.md).
- A person can still search these sites by hand for a watched town. A posting is an employer's advertisement, not a public record in the usual sense.

## What was not verified

- Glassdoor's current terms. The page was behind a captcha.
- Whether Indeed or LinkedIn would grant written permission. No one asked.
- The rest of Indeed's terms past the third part read. About 48,000 characters at the end were not read.
