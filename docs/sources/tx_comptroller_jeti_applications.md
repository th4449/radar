# Comptroller JETI (Chapter 403) applications

- Source id: `tx_comptroller_jeti_applications`
- Page: https://comptroller.texas.gov/economy/development/prop-tax/jeti/applications.php
- Checked: December 1, 2026
- Result: **allowed in part.** Each application's detail page is on the main Comptroller host, which robots allows. The list of applications and the documents themselves sit on the two hosts already held in [tx_comptroller_local_agreements.md](tx_comptroller_local_agreements.md).
- Layer: signal for a new application, context for the incentive.

## What was verified

- **Robots rules.** `https://comptroller.texas.gov/robots.txt`, read with curl, answered 200. It closes every folder with `Disallow: /*/` and opens `/economy/`, `/taxes/` and `/transparency/` among others. The JETI pages are under `/economy/`.
- **The main host answered.** On November 23, 2026 the same robots file answered 403 to the radar's collector three times. See [tx_comptroller_data_centers.md](tx_comptroller_data_centers.md). This time it answered 200 to curl with the radar's user agent. Why it changed was not verified.
- **Reuse.** The Comptroller's privacy and security policy calls information on its sites public domain. It has no sentence about automated access.
- **The list page holds no rows.** It is an empty frame. A script fills the table from `https://api.comptroller.texas.gov/open-data/v1/tables/jeti`. The page says the table lists projects with executed agreements, and that section 403.622(a) has the Comptroller post each application, map, economic benefit statement, amendment, agreement and biennial compliance report.
- **The detail pages hold rows.** `application-details.php?id=J0050`, fetched with curl, is plain HTML. It gives the number, school district and applicant ("J0050, Lamar CISD, Tesla, Inc."), and each document with its posted date: application August 6, 2026, two supplements and a recommendation August 31, 2026.
- **The documents are held.** Each document link points to `https://assets.comptroller.texas.gov/open-data/jeti/`. `assets.comptroller.texas.gov/robots.txt` and `api.comptroller.texas.gov/robots.txt` both answered 403 again, one request each. The radar's fetcher stops there, as it does for the Chapter 312 files.
- **Program terms,** from the JETI home page, fetched with curl: a 10-year limit on school district maintenance and operations taxable value. Jobs and investment required by county population: 75 jobs and $200 million in counties of 750,000 or more, down to 10 jobs and $20 million under 100,000. Eligible projects are set by NAICS codes in the rules. A $30,000 fee goes to the school district.
- **Requests.** Five to the main host: robots, the list page, one detail page, the JETI home page and the Chapter 313 documents page. One to each held host.

## What it could tell the radar

- **A new application** names the applicant company and the school district. A school district ties to a county. That is an early, site-level sign when the applicant is a project company.
- **The posted dates** show where a project stands: application, supplements, recommendation, agreement.
- **For a tax break tracker,** the application and the agreement carry the investment, the jobs promised and the 10-year limitation. Those are in the PDFs, which are held.

## Whether data centers apply

- **Not verified.** The FAQ, read with a web reading tool, says all manufacturing projects and dispatchable electric generation are eligible, along with some water and research projects. It does not mention data centers. The NAICS list in the rules was not read.
- A data center's power plant could qualify as dispatchable generation even if the data center does not.
- Only one detail page was read, and it is a Tesla project. The list of applicants could not be read, so whether any is a data center is unknown.

## How a collector would work, if the owner approves

1. Walk the detail pages by number on the main host, `J0001` upward, once a month. Stop after three numbers in a row return no application. About 60 requests a month at today's count, five seconds apart.
2. Store each detail page with its address, time and hash. A new number or a new posted document is the event.
3. Do not call the data service on `api.comptroller.texas.gov` and do not fetch the PDFs on `assets.comptroller.texas.gov`. Both wait on the owner's decision about the held hosts.
4. Map the school district to its county with a district list kept in config.

Walking numbers is a small sweep. It is the owner's call whether that fits the rules, since the list page that would name the numbers cannot be read.

## Chapter 313, the program before JETI

- The Chapter 313 documents page, `/economy/development/prop-tax/ch313/agreement-docs.php`, is plain HTML on the main host. It lists 692 agreements with district, applicant, application date and first tax year.
- No applicant name held "data" in the saved copy. Most are wind, solar and chemical plants. Chapter 313 took no new applications after 2022.
- It is not worth a source note for the radar. It could feed a tax break tracker for older projects.

## What was not verified

- Whether data centers are eligible under the NAICS list.
- How many applications exist. The highest number seen in search results was J0050.
- The contents of any application PDF.
- Whether the detail page links every document named in section 403.622, such as maps and compliance reports.
- Whether a JETI agreement page names the county as well as the district.
