# VEDP data center tax agreements, released under a records request

- Source id: `va_vedp_exemption_agreements`
- Publisher: Virginia Economic Development Partnership (VEDP)
- Address in the source list: https://www.vedp.org/sites/default/files/2018-05/Data%20Center%20Sales%20and%20Use%20Tax.pdf, the agency's own packet on the exemption. It is not where the files came from. The files have no public address.
- Received: December 3, 2026
- Result: **loaded by hand, for reviewers only.** No program asks any site. Nothing here makes a signal or changes a score.
- Layer: context

## What the release is

The agency released 51 PDF files under a public records request. The organization received them on December 3, 2026 as one zip file, saved at 2:59 p.m. Eastern. That time is the stored retrieval time of every file.

- 49 are memoranda of understanding for the data center retail sales and use tax exemption, Section 58.1-609.3(18) of the Code of Virginia. A company must sign one with VEDP before it claims the exemption.
- 1 is a closeout letter. VEDP ends one of those agreements in it.
- 1 is an agreement under a different program: income tax apportionment under Section 58.1-422.2. It names no locality.
- By the locality each file names: 33 Loudoun County, 17 Prince William County, 1 none.
- Dated May 5, 2011 to July 8, 2026.
- 1,043 pages and 446 MB. Most files are scans. The largest is 39.7 MB.

## What was verified

- **Each file was read by a person's rules, not by a guess.** The pages were turned to text by OCR. The company, the locality, the date, the investment floor, the jobs floor and the performance date were read from that text. Where the text was missing or a day was written in by hand, the page image was read. The note on each row says so.
- **The file's own words win over its name.** A file name often gives a later owner or a different date. The row keeps the company as the agreement names it and puts what the file name adds in the note.
- **Hashes.** Each file's SHA-256 is in the table. The loader refuses a file whose hash differs.
- **The agency's packet.** `https://www.vedp.org/robots.txt` was read on December 3, 2026 and does not bar `/sites/default/files/`. The packet was opened once with the radar's user agent: 8 pages, last changed September 13, 2026. It states the rule the agreements follow: a company "must enter into a memorandum of understanding (MOU) with the Virginia Economic Development Partnership".

## What one row says

One file is one row in `tax_agreements`: the county, the kind of form, the company as named, the date, the capital investment floor, the new jobs floor, the performance date and a note.

- 49 of the 51 files give a capital investment floor of $150 million. One gives $250 million. One reads "at least $150,250,000 million, which is more than $150 million", and the row keeps it as written.
- 50 files give a floor of 50 new jobs. The income tax agreement gives none.
- The closeout letter repeats the floors of the agreement it ends and gives what the company reported: $134,257,173 of capital investment, no new jobs and $0 of exempt equipment.

## What it cannot say

- **No parcel and no address is tabled.** An agreement names a county. It does not say where in the county.
- **The company is often a holding company.** The name in an agreement may not be the name on a building or a zoning case.
- **A floor is a promise, not a result.** No file but the closeout letter says what was built, how many people were hired or what tax went uncollected.
- **It is not the whole program.** The files are what the agency released. Whether every agreement was released is not known.

## What was not verified

- The release letter and the request are not among the files. The date of the request, its wording and any exemption the agency cited are not recorded here.
- The redactions are the agency's. What is under them is not known.
- Two rows carry "Check" in their note. One agreement's performance date is missing from the file's text. One performance date's day was read by OCR from a scan.
- The agency site's terms of use were not read. Nothing is taken from the site.

## Names of people

The agreements carry the names and signatures of company officers and state officials. The table holds companies only. No person's name is copied into the database. The files themselves are stored whole, as released.

## Where it is kept

- **The files** are in the archive under their hashes, like every stored document. They are not in this repository. Neither is the table.
- **Who may open a file.** An approved reviewer or an administrator, after signing in. A released file has no agency address a reviewer could open instead, so the database lets a reviewer open the stored file of an agreement. It is the archive's only policy and it reaches no other file. See `db/migrations/20261203000003_tax_agreements.sql` and `tests/db/test_tax_agreements.py`.
- **Who may read a row.** The same people. No public page, count or function reads the table.
- **The page.** The reviewers' Virginia page lists the agreements under each county.

## How it is loaded

See `pipeline/agreements.py` and `docs/runbook.md`.

1. Every row is checked before anything is stored: the file is there, its hash is the table's, the county is one of the state's or "none named", the date is a date.
2. One bad row stops the load with nothing written.
3. Loading the same release again changes nothing. A row corrected in the table replaces what was stored for that file.

## For the owner

- **The table is one person's reading.** A reviewer who opens a file and finds a row wrong should say so. The table is corrected and loaded again.
- **These are reference records.** Whether an agreement should ever count toward a site is a scoring decision. It has not been made.

## Requests made, December 3, 2026

- www.vedp.org: the robots file and the packet. Two requests with the radar's user agent, six seconds apart.
