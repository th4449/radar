# National Labor Exchange (NLx) and its Research Hub

- Source id: `us_nlx_jobs`
- Pages: https://usnlx.com/ and https://nlxresearchhub.org/data-access
- Checked: December 1, 2026
- Result: **restricted.** The job site's terms allow only personal job seeking, and the Research Hub is paused and open only to state labor offices and some nonprofit research. It bars sharing any single posting.
- Layer: signal

## What was verified

- **Who runs it.** The job site calls NLx a partnership of DirectEmployers Association and the National Association of State Workforce Agencies (NASWA), set up in 2007. Its terms say DirectEmployers owns and operates it.
- **Robots rules, job site.** `https://usnlx.com/robots.txt`, read with curl: `Allow: /` for every agent, with `Disallow` for paths containing `feed/` and `feeds/`. It lists a sitemap. The feeds are closed and the pages are open.
- **Terms, job site.** `https://usnlx.com/terms/`, read with a web reading tool (WebFetch). No sentence names robots or scraping. Section 8 grants a job seeker the right to use the site "only for your personal use seeking employment opportunities for yourself", and to download a single copy for personal, noncommercial use. Section 11 says that outside those licenses you may not reproduce, display or distribute the content. A watch list built from the listings is outside both licenses.
- **Robots rules, Research Hub.** `https://nlxresearchhub.org/robots.txt` is Squarespace's standard file. It closes `/api/`, `/search`, account pages and some query forms for every agent.
- **Data access page.** `https://nlxresearchhub.org/data-access`, read with the reading tool. Access is for "use cases as approved by the NLx Data Trust Governance Board". It says data "is currently only authorized for state workforce agency Labor Market Information (LMI) efforts" and some nonprofit research. Requests are paused. A new access model starts in 2027.
- **Terms of data use.** The request form at `https://form.jotform.com/232134521930042`, read with the reading tool. Only people named on a signed data use agreement may view raw postings. Users may not pass the data to a third party. Summaries, dashboards and code may be shared "so long as individual job posting records cannot be identified". Delivery is by API or by files on a secure server.
- **NASWA's page** for the Hub says data comes daily or in monthly files. It names no fee.

## What it could tell the radar

- NLx gathers postings from state job banks and employers in one place. In principle it holds the Texas and Michigan postings in one format, with a city and an employer.
- The radar's use is the opposite of what the Hub allows. A signal is one posting at one place. The Hub's terms bar showing any posting that can be identified.
- A posting is an employer's advertisement, not a public record in the usual sense.

## What was not verified

- Whether WorkInTexas and Pure Michigan Talent Connect send their postings to NLx. The job site says state agencies take part, but neither state was checked.
- The fields in the Hub's data, such as county or ZIP code. The pages do not list them.
- Whether a public-interest project like the radar would qualify under the 2027 model. Nothing was sent to NASWA.
- The job site's search pages. None was fetched.
