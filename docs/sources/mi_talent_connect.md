# Pure Michigan Talent Connect, the state's job bank

- Source id: `mi_talent_connect`
- Page: https://jobs.mitalent.org/job-search
- Checked: December 1, 2026
- Result: **manual.** The robots file closes the job detail pages, and the terms grant no right to reuse material that employers supply.
- Layer: signal

## What was verified

- **Who runs it.** The terms page names the Michigan Department of Labor and Economic Opportunity, Workforce Development (LEO-WD).
- **Robots rules, main host.** `https://www.mitalent.org/robots.txt` answered 404. That host publishes no robots file.
- **Robots rules, job host.** `https://jobs.mitalent.org/robots.txt`, read with curl. For every agent it closes `/job-seeker/job-details/`, with the comment "Added to block bots from crawling the job details". It also closes `/Feedback/` and a bot trap at `/bot-trap/`. It bars a list of site copiers, wget among them, from the whole site. The search pages are not closed.
- **Terms.** `https://www.mitalent.org/terms-and-conditions`, read with a web reading tool (WebFetch). Nothing in it names robots, scraping, feeds or APIs. The Copyrights section lets a person copy LEO-WD's own material for personal, noncommercial use with the notice kept. It leaves out material owned by other content providers. Job postings come from employers, so that permission does not reach them. Commercial reproduction needs LEO-WD's written permission.
- **The search works without an account.** One search was sent by plain request, statewide, for "data center". The result page loaded without signing in and showed no captcha. Each row gave a title, an employer, a city, a ZIP code, a posted date and a short excerpt. Each title links to a job detail page, which the robots file closes.
- **The test search did not filter.** The page said "16 Job(s) matched your search" and also "There were errors in your form submission". The rows were restaurant and hospital jobs. The keyword was not applied.
- **How the search works.** The advanced search is an ASP.NET form sent by POST, with fields for keywords, city, ZIP code, radius, company and state. There is no county field. Results come back at `/job-seeker/jobsearch-results/`, tied to a session.
- **Requests.** Nine across the two hosts. Five went by curl: two robots files, the job search page and two search attempts. Four went by the reading tool: the terms page twice, the home page and the job host's root. The first search attempt failed with 411 on a redirect.

## What it could tell the radar

- A posting names a city and a ZIP code. The city meets a county through `config/mi_places.csv`.
- A person can run a search for "data center technician" or "critical facilities" with a ZIP code and a radius, and read the rows.
- A posting is an employer's advertisement, not a public record in the usual sense. It can change or vanish.

## What was not verified

- Whether a keyword search returns matching jobs when sent by a person in a browser. The plain request did not apply the keyword.
- Whether the State of Michigan's own website policies, which bar automated access to Michigan.gov, also bind this site. See [mi_state_of_michigan_terms.md](mi_state_of_michigan_terms.md). The site is on its own domain and its terms do not mention them.
- Whether LEO-WD offers a feed or bulk file of postings on request.
- The software vendor. The pages do not name one.
