# Michigan enterprise data center sales and use tax exemption

- Source id: `mi_msf_data_center_exemption`
- Page: https://www.michiganbusiness.org/services/data-center/
- Checked: December 1, 2026
- Result: **restricted.** The law bars the Michigan Strategic Fund from disclosing any certificate holder, and the MEDC's site answered the radar with a Cloudflare challenge.
- Layer: context.

## What was verified

- **The law.** Two sections, read with a web reading tool on `legislature.mi.gov`:
  - MCL 205.54ee, General Sales Tax Act. Added by 2015 Act 251 and amended by **2024 Act 207**, effective April 17, 2025.
  - MCL 205.94cc, Use Tax Act. Added by 2015 Act 252 and amended by **2024 Act 181**, effective April 2, 2025.
  - The 2015 acts exempt "qualified data centers", which host data for other companies. The 2024 acts add "enterprise data centers" that hold a certificate.
- **Who certifies.** An applicant applies to the Michigan Strategic Fund on its form. The fund or its designees, which may include fund and MEDC staff, act within 120 days. The text does not require a board vote.
- **Thresholds for an enterprise data center,** from 205.54ee: at least $250 million in capital investment and at least 30 new full-time jobs at 150% of the regional median wage. Municipal water. Clean energy equal to 90% of forecast use. Green building certification within 3 years. No local property tax break unless each affected local unit approves by resolution.
- **Deadlines.** No new certificates after December 31, 2029. The exemption runs to December 31, 2050, or 2065 on a brownfield or former power plant site.
- **Confidentiality.** Section 205.94cc(7) says the fund "shall not disclose any information that is not aggregated", nor information that could identify a specific person or data center. The exceptions are copies sent to the Department of Treasury and the facility's annual reports to it. The sales tax section reads the same way, as summarized.
- **The only public report** in the sales tax section is a job count for qualified data centers, due April 1, 2022 and April 1, 2026. A "Qualified Data Centers Jobs Creation Report" dated December 12, 2025 appears in search results on michiganbusiness.org. It was not opened.
- **The MEDC's page** answered 403 with `cf-mitigated: challenge`. Its guidelines PDF, seen in search results, was not opened. See [mi_msf_board.md](mi_msf_board.md) for robots and terms.
- **Requests.** One to `www.legislature.mi.gov/robots.txt`, which answered 404. Two statute pages through the web reading tool. Two other statute hosts failed in the tool, one on a certificate error and one refusing the connection. They were not retried.

## What it could tell the radar

- **No site-level signal.** The law keeps certificate holders secret.
- **One local trace.** An enterprise data center that wants a local property tax break needs a resolution from each affected township, city, village or county. That resolution is a local record. The township and county agendas the radar already reads are where it would show.
- The aggregate job report gives statewide context only.

## For a tax break tracker

- This exemption gives no amounts, years or jobs by project. The fund may not publish them.
- A project's local resolution, or a board item for a different incentive, may name it. See [mi_msf_board.md](mi_msf_board.md).

## What was not verified

- The MEDC guidelines, the application form and whether the MEDC publishes a count of certificates.
- The contents of the December 2025 job report.
- Whether Treasury publishes anything about the exemption. The law sends Treasury copies of certificates. It was not checked whether Treasury may disclose them.
- Bills introduced in 2026 to change these sections, such as HB 5785. Their status was not checked.
