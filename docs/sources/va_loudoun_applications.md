# Loudoun County land-use applications

- Source id: `va_loudoun_applications`
- Layers: https://logis.loudoun.gov/gis/rest/services/COL/PlanningZoning/MapServer/3 (Legislative Applications) and https://logis.loudoun.gov/gis/rest/services/Projects/LOLA_DATA/MapServer/0 (LOLA plans)
- Checked: December 2, 2026
- Result: **allowed. Built and switched off.** No robots file, and the County's terms are a liability disclaimer only. The source stays `manual` until Virginia is set up as a state and the owner switches it on.
- Layer: signal (land-use application)

## What was verified

- **Robots rules.** `https://logis.loudoun.gov/robots.txt` answered 404 to the radar's reader. The host publishes none.
- **Terms.** The GIS Disclaimer at https://logis.loudoun.gov/loudoun/disclaimer.html, read with curl, says in full: "Loudoun County is not liable for any use of or reliance upon this map or data, or any information contained herein. While reasonable efforts have been made to obtain accurate data, the County makes no warranty, expressed or implied, as to its accuracy, completeness, or fitness for use of any purpose." Nothing on programs, reuse or credit.
- **The service.** `COL/PlanningZoning/MapServer?f=json` gives its credit as "Loudoun County, Virginia" and its abilities as Map, Query and Data.
- **Legislative Applications.** The layer's own description: approved legislative applications "with the boundary at the time of application approval", among them commission permits, plan amendments, rezonings and special exceptions. Fields: number, name, project name, approval date, description, type. One page holds up to 1,000 rows.
- **LOLA plans.** Every plan and application the County tracks: number, name, type, status, the date filed and a free-text description. One page holds up to 10,000 rows. **It also holds `AssignedTo` and `AssignedEmail`, the County employee a plan is assigned to. The radar never asks for those two fields.**
- **Two queries, December 2, 2026,** five seconds apart, asking for rows whose name or description says "data center", "datacenter" or "data ctr":
  - Legislative Applications, all dates: 41 rows, 13,961 bytes. The newest approval is June 16, 2026.
  - LOLA plans filed since December 2, 2024: 148 rows, 96,169 bytes. By type: 44 engineering plans, 27 zoning letters, 24 plats, 16 special exceptions, 11 performance bonds, 7 legislative applications, 5 planning letters, 4 floodplain, 2 commission permits and one each of a plan amendment, a zoning concept plan amendment, a zoning map amendment, a zoning ordinance amendment and a pre-application meeting.
- **Free text names people.** One zoning letter's description named the person asking and another gave a phone number. Descriptions are searched for terms and never copied into a signal, the stored copies are marked `personal_rows`, and the test fixture has every letter's description replaced.

## What it tells the radar

- **A land-use decision, in the County's words.** A rezoning, special exception, commission permit, plan amendment, zoning ordinance amendment or pre-application meeting whose own name or description says data center. The plans layer shows it when it is filed. The legislative layer shows it once approved.
- **What is left out.** Engineering plans, plats, bonds, floodplain studies and letters. They follow a decision already made, and one project files many.
- **What it cannot say.** No applicant, owner or acreage. An application can name a data center in passing, for a substation or a road. The record page behind each plan says more, and a reviewer opens it.

## How the collector works

See `collectors/va/loudoun_applications.py` and `loudoun_applications_list` in `pipeline/signals.py`.

1. Once a week, two queries: each layer's rows that say data center, dated in the last 730 days. Fields named one by one. Since December 5, 2026 each row comes with the boundary the County draws for it, in longitude and latitude, thinned to about ten meters.
2. Each answer is stored as it came, restricted. A query the service refuses or cuts short stops the run.
3. Processing makes one `zoning_application` signal for each land-use application, dated by its filing or approval, in Loudoun County. A filing and its later approval are two records.
4. One point is kept from each boundary: the center of its largest part. It is stored with the signal as a `place` and puts the site on the map. It never groups records. Two applications side by side are two sites, held apart by the County's own numbers. A point outside the County's box is not kept.
5. A boundary that unrelated records share is not a place. See the next section.

## The stand-in shape, found December 5, 2026

The owner asked whether the map was accurate, with a picture of a marker in a Leesburg neighborhood. It was not.

- **What the County does.** The plans layer draws a record it has not placed on one small eight-sided shape in Leesburg, about 1.2 acres, centered near longitude -77.57832 and latitude 39.11724. On December 5, 2026, 20 of the 148 rows sat on it, under 12 unrelated names. Among them are two countywide rule changes, which have no one place.
- **What that did.** Five published alerts drew their marker there: two filings named Yondr Tarring, one named Belmont Innovation Campus, and the County's two countywide amendments on data center standards. Nothing in the five records points to that spot.
- **The rule now.** A point that rows under four or more different leading names share is set aside, and so is any point within about 50 meters of the recorded stand-in. The row keeps its record and loses its point. The signal says why it has no place. Twenty rows are set aside and 128 keep their boundary.
- **Records already stored.** The next copy read takes the place back from a signal that held a stand-in, keeps what it was and which copy took it, and clears the site's point. An older copy read again does not put it back. A later copy with a real boundary does. When the County's file has not changed, no next copy is stored. Then `python -m pipeline.process --again va_loudoun_applications` reads the stored copies once more under the rule. See the runbook.
- **The other markers.** Each of the other 26 Loudoun markers was tested: it falls inside the largest part of its own case's boundary. Several filings for one project share a spot, which is right.
- **Not checked.** The County's boundaries against any other map. A marker is the center of the land a case covers, not a building.

## What was not verified

- Whether the plans layer drops a row when an application is withdrawn.
- How long after a filing the layer shows it.
- The County's record pages (LandMARC). They were not opened in this check. The plan's id forms the address a reviewer follows.
- Whether the center of a boundary falls on the land the application is about. A boundary of several parts gives the center of its largest part. Nobody compared the points against the County's map viewer.

## Requests made, December 2, 2026

- logis.loudoun.gov: robots, the two layers' descriptions, the service description, the disclaimer page and the two queries. Seven requests with the radar's user agent, at least five seconds apart.

## Requests made, December 5, 2026

- logis.loudoun.gov, for boundaries: the two layers' descriptions, the two queries with boundaries, and two local runs of the two queries. Eight requests with the radar's user agent, at least five seconds apart, robots read before each batch. Both layers hold polygons. Legislative Applications answered 41 rows, each with a boundary, in 23,512 bytes. The plans layer answered 148 rows, each with a boundary, in 145,986 bytes.
