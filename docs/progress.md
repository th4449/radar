# Progress

Newest first. Each entry says what was built, what was verified live and what is still unverified.

## December 7, 2026 — Reviewed alerts get their own page

**The owner's words:** "Reviewed alerts should be a separate page, not on the front page."

- **New page.** `/alerts/` lists every reviewed alert, newest first, with links to each state's alerts and to the alert sign-up. "Reviewed alerts" is first in the site's menu.
- **Front page.** The alert list is gone from it. A link to the new page joins the links at the foot of the page.
- **Fixed.** The links at the foot of the front page, written yesterday, showed stray periods between them. They are gone.

**Verified.** The site's 218 tests, the type check, the build of 369 pages and the built-page test. In the local preview: the new page, its menu entry and the front page.

**Live.** On the owner's words "Yes, go live": pushed as `a28067f`, CI passed, and the site's pin moved to it. The live `/alerts/` page lists 70 reviewed alerts.

**Found live.** 13 Prince William County alerts approved on December 6 carry "land-use application" as both headline and body. The words were entered at the review desk. No code writes them. They lead the new page. Published alert text is left alone until the owner says otherwise.

**Rewritten.** On the owner's words "Rewrite them", the 13 got text built from each alert's one signal, in the Loudoun form. Headline: `Prince William County case REZ2026-00044, "Southgate South"`. Body: the case type, number, name and the date it was sent on for review, the name the County's list of data center campuses gives it, and "An application shows what was asked for. It does not show what was decided." Done in one transaction on hosted that stops unless it finds exactly 13. The guard kept each alert's publish time, approval and confirmation count. The audit log holds an `alert.edited` row and an `alert.text_rewritten` row for each, the second with the old text. Checked live: `/alerts/` shows the new headlines.

**Monitor, December 6.** Two sources needed a person: Ann Arbor's Legistar server answered HTTP 500, and Birmingham's robots refusal, closed by `38d20af`.

## December 6, 2026 — Pushed and live: a simpler radar

On the owner's words "Push" and then "Yes": both commits of December 6 went to `main`, CI passed, and the site's pin moved to `642128b`. The live Texas map shows two switches.

## December 6, 2026 — A simpler radar

**The owner's words:** "The radar should be slick and simple. Hide the function to toggle on drought signals, transmission lines and power plants. The primary use of the radar will be to signal to users that a data center is under discussion. The Ux/ui should have less verbiage on it."

- **Hidden.** The drought shade, power plants and transmission lines are no longer offered on the map. They stay built behind one switch, `OFFERED` in `web/src/components/HeatMap.tsx`. A reader can still turn on built data centers and water service areas: the owner did not name those.
- **Home page.** It now leads with "Where data centers are under discussion", one sentence on what the radar reads and a box to get an alert. Reviewed alerts and upcoming meetings come first below the map.
- **Less text.** The map note, keys and figures, the alert list, and the state, county and data center pages are cut down. Each page keeps one disclaimer and the OpenStreetMap credit. The methodology no longer says a reader can turn on drought, plants or lines.
- **Tests first.** The tests for the map note and the marker note were changed to the new words and failed, then passed.

**Verified.** The site's 218 tests, the type check, the build of 368 pages and the built-page test. In the local preview: the state map shows two switches and no drought shade, and the home page holds at desktop and phone width.

**Not verified.** The pages with live data: the local database has no records from the past year, so the figures read zero. **Not pushed.**

## December 6, 2026 — Michigan's own sites: Birmingham closed

**On the owner's word:** "Yes, record it".

- **Cause.** The scheduled run of `mi_agendas_own_sites` ended partial. A Birmingham Planning Board agenda was sent on to its Revize file host with `?t=` after `.pdf`, which that host's robots rule bars. The reader refused it and stopped asking the site. It is the Sylvan Lake case of December 3.
- **Checked.** The host's robots file read once with the collector's name, and the address held against it with the collector's own parser: refused with `?t=`, allowed without.
- **Closed.** Marked `robots_bar` in `config/mi_agenda_site_terms.csv`. The test was changed first and failed, then passed. 103 pages of 51 governments are read. `web/src/lib/places.json` is regenerated and no longer lists Birmingham.
- **Eight workflow runs deleted** on the owner's word: those made on the two commits taken out of `main` earlier today. Their pages showed those commits' hashes. Nothing they stored in the database was touched.

**Verified.** The full Python suite, the linter and the site's tests and build, below.

**Not pushed.** Until it is, the daily run on GitHub reads the old list and will meet the same refusal again.

## December 6, 2026 — The data center pages go live

**The owner's words:** "Go live". That answered a question that named each step: a push, the migration on the hosted database, the hosted runs and the site's pin.

**What was done, in order.**

- **Pushed** ten commits, `dc3ff96` to `a52eaee`, after a secret scan that found nothing.
- **One migration on the hosted database:** `20261206000001_public_tax_agreements`. A dry run listed exactly that one first.
- **The feed's hosted run,** started by hand: 3 answers seen, 3 new. Texas, Michigan and Virginia, each with votes.
- **Processing, first run: the built set failed.** "two outlines share a kind and a place: tx-91190a27fc". The set stayed as it was, without addresses. Everything else in the run was built.
- **The cause, read on the hosted set.** The atlas lists Microsoft Texas Research Park Campus twice, once under Medina County and once under Bexar County, with the same outline. It has no point of its own. The local fixture holds no such campus, so no test met it.
- **The fix,** commit `febe930`, tests first. Rows that differ only in the county are one data center and share one address. The page and the card name both counties, and the page's links go to the first county the radar has a page for. Two outlines at one place that differ in anything else still stop the build. 1,816 Python tests and 218 site tests pass. CI passed.
- **Processing, second run:** `existing_data_centers` built from 2 stored copies.
- **The site's pin** moved from `d70ae84` to `febe930` after the build was proven in the clean clone: 368 pages for `/radar`.
- **The day's last commit was rewritten once,** on the owner's word. It first carried two working files that were staged by mistake with the notes. They were taken out and the branch was pushed again by force. Nothing else in it changed, and the site's pin sits on an earlier commit.

**Verified live.**

- Hosted set: 624 places and 665 outlines, every one with an address. The campus on the county line has one.
- Hosted database, as a visitor: the agreement list gives 51 rows. 51 archive files can be opened, the released agreements, and no other file. No right to `tax_agreements`, to `documents` or to the private schema.
- In a browser, the page of Amazon IAD-88: one reviewed alert about 450 meters away, the Vadata agreement of May 5, 2011 with the Commission's order as its reason, $1.2M from Amazon with eleven recipients and their vote counts. No console error.
- Loudoun County's page lists 33 files, 18 tied to an operator on the map and 15 tied to none. The Vadata file opened as a PDF.
- The Virginia map: a click on a data center gives its card with the link to its page.
- The Texas campus's page reads "in Medina County and Bexar County, Texas" and links Bexar County.
- The method page carries the new section.

**Still unverified.**

- The file link as a visitor in a browser. The browser used may hold a reviewer's session. The database check above was made as a visitor.
- Each of the 28 ties on its own page. One was read.
- A real phone and a slow connection.
- The points for the owner in the entry below still stand, the two filing ties and the name rule first among them.

## December 6, 2026 — A page for each built data center: its alerts, tax agreements and political money

**The owner's request:** a reader points at a data center and sees whose it is, and clicks it to see what the radar and the QPQ Tracker hold about it. Three answers set the rules: the tax agreements and their files go public, records are tied to a data center by place with the atlas as the cross-check, and the money comes from the study's feed now with a map of it later.

**Not pushed. Nothing here is on the hosted database or the live site.** Ten commits, `dc3ff96` to this one. The migration is applied on the local database only.

**Built.**

- **The study's feed reads Virginia and keeps votes.** For each of a state's twelve largest recipients: the measure, the position, the day and how the measure ended.
- **Each built data center has an address,** made from its state, kind and place, such as `va-bdb498d171`. Processing writes it into the set.
- **Tax agreements are public.** Migration `20261206000001_public_tax_agreements`: anyone reads the list through one function and opens an agreement's file, and no other file. A file marked restricted stays with administrators. The policy tests were written first: 29 pass, among them that a visitor still has no right to the table, to `documents` or to the private schema.
- **`config/company_ties.yaml`,** a list kept by hand that says whose a company is, each line with its reason. Two ties rest on a filing, six on the name the agency gave the released file, one joins Amazon Web Services to the study's payer Amazon.
- **The page,** `/data-center/?id=...`. What the map says. Reviewed alerts inside the outline, and within 500 meters with the distance. The tax agreements tied to the operator in the county, each with its reason and its file. The study's money from the operator's family in the state, the recipients it gave to and their yes and no votes. One caution. A map that opens on the building.
- **The map's card.** Pointing at a data center shows its name, operator and size. A click adds the link to its page. On every state's map.
- **An alert's page** links the data centers its marker falls inside or near. **A county's page** lists every released agreement that names the county, with its file and whether it is tied to an operator on the map.
- **The method page** has a section on the page and its rules. The Sources page, the runbook and three source notes say what changed.

**Rules that changed, each on the owner's word of December 6.**

- The atlas layer now ties radar records to a mapped building by place. It still makes no signal and counts toward nothing, and nothing from it is written into a record.
- Votes are kept from the study's feed. Party is still not kept.
- The agreements and their files are public. Loading a release now publishes it.

**Verified, on the local database with fixture data, in a browser.**

- The page for Amazon IAD-10: an alert on the site with the line that it does not name the operator, one about 100 meters away that does, the Vadata agreement with the Commission's order as its reason and a file that opens, $1.2M from Amazon with 11 recipients and their vote counts, and the map opening on the building.
- A data center with a name tie and no payer in the study, one with no operator, one mapped as a single point and an address that matches nothing. Each reads right.
- The card on pointing and on clicking at state zoom, the county's list, the links under an alert's map, and the page at a phone's width with nothing running off the side. No console error.
- Through the local storage service as a visitor: a released agreement's file opens, a restricted one is refused and another archive file is refused.
- 1,814 Python tests pass, and the linter is clean. One older test of the archive's policies still expected the reviewers' rule alone and was brought up to the public rule. 216 site tests pass. The type check is clean and the site builds 368 pages for `/radar`.

**Still unverified.**

- Anything on the hosted database or the live site. The page's figures there come only after the migration, a feed run and a processing run.
- The 51 real agreements on the page. The preview used six made-up rows. The ties were tested against the real list of 51 company names: 28 are tied to an operator in their county.
- A real phone and a slow connection.

**For the owner.**

- **The files you sent are tax agreements, not board minutes.** The zip holds 50 agreements with the state and one closeout letter. The 45 Virginia records behind alerts are county zoning applications. The radar holds no board minutes about a named data center.
- **Nothing says who built a data center.** The atlas names an operator. The page says so.
- **No county board vote is held.** The votes on the page are state officials' votes on state measures.
- **An agreement names a company and a county, never a building.** It is listed on every data center of that operator in the county.
- **Two ties rest on filings the program's author read, not you:** Vadata to Amazon Web Services and QualityTech to Quality Technology Services. A third rule ties by name alone. `config/study_payers.yaml` asks for your word before a company is joined to a payer. Say if these should come out until you have read them.
- **The released scans carry officers' and officials' names and signatures.** They are public once the migration is applied.
- **A tie cannot yet be corrected by a reviewer.** It is fixed in the rules or the list.
- **An address changes if a mapper moves the building.** An old link then says no such data center.

## December 6, 2026 — After going live: Texas and Michigan checked, and a sentence for an alert with no marker

**Checked live, in a browser.**

- **Texas:** with both layers on the map drew them. The keys read "Around the Texas counties on this map: 29,567 stretches of line" and "2,506 suppliers named", and "Texas: 205 buildings, 12 campuses and 3 single points". Each layer's part answered in about 0.6 seconds on a desktop connection. No console error.
- **Michigan:** the same, with 20,073 stretches of line, 528 suppliers named and "10 buildings, 1 campus and 1 single point". No console error.

**Built, then pushed and pinned the same day on the owner's word: "Yes, push and pin".** Commit `d70ae84`. CI passed. The site's pin moved from `01641b1` to `d70ae84` after the build was proven in the clean clone.

- An alert whose record gives no place said nothing about its missing marker. Its page now reads "This alert's record gives no place, so the map draws no marker for it." with a link to the method page's section on the map. An alert with a place reads as before.
- One test, written first. 192 site tests pass. The type check is clean and the site builds 367 pages for `/radar`.

**The sentence, checked live in a browser.**

- Alert 64, on the old stand-in: "This alert's record gives no place, so the map draws no marker for it. Why a record can have no place." The link opens the method page at "What the map shows". The map draws no marker for it.
- Alert 122, which has a place: "The larger white marker is where this alert's record places it.", as before, with no link. No console error.

**Still unverified.**

- A phone's width on the live site. The browser window would not go that narrow, and the live site refuses to be shown inside a frame, which is its own security setting. The layers were checked at a phone's width in the local preview before going live.
- A real phone, a slow connection and the first scheduled run on December 20, as before.

## December 6, 2026 — The atlas layers and the five corrected markers go live

**The owner's words:** "Go live". That answered a question that named each step: a push, two migrations on the hosted database, the hosted runs, the three atlas sources switched on monthly, then the site's pin.

**What was done, in order.**

- **Pushed** 13 commits in two pushes, `5101956` to `01641b1`, each after a secret scan that found nothing. CI passed on both. They carry the stand-in fix, the built data center layer and the two new atlas layers.
- **Two migrations on the hosted database:** `20261205000001_existing_data_centers` and `20261205000002_atlas_layers`. A dry run listed exactly those two first.
- **Switched on, monthly:** `us_im3_data_center_atlas` on the 20th at 08:30 UTC, `us_im3_transmission_lines` at 08:40 and `us_im3_water_service_areas` at 09:15.
- **Hosted runs, each started by hand once.** Loudoun: 2 answers seen, none new. The atlas file: 2 new. Transmission tiles: 86 new, the description and 85 tiles. Water tiles: 88 new, the description and 87 tiles. Processing built `existing_data_centers` from 2 stored copies, `transmission_lines` from 85 and `water_service_areas` from 87.
- **The five places did not come back on that run.** The County's file had not changed since the copy of 00:58 UTC, so no later copy was stored. That copy had been read before the stand-in rule existed and was marked read, so processing had nothing to read. The note of December 5 said "the next copy read takes the place back". That holds only when the County sends something new.
- **A way to read one source again.** `python -m pipeline.process --again <source id>` marks that source's stored copies unread and reads them under today's rules. The run's log names the source and the count under `read_again`. The Process job takes the source id in a box when started by hand. A scheduled run is unchanged. Two tests, written first. See the runbook.
- **The run with `again` set to `va_loudoun_applications`:** 4 stored copies read, no new signal, **5 places taken back**, 87 sites scored.
- **The site's pin** moved from `dff4ce3` to `01641b1`, after the build was proven in the clean clone: 367 pages for `/radar`.

**Verified live.**

- Hosted database: alerts 64, 65, 66, 85 and 87 each sit on a site with no point, and each signal says copy 1344 took its place back and what the place was. Loudoun has 31 sites, 26 on the map. No alert, review or status was touched.
- Hosted sets, counted in the database: transmission lines Texas 29,567, Michigan 20,073, Virginia 4,112 stretches. Water service areas Texas 4,657 pieces under 2,506 names, Michigan 801 under 528, Virginia 366 under 236. They match the local counts. Texas shows one name fewer than the 2,507 read because one is held back. `context_part` answers for Virginia and the public role may call it.
- The live Virginia page, in a browser: the layer list offers power plants, data centers already built, transmission lines and water service areas. Built data centers are on from the start. With lines and water turned on the map drew them, and the keys read "Around the Virginia counties on this map: 4,112 stretches of line" and "236 suppliers named". No console error.
- A live Prince William alert (122): "The nearest data center already built is Google Mango Farm, about 350 meters away. 4 stand within 2 km.", then "The nearest transmission line on the map is a 500 kV line, about 750 meters away." and the Survey's water service area sentence.
- A live Loudoun alert on the old stand-in (64): the map draws no marker for it, and the map's note reads "39 of 44 reviewed alerts have a place on record."
- The live method page has the section "Transmission lines and water service areas". The live Sources page lists the three atlas sources.

**Still unverified.**

- The Texas and Michigan pages with the new layers on, live. Only Virginia was opened. Texas's line part is the largest, about 1.4 MB.
- The live site on a real phone and on a slow connection.
- The three monthly jobs on their own schedule. The first is December 20, 2026.
- Whether a live page says why an alert has no marker. Alert 64's page drew none and showed no sentence about the stand-in. The reason is stored on the signal.
- A whole reread. Only Loudoun's copies were read again. Every other stored copy is as it was last read, under rules version `2026-11-25.1`.

**For the owner.**

- **A rule for next time.** When the way a stored copy is read changes, the change reaches stored records only if a new copy arrives or the source is read again by hand. Raising `RULES_VERSION` rereads every source and can add signals from old copies, so it was not done here.
- **Open, as before:** the 2035 forecast layer and the fiber layer are not built. One water system name is held back and 2,877 names with an organization word were not read one by one.

**Requests made, December 6, 2026.** By the hosted jobs, each with the radar's user agent and usual pace: immm-sfa.github.io, the atlas's 2 files, then 91 tile positions and a description for each of the two tile layers. Loudoun County's map service, 2 questions. Two processing runs fetched nothing from any site. standuptocorruption.org was read to check the result.

## December 5 and 6, 2026 — More of the atlas: transmission lines, water service areas and figures for what is built

**Built locally. Nothing is pushed, the hosted database is as it was and the site's pin has not moved.** It went live on December 6, 2026. See the entry above.

**The owner's words:** "my third sentence is saying that we have more granular information from local municipalities than does the atlas. But the the atlas has other information we don't and more accurate location data. try and put as much info and functionality from the atlas on the radar."

**The atlas, layer by layer.** Its source was read first, so the list is whole.

| The atlas has | On the radar | Why |
|---|---|---|
| Data centers already built | Yes, since earlier today. Now on from the start on one state's, county's or alert's map. | OpenStreetMap, Open Database License. |
| Figures for them | Yes, new. A state's page and a county's page count buildings and ground covered, by county or by operator. | The same rows. |
| Transmission lines with voltage | Yes, new. A layer, a click and a sentence under an alert's map. | OpenStreetMap, Open Database License. |
| Public water service areas | Yes, new. A layer, a click and a sentence under an alert's map. | U.S. Geological Survey, marked CC0 1.0. |
| Where a model places data centers in 2035 | No. | A forecast. The owner's rule is that the site predicts nothing. Its license could not be read either: DataCite lists none and MSD-LIVE is closed to programs. |
| Fiber provider density | Not yet. | A 91 MB file each month, a new library on both sides and no written reuse terms found for the Commission's data. |
| "Get the data" links, credits, the note that it is not a forecast | Yes. | Links to the atlas's own download and full citations on the method page. |

**How the two new layers are read.** The atlas serves them as map tiles only. The radar reads the tiles at zoom 8, the depth the atlas's own map draws lines from, and only the 91 positions that touch a county on its maps. Each tile is stored as served with its hash. A small reader for the tile format was written with no new library (`collectors/mvt.py`). Processing writes one set for each layer, a part for each state, and the site asks for one state's part at a time through a new function, `context_part`. A place read back is good to about 40 meters. Both sources are built and switched off: `manual` in the config, not in the runner, no workflow file.

**Two things found on the way that changed the build.**

- **The Survey's name for a water area can be a wholesaler's.** The first real place tried, a marker at Ashburn, came back as Fairfax County Water Authority. Loudoun Water's own site calls Fairfax Water its wholesaler. No area around the two Virginia counties is named for Loudoun at all. Every sentence now says whose name it is: "The U.S. Geological Survey's 2017 map puts the marker in the water service area it names …". The note under it and the method page say the name can be a wholesaler's.
- **The tile maker merges crowded lines at the far zooms,** and a merged line carries one line's voltage for all of them. The tile set's own description says it did that at zooms 0 to 5 and not at zoom 8. The collector reads the description first and stops if that ever changes. It also stops if the voltage field is gone, because the atlas's notes show a second way to build the layer from a federal file under other terms.

**Figures from the tiles of November 14, 2026.**

- Transmission lines: 85 tiles, 1.2 MB. Around Texas 29,567 stretches of line, Michigan 20,073, Loudoun and Prince William 4,112. A line is cut at a tile's edge, so these are stretches.
- Water service areas: 87 tiles, 0.6 MB. Around Texas 2,507 names, Michigan 528, Loudoun and Prince William 236.

**Verified locally.** 1,800 Python tests and 191 site tests pass, up from 1,765 and 176. Lint, format and the type check are clean and the site builds 367 pages for `/radar`. In the preview, with the tiles stored through the collectors and sample alerts:

- Virginia's map drew both layers, with the lines over the roads and under the place names. A click on a line near Leesburg gave "Transmission line here: 230 kV" and the Town of Leesburg's water area.
- Texas's map drew 29,567 stretches and 4,657 pieces of area about four seconds after the two boxes were ticked.
- An alert's page said the nearest line is a 230 kV line about 150 meters away. A second calculation from the raw tile gave 165 meters.
- Loudoun County's page counted 227 buildings and 1 single point on about 33.4 million square feet of ground, by operator. Virginia's page listed counties.
- At a phone's width nothing ran off the page. The control headings were ragged, and each now takes its own line.
- The local rows were removed afterwards. The audit log was not touched.

**For the owner.**

- **The 2035 forecast is not on the radar.** It is the one part of the atlas that goes against "I do not want it to predict that one is coming". Say if it should be shown anyway, marked as another party's model. Its license would have to be read by a person at MSD-LIVE first.
- **Fiber can be built next** on your word.
- **Supplier names are shown as the Survey gives them.** 3,266 names, not all read. A small system can carry its owner's name. None was seen in a sample of 60.
- **Going live is unchanged and now includes this:** push, two migrations on the hosted database, the hosted runs, switching on three atlas sources with monthly schedules, then the site's pin.

**Not verified.** The layers on a real phone or a slow connection: Texas's part of each set is about 1.4 MB before compression, and an alert's page loads its state's part to write the two sentences. The lines and areas against any utility's or agency's own map. How many water areas carry a wholesaler's name. No Texas or Michigan alert's page was opened with these layers. See `docs/sources/us_im3_transmission_lines.md` and `docs/sources/us_im3_water_service_areas.md`.

## December 5, 2026 — Every facility name shown, and each place held against the built data centers

**Built locally. Nothing is pushed, the hosted database is as it was and the site's pin has not moved.** It went live on December 6, 2026. See the entry above.

**The owner's words:** "The facilities can display the names that are on the layer I just shared. Our site should use that data layer to double check our data. What we can display is much richer data".

- **Names.** A facility shows the name the atlas's own map shows. The 19 names held back were read first and each is a facility. Operators still come from the list a person has read.
- **The check.** A new line holds a record's place against the built data centers: on one, inside a mapped campus, the nearest and how far with the count within 2 km, or none within 5 km. It is under the map on a public alert's page and beside each record on the reviewer's page. It is worked out in the browser from the set, feeds no score and writes nothing into a radar record. See `web/src/lib/builtcheck.ts`.
- **An alert's page draws the built data centers from the start,** because the line refers to them.
- **The reviewer's page says why a record has no place,** where it has none.
- **An older flaw, fixed.** On an alert's page the map's controls and keys were pale text on the pale page. They take the ink now.

**The check, run by hand on the 48 live places.** Read-only, against the atlas files of November 14.

- Virginia, 39 places off the stand-in shape: 4 fall inside a mapped campus, 24 are within 1 km of a built data center, 6 are between 1 and 5 km and 5 have none within 5 km. Nothing in this says a marker is wrong.
- The 5 places on the County's stand-in shape are 3.9 km from the nearest built data center.
- Texas, 4 places: one falls inside a mapped campus, two are 1.4 and 2.4 km from the nearest and one has none within 5 km.
- **Alert 50.** Its place comes from well reports whose owner is Amazon Data Services, in Carson County. It falls inside a campus OpenStreetMap names Fermi Matador. Two sources name two parties for one piece of land. Nobody has looked into why.

**Verified locally.** 1,765 Python tests and 176 site tests pass, up from 168. Lint, format and the type check are clean and the site builds 367 pages for `/radar`. In the preview, with sample alerts: one alert's page said "The nearest data center already built is Equinix DC21, about 50 meters away. 88 stand within 2 km." with the layer on and its key legible, one said none stands within 5 km, one fell inside a mapped campus, and an alert on the stand-in shape showed no line and no layer. The local rows were removed afterwards.

**For the owner.**

- I read the third sentence as: the atlas is the check, and the radar's own records are the richer thing to show. If it meant more of the atlas on the page, that is a different build.
- With the name rule gone, a name tag on OpenStreetMap that is a person's name would show. None is one today.
- A campus is land and a map can draw it before its buildings are done. The line says "a campus the atlas maps as a data center", not "already stands".

**Not verified.** The check line on the reviewer's page in a browser: it is the same part as on the alert's page and passes the type check, and I did not sign in to see it. The layer and the line on a phone.

## December 5, 2026 — Five markers were wrong, and data centers already built become a layer

**Built locally. Nothing is pushed, the hosted database is as it was and the site's pin has not moved.** It went live on December 6, 2026. See the entry above.

**The owner's words,** with a picture of a marker in a Leesburg neighborhood: "are you sure this map is accurate? Also, integrate the data and functionality, where allowed and useful, from this site. Note, it has a public github and downloadable datasets." The site is the IM3 Open Source Data Center Atlas.

**The map was wrong in five places.**

- Loudoun County's plans layer draws a record it has not placed on one small shape in Leesburg, about 1.2 acres. On December 5, 20 of its 148 rows sat there under 12 unrelated names. The radar took that shape's center as each record's place.
- Five published alerts drew their marker on it: 64 and 85 (two filings named Yondr Tarring), 87 (Belmont Innovation Campus) and 65 and 66 (the County's two countywide amendments on data center standards). Those five markers are still on the live map.
- The other 39 Virginia markers were tested, 26 in Loudoun and 13 in Prince William. Each falls inside the largest part of its own case's boundary. Markers that share a spot elsewhere are several filings for one project on the same land.
- A marker is the center of the land a case covers. It is not a building. Some boundaries are large: one Prince William case covers 877 acres in 7 parts, and its marker sits 2 km from the farthest part.

**The fix, tests first.**

- `collectors/arcgis.py` sets a point aside when rows under four or more different leading names share it, or when it sits within about 50 meters of a recorded stand-in. Loudoun's is recorded. Prince William runs the same test and none is found.
- A record on a stand-in keeps its signal and has no place. The signal says why.
- A place already stored is taken back when a later copy shows it was a stand-in. The signal keeps what the place was and which copy took it. The site's point is cleared. An older copy read again does not put it back. A later copy with a real boundary does. The run log counts `places_taken_back`.
- The method page says a county can draw a stand-in shape and that such a record has no marker.

**The atlas: what is used and what is not.**

- **Used:** data centers that stand today in Texas, Virginia and Michigan, as a layer a reader turns on. A dot from far out, each building's outline close in, a dashed line for a campus. A click gives the name, size, operator and county and says it is not a radar record. Virginia 377 buildings, 9 campuses and 6 single points. Texas 205, 12 and 3. Michigan 10, 1 and 1.
- **Allowed, checked.** The rows are OpenStreetMap's, under the Open Database License. The set, the map's key and the method page credit OpenStreetMap's contributors and the atlas and name the license. The atlas's own site has no robots file. MSD-LIVE's robots file answered 502, so no program asks that host.
- **Not used: the atlas's 2035 locations.** They are a model's forecast and the site predicts nothing. The collector never reads them and a test holds it to that.
- **Not used for now:** transmission lines, water service areas and fiber density. Each has its own publisher and terms, and none was checked.
- **Not a signal.** OpenStreetMap is not a public record. A row makes no signal and counts toward no shade.
- **Names.** An operator is shown only if a person has read it. All 64 named in the three states were read and are companies. A facility's name is shown when it reads as a facility. 19 of 479 are held back, and the place stays.
- **Switched off.** The source is `manual`, the collector is not registered to run and there is no workflow file, as with the Virginia sources before they were switched on. See `docs/sources/us_im3_data_center_atlas.md`.

**Verified locally.** 1,765 Python tests pass, up from 1,748, with the database and the scan reader required. Lint and format are clean. 168 site tests pass, up from 164. The type check is clean and the site builds 367 pages for `/radar` with every address inside. The collector ran once against the atlas's site: 2 files, 2 documents. With both counties' December 5 answers stored locally and 83 sample alerts published, 78 had a place and the 5 on the stand-in had none, each with the reason. In the preview the Virginia page drew no marker in Leesburg, the layer drew the Ashburn buildings with the alert markers among them, a click on a building gave "Amazon IAD-50", its size, its operator and its county in one popup, and the key gave the counts, the file's date and the credit.

**Found in the preview and fixed.** A click that landed on a building's outline and its dot opened two popups. A popup from an outline gave the name alone, so outlines now carry the county, operator and size too.

**What going live would take, each on the owner's word.** Push. Apply one migration on the hosted database. Run Loudoun and processing: five places should be taken back. Switch the atlas on, run it and processing. Move the site's pin last, or the layer's switch would find nothing.

**For the owner.**

- Alerts 65 and 66 are countywide rule changes. They lose their marker for good, because they have no single site.
- Alerts 64, 85 and 87 lose their marker until the County draws their land.
- The layer of built data centers is off until a reader turns it on. It can be on from the start.
- The power plant and drought layers cover Texas and Michigan only.

**Not verified.** The counties' boundaries against any other map. The atlas's rows against any other list. The taking back of places on the hosted database, which is tested locally only. The layer on a phone.

## December 5, 2026 — Markers live on the map

**On the owner's word.** Asked "Should I push this, run both counties on the live database and move the pin?", the owner answered: "Yes, go live."

- **Pushed** five commits to `main` after a clean scan of the patch with a passing self-test and no private detail in the added lines. The checks passed (run 47590269452).
- **Loudoun ran on the hosted database** (run 47590579688): ok, 2 new documents.
- **Prince William failed on its first hosted run** (run 47590642575). The County answered "not modified" for the campus list, the collector skipped it, and no pending case could be marked. Nothing was stored. The flaw was in the collector since it was built: the first run of December 5 could not show it, and the scheduled run of December 9 would have hit it whenever the cases changed and the campus list did not. A test now repeats the failure. The collector reads both lists whole on every run and does not store a list that says what it said last time. 1,748 tests pass. Pushed as `dff4ce3` after the same scan, checks passed (run 47590918977). The failed run stays in the run log.
- **Prince William ran again** (run 47591200764): ok, 2 documents seen, 1 new.
- **Processing** (run 47591285534): ok, 3 documents, no new signal, no new site, 32 places added in Loudoun and 13 in Prince William.
- **Checked on the hosted database.** 31 Loudoun sites and 13 Prince William sites, as before, each now with a place. No signal was grouped by distance. All 44 Virginia public alerts carry a point. Texas: 4 of 8. Michigan: 0 of 18. The 3 new documents are restricted.
- **The owner published the 13 Prince William alerts** during this work, as alerts 110 to 122. That was the owner's doing, not the radar's.
- **Pin moved** in the site's repository, that file alone, commit `b948010`: `075db67` to `dff4ce3`. The deployment finished.
- **Checked live.** The Virginia page draws white markers in both counties, its key has "Reviewed alert" and its note says what a marker is. A click on a Prince William marker opened its alert's link. The Texas page says 4 of 8 reviewed alerts have a place on record. The Michigan page shows no marker line. The method page carries the new paragraph.
- **No email was sent.**

**For the owner.** The 13 Prince William alerts are public with the headline and the body "land-use application" and nothing else: no case number and no date. Their text is the owner's to change.

**Not verified.** Whether each center falls on the land its case is about. The popup on a phone. A scheduled run: the first is December 9.

## December 5, 2026 — Reviewed alerts drawn on the map, Virginia cases given a place

**Built locally. Nothing is pushed, the hosted database is as it was and the site's pin has not moved.** It went live on December 6, 2026. See the entry above.

**The owner's words:** "the data centers still aren't showing up on the Virginia map. It's just a colored map of the county".

**Why nothing showed.** Two causes, both checked.

- The map draws no site. Since November 30, on the owner's word then, it shades counties by record counts in place of dots. The older dot map is still in the code and no page uses it.
- No Virginia site had a location. Both county collectors asked each layer for its fields and no shapes. On the hosted database 31 Loudoun alerts are published and none has a location. The 13 Prince William sites are in the queue with no review and no alert. Texas has 8 published alerts, 4 with a point from a well report. Michigan has 18, none with a location.

**Checked live before building.** Each of the four county layers describes itself as a polygon layer. Asked the way a weekly run asks, with boundaries in longitude and latitude thinned to about ten meters: Loudoun's Legislative Applications gave 41 rows and 41 boundaries, its plans layer 148 and 148, Prince William's pending cases 132 and 132. Every boundary's center fell inside its county.

**What was built, tests first.**

- **A boundary becomes one point.** `collectors/arcgis.py` can ask a layer for boundaries and keeps the center of a boundary's largest part, to five places. No point is kept for a row with no boundary, or where the center falls outside the county's box. A service that ignored the request and answered in feet gives no point.
- **Both Virginia collectors ask for boundaries** on their case layers. Prince William's campus list is still asked for none, and the stored Prince William extract holds the point and not the boundary.
- **A place, not a point.** The first local run turned 45 records into 21 sites in place of 44. A point groups records within 1,000 meters, which is right for wells and wrong for land-use cases: Loudoun's applications crowd one corridor. So a boundary's center is stored with the signal as `place`. It puts the site on the map and groups nothing. The county's own number still says which records are one site. A test holds that neighbors stay separate.
- **Records already stored gain their place.** The same fact read from a later copy was skipped whole. Now it gives the stored signal its place, with the copy it came from, and nothing else. A place once stored is not written over. The run log counts them as `places_added`.
- **Markers on the map.** The state, county and alert maps draw each published alert that has a place as a white marker over the shading. A click lists the alerts at that spot with links. The alert page draws its own marker larger. The key gains "Reviewed alert". The map note says what a marker is and, where some alerts have no place, how many do. The method page says where a marker's place comes from. The publish page no longer says every published site goes on the map.

**Verified locally.** 1,747 Python tests pass, up from 1,738, with the database and the scan reader required. Lint and format are clean. 164 site tests pass, up from 157. The type check is clean and the site builds 367 pages for `/radar` with every address inside. A real run of both collectors against the local database, then processing: 4 documents, 45 signals, 44 sites, 31 in Loudoun and 13 in Prince William, each with a place and none grouped by distance. With 44 sample alerts published locally, the Virginia page drew the markers, a click on a crowded spot listed 10 alerts, the Loudoun page drew them inside the outlined county and an alert page drew its own marker larger. The local rows were removed afterwards.

**Live requests for this work, December 5.** Fifteen, with the radar's user agent, at least five seconds apart: four layer descriptions, three queries with boundaries, and two local runs of four queries each.

**What a push would change.** Nothing until the collectors run. Then each county's next copy is stored with its points, the 44 Virginia sites on the hosted database gain a place, and the 31 published Loudoun alerts gain markers once the site is pinned to the new code. The 13 Prince William sites show only after the owner reviews them and publishes their alerts. The 4 Texas alerts with a well's coordinates gain markers too.

**For the owner.**

- This puts markers back on a map the owner asked on November 30 to shade in place of dots. Only published alerts are drawn. No unreviewed record is.
- No person checked the 44 places. Each is the center of the boundary the County draws for the case. A boundary can take in more land than any building, and a large rezoning's center can sit far from any road.
- Clearing the local trial also emptied the local copies of the agreements table and the study tables. That is the local database only. The loaders refill them.

**Not verified.** The fill-in of places on the hosted database, which is tested locally only. Whether each center falls on the land its case is about. The popup on a phone.

## December 5, 2026 — Prince William County switched on

**On the owner's word of December 4.** Asked "Do you accept Prince William County's indemnity terms so I can switch that source on?", the owner answered: "Yes, switch it on." Automating a source whose terms restrict it is the owner's call under section 11 of the plan.

- **Checked again first.** The County's GIS host still answers 404 for a robots file. The GIS Data Portal terms are the same six points as on December 2.
- **One thing the earlier note left out.** The indemnity covers claims from use of the data by the user, its employees or assignees and by any third parties. The note of December 2 stopped at the user. The owner was told with this entry.
- **Tests first.** Three tests failed before the change and pass after it: the source may be fetched and is in the run registry, a run uses the source as configured, and the source is on the list of those whose stored copies are restricted. Three site-data tests that held "one county read" were missed in that pass. The full run caught them and they were changed after the switch. The suite passes: 1,738, and the site's 157. The type check is clean and the site builds.
- **What changed.** `va_pwc_applications` is `method: http` and `personal_rows: true` in `config/sources.yaml`. The collector is in the run registry. A workflow file schedules it for Wednesdays at 10:32 UTC, fifteen minutes after Loudoun's. The source guide says what the record cannot show in place of "Not read yet". `places.json` is regenerated, so the Virginia page will say both counties are read.
- **Run once, locally.** Two queries to the County's map service, eight seconds apart. 80 campus rows naming 63 zoning cases and 132 pending cases came back. Processing made 13 signals and 13 sites in Prince William County, all sent to the reviewers. They are the same 13 cases the November copy held.
- **Found on the way.** Seven of the 13 cases were sent on for review in 2022 or 2023, and the layer gives no decision. Two cases are named for a family's property. Two cases the campus list marks pending are not in the pending layer. See `docs/sources/va_pwc_applications.md`.
- **Local rows removed.** The local database is as it was before the run.
- **Pushed and run, on the owner's word:** "Yes, push and run." `f5f5abe`, `766dda0` and `075db67` went to the radar repository after a scan of the patch that found no leak and caught a made-up key. CI passed on `075db67`.
- **The hosted run.** The collector, started by hand on GitHub, got both answers from the County's host and stored two documents, both restricted. Processing, started by hand, read 132 pending cases and made 13 signals and 13 sites.
- **Verified on hosted.** The database holds the two documents with their hashes and stored copies, 13 `zoning_application` signals dated April 20, 2022 to June 3, 2026 and 13 sites in Prince William County, all waiting for review. None has an alert. The 57 published alerts are as they were.
- **The schedule is live.** The workflow file is on `main`, so GitHub starts the collector on Wednesdays at 10:32 UTC. The first scheduled run is December 9.
- **No email was sent.** The email job runs only when started by hand.
- **On the live site, on the owner's word:** "Yes, move the pin." The SAC site's `radar.json` moved from `551e344` to `075db67` in SAC commit `7910a5f`, that file alone. The deployment finished. The live sources page carries the new line for Prince William and no longer says "Not read yet". The Virginia page lists both counties. The home page, the Texas and Michigan pages, the queue, the publish page and alert 95 answer.
- **Not verified:** where each of the 13 cases stands today, and a scheduled run, which has not happened yet.

## December 4, 2026 — The public text of all 57 alerts rewritten from the records

**Why.** The owner published 50 alerts from the new page on the evening of December 4. Read from the hosted database, their headlines and bodies were short notes: "land-use application", "Map board meeting minutes", "bears watching". The seven older alerts read the same way, and one predicted a data center. Asked whether to draft text from the records, the owner answered: "Yes, draft them." Asked whether to put the drafts live, the owner answered "Yes, put them live", once for the 50 and once for the 7.

- **What the text says now.** Each alert says what its records say. A Loudoun County application gives the County's type, number, name, filing date and status as read on December 3, and what the County's description says is asked for. An agenda gives the items it lists. A set of well reports gives the count, the date, the owner, the proposed use and the city, and says the reports do not say what is to be built.
- **Where the text came from.** The signal's fields and the text of the document the signal was made from, read from the hosted database. No new request went to any source.
- **Names.** No alert names a private individual. Four source files do, and the names are left out.
- **How it was applied.** Six updates to `alerts.headline` and `alerts.body` through the database connector, on the owner's word. The database kept each alert's publish time, approval and count as they were, and logged each change as `alert.edited`.
- **Verified on hosted.** The stored text of all 57 matches the drafts the owner read, by checksum. All 57 are still published and their sites are still published. For 29 Virginia drafts the number, type, name, date, status and alert were checked against the signals by program. The well report counts, dates, owners and uses were checked the same way. The agenda drafts were checked by reading the full text.
- **Verified live.** The Virginia page lists the 31 new headlines and none of the old ones. The Texas page lists its 8. Alerts 56 and 95 show the new text and link their sources.
- **No email was sent.** The email job runs only when started by hand.
- **Found on the way.** The 31 Virginia alerts cover 13 named projects and one County rule-making. Two of the 31 are the County's own amendments on data center standards. Three are for a utility or a substation and are tied to a data center only by the project's other applications. One Michigan file says no application for a data center had been brought to the township. One Texas site is matched on a code name alone and no record there mentions data centers. Whether any of these should stay up is the owner's call.
- **The publish page.** Its draft for a Loudoun application is one sentence: the number and the date. That is thinner than what the record holds. The page was not changed.
- **Not verified:** whether the boxes on the publish page came up filled on the owner's screen.

## December 4, 2026 — One page to publish accepted sites

**Why.** The owner accepted every waiting site and none appeared on the map. Read from the hosted database: 47 sites hold an acceptance (Virginia 31, Michigan 15, Texas 1), one Michigan site is marked unsure and no alert is drafted or published for any of them. Accepting and publishing are two steps, and the second meant opening 47 pages. Asked whether to build one page for it, the owner answered: "Yes, build it."

- **What was built.** `/review/publish/`, for administrators. It lists every site waiting for review that holds the acceptances it needs, no standing rejection and no public alert, by state. Each site shows its records, then a headline and a body filled with the saved draft or with a draft made from the records, and says which. Publish and Save the draft work as they do on the site's page. A published site turns into one line with a link to its public alert.
- **What it does not do.** No control publishes the list: each alert is read and published one at a time, and a test holds that. The page changes no rule. The database still decides whether a site may be published, and an administrator is still the one who publishes.
- **Links to it.** The desk's menu for administrators, the administrator desk and a line above the queue's list for administrators, which says an accepted site is not on the map until its alert is published.
- **Tests first.** Twelve tests on which sites the list holds, their order, the text the boxes start with and the count lines. The site's tests pass: 157. The type check is clean.
- **Verified locally,** as a test administrator on seeded Texas records: the page listed the one accepted site with its two well reports and a draft from them, left out the site with no decision and said so, saved a draft, then published. The database then held the alert as published with one acceptance counted and the site as published. I removed the test records and put the test reviewer's role back.
- **Live, on the owner's word:** "Yes, go live." `a21d9c0`, `fa1903a` and `551e344` went to the radar repository after a scan of the patch that found no leak and caught a made-up key. CI passed on `551e344`. The SAC site's `radar.json` moved from `00db5f5` to `551e344` in SAC commit `eb4ae4b`, that file alone.
- **Verified live.** Within a minute `/radar/review/publish/` answered with its title and its script held the page. The home page, the three state pages, the queue, the administrator desk and the agreements page answer.
- **Not verified:** the page as a signed-in administrator on the live site, and the drafts for Virginia's applications and Michigan's agendas as they read on real records. The draft code for those is the one the site's page already uses.

## December 4, 2026 — Every site goes straight to the reviewers

**On the owner's word of December 4.** Asked "Should every candidate go straight to Waiting for review?", the owner answered: "Yes, send them." This changes what the review line did, which section 11 of the plan reserves for the owner.

- **What changed.** The processing run moves every candidate site into "Waiting for review" at its next run, whatever its number. `pipeline/sites.py` no longer reads `review_threshold`. The number is still worked out and stored. It decides nothing and no page shows it.
- **What did not change.** A job can still move a site one way only, from candidate to in review: the database guard holds that. A site that is rejected, accepted or published is left alone. No email goes out when a site enters review. `review_threshold` stays in `config/scoring.yaml` because the backtest reads it, and a comment there says the run does not.
- **Tests first.** Four tests failed before the change and pass after it: a site with one weak record reaches the reviewers, a candidate left from an earlier run moves at the next one, a second record type leaves a site in the queue, and with the scoring file as it is every site reaches a reviewer.
- **The words.** The queue's help for each list, its empty text and the runbook say every site the radar finds comes to the reviewers. These reach the live site only when the pin moves.
- **Verified locally.** The full suite passes: 1,738 tests. The site's tests pass: 145. The type check is clean and the built site keeps every address inside `/radar`.
- **Pushed and run, on the owner's word:** "Yes, push and run." `93d9ad6` and `00db5f5` went to the radar repository after a scan of the patch that found no leak and caught two made-up keys. CI passed on `00db5f5`. The processing run was then started by hand and finished without error.
- **Verified on hosted.** The run reported 71 sites scored and 28 moved to review: the 26 that waited (Virginia 25, Texas 1) and two Michigan sites it made from two new agenda records. Read from the database after it: no site is a candidate. Waiting for review holds Virginia 31, Michigan 16 and Texas 1. The confirmed and rejected counts are as they were, the seven published alerts are as they were, and the run wrote no alert and no review.
- **Pinned, on the owner's word:** "Yes, move the pin." The SAC site's `radar.json` moved from `8a512e5` to `00db5f5` in SAC commit `f8a9c45`, that file alone. Between the two pins the site differs only in the queue's help text and its empty text.
- **Verified live.** Within a minute the live queue's script held the new help text. The home page, the Virginia page, the queue, the agreements page and the Sources page answer.
- **Not checked by me:** the live queue as a signed-in reviewer.
- **What the owner still does.** A decision on each site now waiting, and an alert for each accepted site, written and published from its page.

## December 4, 2026 — Virginia is public

**On the owner's word of December 4,** given when asked what should happen with the six accepted Virginia sites: "Open Virginia to the public." Asked the same day whether to push the score change and move the pin: "Push and move the pin."

- **The database, tests first.** Migration `20261204000001_virginia_public.sql` adds Virginia to the one function that says which states are public. The public county counts, the counts by month and the public meetings list now hold Virginia's counties. An accepted Virginia site's alert can be published by an administrator. It still needs its acceptance: a test holds that. No alert is published by the migration.
- **The site.** `HELD` in the export script is empty, so the pages list Virginia beside Texas and Michigan: its page, a page for Loudoun and for Prince William, the map, the sign-up and the thread. The pages say the radar reads county land-use applications in one of the two counties, Loudoun, and nothing in the other yet. The Sources page no longer says Virginia is off the public maps.
- **The tax agreements stay for reviewers.** They moved from the pilot page to a page of their own at the reviewer desk, `/review/agreements/`, since no state is held now. The database rule did not change: approved reviewers only, rows and files. The Sources page says no public page shows them.
- **Holding a state still works.** The code and the database rule stay. Their tests put Virginia back on hold inside a transaction that is rolled back.
- **Verified locally.** The full suite passes: 1,736 tests. The site's tests pass: 145. The type check is clean and the built site keeps every address inside `/radar`. In a browser on the local database, which holds no records: the home page names the three states and draws three maps, the Virginia page draws Loudoun as read and Prince William as not, both county pages open, the reviewer desk shows Tax agreements in place of the pilot, and the queue lists Virginia with the other states.
- **A mistake of mine, put right.** To look at the queue I seeded the local database with test records and left them in. The next full run failed on 62 tests that expect an empty database. I removed the rows and the suite passed. Nothing hosted was touched.
- **Pushed, applied and pinned, each on the owner's word.** `daa5363`, `d6cf928` and `8a512e5` went to the radar repository after a scan of the patch that found no leak and caught a made-up key. CI passed on `8a512e5`. The migration went to the hosted database with `supabase db push`, after a dry run that listed it alone. The hosted ledger's newest entry is this one, 25 rows. The SAC site's `radar.json` moved from `ab4fac8` to `8a512e5` in SAC commit `4f87dcd`, that file alone.
- **Verified live.** Read from the hosted database: Virginia answers as public, the public counts hold Loudoun County with 9 records of the past year, the seven published alerts are as they were and the 51 agreements are in place. On the public site within a minute of the pin: the home page names the three states, the Virginia page shows 9 records, 1 county and no alert with Loudoun shaded, both county pages answer and the Sources page no longer says Virginia is off the maps. The live scripts of the queue and the site page hold none of the score's words.
- **Not checked by me:** the reviewer pages on the live site as a signed-in reviewer: the queue, a site page with its Publish button in Virginia and the agreements page. They need a reviewer's sign-in. The same code was checked locally with a test reviewer.
- **What the owner still does.** Each of the six accepted sites needs its alert written and published from its page. Until then the Virginia map shows its counties' record counts and no alert. The 25 Virginia candidates hold no decision.

## December 4, 2026 — The reviewers' pages show no score

**On the owner's word of December 4:** "remove the scoring system in the review queue." Committed as `d6cf928`.

- **What changed.** The queue has no Score column. The site page has no score table, no key to it and no confidence figure beside a record. The queue lists the sites that wait for the reviewer first, then the sites with the most records, then the newest first record. Neither page asks the database for a site's score any more. `scoring.json`, the two library files that read it and the export that wrote it are removed, so the site is built with no scoring number in it. The runbook and the site's README say the same.
- **What did not change.** The processing run still works out a number for each site and uses it for one thing: to move a candidate into "Waiting for review". `config/scoring.yaml`, `pipeline/sites.py` and the `score` columns are as they were. What sends a site to review with no number is a decision, and it is the owner's.
- **Tests first.** The queue's order is tested on counts and dates. One test reads every page and component of the site and fails on a score word, on a request for a site's score and on any file named for scoring. The export's test fails if a scoring file comes back.
- **Verified.** The full suite passes: 1,731 tests. The site's tests pass: 145. The type check is clean and a fresh build holds none of the scoring words. Locally, as a test reviewer on seeded Texas records: the queue shows Site, Where, Records, First record, Decisions and Yours, and the site page goes from its heading straight to the signals.
- **Asked of the owner the same day:** whether the processing run's last use of the number should go too. The answer was that every site is already reviewed, which decides nothing about the run. The run stayed as it was until the owner answered a narrower question later that day: see the entry at the top.

**Accepted Virginia sites are not on a map. Read from the hosted database, nothing changed.**

- Six Virginia sites hold one acceptance each, all from the evening of December 3. All six are in "Waiting for review". The other 25 Virginia sites are candidates with no decision.
- None of the six has an alert. A site reaches the public map when an administrator publishes its alert, and acceptance alone does not do that. Thirteen accepted Michigan sites wait the same way.
- In Virginia that last step is closed. The state is read for reviewers only on the owner's word of December 2: the site page offers no Publish there and the database refuses one. The reviewers' Virginia map shades counties by their records and draws no site.
- Opening Virginia is one migration and the held list in the export script, then an alert for each site. The owner gave the word the same day: see the entry above.

## December 4, 2026 — Virginia's tax agreements are loaded and the site is pinned at `ab4fac8`

The owner ran the hosted load once more, in one window, and it ended with its summary: `ok`, 51 seen, 51 new.

- **Read back from the hosted database.** 51 rows in `tax_agreements`, one for each file: 33 for Loudoun, 17 for Prince William and one that names no county. One is the income tax form. The dates run from 2011-05-05 to 2026-07-08. 51 documents under the source, none restricted, each retrieved at the time the release was saved. 51 files in the archive at the sizes the documents record, 468,029,208 bytes together. One run, `ok`. No signal comes from any of them.
- **The question before an upload, on the hosted service.** It answers as the local one does. The service's log shows 16 uploads, all stored, and none of a file already there. It shows 34 answers of yes and 16 of no. One yes of the 35 is not in the log. The 16 missing files took 33 seconds.
- **The pin.** On the owner's word, given for when the load was in. The SAC site's `radar.json` moved from `9671368` to `ab4fac8` in SAC commit `cb1dadb`, that file alone. Vercel built it and it was live within a minute. The public Sources page names the release and says its records are kept for reviewers and add nothing to a county's count. The reviewers' Virginia page ships the agreements code.
- **A visitor gets nothing, checked on the hosted project with the site's own public key.** The rows are refused for want of permission. A release file asked for by its path is answered as not found, and so is a request for a signed address to it.
- **Not checked by me:** the reviewers' Virginia page on the live site as a signed-in reviewer. It needs a reviewer's sign-in. The same page was checked locally on December 3 with a test reviewer.
- **Pushed on the owner's word of December 4:** `4dee2f8`, the archive fix `21b5e5b` and this entry as `5dfc5d4`. The patch text was scanned first and held no leak, and the scanner caught a made-up key. CI passed on `5dfc5d4`. No migration came with it and the site's pin stays at `ab4fac8`: none of the three changes a page. The scheduled jobs now run with the archive fix.

## December 3, 2026 — The hosted load stopped at file 35: the archive now asks first and tries again

The owner ran the hosted load of Virginia's 51 released files, in two terminal windows at once. Both stopped at file 35 with a timeout and a traceback. **No row was written. The site's pin has not moved.**

- **What happened, read from three places.** The storage service's log shows it answered both uploads of file 35 at 23:32:01 UTC: one stored, one refused as a duplicate. This machine's power log shows the lid closed at 18:31:58 local time, three seconds earlier, and the machine slept. Neither run heard its answer. Each waited 120 seconds and stopped.
- **What the hosted project holds.** Files 1 to 35 of the release are in the archive, each at its full size. Files 36 to 51 are not. `tax_agreements` holds no rows, the source has no documents and no run.
- **Two faults in the code, both mine.** A timeout is not the kind of error the load command catches, so it ended in a traceback where it should have said `not loaded` and `Run it again`. And a second run would have sent all 35 stored files again in full, only to be told each is a duplicate.
- **The fix, tests first, in `collectors/hosted_archive.py`.** Before an upload the archive asks the service whether it holds a file of that name and size. A plain yes skips the upload. Any other answer sends the file and the service decides as before. An upload that gets no answer is tried three times, with the question asked again before each try, and is then reported as an error a run can catch. A refusal is not tried again. This holds for every job that stores a file, not only this load: a scheduled run now asks one short question for each file it stores.
- **Verified.** Eight new tests: seven on a stand-in for the service and one on the command. The full suite passes: 1,732 tests. Against the local storage service: a 6 MB file was sent once, the second `put` made one HEAD request and no upload, and the file read back whole. The probe file was removed.
- **Runbook.** "Loading a records release" now says to keep the machine awake and to run the command once.

## December 3, 2026 — Virginia's tax agreements, for reviewers, by county

**On the owner's word of December 3.** Pushed as `ab4fac8` on the owner's word the same day, and the migration is in the hosted database. No file is in the hosted archive yet and the site's pin has not moved.

- **The push.** Five commits. The patch text was scanned first and held no leak. The scanner caught a made-up key in the same way. CI passed: 1,724 Python tests, 173 policy tests on a database that holds records, 151 site tests and the build under `/radar`.
- **Hosted database.** The dry run listed `20261203000003_tax_agreements.sql` alone. Applied. The database is up to date. Read back: row level security is on, the table holds no rows, its one policy reads for signed-in accounts, the archive has its one reading policy, a visitor has no grant on the table and may not call the file check.

The organization received 51 files the Virginia Economic Development Partnership released under a records request: 49 agreements for the data center sales tax exemption, one closeout letter and one income tax agreement. 33 name Loudoun County, 17 name Prince William County and one names none. The note is `docs/sources/va_vedp_exemption_agreements.md`.

- **Tests first.** 22 policy tests in `tests/db/test_tax_agreements.py`, written before the migration. A visitor, an account that is not a reviewer and a reviewer who is pending or suspended read no agreement and open no file. An approved reviewer reads every agreement, writes none and opens the file of an agreement and no other file in the archive. An agreement adds nothing to the public counts or the reviewers' counts.
- **Migration `20261203000003_tax_agreements.sql`.** One table, `tax_agreements`: one row for each released file, under the county the file names. And the archive bucket's first policy: a reviewer may open a stored file only when it belongs to an agreement. Every other stored file stays with the service key.
- **A new source setting, `released`.** The first draft reused `hand_entered`. That would also have opened the one-record entry command for this source, which only the owner may do, so the release has its own setting. It opens nothing else.
- **The loader, `pipeline/agreements.py`.** It reads the table a person made, checks every row and file, stores the files under their hashes and writes the rows in one transaction. It makes no request and no signal. `scripts/load_agreements_hosted.py` runs it against the hosted project and asks for the database password at a prompt.
- **The page.** The reviewers' Virginia page lists the agreements under each county: the company as named, the date, the form, the agreed floors, the performance date, the note and a link that opens the file. On a phone each row is a short block.
- **The public Sources page gains one line.** It names the source and says its files were released under a records request and add nothing to a county's count.
- **The table and the files are not in this repository.** They are on the owner's machine, outside the synced folders.

**Verified**

- 1,724 Python tests and 151 site tests pass. `ruff check`, `ruff format --check` and the site's type check are clean. The site builds under `/radar` and every address stays inside. The agreements code is in the reviewers' pilot page's script and no other.
- **The policy tests fail when a guard is switched off.** Checked one at a time on the local database: the file policy opened to every signed-in account (6 tests fail), the row policy opened the same way (3 fail) and the restricted check dropped (1 fails). All 22 pass again with the guards back.
- The agency's robots file allows its packet on the exemption, and the packet opened once with the radar's user agent. The packet states the rule the agreements follow.
- All 51 files loaded into the local database and the local storage service, the 39.7 MB file among them. A second run stored nothing new.
- In a browser against the local services: an applicant who is not approved read 0 agreements and was refused a file. The same account, once approved in the local database, saw 33, 17 and 1 under their headings and opened a file. The same address without its signed token was refused.
- The local load was removed afterwards, rows and files. Other tests count rows and expect a database without it.
- The local storage service was an older version than its tables and refused every upload. Restarting the local services fixed it. The hosted service is not affected.
- The hosted organization's plan includes 100 GB of file storage. Its projects hold about 1 GB. The release adds 446 MB.
- The hosted database gives the migration's role the same right to make a storage policy as the local one does.

**Still unverified**

- The hosted project's own file size limit. The bucket sets none and the largest file it holds today is 33 MB. The largest released file is 39.7 MB. If the project's limit is the usual 50 MB the load passes.
- An upload of 446 MB to the hosted archive. Locally it took seconds. Over a home connection it will take minutes.
- The release letter and the request are not among the files, so their dates and wording are not recorded.
- Two rows say "Check" in their note: one performance date is missing from its file's text and one was read by OCR.

**With the owner**

- **The hosted load is the owner's command.** It asks for the database password. See "Loading a records release" in `docs/runbook.md`.
- Moving the site's pin needs the owner's word. Until it moves, the reviewers' page on the live site does not list the agreements and the public Sources page does not name the source.
- Whether an agreement should ever count toward a site is a scoring decision. It is not made.

## December 3, 2026 — Michigan's own-sites runs: a dead link is a note

**On the owner's word of December 3,** after the scheduled run failed. Pushed as `f961016` on the owner's word the same day. CI passed.

- **Cause.** The collector had ended partial on all three runs since November 30. River Rouge's page links two agenda files that answer 404, and any error made the run partial. Today's run also met a robots refusal on a Sylvan Lake file and could not read three sites' robots files.
- **Tests first.** Six new tests in `tests/test_collector_run.py`. A linked file that answers 404 or 410 is listed under `dead_links` in the run's detail and is not an error. A missing page the collector starts from, and a linked file the server fails on, are still errors.
- **Only the agenda collectors.** The switch `dead_links_are_notes` is off unless a collector sets it. The Texas and Michigan own-sites collectors set it: they follow links a government printed. The others build the addresses they follow, such as the next application number or the newest federal workbook, and a 404 there is still an error. A first try without the switch broke ERCOT's test for a missing meeting page, which is how this was caught.
- **Sylvan Lake closed.** Its file was sent on to its Revize file host with `?t=` after `.pdf`, which that host's robots rule bars. The owner's decision of November 23 covers it. Marked `robots_bar`. 104 pages of 52 governments are read. `web/src/lib/places.json` is regenerated and no longer lists it.
- **Runbook.** `docs/runbook.md` says how to read `dead_links`.

**Verified**

- 1,662 Python tests pass. `ruff check` and `ruff format --check` are clean.
- Read on December 3 with the collector's name: the robots files of gangestownship.gov, laketowntwp.org and www.melvindale.org allow the pages the run was refused. The file host's rule is unchanged from November 23.

- **A run by hand from GitHub, on the owner's word, on `f961016`.** It ended `ok` with no errors: 200 files seen, 10 new, 52 governments. River Rouge's two files are under `dead_links`. No host was refused, so the three robots files were read this time. This morning's run saw 188 files with four hosts closed.
- Before the push, the secret scan in Docker reported 0 commits scanned: git crashes there on this folder. The patch text of the two commits was scanned instead and held no leak. The scanner caught a made-up key in the same way. CI's own scan passed.
- **Monitor.** Its scheduled run of 16:47 UTC failed on this source, before the push. Started by hand at 19:44 UTC, it reported 0 of 19 sources need a person.
- **Site.** On the owner's word, the notes were pushed as `9671368` and CI passed. The hosting repository pins `9671368` (its commit `64d25e7`). The live Michigan agenda list no longer names Sylvan Lake. River Rouge, Ganges and Melvindale are still on it. `/radar/va/` is still not found.

**Still unverified**

- Why the scheduled run could not read those three robots files. Its log does not say what answer it got.
- A scheduled run with the change. The next is December 4 at 11:40 UTC.
- A page whose every link is dead now ends clean with a note. That can hide a mistake in how the collector joins addresses. The runbook says to read the list.

**With the owner**

- Ganges, Laketown and Melvindale stay cleared: the run by hand read them. If a later run is refused again, the question of marking them `refused` comes back.

## December 3, 2026 — Published the held state, Loudoun's first read

**On the owner's word of December 3.** Pushed `189ff52`. CI passed. No secret was found in the two commits.

- **Hosted database.** The dry run listed `20261203000002_held_states.sql` alone. Applied. The database is up to date.
- **Loudoun's first read.** Started by hand after the migration was in place. It stored 2 files with no errors. The processing job then read 150 application records and kept 32 that name a data center, each on a site of its own. The weekly schedule is on: Wednesdays at 10:17 UTC.
- **Site.** The hosting repository pins `189ff52` (its commit `f993230`).

**Verified live**

- Asked without a sign-in, the public counts hold Texas and Michigan only: 93 records in 13 counties, up from 90 in 12 because the same processing run added four Texas records. No Virginia county is in the counts, the monthly counts or the meetings list. Seven alerts are published, none in Virginia.
- `review_county_record_counts` and the sites table refuse a caller who is not signed in.
- `/radar/va/` is not found. `/radar/review/pilot/` shows a visitor who is not signed in the line for approved reviewers, draws no map and asks the database for nothing.
- Of the public pages, only Sources names Virginia, in the one line that says reviewers read Loudoun's records.
- The live count against the fixtures. The saved fixtures hold 189 records and made 70 sites on the local copy. 39 of their 41 approved cases are older than the collector's two-year window, back to 2002. The live read asks for two years only: 2 approved cases and 148 plans, the 150 records it reported.

**Still unverified**

- The pilot page as an approved reviewer sees it on the live site. It was checked signed in on the local copy only. Nobody was signed in or approved for this check.
- Loudoun's first scheduled run, due December 9.

**With the owner**

- Approving a reviewer. A new reviewer signs in at `/radar/review/` and sends the application. The owner approves at `/radar/review/admin/`.
- Prince William's terms, and when Virginia goes on the public maps.

## December 2, 2026 — Virginia for reviewers only: a held state

**On the owner's word:** let a reviewer see Virginia through the reviewer desk. Not pushed. The hosted database is untouched and Loudoun's schedule has not started.

- **Why a new stage.** Until now a pilot state was listed on the site as soon as a source there was read. Switching Loudoun on for a reviewer would have put Virginia on the public maps. A held state is read and reviewed and stays off the public site. Making Virginia public later is two lines, on the owner's word: add it in `private.state_is_public` and take it out of `HELD` in `scripts/export_web_data.py`. A test fails while the two disagree.
- **Database, tests first.** `tests/db/test_held_states.py` (14 tests), then migration `20261203000002_held_states.sql`. The public record counts, the monthly counts and the public meetings list leave a held state out. `review_county_record_counts()` gives every state's counts to an approved reviewer and no rows to anyone else; the public cannot call it. A trigger refuses to publish an alert in a held state, for an administrator too. A draft may be saved. Applied locally only.
- **Loudoun is switched on, for reviewers.** `va_loudoun_applications` is `method: http`, registered in the run registry, with a weekly schedule on Wednesdays at 10:17 UTC. The schedule starts only when this is pushed. Prince William stays off: its terms ask for an indemnity and the owner has not accepted them.
- **Reviewer desk.** A new page, `/review/pilot/`, for approved reviewers: what is read, a map of the two counties shaded by records, Virginia's sites by stage and the two sources with what each cannot say. The desk links to it and counts Virginia's sites. The queue has a state filter and names Virginia's counties. On a Virginia site the administrator's alert form has no Publish button and says why.
- **The public site is unchanged but for one line.** Still 357 public pages, two maps, no `/va/`. The Sources page now says the Loudoun source is read and that Virginia is not on the public maps yet. Three guards hold the line: only reviewer-desk files may import the held states (`web/tests/pilot.test.ts`), no public page source names the state, and the built-site check fails when a public page other than Sources does.
- **Checked locally, signed in.** With the fixtures and Loudoun's saved records in the local database: the public home page showed 3 records in 2 counties, Texas only, while Virginia held 9. A signed-in person who had not applied saw no Virginia link and was refused the page. After applying and being approved in the local database, the same person saw the desk row (70 Virginia sites), the page, Loudoun shaded for 9 records and Prince William as not read, and the queue's 6 Virginia sites waiting for review, each named "Loudoun County, Virginia". As a local administrator the alert form offered a draft and no Publish. The local database was reset afterward.
- **Found in that check and fixed.** The map's caption and key are white for the dark band and were unreadable on the desk's paper. The desk map takes ink. Two held-state tests assumed an empty alerts table; they now look at their own site and run in CI's records-present pass.
- Python: 1,656 pass, and the policy tests with records present: 173 pass. Site tests: 141 pass; type check clean; 358 pages build under `/radar`.

**Left for the owner's word:** pushing; applying migration 20261203000002 to the hosted database; the first Loudoun run; moving the pin; approving any reviewer, which only an administrator does at `/review/admin/`. **Known limits:** the repository is public, so the pilot is visible in the code and the Sources page. A reviewer sees Virginia only after signing in and applying. **Unverified:** nothing here has run against the hosted database or Loudoun's live service.

## December 2, 2026 — Published stage two, Virginia dormant

**On the owner's word:** publish dormant.

- Commits through ede5034 pushed, CI green. Hosted migration 20261203000001 applied; the dry run listed it alone. SAC pin moved (SAC commit 61af968).
- **Verified live** on standuptocorruption.org/radar: the home page still shows two maps and Texas and Michigan in the navigation, with 90 records, 12 counties and 7 alerts, so the count and alert functions the migration recreated answer. `/radar/va/` is a 404. The Sources page lists the two Virginia sources as not read. On the sign-up form ZIP 76048 reaches 9 Texas counties and ZIP 20175, in Loudoun County, reaches none. No console errors.
- **Found, not fixed:** the sign-up form's ZIP field can snap back to an earlier value when keys arrive faster than the page redraws, as with a held Backspace. It is older than this change. Typing at a person's pace works.
- **Found on this machine:** a stale duplicate of the main ref and the index inside `.git`, the kind iCloud leaves, stopped `git fetch`. Both were moved out of the repository. The duplicate ref pointed at an older commit already in history.
- **Not done, and waiting on the owner's word:** switching `va_loudoun_applications` on, with its run registry entry and weekly schedule; Prince William's terms.

## December 2, 2026 — Virginia pilot, stage two: Virginia set up as a state, dormant

**On the owner's word:** stage two. Not pushed. Both Virginia sources are still switched off, and the hosted database is untouched.

- **Config and pipeline.** `config/counties_va.yaml` lists Loudoun (51107) and Prince William (51153). One table, `STATE_PREFIX`, maps a state to its county code prefix for the pipeline, the site grouping and the alert email. A source can now declare the counties it reaches (`counties:`), and both Virginia sources do.
- **Database, tests first.** `tests/db/test_virginia.py` (9 tests), then migration `20261203000001_virginia.sql`: one function, `private.state_of`, gives a county code's state, and the three table checks and four functions that had Texas and Michigan written into them use it. A Virginia county outside the pilot is refused the same way a Texas county outside the list is. Applied locally only.
- **The site lists a pilot state only when the radar reads a county there.** The export skips Virginia while no Virginia source is read, so today's build is unchanged: 357 pages, no `/va/`, and the only mention of Virginia is the two unread sources on the Sources page. A test holds both sides of that rule.
- **Site code no longer names two states.** Maps, ZIP sign-up, account page, navigation, the home page lede and the map frames are built from the listed states (`web/src/lib/states.ts`). The outline file now holds the two Virginia counties and the ZIP file the ZIPs within 100 miles of them (14,259 ZIPs in all), rebuilt from the same Census files; the hashes matched the source note. Both loaders drop any county of a state the site does not list, so a Virginia ZIP reaches nothing today. Tests hold that.
- **Checked locally with Loudoun switched on for an hour, then switched back.** The saved Loudoun fixture went through the real store and processing step into the local database. The home page drew three maps, Loudoun shaded for 9 records in the past year and Prince William as not read. The Virginia page, both county pages, the Loudoun thread and the method page's pilot paragraph rendered with no console errors.
- **Two false sentences caught in that check and fixed.** The Virginia page said the radar reads local meeting agendas in Loudoun. The sentence now names what is read (`read_what`, "county land-use applications" for Virginia). The meetings list said no meeting on the agendas the radar reads uses the words; a state with no agendas read now says "The radar reads no meeting agendas in Virginia yet."
- **A county with no drought figure is no longer shaded as "None".** It takes the not-read color and the key says so. The drought and power plant sets hold Texas and Michigan only. In live data every Texas and Michigan county has a figure, so nothing there changes.
- **Applications now reach a reviewer.** In the first local run all 71 fixture signals sat on no site: an application names no company, point or project, and a record on no site is never reviewed. The county's own application number is now kept as the project number, an existing joining rule. In the second run the 71 signals made 70 sites and 6 moved to review. No threshold or weight changed. A filing and its approval share a number and a site.
- Python: 1,641 pass, and the policy tests with records present plus Virginia's: 168 pass. Site tests: 138 pass; type check clean; 357 pages build under `/radar`.

**Left for the owner's word:** applying the migration to the hosted database; switching `va_loudoun_applications` on, which also means a run registry entry and a weekly schedule; Prince William's terms, which ask for an indemnity; pushing; moving the pin. **Unverified:** nothing has run against the hosted database or either county's live service since stage one's two Loudoun reads. The Loudoun fixture reaches back to 2002, so the 71 signals overstate what the live two-year query returns (32 in stage one's count). The QPQ Tracker's money feed has no Virginia figures, and the Virginia page says so.

## December 2, 2026 — Virginia pilot, stage one: sources, collectors and the land-use signal

**On the owner's word:** bring Virginia in through the radar's review gate. Not pushed. Both sources are switched off.

- **What comes from the map and what does not.** The Northern Virginia map's payload is not used: every row there is an unreviewed lead tied to sites by location. The radar reads the two counties' own records afresh and counts only what a record says in its own words.
- **Sources read first.** Notes for `va_loudoun_applications` and `va_pwc_applications`. Neither county's GIS host publishes a robots file. Loudoun's terms are a liability disclaimer only. **Prince William's GIS Data Portal terms ask the user to indemnify the County.** That is the owner's to accept, so no data query went to that host; its fixtures are cut from copies the map project saved by hand on November 2. The counties' agenda archives and Virginia's campaign finance hosts bar programs and are not part of this.
- **Collectors.** `collectors/arcgis.py` reads a county map service: named fields only, no shapes, and a refused or cut answer stops the run. Loudoun: two queries for applications whose own name or description says data center, in the last two years. Staff names and emails in the layer are never asked for. Prince William: the County's own data center campus list, then its pending cases, stored marked with the campus the County ties each to. Of 13 pending cases on that list, 3 say data center in their own name.
- **A new signal, `zoning_application`,** "Land-use application", at the local approval stage, with reviewer guidance. In the scoring file it sits at the lowest weight, the same as an agenda item, until the owner sets one. No existing score changes.
- **What the fixtures yield.** Loudoun: 30 land-use applications filed in two years (16 special exceptions, 7 legislative applications, 2 commission permits and five others) and 2 approvals in that window, 9 of them in the past twelve months. Engineering plans, plats, bonds and letters are left out. Prince William: 13 pending cases.
- **People in free text.** Two Loudoun letters named a person or a phone number in their description. Descriptions are searched and never copied into a signal, Loudoun's stored copies are marked restricted, and the fixture's letters have their text replaced.
- **Not registered to run.** The collectors are not in the run registry and have no workflow, so nothing can fetch until stage two.
- Python: 1,630 pass. Site tests: 130 pass; 357 pages build.

**Stage two, not started:** Virginia as a state. Database checks on three tables and five functions that map a county code to a state, subscriptions and alert email, ZIP lookup, county outlines, the site's Virginia pages, then the run registry and schedules. **Unverified:** nothing has run against the hosted database, and no Virginia record is anywhere but in test fixtures.

## December 2, 2026 — Published the counting rework

**On the owner's word:** publish.

- Commits through 1b5fc12 pushed, CI green. No migration was needed. SAC pin moved (SAC commit d3579f3).
- **Verified live** on standuptocorruption.org/radar: no sweep on either map; "A count, not a forecast" on the home page; the map note ends "The shade is a count"; the Sources page; the thread index; Harris County's thread with 8 records across 2 processes, 6 named parties and the link to the study's Texas money; the method page with no scoring section and "two had a signal before they were public". No console errors.
- **Not changed:** the Northern Virginia map, the scoring numbers in the public repository and the build plan, the site's name and the paper draft all wait on the owner.

## December 2, 2026 — A counting tool: sweep off, scoring off public pages, Sources page, county threads

**On the owner's word:** take off the spinning sweep; the site collates and counts local signals and does not predict; scoring is for reviewers only; highlight the sources and method; tie the QPQ Tracker in further so a reader can pull a county's thread; build the Citizen Portal connection; fold in the Northern Virginia map; draft a paper. Not published.

- **The sweep is gone** from both maps, with its range rings. A test holds that.
- **Counting, said plainly.** Home page, map note, footer and method page now say the site counts records and does not predict, and that a shade is a count. The method page opens with "Counting, not predicting". The older rule that copy say an area is "worth keeping an eye on" is replaced by this one, and its test with it.
- **Scoring is off every public page.** The method page's scoring section is replaced by a short one: reviewers use an internal ranking, the site does not publish it and no count uses it. The scoring numbers moved from `places.json`, which every page loads, to `scoring.json`, which only the reviewers' check panel imports. Tests hold both. **Still public:** the build plan and `config/scoring.yaml` in the public repository, and the reviewers' page bundle for anyone who asks for it by address. Closing those is the owner's call.
- **Sources page** at `/sources/`: all 18 sources read today in five kinds, each with its publisher, what one record says, what it cannot say and how it is read, then the 11 listed and not read with why. The words live in `config/source_guide.yaml`; the export fails for a source with no entry. The home page gains a summary by kind.
- **County threads** at `/<state>/<county>/thread/` and an index at `/thread/`: every public record for a county newest first with its process, who it names and where to read it, then each named party with what the QPQ Tracker's study counts from a company of exactly that name and any lobby registration. Whole names only: a project company does not match its parent. It states sequence and asserts no cause.
- **Citizen Portal** (`us_citizenportal`): its robots file allows an unnamed reader, and its site answered the radar's identified reader with a bot challenge on the first page. The check stopped there. The radar never reads it. County pages can link to it from `config/citizenportal_places.csv`, which a person fills after opening each page in a browser. The list is empty, so no link shows. An API, feed or embed needs the owner to ask the company.
- **Method page corrected:** the backtest found two early records of 73 judged projects, not one. The new companies sentence no longer says "the past year".
- **The Northern Virginia map is not integrated.** It lives on the QPQ Tracker branch `feat/dc-money-map`. Read in full on December 2: all 205 projects and every other row are unreviewed leads, its approved plan bars anything public before review, its payload names five private donors on unreviewed matches, and no script yet turns reviewed rows into a public payload. The radar's repository is public, so committing that payload would publish it. Nothing was copied. The decision is the owner's.
- **Paper:** a draft on method and sources, about 5,500 words, in `docs/paper/` and not committed, with ten open points for the author.
- **A hang found and fixed.** The site's type check stopped finishing when one component started seven database calls in a single `Promise.all`. Each call now has a plain return type.
- Site tests: 130 pass; 357 pages build. Python: 1,618 pass.

**Verified** locally with throwaway rows, since removed: no sweep, the new wording, the Sources page, and threads for Wise and Harris counties. **Unverified:** nothing is pushed or on the public site.

## December 1, 2026 — Published the four collectors

**On the owner's word:** publish.

- Commits through 2921f6f pushed, CI green, hosted migration 20261202000004 applied. Each collector ran once on GitHub, all "ok": franchise taxpayers 1 copy, Ethics Commission 2 workbooks, Harris 1 extract, PUC 15 pages (14 new, now including the water lists). Processing built `new_companies` and `lobby_clients`. `water_releases` has no copy yet: no water filing this week mentioned expedited release or decertification, so no water docket search ran. Harris made no signal: no recent company buyer matched the Comptroller's list or used data center words.
- **A false sentence, caught live and fixed.** The Texas page said the new companies were "formed in Texas in the past year", but one weekly read covers 30 days. The list now names the date its data starts, and a test holds it (f9e59fd). That commit failed CI on a missing import, which my local check missed because I filtered its output for "errors" and the summary said "1 error". Fixed in 604315f, CI green.
- SAC pin moved twice: b3811cf, then f682ed1 for the fix. **Verified live** on /radar/tx/: "4 companies with data center names were formed in Texas since November 1, 2026", Lubbock Digital Infrastructure tied to Lubbock County, and 48 lobbying companies with 156 registrations, 24 not on last year's list. No console errors.

## December 1, 2026 — Four collectors from the experiments

**On the owner's word:** build the four recommended collectors. Not published yet.

- **No score changed.** Harris purchases use the existing `entity_land_purchase` signal and water dockets the existing `commission_docket` signal, each only for the radar's usual reasons: a data center term or code word, or a company on the Comptroller's list. New companies and lobby registrations have no signal type. Giving them points would change scores, which section 11 leaves to the owner, so they are public lists instead.
- **`tx_active_franchise_taxpayers`**, weekly: new companies with strong data center terms in their names, from data.texas.gov. A company is tied to a watched county only by a watched town or county in its name, or a rural watched mailing county. The experiment's fixture gives 9 ties: the four Red Oak companies (Ellis), Nexus Hubbard (Hill), Three Forks (Parker, by address), Lubbock Digital Infrastructure and the two Round Rock companies (Travis by the place list, though Round Rock lies mostly in Williamson).
- **`tx_ethics_lobby`**, daily, conditional: this year's and last year's lobbyists-by-client workbooks, stored whole and restricted. `config/lobby_watch.yaml` holds the watch names; one company's spellings count as one. On the real 2026 list: 56 companies, 156 registrations, 30 not on last year's list. Lobbyists never leave the parser.
- **`tx_hcad_ownership`**, weekly, conditional: Harris's 31 MB file reduced to company purchases of the last 180 days (8,908 on December 1), stored restricted. People, trusts and estates are dropped before storage.
- **PUC water:** the PUC collector also reads seven daily water lists and searches water dockets that mention expedited release or decertification. A water case style's certificate is never read as a transmission line.
- **Context:** migration `20261202000004_more_context_sets.sql` allows `new_companies`, `lobby_clients` and `water_releases`; policy test first. The Texas page gains the new companies and lobbying lists; Texas county pages gain new companies and water petitions where any exist. Methodology gains a section.
- Fixtures keep real company rows. Every lobbyist, every Harris person and one petition by people were replaced with invented names before saving.
- Schedules: franchise Tuesdays 09:25 UTC, lobby daily 09:30, Harris Mondays 09:45.
- Site tests: 117 pass. Python: 1,614 pass; with residents: 173.

**Verified** locally with the real copies from the experiments: the Texas lists (96 new companies in a year, 9 tied; 56 lobbying companies), Wise County's Andiron petition and Parker County's Three Forks company. The rows were removed. **Unverified:** the collectors have not run on GitHub; the hosted database needs migration 20261202000004; the public site needs the pin. Whether the Harris 2027 folder exists in January was not tested.

## December 1, 2026 — Published the tax break list and map layers; method experiments

**On the owner's word:** publish, then run the collectors and the experiments.

- **Published.** Commits through 1ac1153 pushed, CI green, hosted migration 20261202000003 applied, SAC pin moved (SAC commit fafef19). Each new collector ran once on GitHub: drought 2 copies, EIA 2 (the page and the reduced workbook), JETI 61 (the agreements page and J0001 to J0060, stopping after five empty numbers). Processing built all three sets. **Verified live** on /radar/tx/: drought for November 24, 1,116 running and 323 planned Texas plants, and the JETI list (21 signed agreements, $138 billion proposed, 21 waiting, none naming a data center). No console errors.
- **Experiments.** Each allowed source read once, as its note describes, by four agents with the radar's user agent and at least five seconds between requests. 247 requests in all, none refused. Reports in `docs/experiments/`; each source note lists its requests.
  - **Business filings** (franchise taxpayers): for 29 owners on the Comptroller's list, this file had the company a median of 105 days first. Recommended weekly, 2 requests.
  - **Debt** (bond elections): no proposition names data centers. Useful as context only.
  - **Lobbying** (Ethics Commission): data center and large-load registrations rose from 30 in 2024 to 92 in 2026, 20 companies new this year. Lead time mixed. Recommended daily, 1 request. Austin and lda.gov: no collector.
  - **Land:** Harris's weekly ownership file shows EdgeConnex Operations 5D LLC buying land on July 16, 2026, not on the Comptroller's list. Lead time against the list looks like weeks, not months. Hood's yearly roll suits a backtest. Travis (510 MB) and Harris acreage (139 MB) were not read under the 50 MB rule.
  - **Water:** no TCEQ, PUC or TWDB record names a data center. Adding water cases to the PUC collector would catch petitions to leave a water utility's area, such as Andiron TX 3 LLC in Wise.
  - **Hiring:** postings came 12 to 24 months after the radar's first record for a known project. Leads: a hyperscale development near Vernon, Aligned codes in Lubbock and Mansfield. Michigan and Oakland parcels gave nothing. The boards were found by search and guessing, not from each company's careers page as the note requires; recorded in the report, and a collector must not work that way.
- **Not built yet.** No experiment became a collector. That waits for the owner's choice.

## December 1, 2026 — Published the batch; a JETI tax break tracker; power and water on the map

**On the owner's word:** push and publish the batch, then build features 5 (tax break tracker) and 6 (power and water layers). The owner also decided: the archive may keep whole lobby lists; Workday's terms do not bar reading postings on an operator's own career site; the radar may walk JETI pages by number. All three are recorded in their source notes.

- **Published.** Radar commits through fea4cff pushed, CI green, hosted migrations 20261202000001 and 20261202000002 applied, SAC pin moved (SAC commit ffa1c26). The QPQ feed branch fast-forwarded the study site's main (2a5f215). Its robots file now opens the feed to `DataCenterRadar` only. The feed collector and processing ran once by hand: both states stored (documents 808 and 809). **Verified live:** the favicon, the county briefs and "Data center money in Texas politics" on standuptocorruption.org/radar/tx/ ($6.2M, 1,313 contributions).
- **Tax break tracker (feature 5),** source `tx_comptroller_jeti`. The current agreements page gives project type, proposed investment, limitation and minimum jobs. Each application's detail page gives district, applicant and every posted document with its date. The detail pages are walked by number until five in a row are empty. A first sweep by hand found 42 applications in 26 districts and 21 agreements. None names a data center. Seven are power plants. The documents and the list's data service sit on hosts whose robots answer 403 and are never fetched. The collector reads every page even when unchanged (new `conditional_requests` setting on collectors), since an unchanged page must still lead to the next number.
- **District to county.** `config/tx_school_districts.csv` from TEA's public domain district list, built by `scripts/build_school_districts.py`. A first try turned TEA's county number into a federal code by arithmetic and put Palacios ISD in Marion County. TEA sorts counties with spaces ignored and the Mc counties after Maverick, so the script now maps by name and checks the rule against all 1,022 districts before writing. Source note `tx_tea_district_counties`.
- **Power and water layers (feature 6).** Sources `us_eia_power_plants` (monthly; the 14 MB workbook is not kept, only Texas and Michigan plants rolled up by plant and status) and `us_drought_monitor` (weekly, two calls). New `collectors/xlsx.py` reads a workbook sheet by sheet with defusedxml. The page's newest workbook links sit inside an HTML comment; comments are removed first.
- **One store for context.** `public.context_sets` (power_plants, drought, tax_breaks), each payload listing the stored copies it came from with address, time and hash; `public.context_set(name)` for anyone. Migration `20261202000003_context_sets.sql`, 6 policy tests written first. Built each processing run by `pipeline/context.py`.
- **On the site.** Under each map: shade counties by records or by drought this week, and show power plants (20 MW or more drawn; counts include all). Drought uses the Drought Monitor's colors and credit; plants are teal, planned plants a ring, with a popup per plant. A layer's data loads only when a reader turns it on. The Texas page and each watched Texas county's page list JETI applications: signed agreements by investment, then applications, power plants marked, each linked to the Comptroller's page. Methodology gains two sections.
- Schedules: JETI the 3rd at 09:05 UTC, EIA the 27th at 09:10, drought Fridays at 09:20.
- Site tests: 114 pass. Python: 1,573 pass; with residents: 170.

**Verified** on the local database with the real copies saved today: the Texas map with drought and 991 plants, a plant popup, the home page with both states, the Texas list (21 signed agreements, $138 billion proposed, 21 waiting) and the Harris County list (6 entries). Phone width checked. The rows were removed. **Unverified:** the three new collectors have not run on GitHub; the hosted database needs migration 20261202000003; the public site needs the pin. Whether JETI is open to data centers under its NAICS list is still not read.

## December 1, 2026 — Connected to the QPQ Tracker's study; a radar favicon

**On the owner's word:** connect the radar to purchasingpolicy.org; the owner can change that site's robots rule. Also a radar favicon.

- **On the study's side** (branch `feat/radar-data-feed` of the QPQ Tracker, commit 2a5f215, pushed as a branch only): a feed at `/api/v1/data-centers/feed`, one cached-row read, and a robots group that opens that one path to `DataCenterRadar` while `/api/` stays closed to every other agent. Checked on a local copy with the radar's robots parser. A push to the site's main branch was refused by the session's permission check, so the feed is not live.
- **On the radar's side:** source `us_qpq_data_center_feed`, collector and parser (`collectors/us/qpq_data_center_feed.py`, 12 tests on fixtures from the local copy), processing into `public.study_state_money` (`pipeline/study_money.py`), and `public.study_money(state)` for anyone (migration `20261202000002_study_money.sql`, 5 tests written first). Weekly workflow, Mondays 09:40 UTC; until the site's change is live its robots file refuses the path.
- **State pages** gain "Data center money in Texas politics": what the study's payers gave, the largest payers and recipients with links to the study, the state's data center measures with official links, and the study's caution.
- **Favicon:** the radar mark as SVG, a 32-pixel PNG and an Apple touch icon.
- Site tests: 103 pass. Python: 1,518 pass; with residents: 164.

**Verified** locally: the Texas section with the fixture's figures. **Unverified:** the live feed, the hosted database (needs two migrations) and the public site.

## December 1, 2026 — Source checks for the new methods: debt, business filings, incentives, lobbying, land, water, hiring, map layers

**On the owner's word:** experiment with every suggested method except import records. Before any collector, each source's robots file and terms were read and recorded. 32 new notes in `docs/sources/`. No collector was written.

- **Allowed or partly allowed (13):** Texas Bond Review Board data, including bond elections with a county field (`tx_bond_review_board_debt`); the Comptroller's active franchise taxpayers file (`tx_active_franchise_taxpayers`); JETI application detail pages, though their list and PDFs sit on hosts whose robots files answer 403 (`tx_comptroller_jeti_applications`); Texas Ethics Commission yearly client lists (`tx_ethics_lobby`); Austin's lobby registry (`tx_city_lobby_registries`); four appraisal districts, Hood, Dallas, Harris and Travis (`tx_appraisal_districts`); Oakland County parcels (`mi_parcels`); TCEQ pending water rights (`tx_tceq_water_rights`); PUC water and sewer CCN cases (`tx_puc_water_ccn`); TWDB planning and financial assistance; EIA-860M power plants, Drought Monitor county statistics, and WRI Aqueduct and TWDB water layers; Greenhouse and Lever job APIs; lda.gov.
- **Manual (9):** Texas SOS (paid), Michigan's business registry, MSF board and bond packets (bot screens), WorkInTexas, Pure Michigan Talent Connect, Michigan lobby search, statewide Texas parcels, transmission lines (HIFLD Open closed in August 2025), grid zone outlines.
- **Restricted (10):** MSRB EMMA, Michigan Treasury, Michigan's data center exemption (secret by law, MCL 205.94cc(7)), EGLE water withdrawals, Detroit's lobby lists, NLx, Indeed, LinkedIn and Glassdoor.
- **Two slips, recorded in their notes.** One HEAD request to a Texas Ethics Commission file host before its robots file was read; no body fetched. Three requests to a Dallas appraisal file meant to read under 70 KB each pulled the whole 171.5 MB file because the server ignores byte ranges; all copies were deleted.
- **For the owner:** whether the archive may keep whole lobby lists, which name lobbyists; whether Workday's terms reach operators' career sites; whether to walk JETI detail pages by number.

## December 1, 2026 — Radar loop, upcoming meetings, paper-trail stages and county briefs

**On the owner's word**, four of the ten suggested features (1, 2, 3 and 10). Not published yet.

- **Migration `20261202000001_loop_and_meetings.sql`** (local only). `public.county_record_counts_by_month()` splits the same records as the yearly counts by month. `public.upcoming_meetings()` lists meetings from today through 180 days whose agenda records use "data center" itself, not set aside and not on a rejected site, one row per meeting with its date, county, the government's reference, its page, the words and whether the words sit beside rule making. No summary, snippet, site or score. Tests first: 13 in `tests/db/test_loop_and_meetings.py`, seen to fail; one test then fixed to use the database's date, which is UTC's.
- **Radar loop** under the maps: a play button, a month slider and the month in words. Each frame recolors the counties without redrawing the map. Popups keep the year's count.
- **Upcoming meetings** on the home, state and county pages: date, government, county, the words and a link to the agenda, with a note that an item can use the words and be about something else.
- **Paper-trail stages** on each alert page, and a line in each alert list entry: land, local approval, power and water, state permits, site work. Every signal type in `config/scoring.yaml` sits at exactly one stage; a test holds that.
- **County briefs** at `/<state>/<county>/brief/`: figures, the year by month as bars, alerts with their stages, meetings, the sources read, and a print button. Print hides the screen around it.
- Methodology gains four short sections. Site tests: 100 pass. Python: 1,501 pass; with residents: 159.

**Verified** on the local database with throwaway rows: the loop plays and stops on the full year, two meetings list in date order with the rule-making line, an alert shows 3 of 5 stages, and the Hood County brief draws its bars. The rows were removed. **Unverified:** the hosted database (needs the migration) and the public site (needs the pin).

## December 1, 2026 — Published: the radar screen

**On the owner's word: push and publish.** Pushed 2cd9f01 (CI passed). The site's pin moved to 2cd9f01 (site commit fc748db) and Vercel deployed it.

**Verified live:** the night screen, both maps on the dark style with the scale colors and the sweep, the figures from the hosted database (88 records in the past year, 12 counties, 7 reviewed alerts), and no console errors under the site's security policy.

## November 30, 2026 — The public site redesigned as a radar screen

**On the owner's word:** more color, the feel of a Doppler radar, more polish, no signs of a machine-made site.

- **A night screen at the top** of every public page: the masthead, and on the home, state and county pages the headline and the maps. A strip in the scale's colors runs along the top. The reading below stays on paper, and the footer closes on the night ground.
- **The scale is a weather radar's:** green for one record, then yellow, orange and red, violet for 16 or more. Counties with records get a soft bloom. Read counties with nothing gathered are slate blue; counties not read yet sit close to the ground. The maps use OpenFreeMap's dark style (`docs/services/openfreemap.md`).
- **A slow sweep and range rings** over each map, under its buttons and popups. Off for visitors who ask for reduced motion.
- **The key** is a ruled scale bar. The map note, the home page aside and the methodology now speak of "high on the scale" in place of "darker".
- **A ZIP field on the home page.** It opens the sign-up form with the ZIP filled in (`?zip=`).
- A small radar mark beside the name. Reviewed alerts carry a red rule. The alert map uses the dark style too.
- Site tests: 91 pass. Both builds pass.

**Verified** on the local database with throwaway rows: home, state and county pages at desktop and phone width with no sideways scroll, the sweep, the key, and the home ZIP field opening the form with 48104 filled in and its 8 counties named. The rows were removed. **Unverified:** the public site, which needs a push and the pin.

## November 30, 2026 — Published: heat map, ZIP sign-up, redesign

**On the owner's word: push and publish.** Pushed 06ed41c (CI passed). Migration `20261201000001` applied to the hosted database. The site's pin moved to 06ed41c (site commit 748f35b) and Vercel deployed it.

**Verified live:** the home page shows the new opening and figures (89 records in the past year, 12 counties, 6 reviewed alerts). Both maps load counts from the hosted database through the anonymous key under the site's security policy, with no console errors. `/radar/geo/` serves both Census files. On the sign-up page, ZIP 48104 within 25 miles names 8 counties. Nothing was submitted on the live site.

**Found:** the form said "The radar watches all of them" for Michigan counties, because Michigan is set up for all 83. The radar reads agendas in only 6 today. **Fixed the same day on the owner's word:** the form and the map now count a county only where records are read (`READ_FIPS` in `web/src/lib/places.ts`: Texas' 30, Michigan's 6). The form says "The radar reads records for Washtenaw, Wayne, Oakland and Monroe today, not yet for the others." The map greys the 77 Michigan counties not read and its key says "Not read yet". Site tests: 91 pass.

## November 30, 2026 — A county heat map, ZIP sign-ups and a redesign of the public site

**On the owner's word:** shade counties by record counts in place of dots; let people sign up by ZIP and choose how many miles beyond it; say plainly that a dark county is worth watching and not that a data center is coming; make the site look human-built and sharp. The owner approved county counts of all records and asked not to say "most are not reviewed".

- **Migration `20261201000001_county_counts_and_zip.sql`** (local only): `public.county_record_counts()` gives each Texas and Michigan county's number of records in the past 365 days, leaving out records on a site reviewers rejected. A number per county and nothing else. Subscribers gain `zip` and `radius_miles` (0, 10, 25, 50 or 100), and a ZIP row must name the counties it reaches. Tests first: 13 in `tests/db/test_county_counts_and_zip.py`, seen to fail. Policy tests with residents: 146 pass.
- **Census outlines and ZIP points** for the map and the lookup: see `docs/sources/census_geo.md`. Built by `scripts/build_geo.py` into `web/public/geo/`. The ZIP lookup runs in the browser, so the hosted database holds no reference tables.
- **The heat map** (`web/src/components/HeatMap.tsx`) shades each state's counties from light to deep red by count, fades everything outside the state, and names a county's count and reviewed alerts on a click. Grey counties are not watched yet. It replaces the dots on the home, state, county and alert pages. A key and a note say a darker county is worth keeping an eye on and does not mean a data center is coming.
- **ZIP sign-up:** "By ZIP code" is the default. The form shows the counties a ZIP and its miles reach, and which the radar watches. "By state" stays. The account page edits either.
- **Design:** self-hosted Source Serif 4 and Inter, a red hairline at the top, a serif masthead with the organization's name, an opening with the headline and a side note, three figures, ruled sections, square buttons, no pills, cards, shadows or gradients. Footer and methodology rewritten so they stay true now the map counts every record.
- Site tests: 90 pass. Python: 1,488 pass.

**Verified** on the local database with throwaway rows: the figures, both maps, the county popup, the county page framing, a ZIP sign-up through the emailed link to a stored row (ZIP 76048, 25 miles, 9 counties, verified) and back into the account form, and a phone width with no sideways scroll. The rows were removed and the local database reset. **Unverified:** on the hosted database, which needs the migration, and on the public site, which needs the pin.

## November 30, 2026 — Bridgewater and Milan townships taken off the automatic list

**On the owner's word.** The Michigan run from GitHub's servers could not read either township's robots file and stopped asking both. Read again from elsewhere, both files allow every path, so the likely cause is the shared host refusing cloud servers, not a robots rule. Either way it is a refusal, and it is not worked around. Both are marked `refused` in `config/mi_agenda_site_terms.csv`. The collector reads 106 Michigan pages of 53 governments, and the site's Michigan agenda list drops them on the next pin. Tests: 1,475 pass.

## November 30, 2026 — Published: agenda lists, review queue, commission collector; Michigan scanned

**On the owner's word: push and publish.** Pushed dd64a7d (CI passed). The site's pin moved to it (site commit 172839d) and Vercel deployed it.

- **Verified live:** `/radar/tx/agendas` (66 governments in 22 counties) and `/radar/mi/agendas` (56 in 6) load. The methodology page's four agenda sources link to them and none links the data service. Ann Arbor links its Legistar calendar. The queue's live script holds the new wording. The site answers a trailing slash with a 308 to the address without it, as every radar page does.
- **The commission collector's schedule is active,** daily at 09:55 UTC. Its first scheduled run has not happened.
- **Michigan, run early by hand:** Legistar stored 5 documents. Own sites stored 231 and ended partial with 4 errors: two River Rouge agenda links answer 404, and the robots rules of Milan Township and Bridgewater Township now bar the collector, which stopped asking both. Processing by hand made 30 signals in 25 sites, all now in review, each one meeting's agenda, scored 4.3 to 4.5 against a placeholder line of 3. A township's meetings make separate sites: Augusta and Oshtemo three each.
- **Still to do:** take Milan and Bridgewater off the automatic list under rule 3. Decide whether a township's agendas should cluster into one site.

## November 30, 2026 — The review queue and desk are easier to work from

**On the owner's word: make the dashboard more user-friendly.**

- **A bug fixed:** the queue's "Your decision" column printed the stored value, so it showed the word the owner ruled out. It now says Accepted, Rejected, Unsure or None yet.
- **Stages as tabs with counts** in place of a hidden dropdown: Waiting for review, Candidates, Published, Rejected. Each says in a line what it holds. The tab is kept in the address, so a link can open it.
- **"Published", not "Accepted",** for the last stage. A site takes that status only when its alert is published. A site with enough acceptances stays in review, and its row now says "Ready to publish".
- **New columns:** where the site is, and how far it is toward a decision ("Accepted by 1 of the 2 needed. Rejected by 1."). Sites that wait for your decision are marked, listed first and counted above the table, with a Decide link.
- **On a phone** each site is a short block with labels, not a seven-column table.
- **The desk** shows how many sites wait for your decision, and for an administrator how many people applied, each with a link.
- Logic in `web/src/lib/queue.ts`, tests first in `web/tests/queue.test.ts` (6). Site tests: 80 pass.

**Verified:** on the local database with throwaway rows and a test sign-in: desk counts, tabs, order, marks and the phone layout, no console errors. The rows were removed and the local database reset. **Unverified:** on the hosted database. The public site does not change until the pin moves.

## November 30, 2026 — A collector for the utility commission's filings

**On the owner's word: build the collector.** The commission allowed it the same day, if throttled.

- **`collectors/tx/puc_interchange.py`** reads the last week of daily electric filing lists, one request every five seconds. A list is kept as its rows whose description holds "data center", "datacenter" or "large load", without the filer: filers are often members of the public. Each term found on a day leads to one docket search, which gives the docket's utility and case style. No filing is downloaded and a docket's own page is never read.
- **`puc_docket_search` in `pipeline/signals.py`** makes one signal for each of the 30 counties a case style names. A certificate or a line is a transmission filing. Otherwise a commission docket. No county named: no signal. A docket naming more than two counties counts for half in each.
- **Fixtures** are real pages from today with every filer's name replaced and every unmatched description blanked.
- **Workflow** `collect-tx-puc-interchange.yml`, daily at 09:55 UTC. Local only: pushing it starts the schedule, so it waits for the owner.
- Tests first: 16 new. 1,475 pass.

**Verified live:** a dry run read 7 daily lists and 1 docket search, status ok. **What to expect:** few signals. From September to November, 7 dockets had a "data center" filing and only one named a county. **Unverified:** a results page that runs to a second page; how often "large load" leads to a search.

## November 30, 2026 — The agenda sources link to a readable list, not a page for programs

**On the owner's word: resolve the broken link to the Legistar agendas.** The sources list on the methodology page linked "Meeting agendas of Texas governments that use Legistar", and the Michigan one, to the Legistar data service's home page. That page is a bare page for programmers that says nothing to a reader and looks broken. The two "own websites" sources linked a raw spreadsheet on GitHub.

- **A page for each state, `/tx/agendas/` and `/mi/agendas/`,** lists every government whose agendas the radar reads, by county. A Legistar government links its own meeting calendar. A government that posts files on its own site links the page that lists them, named by board.
- **The lists come from the collectors themselves** (`cleared_clients` and `cleared_pages`), exported by `scripts/export_web_data.py`. The site names only what is read. A government drops off when its check is older than 180 days, as it does for the collector, and the freshness test then says to export again.
- The four agenda sources now link to that page. Each state page links it too.
- Tests first: 2 new in `tests/test_web_data.py`, seen to fail. 1,459 pass. Site: check clean, 74 tests, both builds, every address inside /radar.

**Verified live:** all ten Legistar calendars (9 Texas, Ann Arbor) answer 200. The meeting pages and data-service links on public alert 49 open. **Unverified:** each of the 168 own-site pages was not opened today; each was read by its check and by the collector within the last week. The new pages are not on the public site until the pin moves.

## November 30, 2026 — The administrators' email is on

The owner set `RADAR_ADMIN_NOTICE_LIVE`. The three commits are pushed (CI passed), migration `20261130000002` is applied to the hosted database with row security on, and the workflow "Tell administrators of applications" is active. A run by hand went live and said "No application waits to be told": nobody has applied. **Unverified:** an email through the provider, which happens at the first application.

## November 30, 2026 — Administrators are told by email when a person applies to review

**On the owner's word: build it.** Until now an application showed on the administrator's desk and nowhere else.

- **A job, `pipeline/admin_notice.py`,** finds the applications still pending and not yet told, emails each approved administrator whose address is verified, and records that it did, in one transaction. A failure records nothing, so the next run tries again. Each application is told once. Two runs at once cannot tell one twice.
- **The email names nobody.** It says how many applied and links the administrator's desk, which shows who. It does not use the word the owner ruled out.
- **A migration, `20261130000002_reviewer_notices.sql`:** a private table of which applications were told and when. It names no administrator and no address. Nobody signed in or anonymous can read or write it.
- **A workflow, `admin-notice.yml`,** each hour at 47 minutes past, and by hand.
- **Its own switch,** `RADAR_ADMIN_NOTICE_LIVE`, apart from the switch for subscribers' alerts. Until the owner sets it the job is a dry run: it counts and sends and records nothing.
- Tests first, seen to fail: 9 without a database, 6 against it. All 1,457 pass. The policy tests pass with residents.

**Not done, and the owner's:** the migration is not on the hosted database. The workflow is not pushed, so nothing runs. The switch is not set. Sending email to the administrators is real email, which the build plan's stop list leaves to the owner.

**Not verified:** an email through the provider. Whether GitHub runs an hourly schedule near the hour: its daily ones have run about eight hours late.

## November 30, 2026 — The utility commission answered: public filings may be read, if throttled

**The owner forwarded the commission's reply** to the permission request of November 23, 2026. Its agency counsel wrote that public filings are for public access and use, with no limit beyond general law, and that automated downloads at a high rate may be blocked as malicious, so they must be throttled.

- `tx_puc_interchange` is marked `allowed` in `config/sources.yaml`, with the reply recorded in its source note. **It stays `manual`:** no collector is written. Writing one is a milestone of its own, and running it needs the owner's word.
- The reply did not answer the two questions on method and on limits to rate and hours. The collector would keep the pace the request promised: one request every five seconds or slower, once a day.
- The PUC is the first of the letters to be answered with a yes.

## November 30, 2026 — A second person asked to sign in, and the owner expected an email

**Raised by the owner:** someone tried to sign up to be an administrator, and the owner got no email. **Nothing was changed.** Read from the hosted database and the sign-in service's log, without names or addresses.

- **A second account was made at 17:34 UTC.** The sign-in service took the request, answered 200 and logged that a link was asked for, with no error. So it handed the email to the provider. This is the first sign-in email seen sent since the mail settings were changed. Whether it arrived is in the provider's own log, which this session cannot read.
- **The link has not been opened.** The account's address is not verified and it has never signed in.
- **So there is no application.** A person applies to review after signing in. The reviewers table still holds one row, the owner's.
- **The radar never emails an administrator.** No code does. An application shows on the administrator's desk and nowhere else. The owner expected an email, and that expectation is reasonable: it is a gap.
- **Nobody can sign up to be an administrator.** The plan gives no such path. A person applies to review, an administrator approves that, and the administrator's role is given by hand.
- **The sign-in email is the hosted service's stock one,** whose subject and text use the word the owner ruled out. Its wording is set in the project's dashboard, which is the owner's.
- **A correction.** The entry below says the owner reported that sign-in email works. The database shows the owner's own last sign-in link was sent on November 27, before the mail settings changed. No email through the new settings had been seen until this one.

## November 30, 2026 — Readable sources on a public alert, and the word "confirmed" is gone

**Two instructions from the owner, both while Michigan was being turned on.** Built and tested. **Nothing here is public or on the hosted database yet.**

**1. "The source data needs to be in a readable format and user friendly."** The owner opened a public alert's source link for an agenda read from Legistar and got the data service's raw answer. This is the gap named two entries below and left.

- **A migration, `20261130000001_public_readable_page.sql`:** the public view now passes on, for each record, the page a person can read. The pipeline already keeps it with every agenda signal: the meeting's own page on the government's site. It is passed on only when it is a web address. Nothing else about the view changes.
- **The public alert page links the meeting's page** where what the radar fetched is a file for a program. An agenda file that can be read is still linked itself. A well report still links the board's viewer.
- **Where the record was fetched from is still shown,** apart and named for what it is: the government's data service, or the state's download of every report. The fingerprint and the day stay.
- Database tests first, seen to fail: the page is there, what was fetched is still there, and only a web address is ever passed on. The policy test that fixes what the public can read was updated to the new field.
- **Not on the hosted database.** A dry run of the push names this one migration as the only one missing. Applying it changes what the public key can read, by one field, and waits for the owner's word.

**2. "Don't use the word confirmed. Use something else."** This departs from the build plan, whose section 7 says every public alert carries "the word confirmed". The plan's text is left as written. The owner's instruction governs.

- **An alert a reviewer has checked is now "reviewed."** Reviewed alerts, reviewed alert, "What reviewed means". An alert page reads "Checked against its sources by 1 reviewer."
- **A reviewer "accepts" or rejects a site.** The site's status on the desk reads "Accepted". The guidance's list is headed "Check".
- **A subscriber "verifies" an address.**
- **The alert emails** say reviewed and verified, in their subjects and text.
- **The stored values are unchanged:** the decision is still stored as `confirm` and the status as `confirmed`, since the database's rules read them. One refusal the database words with the old term is reworded by the page for the administrator who sees it.
- A test reads every page and component and fails on the word wherever a person would see it. Another does the same for the emails. The built site was searched: the word is left only in names a program reads.

**Tests:** 1,442 pass, and the site's 74. Both builds pass.

**Made public the same day, on the owner's word: publish all of it.**

- **Pushed:** three commits to the radar repository, `efc8fa1` to `0afd276`, after a scan for secrets found none. CI passed, both jobs.
- **The migration is on the hosted database,** applied with the project's own tool. Checked after: the ledger's newest entry is this one, the six public alerts are unchanged, each record now carries the new field, and it holds an address only on the agenda records. The view's rights and its two safety settings read as before.
- **The public site's pin moved** from `85a38de` to `0afd276`, commit `3fde9fd` in the organization's site repository, after that site's build step was run by hand against the new commit. This move also carries the Michigan wording, whose own push was refused earlier.
- **Verified live, on a real alert opened in a browser:** it is headed "Reviewed alert" and reads "Checked against its sources by 1 reviewer". Each of its two agenda records links "Open the meeting's page", which leads to the city's own page for that meeting, and names the data service apart. The home page says reviewed alerts and gives the Michigan sentence with its six counties. Six pages were read for the old word and none shows it. The organization's home page answers 200.

**Not verified:** the readable page itself was not opened: whether the city's site shows the meeting is the city's. A well report's alert in a browser. The reviewer's desk and the emails with the new words, since no session signs in and no email has been sent.

## November 30, 2026 — Michigan is turned on, and sign-in email works

**The owner's words:** turn on Michigan, the email sign-in worked, forget about the first six public alerts.

**1. Michigan's local agendas are read by a job.** This is a step on the build plan's stop list: automating a source. Three runs by hand came first.

- `config/sources.yaml`: `mi_agendas_legistar` and `mi_agendas_own_sites` go from `manual` to `http`.
- Both collectors are on the list a job can run, in `collectors/run.py`.
- Two workflow files, each on a daily schedule: Legistar at 11:35 UTC, the governments' own sites at 11:40. They follow the Texas collectors, five minutes apart, and processing still starts 100 minutes after the last of them, which the schedule tests require.
- **What a run reads is unchanged by this:** the pages the agenda inventory and each site's terms clear. Today that is 110 pages of 55 governments and Ann Arbor on Legistar, in six counties.
- **The scoring was not changed.** A record that uses the words "data center" reaches a reviewer by itself. A record matched on a code word alone does not.

**2. The site would have said something false, and now does not.** With a Michigan source read, the pages were written to say the radar reads records for all 83 Michigan counties. It reads local agendas in six. Found before the push, by reading the built pages.

- The site's data file now carries, for each state, the counties a read source reaches. A statewide source reaches all of a state's counties. A state whose only read sources are local agendas is read in the counties the inventory covers.
- The home page, the state page, the methodology page and the sign-up form now say: local meeting agendas in 6 of 83 Michigan counties, naming them, and nothing in the other 77 yet. Texas reads as before.
- Tests first, seen to fail. The site has 67 tests. All 1,439 pass. The built pages were read for the sentences.

**3. Sign-in email works, the owner says.** A sign-in link requested on the public site arrived through the hosted project's mail settings, which the owner filled in on November 30 with the provider's key. Not seen by this session. This closes the item that sign-in worked only for addresses on the project's team.

**4. The six public alerts stay as they are,** on the owner's word. Their wording was raised twice and is the administrator's to decide.

**Pushed, on the owner's word: push Michigan.** A first push was refused by the session's safety check and was not worked around. The owner was asked and said yes. One commit, `efc8fa1`, after a scan for secrets found none. CI passed, both jobs. **GitHub lists both Michigan workflows as active,** and the files it serves from the main branch carry their schedule lines: 11:35 and 11:40 UTC, with processing at 13:20. The first scheduled runs are due on December 1.

**The public site's pin had not moved when this was written. It moved later the same day: see the entry above.** The pin was changed in the clean copy of the organization's site and that site's build step was run by hand: the pages say six of 83 counties. The push of the pin was refused by the same check and was not worked around. Until it moves, **the public site still says no Michigan source is read,** which stops being true with the first scheduled run.

**Not verified**

- **A Michigan run from GitHub.** The three runs by hand were from this machine. Whether each of the 55 governments' sites answers GitHub's servers is not known. The first scheduled run will show it, and the monitor reports a source that fails or is refused.
- How long a daily run takes with the everyday limits, four files a page. The runs by hand took one file a page and 17 minutes. A job is stopped at 90.
- Michigan records in the review queue and on the map. None is stored yet.
- The site's new sentences on the public site, until the pin moves.

## November 30, 2026 — The link fault that hid Leighton Township's file is fixed

**On the owner's word.** The fault was named on November 23 and left. It cost a real record on the third run.

- **The first fix was built on a guess and did not work.** The notes said the page writes the link "without `https://`". A test was written from that, the collector changed, all tests passed, and the page was asked again: the same 404. **The guess was wrong, and the test had only proved the guess.**
- **Then the page was read.** One request by hand, with the radar's fetcher. Its link is `/leightontownship.org/wp-content/uploads/...`: the site's own host, after a slash, where the site's address should be. As written it is a folder named for the host. The address holds the host twice and answers 404, in a browser too. The township's other links on the same page are whole addresses.
- **The fix,** in `collectors/tx/agenda_pages.py`, which both states' collectors use: a link whose path starts with the site's own host is read as that host. The same slip with no slash, and with "www.", is read the same way. Only the site's own host: a folder with a dot in its name stays a folder, and an address that names another host is left alone. Three tests, the real shape first and seen to fail. 1,438 pass.
- **Verified live:** the page was asked once more by hand, nothing stored. The file came back: 4,892 characters, the planning commission's agenda for December 9, 2026. **One draft signal:** amendments to define data centers and to permit them by special use permit in the township's industrial district. The lines are the words the rules kept. The file was not opened and read by a person.

**Twelve Michigan governments, then, have a rule on data centers on a recent agenda,** not eleven.

**What this shows about the tests.** A test written from a note is only as good as the note. The page should have been read first, as the standing rule on sources says.

**Not verified:** any Texas page with the same slip. None is known. The whole Michigan run was not made again, only this page.

## November 30, 2026 — A third Michigan run by hand, and the page fixes are public

**1. The page fixes are public, on the owner's word: push and publish.** Two commits pushed to the radar repository after a scan for secrets found none. CI passed. The public site's pin moved from `061be44` to `85a38de`, commit `3543045` in the organization's site repository, after that site's own build step was run by hand against the new commit. **Verified live:** the scripts the review page and the alert page load hold the new lines: how a record was matched, the reminder that the alert's text is public, the draft button, and the well report viewer link. My first check read only the scripts named in the page and missed the shared one. The second followed the imports.

**2. The Michigan run, on the owner's word: run the Michigan test now.** Taken to mean a third run by hand of the two Michigan agenda collectors, as on November 23 and 24. Both sources are still `manual`. **Nothing was stored in a database.** The run log was in memory and the files are in a folder outside the repository.

| | Second run, November 24 | This run |
|---|---|---|
| Pages cleared, and read | 101 and 101 | 110 and 110 |
| Governments | 53 | 55 |
| Sites that refused | 0 | 0 |
| Agenda files and agenda pages kept | 62, of 38 governments | 69, of 39 governments |
| Scans read by character recognition | not counted | 4 |
| Files that failed | 4 | 2 |
| Draft signals, stored nowhere | 16 | 18 |

It took 17 minutes. Each page once, up to two meeting pages from a list and one agenda file from each. Ann Arbor on Legistar was run too: one list and four agendas, no draft signal.

**The 18 draft signals.**

- **14 use the words "data center".** Eleven governments have a rule on data centers on an agenda: a moratorium, a zoning amendment, an ordinance or a resolution. They are Augusta, Lodi, Oxford, Commerce, Highland, Oshtemo (two meetings), Richland and York charter or general townships, Erie Township, Luna Pier and Farmington Hills. The other three are a line in a list of bills, a line about generators deep in a 96-page packet, and a "check presentation". Each needs a person's read.
- **4 rest on a code word alone** and none is about a data center: a subdivision's development agreement, a form's standing words, and a budget department named "data processing". The new line on the review page tells a reviewer to reject these.
- **The set-aside for a government's own computers now catches the county contract** in Keego Harbor's packet that the November 25 pull did not.

**Two fixes from November 24 are now shown live, one is not.** Allegan's files are fetched: three kept, where both earlier runs had none. Holly's download link is kept as the agenda. Whether the labels of Novi's buttons are gone from its agenda's first words was not looked at.

**Two files failed.**

- **Leighton Township's planning commission file, and it is a miss that matters.** The page writes the link without `https://`, and the collector joins it to the page's address, so it asks for an address that does not exist. This fault was named on November 23 and never fixed. The file's own name says the meeting takes up a text amendment on data centers. **The radar missed it.**
- River Rouge's file for December 1 answered 404.

**Not verified, or not done**

- The comparison with the second read's newest agenda, which the first two runs made. It was not made again.
- None of the 18 draft signals was opened and read. The lines above are the words the rules kept.
- The 13 pages that differed on November 24 were not looked at again.

## November 30, 2026 — The three faults the first alerts exposed are fixed, not yet public

**The owner took the two unsupported alerts down** and rejected both sites. Read from the hosted database: both alerts unpublished, both sites rejected, each step in the audit log. Six alerts remain public with their first wording.

**Built, to fix the three faults named in the entry below.** Tests first, each seen to fail.

1. **The alert form says its text is public.** A line above the headline says the headline and body appear on the site, and in emails once sending is on, exactly as written, and that notes belong with the decision. The section is now headed "the public alert".
2. **The form can start from a draft made from the records.** `draftAlert` in `web/src/lib/guidance.ts` writes who, how many, when and for what in the records' own terms, quotes an agenda's own lines, and says so when the records do not use the words "data center". The administrator presses a button to fill the two boxes, then edits. Nothing is published by it. **It was run on the real records behind the six public alerts,** read from the hosted database, and that showed two rough edges, both fixed: one owner spelled two ways was counted as two, and a single report was written in the plural.
3. **The guidance weighs how a record was matched.** A new first line, "How it was matched", reads differently for a record that uses the words, for a company on the Comptroller's list, for a name only close to one on that list, and for a code name or code word alone. The last says to reject unless another record ties it to a data center.
4. **The public alert page links a well report to the board's viewer for that report,** and says so when all it can link is a file for a program.

**Tests:** the site has 64. All 1,435 pass. Both builds pass.

**Verified live:** the new lines were drawn in a browser on a temporary page with made-up records, at desktop and phone width. The page was removed.

**Not verified:** the draft button and the form on the real page. The public alert page with a real alert. An agenda read from Legistar still links the public to the data service's answer: the meeting's own page is kept with the signal but is not in the public view, and adding it means a change to the hosted database.

**Not public.** The pin has not moved, and the six public alerts still carry their first wording. Both are the owner's.

## November 30, 2026 — The first eight alerts are public, and several say more than their records

**The owner confirmed all eight sites and published an alert on each,** between 03:22 and 05:22 UTC. The reversal on the rejected site worked as the rules said it would: reversed with a reason, confirmed again, published. Read from the hosted database: eight sites confirmed, eight alerts in the public view, nine decisions, one reversed. **No email went out:** no send is recorded, no email run exists and the send switch is off.

**Nothing was changed by this session.** What was found, by reading each alert beside its records. Company names are left out of this note.

- **Two alerts rest on records that do not say data center at all.** One site was matched only by a project code name in a well report's location line. One was matched only by the words "reinvestment zone" and a project code name on an agenda, and the code name's full form points to a food project. Both alerts are on a data center radar under a named company or project.
- **Three alerts rest on a company being on the Comptroller's list of registered data centers.** The well reports themselves say soil boring or public supply and do not say what for.
- **Three alerts rest on records that use the words:** one owner's name, two agendas.
- **Most of the alert texts read as a reviewer's notes,** such as that the records check out. The headline and body are published as written.

**Three faults in the page that this exposed, all this session's:**

1. **The alert form does not say its text is public.** It is headed for the administrator and reads like a place for notes.
2. **The guidance beside a record does not weigh how it was matched.** A code name alone, or a company's place on the Comptroller's list alone, says nothing about this record. The guidance reads the same as for a record that uses the words.
3. **The public alert page links each well report to the state's whole download,** the same unreadable file the review page used to link.

**Told to the owner,** with the two alerts to take down and wording for the other six. Taking an alert down and editing one are the administrator's acts.

## November 30, 2026 — Reject no longer invites rejecting a rule on data centers

**Found by the owner on the first real review.** The record was an agenda with two items: one to discuss the possibility of a proposed data center, one to adopt an ordinance banning data centers. The owner read it rightly, chose Reject, then tried to publish an alert about the ban. The database refused: no confirmation stood. It was right to refuse.

**The fault was the wording of the choices.** The radar confirms a place or a rule on data centers a government is weighing, and Confirm said so. But Reject ended "or it is something else", and a ban reads as something else.

**Built, on the owner's word:**

- **Confirm** now reads: the record is real and is about data centers here, and that includes a rule a government is weighing: a ban, a moratorium or a zoning change.
- **Reject** now reads: the record does not say this, or it is not about data centers. A rule on data centers is a confirm, not a reject.
- The line shown on an agenda item about a rule names a ban and says to confirm it.
- The choices moved into `web/src/lib/guidance.ts`, with tests written first and seen to fail. The site has 51 tests.

**How the one wrong decision is put right,** read from the database's rules and not yet seen done: the administrator reverses the rejection, with a reason that is kept. The site returns to review. The same reviewer may then decide again, since only one standing decision per reviewer is allowed. With a confirmation standing and no rejection, the alert can be published.

**Made public the same day, on the owner's word: push and publish.** One commit, `061be44`, pushed to the radar repository after a scan for secrets found none. CI passed, both jobs. The public site's pin moved from `6031232` to `061be44`, commit `b40b6ec` in the organization's site repository, after that site's own build step was run by hand against the new commit. **Verified live:** the script the review page loads holds the new Confirm and Reject lines and no longer holds "or it is something else". The home page, the queue, a site's review page and the organization's home page answer 200.

**Not verified:** the reversal, the second decision and the publishing on the page. A signed-in reviewer sees those, and the owner is the only one.

## November 30, 2026 — The review page's guidance is public

**On the owner's word: push and publish.**

- **Pushed to the radar repository:** thirteen commits, `ae5ff78` to `6031232`, after a scan for secrets found none. CI passed, both jobs.
- **The public site's pin moved** from `b883b16` to `6031232`, in the organization's site repository, commit `d6179df` on its main branch. Before the push, that site's own build step was run by hand against the new commit: 127 pages, every address inside `/radar`.
- **Verified live** at `https://www.standuptocorruption.org/radar`: the home page, the queue, a site's review page and the methodology page answer 200. The script the review page loads holds the new words: where to look, the key's heading, the well report viewer's address and the meeting page link. The organization's own home page answers 200.

**Also now public with the pin:** nothing else a visitor sees. The commits between the two pins are notes, the email settings, which the site does not read, and this page.

**Not verified:** the review page drawn with a real site from the queue. That needs a signed-in reviewer, and the owner is the only one.

## November 30, 2026 — The review page now says where to look, what to confirm and what the score means

**On the owner's word,** after the finding in the entry below. The owner also asked for a key to the score table.

**Built:**

- **Beside every signal on a site's review page: where to look, what to confirm, and what would make it something else.** `web/src/lib/guidance.ts` writes it from what the signal already carries. No record was processed again.
  - **A well report** links to the water board's viewer for that one report, by its tracking number, and says not to use the download. It asks for the owner's name, the place, the proposed use and type of work, and the dates.
  - **An agenda read from Legistar** links to the meeting's own page and names the body, the date, the item number and the file number.
  - **An agenda file** links to the file and to the government's meetings page, names the pages the words are on, and says so when the file is a scan read by machine.
  - **An air permit** links to the agency's list, names the permit and the list's date, and links the application file when one was read.
  - The five kinds of record no collector makes yet have shorter guidance, and a kind the page does not know still gets the three questions.
- **Three questions asked of every record** head the list of signals: it exists and says what is quoted, it is about a data center, it is at this place or is a rule a government is weighing.
- **The link to what the radar fetched is relabeled** when that is a file for a program, such as the state's whole download or a data service's answer, and points the reviewer to the readable link.
- **A key under the score table** explains points, confidence, decay, counts for, the bonus and the score, and works the first row through with its own numbers. **Every number in the key comes from `config/scoring.yaml`:** `scripts/export_web_data.py` now copies the scoring numbers into the site's data file, and `tests/test_web_data.py` fails when the copy is stale.
- The tick box now reads: I opened each record above where it says to look.

**Tests.** The guidance tests were written first and seen to fail. The key's tests were written with the key, not before it. The site has 47 tests. A link is made only from a web address, and a tracking number that is not a number makes no link. The guidance is tested never to say a data center is planned.

**Verified live:** the two blocks were drawn in a browser on a temporary page with made-up records of each kind, at desktop and phone width, with no sideways scroll. The page was then removed. The site builds at the root and under `/radar`, and every address stays inside.

**Not verified:**

- **The reviewer's page itself against a database with records.** The blocks were seen with made-up records, not on a real site in the queue.
- **That the water board's viewer shows the report.** Its address answered with the tracking number filled in and a View Report button. The button was not pressed.
- **The public site.** It is pinned to an older commit and does not have this. Moving the pin is the owner's word.

## November 30, 2026 — The review page does not tell a reviewer what to confirm or where

**Raised by the owner,** on opening the queue: the source files are hard to read and the page does not say what to look for. **Nothing was built. This is what was found.**

- **The queue,** counted on the hosted database without names: seven sites in review. Five rest on Texas well reports, 49 signals in all. Two rest on agendas, one read from Legistar and one from a government's own PDF.
- **"Open the source record" opens the file the collector fetched, which for two of the three kinds a person cannot read.** For a well report it is the board's whole statewide download, a 152 MB archive. For a Legistar agenda it is the answer of Legistar's data service, not a page. Only the own-site agenda opens something readable, the PDF itself.
- **The readable place is already stored with each signal and the page does not show it.** Every signal carries a plain reference, such as the meeting, item and file number, or the well report's tracking number. Agenda signals also carry the address of the meeting's own page. The public alert page prints the reference. The reviewer's page prints neither.
- **The page gives one instruction for every kind of record:** tick that each source was opened. It does not say which field, item or page holds the words, or what would make the record something else.

**Not verified:** how a person opens one well report from its tracking number. The board's page points to a map viewer and to a search report on its `www3` host. Neither was opened.

## November 29, 2026 — Real email: the sending domain is proved, and the email settings are set

**The owner proved `standuptocorruption.org` to the email provider.** Resend's page for the domain reads verified, from the owner's screenshot: records verified at 7:52 PM, the domain at 7:59 PM, ready to send. How it got there, with one miss by this session on the way, is in the entry below.

**Built, on the strength of that:**

- `config/email.yaml` now holds the two settings it lacked. `site_url` is `https://www.standuptocorruption.org/radar`, the public site's address. `from_address` is `alerts@standuptocorruption.org`.
- Three tests asserted the settings were missing. Two were rewritten first and seen to fail. The third, a database test, was found by the full run. They now assert that nothing is missing, what the two values are, that taking any one setting away still stops a send, and that the file alone sends nothing: with no switch the job refuses and names the switch, and with the switch and no key it names the key. 1,434 tests pass.
- `docs/launch_checklist.md`: the settings row reads set.

**This sends nothing.** Of the three locks on real email, this was the one in the repository. The other two are the owner's: the provider's key as the GitHub secret `RESEND_API_KEY`, and the GitHub variable `RADAR_EMAIL_LIVE`. The email workflow has no schedule and is started by hand.

**The owner then set the key,** at a hidden prompt. GitHub lists the secret `RESEND_API_KEY`, updated at 02:03 UTC on November 30. Only its name and time were read. **One lock is left: the owner's switch,** `RADAR_EMAIL_LIVE`, which is not set.

**Verified live:** each kind of link an email carries was followed on the public site with a harmless value: the home page, an alert, the account page, unsubscribe and corrections. Each answers with one redirect that drops the closing slash and keeps the query, then 200.

**Not verified:** that an email is delivered, since none has been sent. That anything receives mail at `alerts@standuptocorruption.org`: a reply to an alert bounces unless the owner adds that address to the domain's forwarding. The sign-in emails, which go through the hosted project's own mail settings, the owner's to fill in.

## November 27, 2026 — Real email: the sending domain is not proved, and that needs DNS

**Nothing was changed.** The owner looked in Resend and found `standuptocorruption.org` not verified. An earlier note here said it very likely was, inferred from the organization's site's code. That inference was wrong.

**Read from public DNS, by lookup only.**

- **`standuptocorruption.org`**, DNS at Namecheap. Of the three records Resend asks for, one is there: the signing key at `resend._domainkey`. The other two are missing: the mail record and the text record at `send`. That is why it is not verified.
- Resend's own guide for Namecheap, read November 27, 2026 (`resend.com/docs/guides/dns/namecheap`): the mail record at `send` is added under Mail Settings after choosing "Custom MX". The domain uses Namecheap's email forwarding today. **Whether choosing Custom MX switches that forwarding off was not established.** If it does, mail sent to addresses at that domain would stop arriving until the forwarding records were put back by hand.
- **`dekleptocracyalliance.org`**, DNS on Google's name servers, mail at Google. It has no Resend record yet. Resend's three records sit on their own names, `send` and `resend._domainkey`, and would not touch its mail records. The radar's contact address is already at this domain.

**A side finding for the owner:** the organization's own site is written to send from an address at `standuptocorruption.org` through Resend. With the domain not verified those emails are likely not going out. Not checked.

**Both ways are a DNS change,** which is on the build plan's stop list and is the owner's to decide and to make.

**The owner chose `dekleptocracyalliance.org`** for the radar's email. Its registrar is Squarespace Domains, read from the public registration record, with its DNS on Google's name servers. The owner adds the domain in Resend and the three records where its DNS is managed. **The email settings in `config/email.yaml` stay unset until Resend shows the domain as verified:** the from address is only true once the domain is proved.

**Not verified:** anything inside Resend or either DNS account. Only public lookups were made.

**Later the same day: what Resend's own page shows for `standuptocorruption.org`,** from the owner's screenshots. Status failed. Three faults, not two:

- **The signing key in DNS is not the one this Resend domain expects.** The record at `resend._domainkey` holds a different key. Checked by public lookup: the first characters match what Resend reports finding, not what it asks for. So the one record that is there was made for another setup. Which one is not known.
- The mail record and the text record at `send` are missing, as found before.
- **Namecheap's own help page, read the same day** (`namecheap.com/support/knowledgebase/article.aspx/322/2237/`, the passages on mail settings and subdomains, not the whole page): Mail Settings is one choice among no mail, Email Forwarding, Custom MX and Namecheap's own mail. Forwarding's records are set by that choice. Namecheap's staff tell a customer that a mail record for a subdomain is added after choosing Custom MX. The domain's mail records today are Namecheap's forwarding servers, by public lookup. **So fixing this domain means leaving the Email Forwarding setting.** Whether forwarding keeps working with its records added back by hand under Custom MX was not established.

`dekleptocracyalliance.org` still has no Resend record, by public lookup. The owner's choice of it stands, and the finding above is a second reason for it.

**November 28: the owner changed the choice to `standuptocorruption.org`** and asked to be walked through it. The DNS changes are the owner's, at Namecheap. Nothing was changed by this session. Read again before the walk-through:

- **Public DNS, at Namecheap's own server and a public one:** unchanged since the day before. Forwarding servers on the domain, the forwarding text record, the old signing key, nothing at `send`.
- **Resend's guide for Namecheap** (`resend.com/docs/guides/dns/namecheap`, read whole): the mail record at `send` goes under Mail Settings after choosing Custom MX. The two text records go under Host Records. It warns that leaving another mail setting stops incoming mail unless that service's records are added again.
- **Namecheap's forwarding page** (`article.aspx/308/2214/`, read whole): forwarding's mail records are set by the Email Forwarding choice, a text record on the domain is needed for it, the addresses are kept in the Redirect Email section, and forwarding cannot be used with another mail service at the same time. **It does not say whether forwarding works with its five servers added by hand under Custom MX.** A public forum thread on that exact question could not be read: the site refuses the reader, and it was left alone.
- **The owner made the changes at Namecheap, and all of them are in public DNS,** looked up on November 29 at both of Namecheap's servers and two public ones, with the same answer from each. The signing key at `resend._domainkey` is now the one Resend's page asked for, in full. The text record and the mail record are at `send`, the mail record at priority 30. The five forwarding servers are on the domain, now entered by hand, and the forwarding text record is still there. **Not yet shown:** that Resend accepts the records, and that a forwarded address still receives mail under Custom MX.
- **November 29: Resend still says failed, because its domain entry is a new one and asks for different records.** From the owner's screenshots: the entry was made on November 28, the signing key shows verified, and under sending it asks for two alias records, `rsend` to `rsend.forge.rmta.net` and `send` to `send.forge.rmta.net`, where the old entry and Resend's Namecheap guide asked for a mail record and a text record at `send`. **The walk-through gave the old kind. That was this session's miss:** it told the owner to copy the values from Resend's page, but took the record types from the guide and the old entry. Looked up: both of Resend's targets hold a mail record and a sender text record of their own, so an alias to them carries both. Other sites describe the same alias setup. No page of Resend's own that explains it was found.
- **What follows from it.** An alias cannot share a name with another record, so the mail record and the text record at `send` have to come out before the alias goes in. And an alias is an ordinary host record at Namecheap, so **Custom MX is no longer needed** and the domain can go back to the Email Forwarding setting, which ends the open question about forwarding.
- **The owner made those changes, and Namecheap's own servers show them,** asked directly on November 29 once a short cache had cleared. `send` and `rsend` are aliases to Resend's two targets and nothing else sits at either name. The domain's mail records are Namecheap's own forwarding set again, at its own priorities, which shows the Email Forwarding setting is back. The forwarding text record and the signing key are unchanged. No DMARC record was added: it is optional. **Not yet shown:** that Resend accepts the records. Public resolvers may hold the old `send` answers for up to half an hour.
- **So the walk-through keeps a way back:** add the forwarding servers by hand, look the records up, test one forwarded address, and if it fails, choose Email Forwarding again, which Namecheap says sets the records itself.

## November 27, 2026 — Sign-in works on the public site, and the first administrator exists

**On the owner's word.** The owner asked for the first administrator to be set up, was told the step, made the sign-in setting, signed in on the public site, applied as a reviewer and showed the result. This is a step on the build plan's stop list: approving a reviewer.

- **The sign-in setting is made, by the owner,** in the hosted project's dashboard: the public address and its return addresses. A first try before it was saved sent the owner's browser to the dashboard's default address, `localhost:3000`, where nothing answered. After it was saved, the sign-in link came back to the reviewer desk on the public site, signed in. So a sign-in under `/radar` is now shown to work, for an address on the project's team.
- **Checked before anything was changed,** without reading any address: the hosted project held exactly one account, with its address confirmed, and exactly one reviewer row, pending, with the terms agreed, applied at 01:47 UTC, belonging to that one account and carrying the owner's own name.
- **The step, as written in `web/README.md`,** run once as the database's owner, and only for that one pending row: status approved, role administrator. The database saw it as the owner's hand. It answered with one row changed, approved at 01:48 UTC, with no approver, which is how the record shows the owner acted by hand.
- **The audit log holds both acts:** the application, by the signed-in person, and the role change, by the database's owner.
- **Nothing else moved.** One reviewer, one administrator, no alert, the approval gate on.

**What this opens.** The owner can now open the queue, where seven sites wait, and the administrator's desk. Alerts are still the owner's to approve one by one.

**Seen by the owner after a reload:** the reviewer desk shows the links to the queue and to the administrator's desk.

**Not verified:** the queue's and the desk's own pages against the hosted database: no session has seen them. A sign-in by anyone outside the project's team, which waits for real email.

## November 27, 2026 — The schedules are on

**On the owner's word.** The owner read the times and GitHub's rules and said to turn the schedules on. The commit from the `schedules` branch was brought onto main and pushed.

- **From this push on, GitHub starts the jobs itself:** two collectors every day, three on Mondays, two on the 2nd of the month, processing every day and the monitor every day. The times are in `docs/runbook.md`. Each can still be started by hand.
- **The first scheduled runs** are due the same day from 10:10 UTC: the two daily collectors, then processing at 13:20 and the monitor at 14:30. The weekly ones first run on Monday, November 30. The monthly ones on December 2.
- **Still off any schedule:** the email job and the policy tests on the hosted database. The Comptroller's list is still saved by hand.
- **GitHub emails the account that pushed the schedule lines** when a scheduled job fails. The monitor fails on purpose when a source needs a person.

**Not verified:** a scheduled run. None has come due yet. That GitHub starts them on time.

## November 27, 2026 — Sign-in, the first administrator, real email and the schedules: prepared, none switched on

**On the owner's word.** The owner asked for help setting up four things. **Nothing was switched on, no setting was changed and nothing was sent.** Each waits on a step of the owner's or the owner's word. Pushed earlier, on the owner's word: `24a5ecf`, CI passed.

**1. The sign-in setting.** The hosted project must be told the public address and its return addresses. The setting is in the Supabase dashboard, which asked for a sign-in when opened from here. It is the owner's to make, or the owner signs in there and a session makes it.

**2. The first administrator.** The step is the one written in `web/README.md`: the person signs in and applies, and the owner's statement makes that reviewer row approved and an administrator. Tried on the local database, inside a transaction that was rolled back:

- A person who has applied is pending and is no administrator, and cannot promote themselves: refused.
- The owner's statement changes one row. The person is then an administrator. The approval carries no approver, which is how the record shows the owner acted by hand.
- The audit log gets a row for the application and a row for the role change.
- It depends on step 1: the person cannot sign in before it.

**3. Real email.** Two separate things need it.

- **Sign-in emails.** The hosted project sends them. Without a mail provider of its own they reach only the project's team, 2 an hour. Resend's page on Supabase, read November 27, 2026 (`resend.com/docs/send-with-supabase-smtp`): host `smtp.resend.com`, port 465, user `resend`, and an API key as the password, entered in the dashboard under Authentication, Email, SMTP Settings, with a sender address.
- **Alert emails.** The radar's own job, behind three locks: the secret `RESEND_API_KEY`, the site's address and the from address in `config/email.yaml`, and the switch `RADAR_EMAIL_LIVE`. None is set.
- **The organization's site already sends through Resend from an address at `standuptocorruption.org`,** read from its code. So that domain is very likely proved to Resend already, and no DNS change would be needed. Not confirmed in Resend itself.
- **Limits, as read on November 20, 2026:** 100 emails a day and 3,000 a month on the free tier. Not read again today.
- No subscriber and no alert exists, so the alert job has nothing to send yet.

**4. The schedules.** Built on a branch named `schedules`, commit `b82134b`. **Not on main and not pushed, so nothing is scheduled.**

- Two collectors daily, three weekly on Mondays and two monthly on the 2nd, each at its source's cadence. Processing each day after every collector has had its full 90 minutes, and the monitor after processing. All between 10:10 and 14:30 UTC.
- Not scheduled, and a test holds it: the email job and the policy tests on the hosted database.
- Tests were rewritten first and failed, then passed with the schedule lines: each workflow has one line of the right form for its cadence, no two collectors start within five minutes, and the order holds. 1,434 tests pass on that branch.
- GitHub's rules that matter, from its page on workflow events, read November 27, 2026: a scheduled job can start late or be dropped under load, it runs the newest commit on the main branch, the person who last changed a schedule line is emailed when one fails, and **in a public repository scheduled jobs are switched off after 60 days with no activity.** The runbook on that branch says so.

**Not verified:** a scheduled run. A sign-in. That the domain is proved in Resend.

## November 27, 2026 — The radar's site is public at `standuptocorruption.org/radar`

**On the owner's word.** The owner looked at the preview, said it looked right, was told what public would mean and said to make it public. This is a step on the build plan's stop list. Times are UTC, so the date has turned. Committed earlier and not pushed: `d58655b`, `7ee1a2e`, `4c3adbd`.

- **Two steps, in order.** The two public values were set for production in the organization's site's Vercel project. Then the `radar-hosting` branch was merged into that site's main as a fast-forward, one commit, and pushed at 00:44. Vercel's production deploy finished within about two minutes. Its log: the radar's commit `b883b16` fetched, "127 pages built for /radar: every address stays inside".
- **Asked from outside, with no sign-in.** Before the push the address answered 404. After it: the home page, Texas, a county, Michigan, the methodology, subscribe, the reviewer desk, the account page, an alert page and corrections all answer 200 with the radar's own titles. An address with a slash at the end takes one redirect. A page that does not exist gets the organization's 404. The address without `www` answers too.
- **The organization's own pages still answer:** its home page and its research page, 200.
- **The security policy on `/radar` allows the map's tile server. The home page's policy does not.** The other security headers are sent on `/radar` as on the rest of the site.
- **In a browser:** the live home page read the hosted `public_alerts` view, answer 200, and shows "No confirmed alert has been published yet." No request failed and the console holds no error. No link on it leaves `/radar`. The Texas link opens Texas with its 30 counties.
- **Every page still carries `noindex`,** and nothing on the organization's site links to `/radar`.

**What does not work yet, as the owner was told before saying yes.**

- **Signing in.** The hosted project's sign-in settings do not hold the public address or its return addresses. That is a setting in the Supabase dashboard and the owner's.
- **Sign-in emails to anyone outside the project's team.** That waits for a mail provider of the project's own, which is the real email decision.
- So a visitor can read. A visitor who tries to subscribe or to apply as a reviewer gets an error.

**How the public pages change from now on:** only when the commit named in `radar.json` in the organization's site's repository is changed and that site deploys. A push to this repository changes nothing public.

**To take it down:** revert the one commit on that site's main.

**Not verified:** a sign-in. The map with an alert on it: no alert exists. The site on a phone.

## November 26, 2026 — The radar is built into the organization's site on a branch, behind a sign-in

**On the owner's word.** The owner chose to serve the radar from inside the existing site and said to set it up, with a stop before the step that makes it public. **Nothing is public.** That site's main branch and its live site are untouched. Committed earlier and not pushed: `d58655b`, `7ee1a2e`.

**What was built, in the other site's repository, on a branch named `radar-hosting`.**

- **A step that builds the radar before that site builds.** It takes the one commit of this repository named in a small file there, downloads it from GitHub, builds the site for `/radar`, runs this repository's own check on the result and copies the pages into that site's public files. The pinned commit is `b883b16`. The radar's public pages change only when that pin is changed.
- **The radar's packages are installed and built with a bare environment.** None of the other site's settings or secrets is handed to them.
- **A rule** that sends a page's address to the page file in its folder. Scripts and styles are files and are served as they are.
- **The security policy for `/radar`** also allows `tiles.openfreemap.org`, for the map. The rest of that site's policy is unchanged, and the rest of that site does not get the map's address.
- **That site's own sign-in code leaves `/radar` alone.**
- **Two public values** are set in that site's Vercel project, for this branch's previews only: the hosted database's address and its public key, the newer publishable kind. Production has neither yet, and a production build refuses to go on without them.

**Proved on this machine first, with that site running locally.**

- The home page, Texas, a county, the methodology, the reviewer desk and an alert page all serve under `/radar`. An address with a slash at the end is redirected to the one without and then served. A page that does not exist gets that site's own 404.
- The home page read the hosted `public_alerts` view with the public key and showed "No confirmed alert has been published yet."
- On a `/radar` page a request to the map's tile server is allowed and a request to another site is refused by the policy. A file outside `/radar` does not carry the map's address in its policy.
- Read first, as that repository requires: the framework's own notes for its version on rewrites, the public folder and the slash at the end of an address.

**On Vercel.**

- The branch was pushed and Vercel built a preview. The step ran there: it fetched the commit and built 127 pages in seven seconds, "every address stays inside".
- The first preview was built before the two values were set and said so in its log. It was built again with them, and that log has no such warning.
- **The preview is behind Vercel's sign-in.** Asked with no sign-in, it sends the visitor to Vercel's sign-in page. Only the owner's Vercel account opens it.

**Not verified:** the preview's pages as a browser shows them. Reading them from here would have meant making a share link or a bypass secret on the owner's project, and neither was made. The owner looks first. A sign-in link, which needs the hosted project's sign-in settings. The map with an alert on it: no alert exists.

**Waiting for the owner's word, in this order:** look at the preview. Then the two values for production, and the merge of that branch into that site's main, which is the step that makes the radar public.

## November 26, 2026 — Hosting: two findings that change the plan, and nothing created

**On the owner's word.** The owner said to set hosting up, in stages, with a stop before the step that makes the site public. The plan put to the owner was a second Vercel project and a rewrite. **Nothing was created and nothing was changed outside this repository.** Two things read first argue against that plan, so it goes back to the owner. Committed earlier and not pushed: `d58655b`.

- **A second project may cost money.** Vercel's own documentation speaks of "project-priced Pro teams". Whether the owner's team is one was not established. Creating a paid resource needs the owner's word.
- **The owner's team protects every `vercel.app` address.** The existing site's project has Vercel Authentication set to all deployments except custom domains, read from the project's settings. A rewrite from the public site to a second project's `vercel.app` address would meet a sign-in wall. Getting round that means loosening the protection or adding a subdomain in DNS. Both are the owner's, and DNS is on the build plan's stop list.
- **A simpler course:** serve the radar's files from inside the existing site. Its build would fetch this repository at a pinned commit, build it for `/radar` and serve the result as its own files, with a rule so that `/radar/tx/` finds its page. No second project, no new cost, no protection to change, one domain. The radar's public pages would change only when the pinned commit is changed there, which is a deliberate step.
- **Checked from outside, with the hosted project's public key,** the newer publishable kind: the API gives `public_alerts`, 0 rows, and answers 401 "permission denied" for all ten other tables tried: sites, documents, signals, entities, study payers, reviewers, subscribers, the audit log, collector runs and settings. This is the key a public site would carry.
- **The other site's checkout on this machine needs care.** iCloud holds back 455 files in its git folder and git reports a pack file as too short. It also holds the owner's own uncommitted files. It was read and not touched.

**Not verified:** that Next.js 16 serves files under `public/` with such a rule the way earlier versions do, and what it does with the slash at the end of the radar's addresses. That is for a protected preview of the other site, before anything is public. Vercel's price for a second project on the owner's team.

**Waiting for the owner's word:** which course.

## November 26, 2026 — What hosting at `standuptocorruption.org/radar` takes

The owner opened `standuptocorruption.org/radar` and got that site's 404 page. That is the expected answer today: the radar is hosted nowhere. Nothing was changed. This is what was read, so the owner can decide.

- **That site is another repository,** a Next.js site on Vercel. It has no `/radar` route and no rewrites. Read on this machine, not changed.
- **Hosting takes two things.** A home for the radar's built files, built with `RADAR_BASE_PATH=/radar` and the hosted project's public address and public key. And one rewrite in that site that passes `/radar` and everything under it to that home. Pushing the rewrite is the moment the radar is public.
- **That site's content security policy covers every path, `/radar` too.** It allows the hosted database's address. It does not allow `tiles.openfreemap.org`, where the radar's map gets its tiles, so the map would be blocked until that address is added for `/radar`.
- **The hosted project's sign-in settings** need the public address and the two return addresses, as noted above.
- **Sign-in emails would reach almost no one yet.** Supabase's page on custom SMTP, read November 26, 2026 (`supabase.com/docs/guides/auth/auth-smtp`): without a mail provider of the project's own, the sign-in service "will refuse to deliver messages to addresses that are not part of the project's team", and it sends 2 messages an hour. So the owner could sign in. A reviewer or a subscriber outside the team could not, until real email is set up, which is its own decision.
- **What a visitor would see today:** no alert, because none exists. The pages say what is read and what is not. Every page carries `noindex`.

**Not verified:** what a second Vercel project costs on the owner's plan. Whether that site's headers reach a rewritten path exactly as its own pages: to be read from Vercel's documentation before anything is built.

**Waiting for the owner's word,** under section 11 of the build plan: making the site public.

## November 26, 2026 — The site builds under `/radar`

**On the owner's word.** The owner said to make the site build work under `/radar`, the address named earlier in the day. Site code only. Nothing is hosted and nothing is public. Pushed earlier, on the owner's word: `4b5f915`, CI passed.

- **The path is a build setting.** `RADAR_BASE_PATH=/radar npm run build` builds the site for that path. With no setting it is built for the root of a domain, as in development.
- **Every address goes through one helper,** `href()` in `web/src/lib/paths.ts`: 46 links in 20 files, three redirects and the three return addresses a sign-in email uses. An address written by hand from the root would leave the radar on the shared domain.
- **Tests, written first.** The helper's rules. A test that reads the source and fails on any address written by hand. A check that reads a built site, pages and scripts, and lists any address that points outside the path. 27 site tests pass, 10 of them new.
- **Both builds were made and read:** 127 pages each. At the root and under `/radar`, every address stays inside. The check was also proved on a real build: with one link written by hand it failed and named the file.
- **Looked at in a browser under `/radar`:** the home page, Texas and its county links, the reviewer desk and an alert page. Every link on each starts with `/radar/`, the styles load, and the sign-in return addresses come out as `/radar/account/` and `/radar/review/`. The plain address `/tx/` answers 404 there, as it should.
- **CI now builds the site both ways** and runs the check on the `/radar` build.
- **One link the source test could not see** was found by reading: the county link on an alert page was built from a variable. It goes through the helper now.
- **The site's packages had to be installed again.** iCloud had evicted 14,733 of their files and was bringing them back at about 500 a minute. `npm ci` installed them from the lockfile, as CI does. The lockfile did not change.

**Not verified:** the site served from `standuptocorruption.org/radar`. How that site will serve these files is not decided. A sign-in link under the path: the hosted project's sign-in settings do not hold the public address yet, and that setting is the owner's. The emails' links, which come from `site_url` in `config/email.yaml`: that is still unset by design.

## November 26, 2026 — The policy tests pass on the hosted database: 159 of 159

**On the owner's word.** After the fix was pushed the owner was told what a second run would do and said to run it. Pushed earlier, on the owner's word: `7ae0dc2`, CI passed.

- **The run.** Started by hand at 23:12 UTC with no other job running. https://github.com/th4449/radar/actions/runs/45909544081. **All 159 cases passed,** in 4 minutes 7 seconds: the main policy file, the processing, site and study policy files. The 16 study cases that stopped on their own data in the first run reached their checks and passed. No database address is in its log.
- **Nothing was left.** The workflow counted 56 tables and 799 rows before and the same after. A count from outside agrees: no account, reviewer, subscriber, review, alert or audit row, and 222 documents, 81 signals, 8 sites, 61 payers and 2 matches as before. No test source and no test payer is there. The approval gate is on.
- **So the proofs the checklist asks for now hold on the hosted database itself,** not only on a local copy of its schema: a pending reviewer cannot confirm, a user cannot approve themselves, the anonymous key reads only the public alerts view, and a reviewer does not read restricted text.
- **The trace:** row numbers were used up twice. The sites counter stands at 175, so the next site is numbered 176.

**Not verified:** the policies as the API serves them to a signed-in person in a browser. The tests act as each role inside the database, the way the API does, and no account exists yet to try the other way. A count shows no row was left or lost, not that none was changed: the rollback is the guard against that.

## November 26, 2026 — The policy tests ran on the hosted database: 143 passed, 16 did not get to their check

**On the owner's word.** The owner said to start the workflow. Pushed earlier, on the owner's word: `b31c45d`, CI passed, with the policy tests run both ways on GitHub.

- **The run.** Started by hand at 23:00 UTC with no other job running. https://github.com/th4449/radar/actions/runs/45908298285. 159 cases in 4 minutes 6 seconds: **143 passed and 16 failed.** No database address is in its log.
- **Nothing was left.** The workflow counted 56 tables and 799 rows before and the same after. A count taken from outside before and after agrees: no account, reviewer, subscriber, review, alert or audit row, and 222 documents, 81 signals, 8 sites and 61 payers as before. No test source and no test payer is there. The approval gate is on.
- **All of `test_policies.py` passed on the hosted database,** with the processing and site policy files. That file holds the three proofs the checklist names: a pending reviewer cannot confirm, a user cannot approve themselves and the anonymous key reads only the public alerts view.
- **The 16 failures are one fault, and it is the tests' own.** All are in `test_study_policies.py`, all the same error: `duplicate key value violates unique constraint "study_payers_url_key"`. The tests used two real payer pages of the study as their made-up data. A payer's page is unique in the table, and since today's processing the hosted database holds the real payers. So the database refused each test's own row before any policy was asked. **Those 16 cases showed nothing about the hosted database's policies, either way.**
- **The trace it left, as foretold:** row numbers were used up. The sites counter went from 8 to 89, so the next site is numbered 90.
- **The run was not started again.** The owner had been told a failure there would be reported first.

**A correction.** I told the owner the policy tests held on a database with records in it. The mode built for that put in no payer, though its own note said it did, and no such mode can catch a test that inserts a value a real record already holds under a unique rule. The fault was found by the hosted database, not by me.

**Fixed locally, not pushed and not rerun.**

- The study tests' two payer pages are now random addresses of the right form, which no record can hold.
- The records-already-there mode now puts in a payer matched to a company at the published site. With that, three more study tests failed for counting whole tables. They would have failed on the hosted database next. Each now counts its own rows.
- Every unique rule in the schema was read against the fixed values the four files insert. The two payer pages were the only real values.
- All 159 cases pass both ways locally. 1,431 tests pass.

**Not verified:** the 16 cases on the hosted database. They wait for the fix to be pushed and for the owner's word to run again.

## November 26, 2026 — A safe run of the policy tests on the hosted database is built, and not run

**On the owner's word.** The owner read the plan below and said to build it. **Nothing was run on the hosted database and nothing was written to it.** Committed earlier and not pushed: `6b25f36`.

- **Nothing a test writes can be kept.** The test setup now opens the transaction itself, before the test's first statement. A block inside a test is then always a savepoint. `tests/db/test_harness.py` holds this: its test fails when the line is taken out, which was tried, and it cleans up after itself if the guard is ever lost.
- **A database that is not on this machine is refused** unless `RADAR_TEST_HOSTED` is 1, and even then only the four policy files may run there. The other database tests exercise the pipeline and assume empty tables.
- **The policy tests now hold on a database with records in it.** With `RADAR_TEST_RESIDENTS=1` the setup first puts in three sites, a published alert, three reviewers and a subscriber, inside each test's transaction. Seven tests failed that way, each because it counted a whole table. Each now counts its own rows. All 159 cases pass both ways, and CI runs both.
- **A check from outside.** `scripts/table_counts.py` counts the rows of every table in the radar's schemas, the accounts and the archive's list, before and after. Any difference ends with an error and names the table. Tried on the local database around the policy tests: 52 tables, the same before and after. With one row left on purpose it failed and named the table.
- **The workflow** is `.github/workflows/policy-tests.yml`: count, run the four files, count again and compare. Started by hand only. It has no schedule.
- **Read-only checks on the hosted database for it:** its owner role can read all 56 tables the count would read, and the accounts table has the same 35 columns as the local one.
- 1,431 tests pass: 16 more than before.

**Not verified:** the workflow has never run. Whether the tests pass on the hosted database is exactly what it is for. A count shows that no row was left or lost. It does not show that no row was changed. The tests' own rollback is the guard against that.

**Waiting for the owner's word:** starting the workflow. One trace it leaves by design: row numbers are used up, so later ids skip.

## November 26, 2026 — The hosted database's rules are the local ones, definition for definition

**On the owner's word.** The owner said to look into a safe way to run the policy tests on the hosted database. Nothing was written to it. Pushed earlier, on the owner's word: `6206657`, CI passed.

**Compared, read-only.** One query was run on the hosted database and on the local one, where the policy tests pass. It digests every definition in the radar's two schemas. All 14 kinds agree in count and in digest:

| Kind | Count |
|---|---|
| Policies | 30 |
| Row security switches, one a table | 19 |
| Table grants | 316 |
| Column grants | 969 |
| Triggers, with those on the accounts table | 16 |
| Functions | 27 |
| Function grants | 54 |
| Views, with their options | 2 |
| Roles: their powers | 5 |
| Role memberships | 6 |
| Schema grants | 2 |
| Default grants | 6 |
| Table columns | 186 |
| Constraints | 89 |

- **One difference:** the hosted server is Postgres 17.12 and the local one 17.6. Same major version.
- **This is not the tests run on the hosted database.** It shows the same rules are installed. With the tests passing locally it is strong evidence, not proof of behavior there.

**How the tests work, read from `tests/db/`.**

- Each test runs in one transaction that is rolled back. No test commits, opens a second connection, runs a command or changes the schema. `RADAR_TEST_DB_URL` names the database.
- **One way a row could be committed.** `refused()` wraps its statement in a block. Where a test has made no earlier statement, that block is a whole transaction and commits if the statement is not refused. One test starts that way, in `test_run_log.py`. On a database whose rules are right it is refused and nothing is kept. The fixture should open the transaction itself so this cannot happen.
- **Some tests assume empty tables.** A dozen assertions count whole tables. Those on sites and documents as a reviewer sees them would fail on the hosted database for a reason that is no fault of a policy: it holds 8 sites and 222 documents.
- **The hosted database would take them.** Read-only checks: its owner role can add an account row and act as each of the three API roles, as locally.
- **It holds no account, no reviewer, no subscriber and no audit row today.** So a count before and after a run is an exact check that nothing was left.
- **A rolled-back run still leaves one trace:** row numbers are used up, so later ids skip.

**Not done, and waiting for the owner's word:** running the four policy test files on the hosted database. It needs the fixture change, the counting tests made independent of what is stored, and a workflow started by hand that counts rows before and after.

## November 26, 2026 — The monitor ran again: every source is ok

**On the owner's word.** Pushed earlier, on the owner's word: `210d526`, CI passed.

- **The job ended green.** Started by hand on GitHub at 22:38 UTC. https://github.com/th4449/radar/actions/runs/45906089620. No database address is in its log.
- **Its report: 0 of 8 sources need a person.** The seven collectors read cleanly on November 26, 2026. The Comptroller's list is `ok`: "A person stored a copy 0 days ago." Processing is `ok`.
- So the monitor has now shown both of its ends on the hosted database: a failed job while the list was due, and a green one once it was stored.

**Not verified:** the monitor on a schedule, and its states `failing`, `blocked`, `stuck`, `stale` and `never_run` on the hosted database. The policy tests have not run there.

## November 26, 2026 — The second processing run read the Comptroller's list

**On the owner's word.** After the list was stored the owner was asked whether to run processing again and said to run it. Committed earlier and not pushed: `db899f7`.

- **The run ended `ok`:** 202 documents read again, 35 new signals, 4 records held back, no errors. Started by hand on GitHub at 22:31 UTC. https://github.com/th4449/radar/actions/runs/45905376752. No database address and no key is in its log.
- **The rules have a new version,** `2026-11-25.1+786ac3165ef4`, because a copy of the list now exists. So every document was read again, as designed. Reading again added signals and removed none: 46 before, 81 after.
- **All 35 new signals rest on the list.** 30 are well reports and 5 are pending air permits, each naming a company that is also on the Comptroller's list of registered data centers. The agenda sources gave nothing new.
- **8 sites, 7 of them in the reviewers' queue.** Before: 5 and 4. The 3 new sites are all groups of well reports under one owner in one county. 53 signals sit on a site. 16 agenda signals sit on none, as designed. 12 air permits are unplaced, because the list gives no county and the step that fetches each application file was not run.
- **The money cross-reference now matches 2 companies** on record to a payer in the study, both in the study's "Hyperscaler" class. A match is by whole name. It is not proof of the same company and says nothing about a site.
- **The scores are still placeholders. Nothing is public:** `public_alerts` is empty and the approval gate is on. **The sites and companies are not named here:** they are unreviewed and this repository is public.

**Not verified:** no signal, site or match was checked by hand against its source record. The same four well reports are held back as before. The monitor has not run since the list was stored.

## November 26, 2026 — The Comptroller's list is stored in the hosted project

**The owner's own act.** The owner saved the page in a browser and ran `scripts/store_by_hand_hosted.py`. Pushed earlier, on the owner's word: `e1a96a9`, CI passed.

- **The first save was not used.** It was a complete webpage, with its links rewritten to a local folder. The helper's check would have taken it. The owner was told why the page as served is the better record and saved it again as HTML only.
- **Stored at 22:25 UTC:** `ok`, 1 document seen, 1 new, runner `by-hand`, marked as saved by a person at 22:23 UTC. 150,699 bytes, SHA-256 `3b444dcf7e95d4913cfaff9ff1fd37eedbf0144142be283123fa1c2854980b87`.
- **Read back and checked.** The file on the owner's machine hashes to the stored value. The archive holds a file of that name and that size. The hosted project holds 222 documents and 222 archive files.
- **The parser reads 195 registrations:** 70 registered qualifying data centers and 125 large projects, six more large projects than on November 23, 2026.
- **The helper's first real use worked,** which was the thing not verified when it was built. The password went in at the hidden prompt. No setting was left in the shell.
- **Processing has not read the list yet.** It was stored after the day's processing run. A new copy of the list gives the rules a new version, so the next run reads every document again.

**Not verified:** the six new registrations were not compared name by name with the earlier copy. The monitor has not run since, so its report still shows the list as due.

## November 26, 2026 — A way to store a hand-saved page in the hosted project

**On the owner's word.** The owner was told of the gap below and said to build the helper. Pushed earlier, on the owner's word: `a02abe7`, CI passed.

- **The gap.** `collectors.by_hand` needs the hosted database's address and the archive's key. Both live on GitHub and on no person's machine, so the Comptroller's page could be saved and not stored.
- **Built: `scripts/store_by_hand_hosted.py`.** It checks the file first and refuses one that is not the page before it asks for anything. Then it asks for the database password at a prompt that shows nothing, checks that the database takes it, reads the archive's key from Supabase's own tool and runs the storing command. It reads which project from the checkout's link in `supabase/.temp/`, which git ignores, so no project name is in the repository.
- **The secrets stay in memory.** Neither is printed or written to a file. The settings are put back as they were when the command ends, also when storing fails. A local archive folder set in the shell is set aside for the one command, since two archives would be refused.
- **17 tests, written first,** with made-up values and stand-ins for the prompt, Supabase's tool, the database and the storing command. They touch no database and no network. 1,415 tests pass.
- **Tried by hand on this machine:** a file that is not the page is refused with no prompt. The saved test page with no password stops with "Nothing was stored." The checkout's link is read, and Supabase's tool gives a key of the right kind. Its value was not shown.
- **The runbook's step now names this command.**

**Not verified:** a page stored in the hosted project with it. That takes the owner's password and a page the owner saved. The key it reads is the older service key, which Supabase says it will retire in early 2027.

## November 26, 2026 — The monitor ran once: one source needs a person

**On the owner's word.** After the processing run the owner was asked whether to run the monitor and said to run it. Committed earlier and not pushed: `ebca51d`.

- **The job ended as failed, and that is the monitor working.** It fails when any source needs a person. Started by hand on GitHub at 22:02 UTC. https://github.com/th4449/radar/actions/runs/45902150136. No database address is in its log.
- **Its report: 1 of 8 sources needs a person.** `tx_comptroller_data_centers` is `due_by_hand`: no copy is stored. The seven collectors are `ok`, each read cleanly on November 26, 2026. Processing is `ok`.
- **It read the run log and changed nothing.** GitHub may have emailed the account that started the run that a job failed. That is GitHub's own notice, not the radar's email job.
- **A gap in the runbook.** Its step for storing the Comptroller's page runs on a person's machine and needs the hosted database's address and the archive's key there. Both exist only as GitHub secrets, and the runbook does not say how a person supplies them. Nothing is built for it yet.

**Not verified:** the monitor on a schedule, and its other states on the hosted database. Only `ok` and `due_by_hand` have been seen there.

## November 26, 2026 — The first processing run on the hosted database

**On the owner's word.** After the seventh collector run the owner was told what processing does and which checklist lines were still open, and said to run it. Pushed earlier, on the owner's word: `ab004ba`, CI passed.

- **Checked first that it asks no outside site for anything.** Without `--fetch-applications` the job reads stored documents only. Model triage is off: its switch is not set.
- **The run ended `ok`:** 202 documents read, 46 new signals, 4 records held back, no errors. Started by hand on GitHub at 21:58 UTC. https://github.com/th4449/radar/actions/runs/45901729641. Rules version `2026-11-25.1+b3b5324b6e26`. No database address and no key is in its log.
- **202 of 221.** The 18 ERCOT large load files are context and make no signal. The study page is read by the money cross-reference, not for signals.
- **The 46 signals:** 19 well reports, 12 Legistar agenda items, 8 agenda files on governments' own sites and 7 pending air permits. The planning group's 3 records gave no reason for one.
- **What gave no signal,** by the run's own count: 8,335 of 8,358 well reports, 1,399 of 1,412 Legistar items, 601 of 608 pending permits and 55 of 63 agenda files. Two agenda records were set aside as a government's own computers.
- **4 well reports were held back:** each had a reason, and the party it names may be a person. They are counted by tracking number and make no signal.
- **5 sites, 4 of them in the reviewers' queue.** 23 signals sit on a site. 16 agenda signals sit on none, as designed for a code word or a zoning term alone. 7 air permits have no county in the list and are unplaced: the step that fetches each permit's application file was not run.
- **The scores are placeholders.** `config/scoring.yaml` says so and the run's summary repeats it. The owner has not yet kept or changed the review bar of 3.
- **The money cross-reference read the study page:** 61 payers stored, no company on record matched one.
- **Nothing is public.** `public_alerts` is empty, the approval gate is on, no reviewer or administrator exists and the site is not hosted. **The sites are not named here:** they are unreviewed, and this repository is public.
- **No copy of the Comptroller's list is stored,** so no record could match a registered data center. The run's summary says so.

**Not verified:** no signal or site was checked by hand against its source record. That a reviewer is refused restricted text on the hosted database: the policy tests have not run there. The monitor has not run on GitHub.

## November 26, 2026 — The seventh real run: agendas on 57 governments' own sites

**On the owner's word.** After the sixth run the owner was told what this collector asks for and that its length was not known, and said to start it. Its limits were read first: one request for a page, at most four dated agenda files and two undated ones a page, 800 requests at most. Committed earlier and not pushed: `b4192b0` through `a0f3448`.

- **The run ended `ok`:** 124 documents seen, 124 new, no errors, in 11 minutes 26 seconds. Started by hand on GitHub at 21:00 UTC. https://github.com/th4449/radar/actions/runs/45895014583. No database address and no key is in its log.
- **No site refused.** The run's detail names no refusal and no closed site. It names 11 pages that listed no agenda link: the nine known on November 21, 2026 and two more, Millsap's home page and Carson County's public notices page.
- **124 is 61 lists and 63 agenda files.** The lists are of agenda links, one for each page read: 57 governments, four of them with two pages. The 63 files are PDFs from 38 governments, 298 pages, 50,952,985 bytes, for meetings from November 5 to December 14, 2026.
- **41 of the 63 PDFs were read by OCR on the runner.** Every one of the 63 has text. Two files have 7 pages between them that stayed unread, and one file has under 200 characters of text.
- **All 124 are marked restricted,** as designed: an agenda can name staff, appointees and applicants.
- **The hosted project holds** 221 documents, 221 hashes and 221 archive files, 79,498,477 bytes in all.
- **Every collector has now run once on GitHub as a real run,** seven of seven, all `ok`. No processing has run, so there is no signal and no site. No email.

**Not verified:** how well OCR read the 41 scans: no page was checked by eye. Why the two new pages list no agenda link. That a reviewer is refused restricted text on the hosted database: the policy tests have not run there. The archive files' bytes were not read back and hashed. Processing and the monitor have not run on GitHub.

## November 26, 2026 — The sixth real run: Legistar agendas for nine Texas governments

**On the owner's word.** After the fifth run the owner was told what this collector asks for and said to start it. Committed earlier and not pushed: `b4192b0`, `3aa2633`, `5597dd5`, `3f3a7a3`, `65dd213`.

- **The run ended `ok`:** 70 documents seen, 70 new, no errors and no refusal, in 5 minutes 50 seconds. Started by hand on GitHub at 20:34 UTC. https://github.com/th4449/radar/actions/runs/45892001196. No database address and no key is in its log.
- **70 is 9 lists of meetings and 61 meetings.** Lewisville 14, Coppell 12, Dallas 12, Pflugerville 8, Round Rock 6, Deer Park 4, Harris County 3, Carrollton 1 and Farmers Branch 1. The meetings run from November 12 to December 9, 2026 and hold 1,461 agenda items. No government reached the cap of 40.
- **Stored as designed.** Each of the 70 is an extract, not the API's whole answer: who moved, seconded or voted is dropped, and the row records that the original was not kept, with its size and hash. All 70 are marked restricted. All have text.
- **The hosted project holds** 97 documents, 97 hashes and 97 archive files, 27,641,672 bytes in all.
- **Nothing else ran.** No processing, so no signal and no site. No email.

**Not verified:** that a reviewer is refused restricted text on the hosted database: the policy tests have not run there. The archive files' bytes were not read back and hashed. The agenda collector for governments' own sites, processing and the monitor have not run on GitHub.

## November 26, 2026 — The fifth real run: the state well reports

**On the owner's word.** After the fourth run the owner was told what this collector does that the others do not, one large download and an extract with owner names, and said to start it. Committed earlier and not pushed: `b4192b0`, `3aa2633`, `5597dd5`, `3f3a7a3`.

- **The run ended `ok`:** 1 document seen, 1 new, no errors, in 14 seconds. Started by hand on GitHub at 20:28 UTC. https://github.com/th4449/radar/actions/runs/45891285142. No database address and no key is in its log.
- **The board's file was read and not kept.** 152,638,103 bytes, last changed November 26, 2026, SHA-256 `d2a21e5afcfadb130d962fe137e781fb6144398765498020714f024f832e5d7d`. The row records that the original was not kept.
- **The extract is what is stored:** 8,358 rows of 23 columns, 1,527,606 bytes, hash `5437efb02049bd3cdf6369fdc012dc9d5fb05cc28395828be3cd95b714554832`. Of 715,668 rows read, 521,136 were in other counties, 111,755 were older than November 26, 2024, 74,415 were household rows and 4 were malformed. The five counts add up to the total. The four malformed tracking numbers are the same four as on November 20, 2026.
- **The document is marked restricted,** as designed: an administrator reads it and a reviewer does not.
- **The hosted project holds** 27 documents, 27 hashes and 27 archive files, 27,041,400 bytes in all.
- **Nothing else ran.** No processing, so no signal and no site. No email.

**Not verified:** that a reviewer is in fact refused the restricted extract on the hosted database: the policy tests have not run there, and no reviewer exists. The archive files' bytes were not read back and hashed. The two agenda collectors, processing and the monitor have not run on GitHub.

## November 26, 2026 — The fourth real run: TCEQ pending air permits

**On the owner's word.** After the third run the owner was asked whether to start the collector for TCEQ's pending air permit lists and said to start it. Committed earlier and not pushed: `b4192b0`, `3aa2633`, `5597dd5`.

- **The run ended `ok`:** 2 documents seen, 2 new, no errors, in 11 seconds. Started by hand on GitHub at 20:25 UTC. https://github.com/th4449/radar/actions/runs/45890978008. No database address and no key is in its log.
- **Read back from the hosted project afterwards.** `collector_runs` has a fourth row: `ok`, runner `gha-45890978008`. The source has 2 documents, both pages with text: the pending new source review list, 132,343 bytes, and the pending Title V list, 96,907 bytes. The hosted project holds 26 documents, 26 hashes and 26 archive files, 25,513,794 bytes in all.
- **Nothing else ran.** No processing, so no signal and no site. No email.

**Not verified:** the archive files' bytes were not read back and hashed. The policy tests have not run on the hosted database. Three collectors, processing and the monitor have not run on GitHub.

## November 26, 2026 — The third real run: the ERCOT planning group

**On the owner's word.** After the second run the owner was asked whether to start the ERCOT planning group's collector and said to start it. Committed earlier and not pushed: `b4192b0`, `3aa2633`.

- **The run ended `ok`:** 5 documents seen, 5 new, no errors, in 26 seconds. Started by hand on GitHub at 20:21 UTC. https://github.com/th4449/radar/actions/runs/45890421063. No database address and no key is in its log.
- **Read back from the hosted project afterwards.** `collector_runs` has a third row: `ok`, runner `gha-45890421063`. The source has 5 documents: 2 pages and 3 PDFs, all with text and none waiting on a scan. The hosted project holds 24 documents, 24 hashes and 24 archive files, 25,284,544 bytes in all.
- **Fewer than the dry run of November 19, 2026,** which read 13. The count follows the meetings in the collector's window on the day. It was not checked by hand against ERCOT's page today.
- **Nothing else ran.** No processing, so no signal and no site. No email.

**Not verified:** the archive files' bytes were not read back and hashed. The policy tests have not run on the hosted database. Four collectors, processing and the monitor have not run on GitHub.

## November 26, 2026 — The second real run: ERCOT's large load reports

**On the owner's word.** After the first run the owner was asked whether to start the next smallest collector, ERCOT's large load reports, and said to start it. Committed earlier and not pushed: `b4192b0`.

- **The run ended `ok`:** 18 documents seen, 18 new, no errors, in 91 seconds. One site, one request every 5 seconds. Started by hand on GitHub at 20:17 UTC. https://github.com/th4449/radar/actions/runs/45889963738. No database address and no key is in its log.
- **Read back from the hosted project afterwards.** `collector_runs` has a second row: `ok`, runner `gha-45889963738`. `documents` holds 18 rows for the source, each with its own hash. The archive went from 1 file to 19, 22,514,772 bytes in all.
- **Two of the 18 were stored without text.** Both are the working group's agendas as spreadsheets, 11,742 and 13,142 bytes, of October 8 and November 19, 2026. The reader takes no text from a spreadsheet. The files are kept whole.
- **Nothing else ran.** No processing, so no signal and no site. No email.

**Not verified:** the archive files' bytes were not read back and hashed. The policy tests have not run on the hosted database. Five collectors, processing and the monitor have not run on GitHub.

## November 26, 2026 — The first real run: one page stored

**On the owner's word.** The owner said to start the first real run. Pushed earlier, on the owner's word: `cbd8096`, CI passed.

- **Which collector, and why.** `us_qpq_data_center_payers`, the smallest: one request, to the QPQ Tracker's study page, which its robots file allows. It was chosen to prove the path from GitHub to the hosted project before a collector that asks many sites.
- **The run ended `ok`:** 1 document seen, 1 new, no errors, in 7 seconds. Started by hand on GitHub at 20:08 UTC. https://github.com/th4449/radar/actions/runs/45888861911. The log shows the database address and the archive key as `***`, and neither appears anywhere else in it.
- **Read back from the hosted project afterwards.** One row in `collector_runs`: `ok`, runner `gha-45888861911`. One row in `documents`: the page's address, retrieved 20:09:11 UTC, 116,680 characters of text, hash `b678f3f9b02f5032f75ed5bc8f4245be0ff0a0e0df417602b9c9688652f35a40`. One file in the `archive` bucket: 1,393,885 bytes, `text/html`, named by the same hash. Before the run both counts were 0.
- **So three things that were open are now shown:** the pooler's address answers GitHub's servers, GitHub stored the database address whole and GitHub stored the archive key whole.
- **Nothing else ran.** No processing, so no signal, no site and no payer row: `study_payers` is empty on the hosted database. No email. No other collector.
- **One checklist line was open when the run started and still is:** the policy tests have not run on the hosted database. They guard reviewers and the public view. This run touched neither.
- **Supabase's management service answered 502 twice** while the result was being read, then answered. The run itself was not affected.

**Not verified:** the archive file's bytes were not read back and hashed. Its name and the row's hash agree, and the storage service reports its size. The other six collectors, processing and the monitor have not run on GitHub.

## November 26, 2026 — The database's address is set

**The owner's own act.** The owner reset the database password in the Supabase dashboard and ran `drafts/set_database_url.py`.

- **The helper connected before it set anything.** It reached the hosted database through the session pooler as the owner role and counted 19 tables in the public schema. Then it handed the address to GitHub. The password was typed at a prompt that shows nothing. It is in no file and not in the transcript.
- **`gh secret list` shows both secrets:** `RADAR_ARCHIVE_KEY` and `RADAR_DATABASE_URL`, the second set at 19:50 UTC.
- **Nothing now stands between a started workflow and a real run.** `RADAR_LIVE` is true and both secrets are set. A collect workflow started on GitHub asks its source for records and keeps them. No workflow has a schedule and none was started. Email is still a dry run: `RADAR_EMAIL_LIVE` is not set and there is no `RESEND_API_KEY`.
- **A new database password breaks the secret.** After any later reset, run the helper again.

**Not verified:** a workflow on GitHub's servers, and so that the pooler's address answers them and that GitHub stored both secrets whole. The helper connected from this machine only. The policy tests have not run on the hosted database.

## November 26, 2026 — The database's address is not set: Supabase refused the password change

**On the owner's word.** The owner said to fix `RADAR_DATABASE_URL`. Committed earlier and not pushed: `411f45d`.

- **Why it needs a password.** The jobs connect as the database's owner role. Nobody holds that role's password: Supabase made one when the project was created and showed it to no one. So the address cannot be written until the password is set again.
- **What was tried.** One statement on the hosted database, through Supabase's own tool, to give the owner role a new password. It carried only the password's verifier, the form Postgres stores, because the hosted database logs every statement of that kind. The method was tried first on the local database with a throwaway role: the password connected and a wrong one was refused.
- **Supabase refused it:** "permission denied to alter role. Only superusers can alter privileged roles." That is Supabase's guard on its own roles. **Nothing was changed** and no secret was set. Supabase's tool has no command that resets the password. No other way in was tried.
- **What is left is the owner's:** reset the database password in the project's database settings in the dashboard. Then run `drafts/set_database_url.py`, which asks for the password without showing it, checks that the address connects through the session pooler and hands it to GitHub. It was tried against the local database with a right and a wrong password. The file is in `drafts/`, which git ignores.

- **The owner ran the helper three times, later the same day, and the password was refused each time.** The pooler's log puts every refusal between 19:43:31 and 19:44:12 UTC and shows none after, so the three tries came within 41 seconds. The pooler answered from this machine and knew the project: "password authentication failed for user "postgres"". So the address's host and user name are right, and the password given was not the one the database holds. Nothing was set. `gh secret list` shows `RADAR_ARCHIVE_KEY` alone.
- **What Supabase's logs show, read the same hour.** The pooler logged each refusal with "using a one-off auth_query connection", so it asks the database afresh on each try and holds no old password. The database's log for the day holds one statement that changes a role's password: the refused one above, at 17:23 UTC. It holds none from a reset. No network address is banned.
- **Two facts from Supabase's page on connecting**, read in excerpt on November 26, 2026 (`supabase.com/docs/guides/database/connecting-to-postgres`): the shared pooler answers on IPv4 on every plan, and the direct address needs a paid add-on to do so. The reset is in the project's Database Settings.
- **The helper now says what it does not do.** Its prompt read "Database password", which can be taken as a place to choose one. It now says first that it does not choose or change the password and that the reset comes first. It also stops if a paste brought in characters that are not plain keyboard characters. Tried against the local database with a right password, a wrong one and one wrapped in paste marks.

**Not verified:** the helper with a password the hosted database accepts, and that the pooler's address answers GitHub's servers. Whether a reset in the dashboard leaves a line in the database's log: not known, so the missing line suggests no reset reached the database and does not prove it.

## November 26, 2026 — The live switch is on and the archive's key is set

**On the owner's word.** The owner said: add `RADAR_ARCHIVE_KEY` and set `RADAR_LIVE` to true. The owner also said the radar will be at `standuptocorruption.org/radar`. Pushed earlier, on the owner's word: `e22c50e`, CI passed.

- **`RADAR_LIVE` is the word true.** It reads back from GitHub as set. From now on a workflow started on GitHub is a real run, not a dry run. Nothing started: no workflow has a schedule and none was started by hand.
- **`RADAR_ARCHIVE_KEY` is a GitHub secret.** It is the hosted project's `service_role` key. It was piped from Supabase's tool into GitHub. It was never printed, and it is in no file.
- **Checked before it was set,** with two read-only requests to the hosted storage: the key reads the `archive` bucket, the bucket is private and it holds no files.
- **The project's newer secret key was not used.** Supabase's tool hides its value, so it could not be passed on. Two things follow, both from Supabase's own pages, read in excerpt on November 26, 2026. The older key and the older public key are signed by one secret, so revoking that secret ends both. And Supabase says it is retiring both older keys in early 2027. **Before then the owner should make a secret key in the project's API key settings and put it in `RADAR_ARCHIVE_KEY`.** Sources: `supabase.com/docs/guides/auth/signing-keys` and `supabase.com/docs/guides/getting-started/api-keys`.
- **A real run still cannot start.** `RADAR_DATABASE_URL` is not set. A run without it stops with "a real run needs DATABASE_URL and an archive" before it asks any site for anything. That address holds the database's password, which only the owner can set or read.
- **A dry run on GitHub is no longer possible through the workflows.** With the switch on, each one goes straight to a real run. A dry run still works from this machine.
- **The site's address is written down and nothing is hosted there.** `config/email.yaml` still has no site address: that is one of the three locks on real email and it was not asked for.
- **The build does not work under `/radar` yet.** 39 links start at the root of a domain, the sign-in emails send a person back to `/account/` and `/review/`, and the build sets no base path. Not changed in this step.

**Not verified:** a workflow on GitHub's servers. None has been started. Whether GitHub stored the key whole: a secret cannot be read back, so the proof is the first real run.

## November 25, 2026 — Two GitHub variables are set

**On the owner's word.** Pushed earlier, on the owner's word: `cff1d97`, CI passed.

- `RADAR_CONTACT` is the project's public contact address. `RADAR_ARCHIVE_URL` is the hosted project's address. Neither is a secret, and both read back from GitHub as set.
- **A correction.** I told the owner four settings stood between the radar and real runs. There are five. I had left out `RADAR_CONTACT`, without which a workflow refuses to start, even as a dry run.
- **Three are not set and are the owner's:** the secrets `RADAR_DATABASE_URL` and `RADAR_ARCHIVE_KEY`, and the switch `RADAR_LIVE`. Until then every workflow is a dry run and keeps nothing.

**Not verified:** a workflow on GitHub's servers. None has been started.

## November 25, 2026 — A long file's summary names the page

**On the owner's word.** The owner was told that 142 of 228 Texas file signals read "past its first page", was offered *uses the words "data center" on page 2*, and said to name the page. Pushed earlier, on the owner's word: `bc98731`, CI passed.

- **The rule:** where a file has more than two pages, the words are not on its first page and the file's own page numbers are sure, the summary names the page.
- **The wording.** The one-page form is the one the owner was shown first. The owner was then shown all four and said the same day to keep them. The approval is noted beside the wording in `pipeline/signals.py`.

| Pages with the words | The summary ends |
|---|---|
| One | *on page 2.* |
| Two | *on pages 2 and 3.* |
| Three | *on pages 2, 3 and 7.* |
| Four or more | *on 5 of its pages, first on page 3.* |

- **Where the numbers are not sure, or the words are only in a file attached inside the PDF,** the summary still ends *past its first page*, the wording the owner approved on November 24.
- Nothing else changes: which files are signals, how sure, the meeting they are held to and the reference line.
- `RULES_VERSION` is `2026-11-25.1`.
- Tests came first: 6 new. 1,398 pass.
- **On the stored Texas agenda files, all 142 now name a page:** 93 one page, 37 two and 12 three. None has four or more and none falls back. The other 86 of the 228 read "An agenda that", as before. A real one: *A 3-page file that Maud posted for a meeting of January 1, 2026 uses the words "large load" on page 2.*

**Not verified:** the four-page form on a real file. No stored file has the words on four pages or more.

## November 25, 2026 — Every letter of the day is out

Pushed earlier, on the owner's word: `cae92af`, CI passed.

**The owner said** Ross Township's letter and Revize's letter are sent, and gave an address for Southgate.

- **Southgate's notice: sent** from the Dekleptocracy Alliance mailbox to the address the owner gave, an address at `southgatemi.gov`. The text is the notice the owner approved.
- **Eighteen letters are out.** Nine went on November 25:

| To | What | Sent by |
|---|---|---|
| Otsego Township | request for permission | the session, on the owner's word |
| Berlin Charter Township | request for permission | the session, on the owner's word |
| Plymouth Charter Township | request for permission | the session, on the owner's word |
| Rockwood | request for permission | the session, on the owner's word |
| Ross Township | request for permission | the owner |
| Dearborn | notice that its agendas are read | the session, on the owner's word |
| Keego Harbor | notice that its agendas are read | the owner |
| Southgate | notice that its agendas are read | the session, to the address the owner gave |
| Revize | question about its robots rule and 24 sites | the owner |

- Nothing drafted is unsent.
- The watch on the mailboxes lists all eighteen. An objection from Dearborn, Keego Harbor or Southgate goes first in its report.

**Nothing changes until an answer comes.** The five held sites stay held and the 24 Revize sites stay closed.

**Not verified:** that any letter arrived. Which address the owner used for Ross Township, Keego Harbor and Revize is not known to the session.

## November 25, 2026 — A county's contract for space in its own data center is set aside

**On the owner's word:** add the county contract's wording to the list that sets aside a government's own computers. Pushed earlier, on the owner's word: `2dc53f6`, CI passed.

- **Two entries under `own_computers` in `config/keywords.yaml`,** both spellings as the contract writes them: "data center use & services" and "data center use and services". They come from page 92 of the Keego Harbor packet read that day.
- "Data center use" by itself is not added. It is how a zoning item names the land use.
- Tests came first: 2 new, on the contract's own lines. One holds that the same words beside a rezoning still give the signal.
- **On the file itself:** the words "data center" are now set aside. The file still gives one draft signal, for "development agreement" alone on page 16, as sure as 0.3 where it was 0.9, held to no meeting. It opens no site.
- **On the stored Texas agendas: nothing changes.** The same 1,052 signals and the same 31 items set aside. No Texas document holds the words "data center use".
- The rules' version changes by itself when the keywords file does.

**Also recorded.** The owner said Keego Harbor's notice is sent. Fifteen letters are out. Southgate's notice, Ross Township's letter and Revize's letter are not sent.

**Tests.** 1,392 pass.

**Not verified:** the wording on any other county's contract. Another county will word its services differently, and each new wording needs its own record.

## November 25, 2026 — A notice to Dearborn. Southgate's and Keego Harbor's are the owner's to send

**On the owner's word:** send the three cleared cities a notice in place of the request. The owner was shown the three changes first: the subject, the opening and the words after the quoted terms.

- **Dearborn: sent** to the City Clerk, at the address on the city's clerk page.
- **Southgate: not sent.** The city's contact page says it lists no addresses "due to spam bots" and writes the clerk's office address out in words. A program did not use an address the city keeps from programs. The notice is written, in `drafts/mi-notices-2026-11-25.md`.
- **Keego Harbor: not sent.** Its contact page gives a form and no address. The notice is written, in the same file.
- Four pages were read for this by the radar's reader, once each: a clerk or contact page of each city, and Southgate's contact page.
- The watch on the mailboxes lists fourteen letters.

**Not verified:** that any of the five letters of the day arrived.

## November 25, 2026 — Letters sent, three Michigan sites cleared and read, three Texas checks run

**The owner's words:** send the letters, pull the Michigan data for the sites that allow non-commercial use, and run the three Texas checks. Pushed earlier the same day, on the owner's word: `69040fa`, CI passed.

**1. Four letters were sent. Four were not.**

- **Sent,** by email from the Dekleptocracy Alliance mailbox, each as the owner saw it: Otsego Township, Berlin Charter Township, Plymouth Charter Township and Rockwood. Otsego Township's address is on its home page. The other three are the clerk's address on each site's clerk page, which the radar's reader opened once.
- **Not sent: Revize.** No address. Revize's own site bars every program, so its contact page was not opened.
- **Not sent: Ross Township.** Its contact page hides its addresses from programs and offers a form. The hidden addresses were not decoded. The form is the owner's to fill in.
- **Not sent: Keego Harbor, Southgate and Dearborn.** The owner cleared them the same day and their agendas were read. Each letter says "We have collected none of your agendas", which is no longer true. They need new words or no letter. That is the owner's to say.
- No message came back as undeliverable in the first minutes.
- The watch on the mailboxes now lists thirteen letters.

**2. Three sites are cleared and were read once.**

- Keego Harbor, Southgate and Dearborn are marked `noncommercial_cleared` in `config/mi_agenda_site_terms.csv`, a new mark that lets a collector take a confirmed row. Each note keeps the sentence that was read and the day. Tests came first. Texas' four sites with like terms are untouched.
- **What a collector could take in Michigan is now 121 rows of 56 governments,** 51 with their governing body: Allegan 12, Oakland 11, Washtenaw 9, Wayne 7, Kalamazoo 6, Monroe 6. It was 112 rows of 53.
- **The pull, by hand, nothing in a database:** 9 pages, 9 agenda files, no refusal, 21 requests. Two files are scans read by character recognition. The files are outside the repository, each under its hash.
- **One draft signal, and it is not a project.** A 151-page Keego Harbor packet uses "data center" on page 92 and "development agreement" on page 16. Both pages were opened. Page 92 is a county contract for computer services. Page 16 is a form's standing words. The set-aside for a government's own computers did not catch it: the contract says "Data Center Use & Services" and "County's Data Center", and neither is on the list. Adding a word is the owner's to decide.
- Both Michigan sources are still `manual`. No job reads them.

**3. The three Texas checks, on the stored history.** 1,784 agenda files and 3,635 Legistar agendas with 107,102 items. Read only.

- **How many agenda files take the "past its first page" wording: 142 of 228 signals, 62 percent.** The owner approved the wording on three Michigan files of 16. In Texas it is the common case. In 53 of the 142 the first page with the words is page 2, and in 20 it is page 11 or later. 15 of the 142 hold the direct term. Another 25 long files have the words on their first page, and 61 are one or two pages or uncounted. The page numbers of all 142 are sure, since the re-read.
- **The phrase "facility used for" changes nothing in Texas.** With it and without it the rules give the same 1,052 signals and set aside the same 31 items. No stored Texas agenda holds the phrase.
- **"Special land use" is not used in Texas' stored agendas.** No document holds the words, so the rule that stopped a signal on them alone removed none.

**Tests.** 1,390 pass, one of them new.

**Not verified, or not done**

- Whether the four letters arrived. No bounce is not proof.
- The three cleared sites' terms were not read again today. The sentences are those read on November 23.
- Dearborn's five other pages. Their rows are inferred and no second read confirmed them.
- The pull's files against a second read. The collector's newest agenda was not compared with the checks file.
- Whether a wording change is wanted for Texas, where most file signals read "past its first page".
- Nothing is pushed.

## November 25, 2026 — The hosted database is created and every migration is on it

**On the owner's word.** The owner was told the price, 10 dollars a month, and said to create it. Pushed earlier the same day, on the owner's word: `861c1bb`, CI passed.

- **A Supabase project named `radar`,** in the owner's organization, us-east-1, Postgres 17. Created through the account's connector with the price confirmed.
- **All 14 migrations applied in order** with `supabase db push`, from this checkout linked to the project. A dry run listed them first. The ledger holds 14 rows under the files' own numbers, `20261119000001` to `20261124000001`.
- No secret passed through the session. The push used the sign-in the Supabase tool on this computer already holds. The database's password was never shown or set by me.

**Checked on the hosted database**

- **Its schema is the local one's.** A dump of the `public` and `private` schemas from each is the same, line for line: 2,334 lines, 19 tables, 30 policies, every grant, function and trigger.
- Every table in `public` has row level security on. The anonymous role holds one grant: select on `public_alerts`. That view has the `study_payers` column.
- **Asked through the hosted API with the public key:** `public_alerts` answers with an empty list. Twelve other tables and views were refused: documents, signals, sites, subscribers, reviewers, corrections, the audit log, the settings, the record of emails sent, both study tables and `document_refs`.
- The archive bucket exists, is private and has no policy. The public key lists nothing in it.
- Settings: one confirmation, the approval gate on.
- PostGIS 3.3.7 is in the `extensions` schema.
- No row in documents, signals, sites, reviewers or subscribers.

**What Supabase's own security check says,** all by design and none changed:

- Two views run with their owner's rights: `public_alerts` and `document_refs`. That is how the anonymous key reads one narrow view over tables it cannot read.
- Five functions run with their owner's rights and can be called through the API: `submit_correction` and `unsubscribe` by anyone, `confirm_subscription`, `merge_sites` and `reviewer_directory` by a signed-in user. Each is the one door to what it does and checks its caller.
- `alert_sends` has row level security and no policy. Only the service role reads it.

**Not verified, or not done**

- **The policy tests on the hosted database.** They need its address, a secret, and they write test rows. They pass on the local database, whose schema is the same.
- **No job can reach it.** The owner adds `RADAR_DATABASE_URL` and `RADAR_ARCHIVE_KEY` as GitHub secrets and `RADAR_ARCHIVE_URL` as a variable. `RADAR_LIVE` stays the owner's switch. None is set.
- The archive against the hosted storage service. `collectors/hosted_archive.py` has run only against the local copy.
- No administrator exists. The owner creates the first by hand.
- The sign-in settings of the project: its site address, its redirect addresses and its emails are as Supabase made them.
- No copy of the study's page is stored there, so nothing is matched.
- The stored history was not copied to it.

## November 25, 2026 — Five things the owner asked for: one cannot be done, four are

**The owner's words:** apply the migration to the hosted database, switch on the study source, draft a letter to Revize about the 24 closed sites, re-read stored documents so their page numbers are right, and address the eight Michigan sites whose terms are held and Otsego's files on a second host.

**1. The migration: not applied. There is no hosted database.**

- **A correction first.** Notes of November 24 and my messages to the owner spoke of "the hosted database". None exists. The Supabase account lists four projects and none is the radar's. The repository has no variable and no secret. The stored history is in `radar_backtest` on the owner's computer, as the launch checklist has said since November 23. Seven lines below are corrected where they stand.
- Creating a hosted project is a paid resource and the owner's decision under section 11. It was not created.
- **The price, checked today:** the Supabase account priced a new project in the owner's organization, which is on the Pro plan, at 10 dollars a month.
- Three "not verified" lines of November 24 said a check could not be made because the documents were hosted. They are on this computer. Those checks are still not made: how many long Texas agendas take the "past its first page" wording, the set-aside phrase against the 28 items the owner reviewed, and how often "special land use" stood alone in Texas.

**2. The study source is switched on.**

- `us_qpq_data_center_payers` is `http`, its collector is on the list in `collectors/run.py`, and `.github/workflows/collect-us-qpq-data-center-payers.yml` starts it by hand. No schedule. Like every workflow it is a dry run until the owner sets `RADAR_LIVE`.
- **One dry run by hand,** by the radar's reader: robots read, the page loaded, the parser read the table. Nothing kept.
- The methodology page lists it among the sources read, as "United States". That label is mine.
- **No copy is stored, so nothing is matched.** A real run needs a database to keep the copy in.

**3. A letter to Revize is drafted, not sent:** `drafts/revize-request-2026-11-25.md`, outside the repository.

- It quotes the rule, `Allow: /*.pdf$`, and shows why a file linked with `?t=` after `.pdf` falls outside it. It asks Revize to change the rule, to permit the files in writing, or to say the bar is meant.
- **The address is the owner's to fill in.** Revize's own site bars every program but seven named crawlers, read today, so its contact page was not opened.

**4. The re-read job is built and has run on the stored history.** `python -m pipeline.reread`.

- It notes, with each PDF stored before November 24, which of its pages hold no words. Where the stored text has a piece for every page, the note is empty and the file is not opened. Otherwise the file is read again from the archive, and the note is written only if it reads today as the stored text, to the letter, with the same count of pages.
- A signal already made from the file gets the file's own page numbers in the same step, and is marked. Nothing else about it changes.
- It writes nothing without `--write`, changes no stored text and fetches nothing from any site. 12 tests.
- **Run on the history database,** after a dump to `~/.local/share/radar/backtest/backups/`:

| | |
|---|---|
| PDFs with no note | 2,139: 1,777 agenda files and 362 ERCOT planning files |
| Noted without opening the file | 1,957 |
| Read again from the archive | 182: 181 agenda files and 1 ERCOT file |
| Read again and matched the stored text to the letter | 182 |
| Left without a note | 0 |
| Pages with no words, in those 182 files | 2,548. The most in one file is 156 |
| Signals changed | 0. The history database holds none |

- 14 of the 182 are scans read by character recognition. Each read today exactly as it was stored.
- **Checked afterward in the database:** for every one of the 2,139, the pieces of the stored text equal the file's pages less the pages noted. The count of documents is 5,919, as in the dump.
- Not verified: the stored text against the dump, byte for byte. The job has no statement that changes text. And the signal step on a real signal: it is tested on made-up files only.

**5. The eight held sites: a letter to each is drafted, not sent, and none is cleared.** `drafts/mi-held-sites-requests-2026-11-25.md`.

- Each home page was read once by the radar's reader for the address to write to. Otsego Township's gives an email address. The other seven give a contact or clerk page, which was not opened.
- The draft gives my reading of each sentence, for the owner to decide: Keego Harbor, Southgate and Dearborn allow non-commercial use on their plain words. Otsego Township, Berlin and Plymouth turn on the phrase "any means not intentionally made available". Ross Township and Rockwood need written permission. It is a reading, not legal advice.
- **Clearing any of the eight is still the owner's word.** "Address" was not taken as that.

**6. Otsego's second host counts as the city's own.**

- The reader asked `cdn-www-cityofotsego-org-g4w4.b-cdn.net` for its robots file. It answered with the city's own file, which bars `/wp-admin/` and names the city's sitemap. The agenda files are allowed.
- One agenda file was then fetched from it, once: a two-page PDF, the City Commission's agenda for November 16, 2026. Kept outside the repository.
- The host is listed in `OWN_FILE_HOSTS` and counts for Otsego's pages only. Three tests, written first.
- bunny.net's terms of service were read through a tool that gives a summary. It found nothing on robots or on the public's access. Not read in full.

**Tests.** 1,389 pass, 15 of them new. The web tests are 17, and the site builds.

**Not verified, or not done**

- Anything on a hosted database. None exists.
- The study workflow on GitHub's servers. It has not been started.
- Otsego's files through the collector on the live site. Both Michigan sources are still `manual`.
- Whether each of the eight sites' terms still read as they did on November 23.
- Revize's address.
- Nothing is pushed.

## November 25, 2026 — M12: the owner approved the methodology page's section on the study

- The owner was shown the section "Company names and the QPQ Tracker's study" as it stands on the methodology page and said to keep it. No word of it changed.
- The approval is noted at the top of `web/src/pages/methodology/index.astro`.
- All three pieces of the study's wording are now approved: the review page's note, the alert's section and this one.

**Verified:** the tests, the lint and the web checks pass. Nothing else changed.

**Still not verified, or not done:** everything listed in the two entries below, apart from this wording. Nothing is switched on. The migration is not on the hosted database. (Corrected the same day: there is no hosted database. See the entry above.)

## November 24, 2026 — M12: 45 operating companies added to the payers' names

**On the owner's word.** The owner asked for the research, was shown the list with its sources and said to add it.

- **45 names for 16 payers** in `config/study_payers.yaml`, each with the filing that states whose it is. 38 come from the company's own SEC filing, three from another company's SEC filing, three from the company's own site and one from a City of Detroit record.
- **A name listed with its legal form now meets a record only as written.** Without that, listing "Switch, Ltd." would have let "Switch LLC" match. It also closes the same gap for "Southern Company", which was already listed.
- A payer may now have several entries in the file, one for each source.

**How it was checked**

- Three research agents found the names. Each reported that the SEC refused a plain request and that it read the filings through a third-party fetch service.
- That reading was not relied on. The SEC's robots file allows its filings archive. All 20 filings were fetched directly, once each, with a user agent that gives the project's public contact address. The SEC answered every one, and the words were read in the saved copies.
- **On the Comptroller's saved list of 290 companies, 5 met a payer before and 19 do now.** A test holds that count.

**Tests.** 1,374 pass.

**Not verified, or left out**

- Walbridge Aldinger LLC, the two QTS names and the Vantage name were read with a web reading tool, not as raw files.
- Numbered project companies, such as "Vantage Data Centers TX11, LLC", are left out. No filing was found that states whose they are. The same holds for the project companies that only news reports tie to Google.
- Electric Transmission Texas, LLC is left out: a joint venture of AEP and Berkshire Hathaway Energy.
- Whether each filing is still current. Switch's is from 2021.
- Oncor's annual report says a Sempra subsidiary owns 80.25% of it, and Sempra is a separate payer in the study. Nothing was changed for that.
- Still nothing is matched in a database: no copy of the study's page is stored.

## November 24, 2026 — M12: the money cross-reference, built and not switched on

**Two departures from the plan, both put to the owner first.** The owner said to build it this way.

- **The study's page, not its API.** The plan says to match through the QPQ Tracker's API. The site's robots file bars `/api/` to every agent, and no endpoint returns the list of payers. The study's page is allowed and holds the whole list.
- **Names, not parent companies.** The plan says to match resolved parent companies. The radar has none: `entities.parent_entity_id` has been empty since M4. Matching is on a company's name as a record gives it.

**Built**

- **Source note** `docs/sources/us_qpq_data_center_payers.md`: the robots file, the API notes, the missing terms page and what the page holds.
- **Collector** `collectors/us/qpq_data_center_payers.py`. One page. It reads the table of 61 payers: name, class, direct giving, contributions, states and the address of each payer's page. A new copy is stored only when the table says something new. A changed layout fails the run and keeps the page for a person.
- **Matching** `pipeline/study.py`. A company meets a payer when the whole name is the same, with a legal form at the end set aside. A longer name never matches.
- **Other names** `config/study_payers.yaml`. 11 payers have other names, 17 names in all. Each is a part of the payer's label or a filer the page lists under it. Four names that are ordinary words match only when they stand alone: Switch, Meta, Oracle and Amazon.
- **Two tables** `study_payers` and `entity_study_payers`, rebuilt from the newest stored copy on every processing run. Policy tests were written first. Approved reviewers read them. No one writes through the app. The anonymous key reads neither.
- **The review page** tells the reviewer a company has a payer's name, how the names met, the study's class for the payer and the states, with a link.
- **The public alert** gets a short section when there is a match: the payer's name as the study writes it, a link to its page and three sentences on what a match does not show. The public view never gives the name a record gave.
- **The methodology page** has a section on it.

**Verified live**

- One request for the study's page, through `collectors.capture`, on November 24. The radar's fetcher read the robots file and went on. The table was in the page as served, so no browser is needed.
- The 61 rows add up to the page's own figures: $148,392,563 and 16,389 contributions.
- On the local database's API: the review page's query answers, the public view gives the new column to the anonymous key and the payers table refuses it.

**Tests.** 1,351 pass, 93 of them new. The web tests are 17, and the site builds.

**Not verified, or not done**

- **Nothing is matched yet.** No copy of the page is stored, the local database holds no company, and the hosted database was not read. (Corrected November 25, 2026: no hosted database exists. The history database on the owner's computer holds no company either.) The matching is tested on the real list with names I wrote.
- **The migration is not on the hosted database.** The alert page now asks for the new column. Apply the migration before the site is built against that database. (Corrected November 25, 2026: no hosted database exists yet. The migration waits for one.)
- **The methodology page's section is mine.** The owner approved the wording of the review page's note and of the alert's section on November 24, 2026, and has not been shown the methodology section. (Shown and approved on November 25, 2026. See the entry above.)
- **Most real matches will be missed.** A project filed under a new LLC does not meet its parent. Subsidiaries the study's page does not name are not listed: CenterPoint Energy Houston Electric, AEP Texas, DTE Electric, Amazon Data Services and others. Adding them is the owner's call.
- 35 of the 61 payers are utilities. A utility named in an interconnection record says little about who is building.
- How often the study's list changes, and whether the site answers GitHub's servers.
- Neither page was looked at in a browser with a real match.
- No workflow file and no place in the registry, as with Michigan's agendas. Both come when the owner says to run it.

## November 24, 2026 — M11: a second run by hand, and three more faults fixed

**Pushed** on the owner's word, as `552734f`. CI passed.

**On the owner's word, nothing stored.** The 101 pages cleared now, up to two meeting pages from a list and one agenda file from each. Ann Arbor's Legistar was left out: nothing in that collector changed.

| | First run | Second run |
|---|---|---|
| Pages cleared | 145 | 101 |
| Pages read | 142 | 101 |
| Newest agenda matches the second read's | 111 | 79 |
| Differs | 22 | 13 |
| No agenda file on the list | 9 | 9, of which 7 are lists of meeting pages |
| Sites that refused | 25 | 0 |
| Files and agenda pages kept | 56 | 62 |
| Draft signals | 23 | 16 |

**What the run confirmed**

- The date fixes, where their pages are still read: Ganges Township's agenda is dated, and Lodi Township's mistyped 2027 is no longer its newest.
- **Novi is read.** Its two recent council agendas were kept from their own pages.
- **Heath Township is read.** Its file was fetched through its meeting page.
- **Plainwell is read:** three pages, three files. Its lists link PDFs. The second read's note that they end in `.aspx` was wrong, and so was my table that left it out.
- Otsego's file on another host and Lyndon Township's pages were named in the run log and not asked for.
- The 16 signals are the same 16 the keyword trial left. Three take the long-file wording.
- No fetched file carried a meeting date outside October 2026 to January 2027.

**Three more faults, fixed after the run, with tests. Not run again.**

- **A page's base address was ignored.** Allegan's page names one in its head, so its links are at the site's root and not beside the page. Each of its files was a 404 on both runs. My fixture had cut the base address out and my test held the wrong address. Both are corrected.
- **A link that leads to the file itself was kept as nothing.** Holly's list links a download address with no file type. The collector followed it as a meeting's page and kept an empty list. Such an answer is now kept as the agenda. It is tested on a made-up site, not on Holly's.
- **The labels of buttons were kept as words of a page.** One of Novi's agendas began with three of them.

**Not verified**

- The three fixes above, live.
- Nine of the first run's 22 differing pages. They are on Revize sites that are now closed.
- The 13 pages that still differ are not fixed: packets that nothing calls an agenda, names with no day or no year, and Novi's corridor authority, whose list holds old packet files and so is not followed.

**Cost:** about 230 requests by the radar's fetcher: 101 pages, 6 meeting pages, 62 files and pages kept, 4 that failed, and a robots request for each host. Worked out from the report.

## November 24, 2026 — M11: a list that gives each meeting a page of its own is followed

**Pushed** on the owner's word, as `35c53d8`. CI passed.

**On the owner's word.** Both Michigan sources are still `manual`. Nothing here has run live but the seven requests below.

**Seen first.** Seven identified requests by the radar's fetcher, robots read before each site: three list pages and one meeting page on each of four sites. Novi's list was saved on November 23. All seven loaded. Each is a fixture, cut down. One post author's name was taken out of a fixture.

**Four sites, four shapes**

| Government | What its meeting page holds | Read now |
|---|---|---|
| Novi | The agenda itself, written on the page, with a link to each packet item | Yes |
| Heath Township | A link to the agenda file on the township's own site | Yes |
| Otsego city | A link to the agenda file on another host | No. The run log names the file |
| Lyndon Township | Links with download addresses and no file type | No. The run log names the page |

**What was built,** in Michigan's collector only. Texas' does not follow such a list: it was not tried there.

- Where a list links no agenda file, the collector finds the links that lead to a page on the same site, say agenda or meeting, and give a day in their words or their address. It follows the recent ones, four at most.
- On a meeting's page it takes a file whose own words or name say agenda, two at most. A link to a packet item is not the agenda.
- Where the page links no such file and its main part says agenda and runs to 800 characters, **the page itself is the agenda.** Its words are kept, without the site's menus, and read for signals as a file's are.
- A past meeting's page that is stored is not asked for again. One for a meeting still to come is.
- The run log names a meeting page that holds no agenda, and a file on another host.
- Tests came first: 11 new, on the real pages. 1,256 pass.

**Not verified**

- **No run has followed a real list.** The tests run on the saved pages.
- Novi's three other lists, for its planning commission and two authorities. They are taken to read as its council's does.
- The 800-character line comes from one real page.
- What Lyndon Township's download addresses serve. None was asked for.

**The owner's, if wanted:** Otsego's agenda files sit on `cdn-www-cityofotsego-org-g4w4.b-cdn.net`. Reading them means reading that host's robots file and counting the host as the city's own. Neither is done.

## November 24, 2026 — M11: the pages with the terms are the file's own page numbers

**Pushed** on the owner's word, as `1b005ae`. CI passed.

**On the owner's word.**

**A correction first.** I told the owner a reviewer sees these page numbers. The review page did not show them. They were kept with the signal and never displayed. It shows them now, and only where they are sure.

- **The fault:** the stored text holds nothing for a page with no words, such as a scanned insert in a packet. The pages were counted over the text, so the count ran behind the file. In one real 260-page packet a term on page 170 was given as page 148.
- **The extractor notes which pages of a PDF have no words.** The archive step keeps the note with the document, as `pages_without_text`. No stored text changes.
- **The agenda processor gives the file's own page numbers.** Text from a file attached inside a PDF has no page of the PDF and is given none.
- **A document stored before the note was kept** gives its numbers as before. They are marked sure only when the text has a piece for every page.
- **The review page says where the words are,** under "Why it is here": *The words are on page 28. The file has 31 pages.* Where the numbers are not sure it says nothing.
- The wording for a long file still turns on the first page that has words. That is the agenda even behind a cover that is a picture.
- Tests came first: 6 in Python and 1 for the page, then 1 more for a scan. 1,245 and 14 pass. The page type-checks and builds.

**Checked against the real files.** The 56 Michigan agendas were read again from the scratch folder with the changed extractor. 2 of the 52 PDFs have pages with no words. One signal's pages moved, the 260-page packet's. **Each of the 37 pages the signals now name was opened in the file itself and holds one of the terms. None was wrong.**

**Not verified**

- Documents already in the hosted database carry no note. Their numbers can still run behind until each is read again. That would be a job over the stored files, and it is not built. (Corrected November 25, 2026: no hosted database exists. The stored documents are in the history database on the owner's computer, which that session could have read and did not.) The job was built and run on November 25, 2026.
- The page in a browser. It was built, not opened.
- Scans read by character recognition: the note is made there too, and is tested only on a made-up scan.

## November 24, 2026 — M11: a long file with the words past its first page is not called an agenda

**Pushed** on the owner's word, as `5cc8904`. CI passed.

**On the owner's word.** The owner read the wording and said on November 24, 2026 to keep it. It is in the summary a subscriber would read. Nothing uses it yet: both Michigan sources are `manual` and the site is not public.

- A packet binds the agenda to the minutes of earlier meetings and to lists of bills. In three of the 15 Michigan files that said "data center", the words were there and nowhere on the agenda. The summary called each an agenda for that day's meeting.
- **The rule:** where a file has more than two pages and the words are not on its first page, the summary does not call it an agenda. It says what the record shows.
- **The wording, as the owner approved it:** *A 31-page file that Augusta Charter Township posted for a meeting of November 24, 2026 uses the words "data center" past its first page.* The reference under it reads *Augusta Charter Township, file posted for the meeting of November 24, 2026.*
- Everything else reads as before: a file of one or two pages, a long file with the words on its first page, and a file whose pages were not counted.
- The same records are signals, as sure as before and held to the same meeting. A test holds that.
- Tests came first: 12 new. 1,238 pass.
- **On the 56 Michigan agendas: 3 of the 16 signals take the new wording,** the three that were found by reading: a list of bills, and two packets' minutes.

**Why no page number.** The stored text drops a page that has no words, so the count of pages with words can run behind the file's own page numbers. In 2 of the 52 PDF files it does. "Past its first page" is true either way. The same count is what a reviewer sees as the pages with the terms. That is not fixed.

**Not verified:** the rule on Texas agendas. A long Texas agenda that takes up a matter on its third page would read as a file, which is true and says less. How many do is not known: the stored documents are in the hosted database. (Corrected November 25, 2026: no hosted database exists. The stored documents are in the history database on the owner's computer, which that session could have read and did not.)

## November 24, 2026 — M11: an ordinance's definition of a data center is no longer set aside

**Pushed** on the owner's word, as `36460d6`. CI passed.

**On the owner's word.** The set-aside for a government's own computers is the owner's rule of November 23. It read one real item wrongly: the definition of "Data Center" in a Michigan township's moratorium ordinance, which lists "computer servers".

- `config/keywords.yaml`: the phrase "facility used for" is added to the rule's `unless` list. It comes from that item. The owner chose it over the single word "facility", which could bring back hosting items.
- Adding a word to that list can only keep more records. It cannot lose one.
- Tests came first: 2 new, one on the real item and one on a file that holds only such a definition. 1,226 pass.
- **On the 56 Michigan agendas: nothing is set aside now, where one hit was.** The same 16 signals, the same 10 labelled.

**Not verified:** the phrase against the 28 real Texas items the owner reviewed. They are in the hosted database and the local one is empty. (Corrected November 25, 2026: no hosted database exists. The stored documents are in the history database on the owner's computer, which that session could have read and did not.) The seven real hosting wordings kept in the tests are all still set aside. Another ordinance that words its definition differently would need its own word, from its own record.

## November 24, 2026 — M11: a label for the reviewer where "data center" sits beside the words of rule making

**Pushed** on the owner's word, as `7af9565`. CI passed.

**On the owner's word.** The owner read the wording and said on November 24, 2026 to keep it. No reviewer can see it yet: both Michigan sources are `manual` and the site is not public.

- `config/keywords.yaml` has a new list, `rule_making`: moratorium, ordinance, zoning amendment, text amendment. Each was read on a real agenda.
- **It is a label and nothing else.** Where one of the words sits in the same agenda item as "data center", the signal keeps which words. The record is a signal as before, with the same summary and the same confidence. A test holds each of those.
- The review page shows it under "Why it is here". The wording, as the owner approved it: *Also in the item: "moratorium", "ordinance". These are the words of a government writing its own rules. A project can use them too.*
- The last sentence is there because an ordinance can rezone land for a project. The label names the words and decides nothing.
- Tests came first: 5 in Python and 1 for the page. 1,224 and 13 pass. The page type-checks and builds.

**Tried on the 56 Michigan agendas: 10 of the 15 signals that say "data center" are labelled.**

| My reading of the file | Files | Labelled |
|---|---|---|
| A moratorium or a zoning ordinance | 11 | 9 |
| A named project | 3 | 1 |
| Unclear | 1 | 0 |

- **Two rule-making files got no label.** Their items use none of the four words: one says "no new draft", the other "resolution language".
- **One project file got the label.** The township's packet holds a list of state bills, one of them a statewide moratorium on data centers. The label is true to the words and says nothing false. It is not the township's own rule.

**Not verified:** the label on Texas agendas, and on any agenda item from Legistar beyond the tests. The page was built, not opened in a browser.

## November 24, 2026 — M11: "special land use" is no longer a reason by itself

**On the owner's word.** This changes a keyword rule that came from the build plan.

- `config/keywords.yaml` has a new list, `only_with_another_term`, with one term in it: "special land use". A record that uses it and no other term gives no signal. Beside another term it still counts and is still shown to the reviewer.
- The rule holds in every processor: agenda files, agenda items, planning files, permit rows and a file entered by hand. In an agenda file "beside" means anywhere in the file.
- Tests came first: 5 new, in four files. 1,219 pass.
- **Tried again on the 56 Michigan agendas: 16 signals where there were 23.** The seven that went are the drive-through, the campground and the like. Every file that says "data center" still gives its signal.
- Texas' saved agendas and tests read as before. No Texas test used the term alone.

**A correction.** I told the owner the set-aside for a government's own computers met nothing in the sample. It met one hit, and set it aside wrongly: a zoning ordinance's definition of a data center, which lists "servers". The table below is corrected. The rule is not changed.

**Not verified:** how often Texas' stored agendas used "special land use" alone. The stored documents are in the hosted database, which this session did not read. (Corrected November 25, 2026: no hosted database exists. The stored documents are in the history database on the owner's computer, which that session could have read and did not.)

## November 24, 2026 — M11: the keyword rules tried on 56 Michigan agendas

**Pushed** on the owner's word, as `3f9f2b3`. CI passed.

**No request was made and nothing was changed.** The 56 agenda files of the run by hand were still in the scratch folder. Their text was rebuilt from the files and matched the run's, file for file: 819 pages, 36 governments, meetings of November 4 to December 2, 2026. I read the words around every kind of hit.

| Rule | Hits | Files | What the files were about |
|---|---|---|---|
| "data center" | 86 | 15 | 11 a moratorium or a zoning amendment, 3 a named project, 1 unclear |
| "special land use" | 62 | 11 | a drive-through, a campground, a repair shop, a market, a subdivision. One was a data center overlay, which the direct term had caught |
| "development agreement" | 2 | 2 | a subdivision, and the data center overlay again |
| "light industrial", "data processing" | 3 | 1 | the data center overlay again |
| A project code name | 0 | 0 | none in the sample |
| A government's own computers, set aside | 1 | 1 | a zoning ordinance's definition of a data center, which lists "servers". Wrongly set aside. Corrected November 24: this row first said none |

**What it shows**

- **The direct term missed nothing.** Every file that says "data center" in any form gave a signal: 15 of 15.
- **"Special land use" alone is noise here.** It is Michigan's ordinary term for a use that needs a hearing. It gave 7 of the run's 23 signals by itself, and none of the 7 was about a data center or anything like one. "Development agreement" gave one more by itself, for a subdivision.
- **Most Michigan mentions are a town writing its rules, not a project arriving.** 11 of the 15: a moratorium in three townships, a zoning amendment or ordinance in eight governments. The signal's summary says only that the agenda uses the words. It does not tell a reviewer which kind it is.
- **Three were about a named project:** a line in a list of bills that names a company beside the words, the minutes of a township where one is being built, and a resolution about a university's.
- **In three of the 15 files the words were not in the agenda itself.** They were in a packet: a list of bills, or the minutes of an earlier meeting. The summary still calls the file an agenda for the meeting of that day.
- **One township's packet came out of extraction with its letters spaced apart.** The words still matched. The snippet a reviewer would see is hard to read.
- **One item a person would want and no rule caught:** "Power plant moratorium", on a township board's agenda.

**Not verified**

- 56 files from two weeks is a small sample. The newest file of each page only, and none from the 24 Revize sites or from Ann Arbor's Legistar, whose six agendas gave no hit.
- The code-name rule met nothing to try it on. The set-aside for a government's own computers met one hit and got it wrong: a definition in a zoning ordinance. The file still gave its signal from its other hits. A file that held only such a definition would give none. Not fixed.
- I judged what each hit was about by reading the words around it, not the whole file.

**Proposed, not done.** Each is the owner's: `config/keywords.yaml` came from the build plan.

1. Stop a signal on "special land use" alone.
2. Tell the reviewer when the words sit beside "moratorium" or "ordinance".
3. Say "packet" where the words are past the agenda's own pages.

## November 23, 2026 — M11: the Revize files stay closed, on the owner's word

**The owner said to leave the 24 Revize sites' files closed.** No address is built to pass the robots rule.

- The 24 sites are marked `robots_bar` in `config/mi_agenda_site_terms.csv`, the way Texas' two such sites are. No run asks them for anything, their lists included. A list with no file gives the radar nothing, and each run would have been refused 24 times.
- **I told the owner the lists would still be read. That was wrong** by Texas' own precedent, and is corrected here.
- **What a collector could take is now 112 rows of 53 governments,** 48 with their governing body: Allegan 12, Oakland 10, Washtenaw 9, Kalamazoo 6, Monroe 6, Wayne 5. It was 168 rows of 77.
- Seven other sites Revize builds stay cleared. Four gave the run a file. Three were not settled by it: Allegan, Birmingham and Sylvan Lake.
- A letter to Revize is not written. It would be the owner's to send.

**Not verified:** whether the three unsettled Revize sites' files are barred too. A run would be refused and say so.

## November 23, 2026 — M11: one run by hand of the Michigan collectors, nothing stored

**On the owner's word.** Each cleared page once and at most one agenda file from each, then Ann Arbor's list and its published agendas. The run log stayed in memory and the files in a scratch folder outside the repository. Both sources are still `manual`.

**Legistar, Ann Arbor:** seven requests, all answered. Six agendas, 127 items, no draft signal.

**Own sites**

| | |
|---|---|
| Pages asked for | 145 |
| Pages read | 142 |
| Newest agenda matches the second read's | 111 |
| Differs | 22 |
| No agenda link | 9 |
| Sites whose files a robots rule refused | 25 |
| Agenda files fetched | 56, of 36 governments |
| Text, and scans read by character recognition | 54 and 2 |
| Draft signals, stored nowhere | 23 |

**What the run showed**

- **Revize's file hosts refuse the files as the sites write them.** The robots rule allows an address that ends in `.pdf`. The sites add `?t=` and a number. 24 sites' files were refused, and the fetcher left each site alone. **My note of this morning said those files were open. It was wrong, and is corrected** in the source note and the robots table. The same file without the `?t=` mark is an address the rule allows. Whether to ask for it is the owner's to decide. It is not done.
- **Plainwell was not read.** The fetcher's robots request did not come back open. This morning's answer was a web page with a 200. Why it differed is not known.
- **The date reader misread six kinds of file name,** one of them badly: a 2012 agenda in a folder for 2012 was read as December 2026 and asked for as the newest. All six are fixed and tested on the names the run reported. A notice that there is no meeting is no longer an agenda.
- **Five or more pages' newest files are not taken:** packets that nothing calls an agenda on a page whose title does not speak of meetings, and names with a month and a day and no year. Not fixed.
- **15 of the 23 draft signals came from "data center",** in the agendas of 14 governments. Most are a moratorium or a zoning amendment under discussion. The other 8 came from "special land use" or "development agreement" alone. "Special land use" is Michigan's ordinary term. The keyword rules were written for Texas and need trying here before any Michigan signal reaches a reviewer.

**Code:** `collectors/tx/agenda_pages.py`, the date reader, for both states. 13 new tests. Texas' fixtures read as before.

**Not verified**

- The 142 pages were not read again after the fixes.
- Why three of Allegan's files failed. The run log does not keep the reason for a failure.
- Any file of the 24 Revize sites.

**Cost:** about 330 requests by the radar's fetcher: 7 to Legistar's API, 142 pages, 56 files fetched, 28 file requests refused or failed, and about 90 robots requests, one for each host. The count is worked out from the report, not logged. No subagent and no web search.

## November 23, 2026 — M11: Michigan collectors written on the owner's word

**The owner said the Texas clearing of own sites and Legistar holds for Michigan.** The platforms file records it for both. The eight sites whose terms are held stay held.

**What was built**

- `collectors/mi/legistar.py` and `collectors/mi/agenda_pages.py`. Each is the Texas collector pointed at Michigan's inventory: its own source id and its own state, nothing else. The Texas collectors gained a `state` setting so the two share one body of code.
- `tests/test_mi_agendas_legistar.py` and `tests/test_mi_agendas_own_sites.py`, 28 tests on saved fixtures.
- **No job can run either.** Both sources stay `manual`. The collectors are not on the list in `collectors/run.py` and have no workflow file. Tests hold that.
- Both sources now carry `verified_at: 2026-11-23`. That is what lets a person save a fixture by hand. It does not let a job run.

**Verified live, with the radar's fetcher**

- **Ann Arbor's Legistar answers the API without a token.** Two requests: the list of meetings from November 9 on, and one council meeting. Eight meetings, six with a published agenda.
- **Ten cleared own-site pages, one request each, robots read first.** All ten loaded. One for each of ten governing bodies across the six counties.
- **On nine of the ten the collector finds the agendas,** and its newest agenda matches the second read's.

**What the pages showed**

- **A fault, fixed.** Oshtemo Township lists a report of receipts and disbursements between its packets, in a file named for the meeting's day. Read as an agenda, it took the place of that day's packet. Such a report is now left. Texas' fixtures read as before.
- **Novi is not read.** Its list links each meeting to a page of its own, not to a file. By the second read's notes four more governments are the same or close: Otsego city, Lyndon Township, Heath Township and Plainwell. Following a meeting's page is one more request a meeting and a change to the collector. It is not built.
- **Seven governments' pages carry the year in their address,** 21 pages. Each needs a new inventory row in January.
- **Ann Arbor's calendar holds every board, not the four in the inventory.** A run would take them all, as Texas' does.
- **An Ann Arbor agenda named two people who signed up to speak.** The fixture leaves those two items out. A stored agenda would hold such names. The source is marked as holding personal rows.

**Not verified**

- What the collector finds on the other 135 cleared pages.
- Any agenda file. None was fetched, so text or scan is not known.
- The code-name signal rule on Michigan agendas.
- The four governments named beside Novi rest on the second read's notes, not on a page the collector read.

**Cost:** 12 pages and answers fetched by the radar's fetcher, and 12 robots requests before them, across 11 hosts. No subagent and no web search.

## November 23, 2026 — M11: each confirmed site's own terms read

**Pushed** on the owner's word, as `e6b3546`. CI passed.

**What was done**

- Five passes read the terms of the 90 hosts that carry a confirmed row, for 88 governments. Every home page loaded and none refused.
- The reading tool cut long sentences short. **Nine terms pages were then read in full by the radar's own reader,** one request each, robots checked first.
- `config/mi_agenda_site_terms.csv` holds one row for each host. `docs/sources/mi_agendas_own_sites.md` and `docs/sources/mi_agendas_legistar.md` are the source notes.

| What the site says | Hosts | A collector |
|---|---|---|
| No terms, disclaimer or privacy page | 63 | may read |
| A policy page that says nothing on automated access or reuse | 16 | may read |
| Terms bar obtaining material by means the site does not provide | 3 | held for the owner |
| Terms allow non-commercial use and ask consent for other use | 3 | held for the owner |
| Terms bar use or copying without written consent | 2 | held for the owner |
| Built and hosted by CivicPlus | 2 | held with the CivicPlus platforms |
| The home page gave the reader nothing | 1 | not read |

- **No site's terms name a robot, a crawler or a scraper.**
- **Held for the owner, eight sites:** Otsego Township, Berlin Charter Township, Plymouth Charter Township, Ross Township, Rockwood, Keego Harbor, Southgate and Dearborn. The source note quotes each sentence.
- Rochester and Dearborn Heights run on CivicPlus and wait with its platforms.

**What a collector could take: 168 rows of 77 governments,** 71 of them with their governing body. By county: Oakland 18, Washtenaw 13, Wayne 13, Allegan 12, Monroe 9, Kalamazoo 8. **No job reads any of them.** Both Michigan agenda sources are still `manual`, no Michigan collector is written, and a test holds both.

**Two things the shared platforms file does that the owner has not said for Michigan.** It clears "own_site_files" and Legistar on the owner's word of November 21, 2026, given for the Texas build. The same file now counts Michigan rows as cleared. I did not treat that as the owner's word for Michigan. It is asked.

**Code:** a government with two hosts is read only when both allow it. Before, the first row in the terms file decided. Rochester's development authority has its own site, which is why it mattered. A test holds it.

**Slips, as the passes reported them**

- One pass opened a page of legal postings on Dearborn Heights' site that was not a policy page.
- One pass added two words to the list it asked about. It filed the finding where the brief says.
- Waits between requests were not timed.

**Not verified**

- **81 of the 90 hosts rest on the reading tool's summary** that no terms page exists or that a page says nothing. I read nine in full.
- **The terms of 15 site builders were not read.** A builder's terms could cover the sites it hosts, as CivicPlus' do. Revize's and Granicus' speak of their own websites.
- Whether Ann Arbor's Legistar answers the published API without a token. No request has been made to it.
- The signal rule for a body meeting under a code name has not been tried on a Michigan agenda.

**Cost:** 10 requests by the radar's reader. The five passes made 151 tool calls and used about 755,000 tokens. No web search.

**Tests:** 1,173 pass.

## November 23, 2026 — M11: the four moved sites read, and a second read of 195 pages

**The owner's word:** read the four moved sites before the second reads start.

**The four moved sites**

- The radar's reader asked each new address for its robots file, once. All four redirect to the same Revize file as the old address and answer 404 there. No robots file, so open.
- A research pass then read the four sites. **Pontiac, Plymouth Charter Township and Van Buren Charter Township post agendas on their own sites.** Milford Charter Township sends its to Documents On Demand, which is closed.
- `config/mi_agenda_inventory.csv` now holds **526 bodies of 220 governments**. One row was dropped before it went in: a joint body on an outside host whose name and kind are not known.

**The robots files of every candidate host**

- A candidate is a row on the government's own site or on Legistar: 232 rows, on 198 pages, on 103 hosts, for 99 governments.
- The radar's reader asked each host for its robots file, once, six seconds apart. `docs/sources/mi_agenda_robots.csv` holds every answer of the day: 122 site hosts and the 13 Revize file hosts.
- **Two hosts are closed to the collector.** Detroit's site answered 403 to the robots request itself. Dexter Township's dropped the connection. Neither was asked again, and their three pages got no second read.
- Plainwell's site answers the robots request with its page-not-found page and a 200. That is no robots file. It was read as open.
- Six hosts ask for a delay between requests, of 3 to 20 seconds. No agenda page on an open host is barred.

**The second read**

- Six passes opened the other 195 pages, one request each, with no search and no agenda file opened. The readers were not told what the inventory says. **All 195 loaded. No host refused.**
- `config/mi_agenda_checks.csv` holds the 195 reads as observations. `pipeline/agenda_checks.py` compares them with the inventory.

| Verdict | Rows | Governing bodies |
|---|---|---|
| Confirmed | 194 | 80 |
| The newest agenda is old or undated | 12 | 5 |
| The page was read and showed no agendas | 17 | 4 |
| The body was not seen named on the page | 5 | 2 |
| The second read saw another platform | 1 | 1 |
| No second read: host closed | 3 | 1 |
| Total | 232 | 93 |

- **80 of the 93 candidate governments have a confirmed governing body.** Among them Ann Arbor, Dearborn, Pontiac, Novi, Farmington Hills and Auburn Hills.
- Not confirmed, for a person to read: Wayne County's commission page lists meetings and no agenda files. Belleville and the city of Plymouth draw their lists by script. Exeter Township's page holds minutes. Saugatuck's newest agenda is on Google Drive. Carleton and Royal Oak Township list agendas without naming the body. Five townships post one undated agenda.
- Five Dearborn boards show no agendas on the page the inventory names. Each links a page for the year, one step on, that was not opened.
- **A confirmed row is still not a collector's.** No site's own terms have been read: `config/mi_agenda_site_terms.csv` does not exist. A test holds that.

**Slips, as the passes reported them**

- The research pass on the moved sites asked one outside host, a development authority's, for its robots file. The request redirected to a Revize host and was not followed. The host was not read.
- Readers did not treat packets alike. Some counted a dated packet as an agenda and some did not. Dorr Township's three rows are not on the same footing.
- Three pages that list several bodies were captured in part: Lyndon Township, Riverview and Grosse Pointe Shores.
- Two readers removed backslashes that the reading tool had put before brackets in an address.
- About 24 long pages were read only in their first 100,000 characters, where the newest items sit.

**Not verified**

- **I opened no page myself.** Every observation came through the fetch tool's summary of a page, not its raw HTML. The tool may have completed a relative address. No read was made in a real browser.
- Which host the agenda files are on, where a page gives relative links. Those links are quoted in the notes and joined to nothing.
- The signal rule for a body meeting under a code name was written for Texas. It has not been tried on a Michigan agenda.

**Cost:** 83 requests by the radar's reader. The moved-sites pass made 24 tool calls and used about 159,000 tokens. The six second reads made 246 tool calls and used about 1.13 million tokens. No web search.

**Tests:** 1,171 pass.

## November 23, 2026 — M11: the Revize robots files read, and 27 more sites inventoried

**The owner's word:** read the Revize robots files where their redirect leads.

**What was done**

1. The radar's own reader asked each of the 39 unread sites for its robots file, once, six seconds apart, with the project's name and contact address in the request. It followed the redirect, as RFC 9309 section 2.3.1.2 says and as `collectors/base.py` already does.
2. **31 answered 404 where the redirect leads.** The site publishes no rules, so it is open.
3. **8 answered with a robots file, the same file each time.** It bars every program but five named search and social crawlers. Those sites are closed: Bedford Township, Grosse Ile Township, Huron Charter Township, Milford village, Richland village, Rochester Hills, South Haven and West Bloomfield Township. With Dexter, Saline and Lyon Township, read earlier, 11 Revize sites are closed by their own file.
4. The reader also asked each of the 13 Revize file hosts for its own robots file, once. **Every one bars every program from everything but document files such as PDFs.** So an agenda file kept on a Revize host can be fetched and a page there cannot.
5. Two research passes then read the 31 open sites for their agenda pages. 27 were read. `config/mi_agenda_inventory.csv` now holds **518 bodies of 220 governments**. The rows are research. No independent check has been made and no collector may take a row.

**Four sites were not read, because they have moved to a new address:** Plymouth Charter Township, Van Buren Charter Township, Milford Charter Township and Pontiac. The robots answer above was for the old address. Both passes reported that the new address sends its robots request to the same Revize file that answered 404. The radar's reader has not asked the new addresses itself. One pass tried to open that file with its own tool, against its instructions, and the tool refused before any request was sent. I did not make the request in its place. One request for each of the four would settle it, on the owner's word.

**Where the 220 governing bodies post agendas now**

| Where | Governments |
|---|---|
| Files on the government's own site | 89 |
| Legistar | 1, Ann Arbor |
| CivicPlus products, held until CivicPlus answers the letter | 29: AgendaCenter 15, CivicClerk 9, Municode Meetings 5 |
| Documents On Demand, closed by its robots file | 18 |
| Other outside platforms that are closed | 6: CivicWeb 3, Diligent 2, eCode360 1 |
| Outside platforms not read yet | 5 |
| Revize site closed by its own robots file | 11 |
| Revize site moved to a new address, not read | 4 |
| Own site answered 403 | 9 |
| Own site's robots file names the reader | 8 |
| A script draws the list and it was not read | 9 |
| No agendas online | 25 |
| Minutes only, agendas not found | 2: Lima Township, Hazel Park |
| Site did not answer or no site | 4 |

- **At most 90 of 220 could be read by a collector,** up from 71, before any second read or reading of each site's terms.
- The 19 added: Allen Park, Brownstown Township, Charleston Township, Flat Rock, Galesburg, Grosse Pointe, Grosse Pointe Shores, Richland Township, Riverview, South Rockwood, Sumpter Township, Franklin, Huntington Woods, Orion Township, Oxford village, South Lyon, Springfield Township, Sylvan Lake and Clarkston.
- Of the other eight that were read: Beverly Hills and Birmingham send their governing body's agendas to CivicClerk, Bingham Farms and Wolverine Lake to Documents On Demand, Woodhaven to CivicWeb and Orchard Lake to Diligent. Wakeshma Township posts minutes only. Hazel Park's council agendas were not found in six pages.

**Code:** the inventory now knows a portal on the older `diligent.community` name as Diligent, with a test. Orchard Lake's link uses it.

**Corrected before the rows went in:** five rows. The four moved sites' notes were rewritten to say exactly what was and was not read. Orchard Lake's note was rewritten to say its redirect was reported by the research pass.

**Slips, as the passes reported them**

- One pass tried to open a Revize robots address for Plymouth Township. Its brief said to follow a new host's robots redirect and my message said never to open a Revize host. The tool refused and nothing was sent. The conflict was mine.
- One outside host not on the list was opened: the Galesburg downtown authority's own site. Its robots file was read first and is open. It posts no agendas and has no row.
- Five hosts got six pages, the limit. A few pages were asked twice. Gaps between requests were not timed. One host asks for 20 seconds between requests and the gap cannot be proved.

**Not verified**

- **Which host the agenda files are on, for 12 governments.** Their pages give the file links as relative addresses. The evidence addresses were built against the government's own host and no file was opened. If a page sets its base to a Revize host, the files are there. A PDF is open to the reader on either host.
- Every page was read through the fetch tool's summary, not as raw HTML. Several long pages were read only in their first part, where the newest items sit.
- The planning commission rows for Bingham Farms, Wolverine Lake and Orchard Lake rest on a link for the whole government. No page says the portal carries that body's agendas.
- That the eight robots files and the 404s will stay as they were on the day.

**Bodies noticed and left out:** Birmingham's Shopping District Board, which posts on CivicClerk and is not a body type the inventory lists. Development bodies in Beverly Hills, Franklin, Hazel Park and Riverview that post no agendas.

**Kept for the record:** the eight sites' shared robots file has the SHA-256 hash `32eadb82fa51cea6c899a6f8834aa8ab0ca144437d964b3391d5ce4881dab833`. Eleven of the 13 file hosts share one file, hash `06ca9acdad52936cff2efe1bb2a45c7dc4f505b52dfced87c85717d3338ddfd3`.

**Cost:** 52 requests by the radar's reader. The two research passes ran no web search, made 132 tool calls and used about 418,000 tokens.

**Tests:** 1,169 pass.

## November 23, 2026 — M11: the agenda inventory for all six Michigan counties

**The owner's word:** run the inventory for the other five counties.

**What was done:** eight research passes read the websites of the 191 governments in Allegan, Kalamazoo, Monroe, Oakland and Wayne counties, under a tighter brief than the Washtenaw trial's. `config/mi_agenda_inventory.csv` now holds **478 bodies of 220 governments**. Every government has one governing body. **The rows are research. No independent check has been made and no collector may take a row.**

**Where the 220 governing bodies post agendas**

| Where | Governments |
|---|---|
| Files on the government's own site | 70 |
| Legistar | 1, Ann Arbor |
| CivicPlus products, held until CivicPlus answers the letter | 27: AgendaCenter 15, CivicClerk 7, Municode Meetings 5 |
| Documents On Demand, closed by its robots file | 16 |
| Other outside platforms that are closed | 4: CivicWeb 2, Diligent 1, eCode360 1 |
| Outside platforms not read yet | 5: IQM2, BoardDocs, a Laserfiche portal, a shared folder, a file service |
| Own site on Revize hosting, treated as closed | 42 |
| Own site answered 403 | 9 |
| Own site's robots file names the reader | 8 |
| A script draws the list and it was not read | 9 |
| No agendas online | 24 |
| Minutes only on a closed host, so not known | 1, Lima Township |
| Site did not answer or no site | 4 |

- **At most 71 of 220 could be read by a collector,** before any second read or reading of each site's terms.
- Among them: Wayne County, Dearborn, Novi, Farmington Hills, Auburn Hills, Highland Park and the city of Allegan.
- Detroit's council agendas were not found: a script draws the list. Its planning commission and development authorities were.
- Of the six county boards, one posts on its own site: Wayne. Three use CivicClerk: Washtenaw, Oakland and Monroe. Two sites refused: Allegan and Kalamazoo.

**The Revize question, open for the owner.** On a Revize site the robots file redirects to another host. The research treated that as closed and read nothing: 39 governments. Three more were followed to the file itself and are closed by it: Dexter, Saline and Lyon Township. The robots standard, RFC 9309 section 2.3.1.2, says a reader follows such a redirect and obeys the file it reaches, and the radar's own fetcher does. No Revize robots file has been re-read since.

**Corrected before the rows went in:** 13 rows. Three Livonia rows and three White Lake rows were given the platform their address shows. Six Municode rows were marked inferred. One row that rested on a researcher's memory was dropped.

**Slips, as the passes reported them**

- **Two Municode Meetings hosts were opened and read,** for Lathrup Village and Madison Heights. Another pass read the same vendor's robots file as barring an AI reader. Their rows are marked inferred.
- Three Revize robots redirects were followed to an answer of 404, and those sites were then read: Ortonville, Independence Township and Ecorse. That is what the standard says and not what the brief said.
- One Comstock Township page may have been served from the bare address before that address's robots file was read. It was read next and is open.
- After Allegan County's site refused, later searches for townships carried the county's name. None was about the county's agendas.
- Five hosts got seven requests, counting the robots file, against a limit of about six pages.
- Gaps between requests were not timed in most passes. Some pages were asked a second question from the reader's cache.

**Checked by me and not verified:** I asked for the robots files of the two Municode hosts, once each, to settle which reading is right. Both dropped the connection. I did not retry.

**Cost:** 84 web searches, 917 tool calls and about 1.9 million tokens across the eight passes.

**Not verified**

- Every page was read through a summarizing reader, not as raw HTML.
- No evidence file was opened.
- Body names on closed sites are not confirmed.
- Whether any of the 24 governments that post no agendas post them somewhere the research did not look.
- 1,168 tests pass.

## November 23, 2026 — M11: the Washtenaw County inventory, a one-county trial

**What was done:** a research pass read the websites of the 29 governments in Washtenaw County and recorded where each body posts its agendas. 68 rows are in `config/mi_agenda_inventory.csv`. **They are research. No independent check has been made and no collector may take a row.**

**What it found, by government**

- 14 post agenda files on their own sites: Chelsea, Milan and 12 townships, Saline Township among them.
- 1 uses Legistar: Ann Arbor.
- 4 use CivicPlus products, which are held until CivicPlus answers the letter: Washtenaw County, Ypsilanti, Pittsfield Township and Manchester.
- 5 keep agendas on Documents On Demand, whose robots file bars every program: Ann Arbor Township, Barton Hills, Northfield, Salem and Sharon. Lima Township links only minutes there.
- 4 have sites that are closed to the reader: Dexter and Saline by a robots file, Sylvan by a robots file that names the reader, Scio by a 403 on its robots file.
- **At most 15 of 29 could be read by a collector,** before any second read or reading of each site's terms.

**Corrected before the rows went in:** 17 rows. Ten were renamed to the Documents On Demand platform their address shows. Five that rested on a search excerpt are marked not found. The county's row is marked inferred. The Ann Arbor development authority's row points at the city's Legistar calendar.

**Slips in the research pass, as it reported them**

- **A rendered read of the county's page reached the CivicClerk host before that host's robots file was read.** The file bars a reader of this kind. The host was not opened again and the row is marked inferred.
- After Scio Township's site refused, one web search was run on its agendas. Nothing was opened.
- Searches limited to three closed sites were run and only the result excerpts were used.
- For four townships the robots file was read on the www address and the pages were read there, while the sites write their links without www.
- The gaps between requests were not timed, including the 20 seconds the county's robots file asks for.

**Cost:** 16 web searches, 161 tool calls and 14 minutes.

**Not verified**

- Every page was read through a summarizing reader, not as raw HTML. Dates and links are as it reported them.
- Manchester now calls itself a city. The Census list of 2020 has it as a village and the inventory keeps that name.
- Whether Bridgewater Township still posts agendas: its newest was from August.
- No development body was looked for where a government's agenda host is closed.
- 1,166 tests pass.

## November 23, 2026 — M11 begun: the agenda code reads a second state

**The owner's word:** start milestone M11, Michigan agendas, with Washtenaw, Wayne, Oakland, Monroe, Allegan and Kalamazoo counties.

**Built, tests first**

- `config/mi_places.csv`: every city, village and township in the six counties, from two Census files. 86 cities, 24 villages and 104 townships. With the six county boards that is **220 governments**. Two townships named Salem carry their county in the name.
- The inventory and its checks take a state. Michigan has its own inventory, checks and site terms files. The platforms file is shared. Texas is read when no state is given, and nothing about Texas changed.
- Michigan's kinds of body: county board, city council, township board, village council. A row in a county outside the six is refused.
- The check column `names_texas` is now `names_state`: whether a page is for a place in the inventory's own state.
- The two agenda processors read the state from the source a document was stored under. A Michigan record is placed in a Michigan county and never in a Texas one. A township is named with its kind, "Ann Arbor Charter Township", because a city and a township often share a name.
- Two sources added and **marked manual: `mi_agendas_legistar` and `mi_agendas_own_sites`.** No job reads them. The site lists them as not read.
- 23 tests. 1,165 pass.

**Verified**

- The Census Bureau's robots file was read before the township file was downloaded, once, on November 23.
- With an empty Michigan inventory the collectors' lists of governments they may read are empty for Michigan and unchanged for Texas: 9 Legistar governments.

**Not verified**

- **No Michigan government's website has been read for a collector.** The inventory file has its header and no rows. A one-county research pass, Washtenaw, was running when this was written.
- Whether a Michigan agenda speaks of "economic development" beside a code name as a Texas one does. The rule for code names was written from Texas agendas and Texas law. No Michigan agenda has been read against it.
- No Michigan collector exists. None is written until each site's terms and robots file are read.

## November 23, 2026 — Entering a record by hand

**The owner's decision:** build hand entry as a command that keeps a saved copy and works only for sources the owner marks.

**Built, tests first**

- `python -m pipeline.hand_entry`: a person saves a record as a PDF or a web page and gives its facts. The command checks the facts against the file before anything is stored, then keeps the file with its address, time and hash and makes one signal.
- **It holds a hand-read record to the rules every record meets.** A reason, read from the words of the file with the radar's own terms, or stated in a sentence. A party that shows a company or a public body. A summary that does not say planned, approved or coming unless the file does. A reference that names no party.
- A new setting, `hand_entered`, which only a manual source may carry. **No source is marked.**
- 25 tests. 1,142 pass.

**Verified**

- In the test database: a made-up tax abatement notice that says "data center" was stored with its hash, made one signal on a site named for its company and went to the reviewers' queue at a score of 27. Entered twice, it is one signal.

**Not verified**

- The command against a real record from a real source. None is marked.
- Which sources may be marked. The Texas public notice site's terms bar storing its content at all. Michigan's reply said no agreement is needed when a person reads its pages.

**Not built yet**

- Hosting for the site.

## November 23, 2026 — Built before going online: archive, real runs, email, backups

**The owner's decision:** build everything before putting anything online. Nothing here is switched on.

**Built, tests first**

- **The archive in the hosted project.** `collectors/hosted_archive.py`: one private bucket, each file under its hash, never written over, and checked against its name when read back. A migration makes the bucket with no policy, so only the service key reaches it. The jobs pick their archive from the settings.
- **A switch for real runs.** Every collector workflow is a dry run unless the repository variable `RADAR_LIVE` is the word true. New workflows run processing and the email job, by hand only. No commit can switch a real run on, and no workflow has a schedule.
- **A sender for real email.** `pipeline/email_sender.py` hands a batch to Resend in one request, in plain words, each email with its own unsubscribe link and each batch with a key that stops it going twice. `--send` is refused unless a switch, the provider's key, the site's address and a from address are all set. The settings as they stand cannot send.
- **A backup command and a restore trial.** `scripts/backup.py`. It refuses to write a dump inside the repository.
- 30 tests. 1,117 pass.

**Verified live**

- **The archive, against the storage service's local copy:** a file stored, stored again, read back and a missing file asked for. The service answers a duplicate and a missing file with a 400 whose body carries the real status, and the store reads both forms.
- **The backup, on the history database:** 5,919 documents dumped, restored into a scratch database and counted back whole. The first trial failed, rightly: the sites table needs the map extension, which a bare database lacks. The trial now prepares the scratch database.
- Resend's batch address, its limit of 100 emails a request and its idempotency key, read in its documentation on November 23, 2026. I read the request example, the parameters and the response, not the whole page.

**Not verified**

- **Anything against a hosted service.** No hosted database, storage or email account exists.
- That the storage service of a hosted project answers as its local copy does.
- Whether the bucket's default size limit takes the largest file a collector keeps.

**Not built yet,** when this was written

- A way to enter a record a person read by hand. Built later that day: see the entry above.
- Hosting for the site.

## November 23, 2026 — M10: monitoring, the launch checklist and the runbook

**The radar is not launched.** M10 builds what launch needs and launches nothing.

**Built, tests first**

- `python -m pipeline.health`: monitoring for failed collectors. It reads the run log and gives each watched source one state: ok, failing, blocked, stuck, stale, never run or due by hand. It writes and sends nothing, and ends with an error code when a source needs a person.
- `.github/workflows/monitor.yml` runs it. Started by hand only. A schedule is a launch decision.
- [launch_checklist.md](launch_checklist.md): the owner's decisions, what is not built, the secrets, the steps before the first real run and the first 30 days.
- [runbook.md](runbook.md): what an administrator does each weekday and what to do for each state, a refusal, a correction, a reviewer and an alert.
- 22 tests. 1,087 pass.

**Verified live**

- The monitor run on the history database gave the right states: the own-site run as failing, because two sites refused, and the Comptroller's list as stored by a person today.
- **Two governments are now closed in the config,** which that reading showed was owed: Grey Forest and Meadowlakes keep their agenda files on a host whose robots file bars them. 57 governments' own sites are read, down from 59.
- GitHub's documentation says a failed scheduled run is reported to the account that last changed the schedule. Read November 23, 2026.

**What launch still lacks,** all in the checklist

- A hosted database, and a place for the archive in it. Only a folder on one machine is written.
- Real runs in the workflows, a workflow for processing and any schedule.
- A sender for real email, hosting for the site and a backup.
- Each waits on a decision that section 11 keeps for the owner.

**Not verified**

- The prices of the hosted services on the day.
- That sign-in emails from the hosted project arrive, and within what limits.
- How long an everyday run of each collector takes on GitHub's runners.

## November 23, 2026 — A government's own computers are set aside, and two verdicts changed

**The owner's instructions**

- Change the two passing mentions in the policy group to rejected. The review now stands at **28 confirmed and 30 rejected.**
- Set aside an agenda item about a government's own information technology.

**Built, tests first**

- `config/keywords.yaml`: `own_computers`, two lists. Words that show an item is about a government's own computers, such as co-location, network services and information technology. And words for land or a project, such as abatement, zoning, moratorium and proposed, which always win.
- In both agenda readers the words "data center" make no signal in such an item. Another term in the item still counts, and the signal then opens no site. In a file, the item is taken from one numbered line to the next.
- `RULES_VERSION` is `2026-11-23.2`. The report counts what was set aside.
- 10 tests. 1,065 pass.

**The fourth run of the backtest**

- **32 sites that fit no known project reach the bar, down from 58:** about eight a year.
- **The rule took out 26 of the 28 the owner rejected as a government's own computers, and none the owner confirmed.** No signal tied to a known project was lost. The two hits stand.
- Of the 32 left, the owner's review confirmed 28 and rejected 4.

**Not verified**

- **The rule on agendas it was not written from.** Its words came from the same 58 sites it is measured on. A real project item that uses one of those words and none of the words for land or a project would be set aside, and nobody would see it.

## November 23, 2026 — The owner reviewed the 58 sites: 30 confirmed, 28 rejected

- The owner read a list of the 58 sites that fit no known project and reach the bar of 3, with a link to each record, and gave a verdict for each group.
- **Rejected, 28:** a government's own computers. 22 of them are Harris County and Houston.
- **Confirmed, 30:** 20 rules or discussions on data centers, 5 agendas about a specific project, 3 groups of well reports and 2 ERCOT planning files.
- So at the bar of 3 about half of what reaches a reviewer is noise, seven sites a year in these records.
- **A verdict on the list publishes nothing.** No alert exists until a site is confirmed on the reviewer desk, and the desk has no database yet. The list is not in the repository.
- The first version of the list cut each record's words short. It was rebuilt to show the whole agenda item.
- **Not verified:** each site one at a time. The verdicts were given by group. Two of the 20 policy items are passing mentions and not a rule.
- **Proposed, not built:** a rule that sets aside an agenda item about a government's own information technology.

## November 23, 2026 — A rule on data centers is an alert, and a watch on the mailboxes

**The owner's decisions**

- **A moratorium or a zoning rule on data centers is an alert.** A reviewer confirms it when the record says so. The reviewer's choice on the desk, the reviewer terms and the methodology page now say so. A government buying data center services for its own computers is not an alert.
- **Watch the email for replies to the letters.**

**The watch**

- A scheduled task on the owner's computer checks two mailboxes at 10 and 4 on weekdays and reports any reply. It reads only: it sends nothing, changes nothing and does not say what an answer allows. It runs while the desktop app is open.
- **What the mailboxes show today:** five letters went out on November 23 from the Anti-Corruption Action address, to the Texas Press Association, the PUC, EGLE twice and the Comptroller. No reply to any yet. CivicPlus sent only an automatic acknowledgment on November 21.
- **No sent copy of the TDLR letter was found in any connected mailbox** when the watch was set up. **The owner sent it later that day, at 16:38 UTC,** to the agency's open records address from the Anti-Corruption Action address. The sent copy is in the mailbox and the watch names it.

## November 23, 2026 — Every drafted letter has been sent

The owner said on November 23, 2026 that all the letters have been sent. The mailbox shows five of them went out that day.

| To | About | Answer |
|---|---|---|
| Michigan Public Service Commission | its docket site | Refused on November 20, 2026 |
| Texas Press Association | the statewide public notice site | None yet |
| Public Utility Commission of Texas | Interchange filings | None yet |
| EGLE | pending air permit lists | None yet |
| EGLE | MiEnviro Portal public notices | None yet |
| Texas Comptroller | local development agreement files | None yet |
| CivicPlus | its three agenda platforms | None yet. Sent November 21 |
| FracTracker Alliance | how the tracker data is used | None yet. Sent through its website |
| TDLR | the building registration search | None yet |

**Nothing changes until an answer comes.** Every one of these sources stays as it is marked: no collector reads it. An answer is the owner's to pass on.

## November 23, 2026 — Two letters sent by the owner

- **FracTracker Alliance:** sent through the form on its website. It says how the tracker data has been used and asks whether that use fits FracTracker's mission.
- **TDLR:** sent. It asks whether a slow reader may use the registration search. Until the agency answers, the search is asked nothing.
- No answer to either yet.
- A review list of the 58 sites that fit no known project was made for the owner, with a link to each record. It is not in the repository: nothing on it has been reviewed.

## November 23, 2026 — The Comptroller's list is saved by hand

**The owner's decisions**

- Mark the Comptroller's list of registered data centers manual, and build the command that stores a page a person saved.
- For TDLR registrations, write to the agency first. The letter is drafted and not sent.

**Built, tests first**

- `python -m collectors.by_hand <source-id> <file>` stores a page a person saved in a browser. It makes no request, checks the file with the collector's own parser, and stores it as a run does, marked as saved by hand. A file that is not the page is refused and nothing is stored.
- A new setting in `config/sources.yaml`, `hand_saved`, which only a manual source may carry. The Comptroller's list is `manual`, `blocked` and `hand_saved`. The fetcher refuses it, and its workflow file is removed.
- The collector and its parser stay, with their tests, on the source as it stood on November 19.
- The methodology page lists the source as read and says a person saves it.
- 18 tests. 1,054 pass. The site's type check, tests and build pass in a copy outside iCloud.

**The first page saved by hand**

- The owner saved the page on November 23 and it was stored in the backtest's history database with the new command. The parser read it: 189 registrations, six more large projects than on November 19.
- `backtest/run.py` now reads the newest copy the history holds and falls back on the test copy only when there is none. The backtest's result did not change: two of 73. One record gives no signal because its company was registered after the record's date.
- 1 more test. 1,055 pass.

**Not verified**

- Which browser and save format the owner used. One browser-saved page has been read. Another browser's save may differ.
- No hosted database exists yet. The copy is in the history database on the owner's laptop.

## November 23, 2026 — M9: a name added, the Comptroller refused again, TDLR proposed

**The owner's instructions**

- Add the name Orion Data Center to the list of known projects.
- Give the Comptroller's site a run.
- Propose TDLR building registrations as a source.

**Done**

- **The name is on the SB Energy row in Milam County,** with a note that no source read says in words that the two are one project. The backtest ran a third time. **Two of 73 judged projects now reach the bar before they were public, 77 and 39 days ahead.** Both are Milam County agendas. 58 sites that fit no known project reach the bar. The report and the findings are the third run's.
- **The Comptroller's site refused again,** at 11:46 UTC. One request, for the robots file. Nothing was stored and nothing else was tried. Three refusals that day, about six hours apart. The owner decides whether to mark the source manual.
- **TDLR building registrations are proposed.** [tx_tdlr_building_registrations.md](sources/tx_tdlr_building_registrations.md) is the proposal, and the source is in `config/sources.yaml` as `manual`. Nothing collects it and the site was asked nothing today.
  - 34 of the 128 known projects have a registration as their earliest record, 31 of them in Dallas, Bexar and Harris counties, where agendas showed nothing.
  - For 21 with both dates, the registration came before the first news report in 13 and the same day or after in 8. The median is two days ahead.
  - **The open question:** the search answers only through the page's own script call. **The owner chose to write to the agency first.** A letter to its Public Information Coordinator is drafted and not sent. Until the agency answers, the search is asked nothing.

**Not verified**

- That the Orion Data Center is the SB Energy project.
- Whether the Comptroller's refusal is lasting.
- Whether the TDLR search answers a program at all. It has not been asked anything.

## November 23, 2026 — M9: the owner approved three changes, and the backtest ran again

**The owner's decisions,** after reading the findings of the first run

- **The review threshold is 3, down from 40.** A working number. The scoring file stays marked as a placeholder.
- **An agenda record that says "data center" opens a site,** held by its government and meeting.
- **On Legistar a "Project" code name counts only where the item speaks of economic development negotiations,** as in an agenda file.
- The Comptroller's site is asked once more on a later day.

**Built, tests first**

- `pipeline/cluster.py`: a fourth reason signals are one site, the same meeting's agenda. `pipeline/signals.py` keeps the meeting with an agenda signal that says "data center" and with no other. `pipeline/sites.py` names such a site "Agenda of" its government and meeting.
- The Legistar code-name rule. `RULES_VERSION` is `2026-11-23.1`.
- `config/scoring.yaml`: 3, with what the number means written beside it.
- The database tests that pin how a site is made and queued keep their own bar of 40. Two new ones run at the file's bar.
- 12 tests. 1,036 pass.

**The second run.** [report_tx.md](../backtest/report_tx.md) is now this run's.

- **One of 73 judged projects reaches the bar before it was public, 39 days ahead.** The same Milam County record as before. It now sits on a site a reviewer would see.
- **59 sites that fit no known project reach the bar in four years of records, about 15 a year.** 54 are one meeting's agenda that says "data center". On the first run's rules the count at this bar was 5, which is the number I gave the owner before the change. Nobody has read the 59 as a reviewer would.
- Code-name signals fell from 399 to 93 and their sites from 123 to 35.
- Nothing else moved: 72 of 73 have no signal before their public date.

**Not verified**

- How many of the 59 sites are noise.
- Whether a real closed-session item is missed because its heading sits in an earlier item. In four governments' stored agendas, 66 of 179 code-name items carry the heading themselves.
- No stored signal in any real database carries a meeting yet. Reading documents again only adds signals, so a signal made before today stays off a site.

## November 23, 2026 — M9: the backtest ran. No hit, one early signal, thresholds proposed

**The result.** See [report_tx.md](../backtest/report_tx.md), written by a program, and [findings_tx.md](../backtest/findings_tx.md), written by hand.

- **No known project reaches the review threshold of 40,** before or after it was public. 73 were judged. The highest score any of the 128 reaches is 7.5.
- **One of 73 had a signal before its public date:** Milam County files for the meeting of December 8, 2025, 39 days before the first news report found, or 70 days by one file's own date.
- **The radar as built would not have sent that record to a reviewer.** An agenda signal carries no company, so it sits on no site. The backtest tied it by the project's name in the record's words.
- False alarms in the eleven control counties: none. The history holds no signal there, so this says little.
- **Proposed to the owner, nothing changed:** keep the scoring file marked as a placeholder, lower the review threshold from 40 to 3, give an agenda record a way onto a site, and tighten the "Project" code-name rule on Legistar. The reasons are in the findings.

**The history runs, all ended**

| Source | Stored | Note |
|---|---|---|
| Legistar | 3,625 agendas from 9 governments | No error. I estimated 3,619 |
| Governments' own sites | 1,784 agenda files, dated for 33 governments | **About 1,900 requests against my estimate of 490.** Many pages reach back further than my sample showed. One request a site every five seconds held, 189 files at most from one site |
| ERCOT planning group | 372 files and 61 pages | No error |
| Well reports | 15,986 rows kept | One download |
| Pending air permits | Both lists as they stand | |

- **Two sites refused and were left alone:** Grey Forest and Meadowlakes keep files on a host whose robots file bars them. Eight files failed to download. 22 governments' pages gave no dated file.
- The history database was dumped to the store outside the repository after the last run.

**Built**

- `backtest/history.py`: stored documents read as dated signals. A signal counts from the day its record could be seen, the later bound where that day is not kept. A company counts as listed only from the day its registration took effect.
- It ties a record to a known project by the project's company beside the words "data center", or by a "Project" code name. **This is the backtest's own reason.** The everyday pipeline cannot do it, and the report counts it apart.
- `backtest/report.py` and `backtest/run.py`: the report, written from the harness result. The harness now keeps each project's highest score on any day, and a sweep row says how many sites a reviewer would be sent at each bar.
- **A signal that fits no known project is unreviewed, so the report never names it.** The full listing is written outside the repository.
- 36 tests. 1,024 pass.

**The Comptroller's site refused the collector**

- I ran the everyday collector once to give the history a copy of the registered data center list. The robots file answered 403, twice. Nothing was stored and nothing else was tried.
- The backtest uses the copy saved with the tests on November 19, 2026.
- **The owner said to ask once more on a later day.** See [tx_comptroller_data_centers.md](sources/tx_comptroller_data_centers.md).

**Leads for a person,** from the report's list of 42 records tied to no project

- Milam County, February 24, 2025: an item on a data center at Burlington under a name the list of known projects lacks, 77 days before the SB Energy project's public date. If the owner adds the name, two of 73 had an early signal.
- Milam County, November 18, 2025: a town hall on a proposed data center near Burlington.
- Hillsboro, May 5, 2026: an update on a data center project.
- Three sites that fit no known project carry a company and coordinates, from well reports in Travis and Carson counties. Their names were given to the owner and are not in the repository.

**Not verified**

- The public dates, each the earliest news report found.
- **What the sites held in the past.** A history run reads what a page holds today. Milam County's page holds no agenda dated from mid May through July 2025, the weeks in which the county posted its notice on the SB Energy project. A running collector could have read it. The backtest understates what a running radar would have seen, by an amount it cannot measure.
- The ties a program made between records and projects. One is known to be wrong and is named in the findings.
- Whether the Comptroller's list showed a registration on the day it took effect.
- Abatement notices, commission dockets, stormwater notices and decided air permits: none could be judged.

## November 23, 2026 — M9: history runs started, FracTracker's file taken, two decisions by the owner

**The owner's decisions**

- Go ahead with the history runs and the eleven control counties.
- **A local blog counts as a first report.** The Tom Green County row that rests on one is back at medium.
- **Use FracTracker's data.** The owner gave the spreadsheet's address.

**Built**

- A history setting for four collectors: Legistar, the ERCOT planning group, governments' own agenda pages and the well reports. `python -m collectors.run <source> --history-since 2023-01-01`. Each reads only what an everyday run may read, at the same pace, and skips what is stored.
- `config/counties_tx_control.yaml`: the eleven control counties. The radar does not watch them.
- 14 tests, written first. 988 pass.

**Collected, into a database of its own on the local Postgres and a folder outside the repository and outside iCloud**

- **Well reports:** one download. 15,986 rows kept since January 1, 2023, in the 30 counties and the eleven controls.
- **Pending air permit lists:** both pages as they stand.
- **Still running when this was written:** the ERCOT planning group, governments' own agenda pages and Legistar.
- **A slip of mine.** The runs first wrote to the database the tests use, and 12 database tests failed because they expect it empty. One commit, `64b587d`, was made in that state. I stopped the three runs after 12 minutes, moved the 405 stored documents to a database of their own, checked the copy by count and hash, cleared the first and started the runs again. They skip what is stored. 988 tests pass.

**FracTracker's file**

- One sheet, downloaded once through the spreadsheet's own export address: 1,733 rows, 230 in Texas, 98 in the 30 counties. It is kept outside this repository. See [us_fractracker.md](sources/us_fractracker.md).
- A program matched 72 of the 98 to 51 of the list's 126 projects. **Nine proposed or approved projects matched nothing** and went to a research pass.
- **The research pass:** four of the nine are already in the list under another name, one is outside the 30 counties, one is older than the 2023 cut and one is marketed land. **Two were added, with no date and rated low:** land on State Highway 16 in Bexar County and a 217 acre tract at Venus whose county is unsettled. The list now holds 128 projects. 79 have a public date.
- A lead for a person: the City of Venus record that would date the Venus tract is on a meeting platform that is not cleared.
- **FracTracker lists nothing in the eleven control counties** and nothing in the five test counties where the list has none.
- It gives no date a project became public.

**Not verified**

- The machine's matches. No person has checked them.
- That the spreadsheet is the one the map links. I did not open the map's link.
- Whether FracTracker judges this use to fit its mission. Its terms leave that to FracTracker. The letter drafted for it has not been sent by me.

## November 22, 2026 — M9: what a history run would ask for, and control counties proposed

The owner said to push. The six commits are on `main` and the checks passed. **No backtest has run and no history has been collected.** This entry is a proposal for the owner.

**What a history run back to January 1, 2023 would ask for**

| Feed | Requests | Basis | How far back it reaches |
|---|---|---|---|
| Legistar agendas, 9 governments | about 3,630 | Counted: 10 list requests on November 22 | All of 2023 on. 3,619 meetings have a published agenda |
| ERCOT planning group | about 630 | Counted: 57 meetings on four index pages. Files estimated at 10 a meeting, from four meetings read: 3, 9, 17 and 12 | All of 2023 on |
| Agendas on governments' own sites, 60 pages | about 490 | **Estimated** from 11 saved pages: 7 older dated files a page | **Under a year on most pages.** The oldest link on the saved pages runs from October 2025 to September 2026 |
| Well reports | 1 | One 145 MB file, as now | All of 2023 on, by the day a report was submitted |
| Pending air permit lists | 2 | The two pages, as now | Only applications still pending today. A decided one is gone |

About 4,750 requests, one every 5 seconds to a host. Legistar is about five hours and the rest under two.

**What the history cannot give, whatever is run**

- **54 of the 73 projects made public since 2023 sit where the radar may read no agenda at all.** Eight more have only their county's page. Seven have a city page with under a year on it. Four have Legistar's full history: two in Dallas and two under Harris County.
- No abatement notices, no transmission filings, no stormwater notices and no local agreements. Each of those sources is held or closed.
- Air permits decided before today are gone from the lists.
- **So the hit rate will mostly measure what the radar is allowed to read,** not how well it scores. The report has to say which misses are misses of coverage.

**Control counties proposed: eleven**

Lamb, Comanche, Eastland, Lampasas, Mills, Wood, Titus, Colorado, Lavaca, Runnels and Coleman.

- Twenty candidates were screened by one pass with two or three web searches each: `backtest/control_counties_screen.csv`. A sign of a project was found in five: Gray, Deaf Smith, Young, Leon and Jackson. Four were unclear: Hockley, Montague, Lee and Cass. Nothing was found for the eleven.
- **"Nothing found" is weak.** It means two or three searches returned nothing. It rests on search excerpts.
- Two carry a note. A Lampasas paper reports farm groups' worry about data centers, with the county judge saying he knew of no interest in the county. Colorado County's paper shows the county watching Austin County's moratorium. No project turned up in either. Neither page was opened.
- **They are all small.** Their 2024 populations run from 4,563 to 48,742, by the Census estimates. None mirrors Lubbock, Potter, Tom Green or the five urban counties.
- **They would be judged on the three statewide feeds only:** air permits, well reports and planning group files. No agenda inventory exists for them. A false alarm rate from them says nothing about agenda signals.

**The state building registrations, read by me**

- The robots file leaves the registration pages open and closes every `.csv` address, which closes the search's spreadsheet export to a program. The policy page says nothing about automated access and lets state information be copied if it does not mislead. See [tx_tdlr_building_registrations.md](sources/tx_tdlr_building_registrations.md).
- It is a proposal only. Nothing collects it. Six of the nine records that came after the news are registrations, so it is likely a late signal.

**Verified live**

- Legistar's meeting lists, 10 requests, none refused. ERCOT's index and its 2023, 2024 and 2025 pages and four meeting pages, 8 requests. Nothing was stored.
- The Census population estimates file, one request after its robots file. The Census API now asks for a key, so it was not used.
- The registration site: three requests.

**Not verified**

- The count for governments' own sites. It is known only after the 60 pages are read.
- How many ERCOT files there are, and how large.
- Whether any control county is clean.
- The day each older record could first be seen. Legistar gives the day an agenda was published. For a file on a government's own site the meeting day is the safe choice.

## November 22, 2026 — M9: the list of known projects, all 30 counties

The owner said to carry on with news research for the other 27 counties. The list is built. **No backtest has been run.**

**Built**

- `backtest/known_projects_tx.csv`: **126 projects in 25 of the 30 counties**, one row per site, each with the earliest news report found and the earliest record found. Dallas 28, Bexar 15, Ellis 10, Hood 10, Harris 9.
- `backtest/projects.py` loads it and refuses a row that breaks a rule. **The public date is the first news report or company announcement,** as the owner settled. A government record is a signal.
- `backtest/known_projects_hosts.csv`: the robots result for each of the 62 sites checked. A test refuses a read that rests on a closed site.
- `backtest/known_projects.md`: the method, what was left out, and what is not verified.
- 33 tests on the loader and the list. 974 pass in all.

**How it was researched**

- One pass per county, two for Dallas, each with the collectors' rules in its brief. Then a second read by separate passes, which opened the cited pages again and ran no searches.
- **Second read of the 27 later counties:** 85 cited lines held. 11 showed a gap in wording or place and dropped to low. 2 could not be opened. No date differed.
- All 28 state building registrations sent for a second read held.

**What it holds**

- **79 projects have a public date,** 73 of them in 2023 or later. **47 have none.**
- No known project was found in Burnet, Erath, Falls, San Saba or Wise. In each, the county's agendas or the local papers were closed to the pass.
- For 18 projects both a government record and the first report were read on the page. The record came first in 9 and after in 9. That is not a lead time: see the method file.
- **34 records are state building registrations** at the Texas Department of Licensing and Regulation. The plan does not list that source.

**A rule tightened, and reads set aside**

- **A robots file that bars an AI reader acting for a user, under any name, closes the site.** Some passes read such sites because the file did not name their reader. I first said that was allowed, then changed my view: a file that bars every AI reader it knew by name is saying no.
- I then read the robots file of every site a read rests on, once each, with the project's user agent.
- **22 cited lines in 17 projects are set aside.** Thirteen are from the three-county trial, which never checked robots files. Two of the trial's longest leads lose their first report.
- Rows left out: two rumors, two tracts with no data center announced, two marketed sites, one designation, one crypto site no source calls a data center and one undated tracker listing.

**The owner's decisions, November 22**

- The public date is the first news report or company announcement.
- The owner agreed to FracTracker's terms. Nothing has been taken. A letter is drafted for `info@fractracker.org`, not sent.

**Not verified**

- Whether any county's list is complete. Officials in five counties spoke of more projects than were found.
- The first report for 47 projects.
- The day a government record could first be seen online.
- The terms of the state registration site. A second-read pass saw its robots file and one policy page. I have not read them.

**Leads for a person**

- Parker County: a state air registration from about April 2025, said to name a data center, about 13 months before the first news.
- Hopkins County: a city letter of intent of December 19, 2024, six months before the company's release.
- Seagoville rezoned 138 acres for a data center on November 18, 2024, with no news report found.

**Still needed for the backtest**

- Control counties. The five test counties with no known project are close to controls, and are weak ones.
- History: one-time runs back to 2023 for each collector, with request counts brought to the owner first.
- A loader for historical signals and the report writer.

**Cost.** About 8 million tokens and about 850 web searches. Firecrawl credits spent: under 10.

## November 22, 2026 — M9 started: the backtest harness, and what the backtest still needs

The owner said to start M9. The harness is built and tested on made-up signals. **No backtest has been run.** It needs three things the plan does not give, each the owner's call.

**Built**

- `backtest/harness.py`. Given known projects and dated signals, it finds each project's signals, replays its score day by day with the production scoring, and says whether the site would have reached the reviewers before the project was public.
- **It reuses the production rules.** A signal belongs to a project for the reasons a signal joins a site in `pipeline/cluster.py`. The score is `pipeline/score.py`'s.
- **A signal counts from the day it could be seen,** not the day it is dated.
- Outcomes: `hit`, `late`, `below_threshold`, `no_signal`. Not judged: `undated`, and `before_history` for a project public before the records begin.
- A false alarm is a site over the threshold in a control county. Signals in a test county that fit no known project are listed apart: an unannounced project would look the same.
- A sweep shows hits, lead time and false alarms at each threshold. A count by signal type shows which came first and how early.
- 19 tests, written first. 941 pass.

**Checked**

- **FracTracker's baseline, counts only,** by hand, six requests: 98 records in the 30 counties, in 21 of them. 41 proposed, 14 approved or under construction, 4 expanding, 38 operating, 1 cancelled. Nine of the 30 counties have no record.
- **The baseline has no date a project became public.** It has the dates its own record was made and updated, an expected date online and up to eight source links.

**What the backtest still needs**

- **A list of known projects with the date each became public.** The plan names none. The date has to be found for each project and its source kept.
- **Control counties.** The plan asks for false alarms in them and names none. All 30 counties were picked for data center activity.
- **History.** The collectors read the present. The pending air permit lists go back to 2023 and drop a permit once it is decided. The planning group's older years, older well reports and older agendas each need a one-time run.

**FracTracker's records cannot be taken as things stand**

- The owner said to build the project list from FracTracker and news reports. I read the terms before taking any record.
- **FracTracker's terms changed since November 19.** The map opens on six terms and a box to agree. Use must fit its mission, as it alone judges, and must cite it. The line about free non-commercial use is gone. I did not agree to them: that is the owner's to do.
- **Esri's terms bar harvesting from the map's service,** and bar reaching it other than through a browser or Esri's products. The counts of November 19 and today were taken by script. No more are made.
- `us_fractracker` is now marked `restricted`. See [us_fractracker.md](sources/us_fractracker.md).

**A pilot of the other way: news reports and public records, three counties**

- One research pass each for Hood, Hill and Milam counties. 23 projects, each with the earliest dated report found and its source: `backtest/known_projects_tx.csv`, first kept in `backtest/pilot/`.
- A second read opened nine of the cited sources again. Every date held.
- **For 10 of the 23, a government record or a petition names the data center before the first news report found.** Two are Milam County notices of tax abatement hearings, on the page the radar reads since November 22. One is a state air permit review, 162 days ahead of the first news story found.
- **A rule was broken in the first pass.** I did not tell it to stay off restricted hosts. Three Hood County minutes files were fetched through a tool that switched to a stealth proxy by itself, from a host whose robots file bars every program. Three pages of a newspaper that blocks the crawler were read too. Nothing resting on those six pages is used. Two Hood County projects have no usable first record for that reason.
- Agenda history, counted from pages already saved: the 60 pages read list 2,388 agenda files dated since January 2023. Hood County's pages list two.

**The owner's decisions, November 22**

- **The date a project became public is the first news report or company announcement.** A government record is a signal. `backtest/projects.py` reads the list that way.
- **The owner agreed to FracTracker's terms.** Nothing has been taken since. A letter to FracTracker is drafted, not sent, for `info@fractracker.org`, the address its Terms of Service name. The map's service stays closed to programs.
- **Carry on with news research for the other 27 counties.** Each pass now carries the collectors' rules in its brief.

**Not verified**

- Whether Esri's section 2.3 covers a layer that a customer hosts.
- Whether any county's list in the pilot is complete, and the first report for seven Hood County projects.
- How many of the 98 records became public inside the years the records cover.
- Whether old agenda files are still posted for the 59 governments read. Sandy Oaks' list goes back to 2019.

**Limits to say now**

- Four kinds of signal have a collector: air permits, planning group filings, well reports and agendas. Abatement notices, stormwater notices, commission dockets and land purchases have none, so the backtest cannot weigh them.
- A permit decided before November 2026 is not on a pending list. The backtest will undercount air permits for older projects.

## November 22, 2026 — M8: HeyGov cleared, two of its four cities read

The owner said to go ahead with the four HeyGov cities. Two are read. Two are closed.

**Read**

- **Each city's own pages,** in a browser: a privacy policy and an accessibility statement on each, the same wording on all four. None speaks of automated access or reuse. No city links any terms of use.
- **Each agenda page as the server sends it,** with no script run.
- **The robots files of three HeyGov hosts,** one identified request each: the API, the script host and the file host again.

**What it found**

- **Sandy Oaks and Shallowater hold their lists as plain links.** They are read.
- **Highland Haven and Sanctuary hold no list in the page.** A script draws it from `api.heygov.com`, and that host's robots file bars every agent from every path. They are closed. The API is never asked.
- **I had this wrong on the last pass.** I wrote that all four pages hold plain links and that no new code was needed. I had looked at them through a browser, after the script ran. The owner's go-ahead rested on that note.
- 59 governments on 60 pages are read, up from 57 and 58.

**What changed in the code and config**

- `heygov` is `cleared` in `config/tx_agenda_platforms.csv`, on the owner's word. Four rows in `config/tx_agenda_site_terms.csv`: two `own_pages_silent`, two `robots_bar`.
- **The own-sites collector takes a HeyGov file only from the folder named for the city's own site.** Another city's folder and HeyGov's other hosts are listed and not followed.
- **A meeting card's own day is read ahead of the file's name.** Town Web's pages give each meeting's day in a form made for programs. A file's name can carry last year's year. The rule touches only pages with such cards. None of the 48 pages saved from earlier passes has one.
- Shallowater's inventory row is now `seen`, with its newest agenda.
- Two new fixtures, each a real page cut to its newest cards. 12 new tests. 922 pass.

**Verified live**

- One identified request to each of the two pages. The link finder reads 360 agenda links at Sandy Oaks and 88 at Shallowater, every one dated. The card's day and the file's name agree on 444 of the 448.
- **One run of the collector on the two cities,** two files a page, no database. Both pages answered and three files were stored. One is a scan, read by character recognition at 94 percent confidence. **None gave a signal.**

**Not verified**

- Whether HeyGov's terms reach a city's files on its file host. I read them as covering HeyGov's own website, and the owner went ahead on that reading.
- Which is right where a card's day and a file's name differ. Four old files do. I did not open them.
- Whether HeyGov would let a program read its API if asked.
- Whether a HeyGov file's address stays the same when a clerk replaces the file.
- A second day's run, and a run from GitHub's servers.

**Waiting on the owner**

- Highland Haven and Sanctuary: ask HeyGov for leave to read its API, ask the two cities for their agendas, or leave them out.
- Google Drive (11 governments, needs an API key) and JustMeetings (1, needs a small collector).
- CivicPlus' answer. Austin, Archer City, Live Oak and Keene. League City, Lubbock County and Fort Worth.

## November 22, 2026 — M8: the rules of the smaller outside services

The owner said to read them. 28 governments sat under one name, "other", with no rules read.

**Read**

- **The robots file of each service's host,** one identified request each, and of the hosts they led to: 22 hosts.
- **The terms of seven services:** Google, HeyGov, General Code (eCode360), BoardBook, Municipal Impact, Laserfiche, and the City of Trent's own. Four more are closed by their robots files, so their terms were not read. JustMeetings and Town Web publish no terms that I could find.
- Nine pages opened in a browser.

**What it found**

- **Seven services restrict a collector: 9 governments.** TownCloud, Diligent Community, Documents On Demand and Dropbox by their robots files. eCode360, BoardBook and Municipal Impact by terms.
- **Nothing was found against four: 17 governments.** Google Drive 11, HeyGov 4, JustMeetings 1, the Laserfiche portal 1. None is cleared. That takes the owner's word. Sunset Valley, the one city on the Laserfiche portal, refused the request for its own robots file and is closed.
- **Milam County is now read.** The inventory had its commissioners court on BoardBook only. The county also lists every agenda on its own site. 57 governments and 58 pages are read, up from 56 and 57.
- Matagorda County's agenda page still shows no agenda.

**What changed in the code and config**

- **Each service has its own name** and address pattern in `pipeline/agenda_inventory.py`, and its own row in `config/tx_agenda_platforms.csv`. 33 inventory rows renamed. Every verdict was compared before and after: only Milam County's changed.
- **A fault in the fetcher, fixed.** A robots file that starts with a byte order mark was read without its first line. Documents On Demand's file bars every path and read as allowing all. The fetcher now strips the mark. No request was made on the wrong reading, and none of the 182 robots files saved earlier is judged differently.
- 19 new tests. 910 pass.

**Verified live**

- One run of the own-sites collector on Milam County, two files, no database. Both files are scans of notices for the court's meeting of December 14, 2026, read by character recognition. **Both gave a signal on the words "reinvestment zone".** The notices are for a hearing on a tax abatement in a zone named for a solar project. Neither names a data center.

**Not verified**

- Whether HeyGov's terms reach a city's files on its file host. I read them as covering HeyGov's own website.
- Google's API terms, and whether the API costs anything.
- What the signal `use=reference` in two robots files asks of a reader.
- The terms of the four services closed by robots files.
- The own terms of the 16 governments on Google Drive, HeyGov and JustMeetings.
- Whether Milam County's file addresses, which end in a time stamp, stay the same from day to day.
- A second day's run, and a run from GitHub's servers.

**Waiting on the owner**

- Whether to go ahead with HeyGov (4 governments, no new code), Google Drive (11, needs an API key) or JustMeetings (1, needs a small collector).
- CivicPlus' answer. Austin, Archer City, Live Oak and Keene. League City, Lubbock County and Fort Worth.

## November 22, 2026 — M8: the 38 own-site governments that were not confirmed

The owner said to check them. Each agenda page was opened in a real browser. Robots files came first and terms before any collecting.

**Read first**

- **All 38 robots files allow the collector.**
- **Each page opened in a browser,** with the pages it led to. 39 reads are recorded in `config/tx_agenda_checks.csv`.
- **The terms of the 15 sites a collector could read.** Two bar robots in their own terms: Alma and Abernathy. Idalou answered the collector with a firewall's challenge and is closed. Nothing was worked around.

**What changed**

- **11 more governments are read:** Annetta North, DeCordova, Industry, Meadowlakes, Milano, Millsap, Rosebud, San Saba, Tolar, Wallis and Webberville.
- **Four that were read are closed again:** Buffalo Gap, Clyde, Malakoff and Mustang Ridge. Their sites are built and hosted by CivicPlus, whose terms bar automated systems on any CivicPlus site. Yesterday's readers looked for terms pages and missed the vendor's credit in the footer. Three of the 38 are the same and are closed with them. The new mark is `vendor_site`.
- **56 governments and 57 pages are now read,** up from 49 and 50.
- **Nine governments list agendas in a form the collector does not read:** script buttons, a page for each meeting, or a file host that is not theirs. Five post on another service. Six show nothing current.
- 14 inventory rows corrected. Four named the wrong page.

**Four faults in the link finder, found on the new pages and fixed**

- **A wrong date.** `june2026agenda.pdf` was read as June 20, 2026. Houston's page had 16 files named this way. None was fetched under a wrong date, and nothing is in a database.
- A treasurer's report and a financial statement were taken as agendas.
- Two ways of writing a date were not read.
- A page with one dated link read none of its month-only links. Such a link is now kept with its month.
- Three new fixtures cut from real pages. 18 new tests. 891 pass.

**Verified live**

- One identified request for each robots file, each page read for terms and five agenda files.
- **The finder before and after, on all 63 pages saved by earlier runs.** Only the wrong dates changed.
- **A run of the collector on the 12 then cleared,** two files a page, nothing written to a database. Ten agenda files of seven governments. Richland Springs' file host refused by its robots file, so it is closed.
- **One signal. Webberville's agenda for November 11, 2026 has an item to discuss the possibility of a proposed data center in Webberville,** and one on an ordinance to bar data centers there. I read both lines.

**Not verified**

- **Whether CivicPlus' terms bind a visitor to a site it builds.** I closed the four on the reading already used for its platforms.
- The terms of the nine governments the collector does not read.
- Millsap's page gives the finder no links. Its files sit under a heading and name only a month.
- The counts in the check rows of script-drawn lists. They are the rows I read.
- A second day's run, and a run from GitHub's servers.

## November 22, 2026 — M8: the five county association sites

The owner said to start on the five commissioners courts whose sites the Texas Association of Counties provides: Archer, Carson, Falls, Freestone and Hill. Terms and robots rules came first.

**Read first**

- **No robots file** on any of the five sites or on the association's host for files and calendar feeds.
- **No terms, disclaimer or privacy page** on any of the five. Each has a copyright line and a credit to the association.
- **The association's terms** speak of county.org and its related services. They say nothing on automated access and bar copying for commercial purposes.
- The software vendor, ezTask, publishes a privacy policy for its own website only.
- Nothing read stands against a collector. The platform is marked cleared and each county `no_terms_found`.

**Built**

- **The own-sites collector reads these five.** They are the counties' own sites.
- **Three of them keep agendas in a calendar that a script draws.** The calendar publishes an RSS feed of the meetings to come, with each agenda attached. The page gives the feed's address. The collector reads the feed with one more request. It never copies the page's script calls.
- A meeting's day is its start time, turned from Greenwich time into Texas time.
- A space in a file's address is now written `%20`.
- **A fault in yesterday's OCR found and fixed.** One real scan gave the text reader no pages, so it was never sent to OCR. The page drawer now counts the pages when the text reader finds none.
- Four browser checks recorded in `config/tx_agenda_checks.csv`. Two inventory rows corrected: Hill County's had recorded a court rules file as its agenda.
- Five new fixtures cut from the real pages and feeds. 12 new tests. 873 pass.

**Verified live**

- One identified request for each robots file and each page read for terms.
- **I opened Falls, Carson, Freestone and Hill in a real browser** and saw the agendas listed or attached. Archer's row was already confirmed.
- **A run of the collector on the five sites,** two files a page, nothing written to a database: 14 requests, none refused. Six agenda files of four counties. Freestone's feed was empty that day.
- Four of the six files are scans. All four now read by OCR, at scores of 92.5 to 94.8.
- **One signal.** Hill County's 108-page file for November 24, 2026 uses the words "data center" on two pages. I read both. One is a session title on a form for training credit and the other a definition in a software license. Neither is about a development in the county.

**Not verified**

- **Whether the association's terms reach the county sites.** None of the five links them.
- Freestone's feed with an agenda in it.
- An agenda attached to a calendar entry after its meeting started. The feed lists only meetings to come.
- A second day's run, and a run from GitHub's servers.

## November 21, 2026 — M8: scanned agendas are read by OCR

The first own-sites run stored 43 agenda files. 28 were scans with no text, and the radar read none of them. The owner said to build OCR.

**Checked first**

- **Tesseract** is free, under the Apache 2.0 license, and so is its English language data. It runs on our own machine. Nothing is sent to any service.
- **I measured it before building around it,** on the 28 real scans. All 28 gave text, at under a second a page.

**Built**

- **`pipeline/ocr.py`.** A PDF with no text at all is drawn page by page at 300 dots an inch and read by Tesseract. At most 150 pages of one file.
- **Text a machine read is marked as such.** The stored document carries the engine, the pages read and Tesseract's score. A signal made from it says in its summary: "The file is a scan, read by character recognition."
- A PDF with its own text never goes to Tesseract.
- **Without Tesseract nothing fails.** A scan is stored unread and counted as unread, as before.
- CI and the collect workflow install Tesseract. CI fails if the OCR tests are skipped. The collect workflow's time limit went from 30 to 90 minutes.
- Pillow is now named as a dependency. It was already installed by another package.
- `docs/services/tesseract.md`. 12 new tests. 861 pass.

**Verified, on files kept on this machine**

- **All 43 files of the first run now give text.** 28 by OCR.
- **5 signals, up from 3.** The two new ones come from scans. Merkel's council agenda for November 17, 2026 has two items on a tax increment reinvestment zone. A 125-page packet uses the words "development agreement".
- **I checked Merkel's page against its picture by eye.** The two items are there as read.
- **OCR against the truth, on the 13 files that have their own text:** 9,762 of 9,771 words came out the same, and both keyword matches were found. This is the best case: a clean page, not scanned paper.

**Not verified**

- **How well it reads real scans, as a number.** There is no typed copy to check against. Two pages were checked by eye.
- **Tables come out jumbled.** Sentences read correctly.
- Sideways pages, handwriting, and a file that is part text and part scan. Only a file with no text at all is read by OCR.
- Whether GitHub's runners read a real scan as this machine does. CI passed there with Tesseract 5.5.0 and Ubuntu's English data package 4.1.0, all 861 tests, none skipped. This machine has 5.5.4, and the 28 scans were measured here only.

## November 21, 2026 — M8: the second agenda collector, for governments' own sites

The owner said to build next for the governments that post agenda files on their own sites. There is no vendor. Each site has its own robots file and terms, so each was read first.

**Read first**

- **76 governments** have a confirmed inventory row on their own site. The other 38 wait for a hand read.
- **Robots files of 81 hosts,** one identified request each. **12 governments are closed:** the file bars the page or the files, answers 403, or could not be read.
- **Each of the other 64 sites' own terms,** by five research passes that copied the sentences on automated access and reuse.
  - 52 say nothing against it. 45 of those have no terms page at all.
  - **8 bar robots in their terms of service.** They share one site builder's terms page. Closed.
  - **4 limit reuse of their content:** Austin, Archer City, Live Oak and Keene. Held for the owner.
- I checked the readers against the pages the collector later fetched. One policy-like page had been missed, on Cumby's site. I read it. It restricts nothing.
- **One identified request to each of the 55 agenda pages. Two answered 403:** New Fairview and Taylor Lake Village. Both are closed and not asked again.
- **The first run then closed six more:** their agenda links lead to a site builder's file host whose robots file bars the files.
- **44 governments and 45 pages are read.** 18 are closed by a robots file, 8 by their own terms, 2 refused and 4 are held.

**Built**

- **`collectors/tx/agenda_pages.py`.** One request for each agenda page, then one for each agenda file dated from 21 days back to 60 ahead that is not stored yet, four a page at most.
- **A link finder for pages laid out every which way.** It takes a link that says it is an agenda in its words, its file name, its table column or its row. It leaves minutes, recordings, quorum notices and packets that have a plain agenda beside them.
- **A date reader that gives no date when it is not sure.** The page's words come before the file's name. A scanner's file name is never read. `1122026` is no date.
- **The shared collector learned two things.** A source that is many sites can have one site refuse without ending the run: that site is closed for the run and named in the run log. And a file stored as it is can carry facts, such as the page it came from.
- **A file is fetched only from the government's own site** or its site builder's file host.
- **`agenda_file` in `pipeline/signals.py`.** A file that uses a term becomes one `agenda_keyword` signal. **The summary carries no file name and no link text.** One real file is named for a person. A scan with no text is counted as unread, not as clean.
- Three results added to the site terms file, `bars_automated_access`, `robots_bar` and `refused`, and 76 rows.
- The source is marked `personal_rows`. A workflow file, started by hand only. `docs/sources/tx_agendas_own_sites.md`.
- 67 new tests. 849 pass.

**Verified live**

- **The link finder against the independent second read:** 44 of 53 pages give agenda files. On 38 the newest date matches. On five the finder found a newer agenda. One page could not be dated.
- **A run of the collector,** capped at two files a page, nothing written to a database. 52 of 53 pages answered. **43 agenda files of 29 governments, 365 pages.**
- **28 of the 43 files are scans with no text.** The radar read none of them. Sixteen governments gave only scans, Austin County among them.
- **3 signals from the 15 files with text.** Red Lick's council agenda uses the words "data center". A Cameron agenda has a reinvestment zone study and a code name under economic development negotiations. The third is a drainage table.

**Faults found and fixed**

- **Code names.** A 91-page file gave "Project Documentation" as a code name. In a file, a code name now counts only where the agenda speaks of economic development negotiations.
- **The email job's clock.** Three email tests failed off and on. The local database's clock runs 30 ms ahead of this machine's, and the job compared an alert's database timestamp with this machine's time. The job now takes its time from the database. The tests passed six times of six after.

**Not verified**

- **Nine pages list no file links** and are not read yet: their agendas are in the page, behind a script or on one page per meeting.
- **Scanned agendas give no text.** The pipeline has no OCR. This is most of what small governments post.
- Whether a date read from a file's name is always the meeting's.
- A full run with no cap, a second day's run and a run from GitHub's servers.
- Whether a site with no terms page has terms elsewhere.

**For the owner**

- **Austin, Archer City, Live Oak and Keene wait on your word.** Their terms limit reuse and say nothing on automated access.
- Eight cities' own terms bar robots. Reading them by program would take each city's written consent.
- **Scans need OCR to be read at all.** It can be done with free tools on our own machine. It is not in the plan, so I have not built it.
- A run is slow by design: 44 sites, each asked at the pace its robots file sets.

## November 21, 2026 — M8: the first agenda collector, for Legistar

The owner sent CivicPlus the request for written consent and said to go on with the build. Legistar was next.

**Read first**

- **The Legistar Web API is published for programs.** Granicus' own pages say it gives public records over HTTPS. No terms of use or rate limit is stated.
- **No robots file** on the API or on any of the 14 governments' Legistar hosts. **The hosts that hold the agenda PDFs bar every agent,** so the collector never fetches an agenda file.
- **Each government's own terms.** Nine have nothing against it. Three ask for written consent to reuse their content: League City, Lubbock County and Fort Worth. University Park's site did not load. San Antonio has left Legistar.

**Built**

- **`collectors/tx/legistar.py`.** One request for a government's list of meetings, then one for each meeting whose agenda is new or changed. It keeps each item's number, file, type, title and note, and drops who moved and voted.
- **The inventory decides who is read.** `collectable()` now needs three things: a confirmed row, a cleared platform and the government's own terms read with nothing against them. Legistar is cleared. Nine governments come through.
- **`legistar_agenda` in `pipeline/signals.py`.** An agenda item that uses a term the radar looks for becomes one `agenda_keyword` signal. **The summary never quotes the item,** because an item can name a private person.
- The source is marked `personal_rows`: an agenda's stored text is closed to reviewers and never sent to the model.
- A workflow file, started by hand only. `docs/sources/tx_agendas_legistar.md`.
- 37 new tests. 782 pass.

**Verified live**

- All 14 governments answered the API without a token.
- **A run of the collector on the nine governments,** capped at five meetings each: 41 requests at one every five seconds, no errors. 32 meetings, 1,207 agenda items.
- **7 signals from those 1,207 items.** One is a city council designating a reinvestment zone for a named company. One "data center" item is a county buying a service for its own computers.
- A search of four governments' records found Harris County's commissioners court taking up data center development on October 15, 2026.

**A fault found and fixed**

- The first pass gave 15 signals. Eight read "Project" plus an ordinary word, such as "Project Funding", as a code name. Those words are now excluded.

**Not verified**

- Any limit on requests to the API. None is published.
- A full run with no cap, and a run from GitHub's servers.
- Whether an agenda signal ever joins a site. It carries a county and no company or point.

**For the owner**

- **League City, Lubbock County and Fort Worth wait on your word.** Their terms limit reuse of their content. None mentions automated access.
- **Most agenda matches will be noise.** A reviewer tells a real item from a county's own computer purchase. The backtest should decide whether code words on agendas earn their keep.
- The reviewer's "open the source" link for an agenda signal goes to the API's answer. The meeting's own page is stored with the signal and the screen should use it.

## November 21, 2026 — M8: the platforms' own rules stop the first collector

The owner approved batches by platform. Before writing the first collector I read the platforms' terms and robots files, as the plan requires. **No collector is written.**

**Found**

- **CivicPlus' terms restrict the radar's use.** Section 8 bars automated collection of a government's content for use in any algorithmic or automated decision system without CivicPlus' written consent. The Agenda Center, CivicClerk and Municode Meetings are all CivicPlus products: 100 governments.
- **Granicus pages and CivicWeb are closed by their robots files.** Swagit's file host refuses its robots file. 17 governments.
- **Legistar and the county association sites are candidates:** 19 governments, 7 commissioners courts. Granicus publishes the Legistar Web API for programs.
- The governments' own pages mostly say nothing. Of 38 Agenda Center sites, 27 carry no word on automated access and 3 link CivicPlus' terms.
- All 38 sites' robots files allow the agenda pages, with a 10 second delay.

**Built**

- `config/tx_agenda_platforms.csv`: each platform's standing, with the reason.
- `config/tx_agenda_site_terms.csv`: what each of the 38 sites' own pages say.
- **`collectable()` now also needs a cleared platform.** None is cleared, so nothing is collectable. A test pins each platform's standing.
- The note is `docs/sources/tx_agenda_platform_terms.md`.
- 6 new tests. 745 pass.

**Verified by me**

- CivicPlus' terms, sections 1, 2, 3, 7 and 8, read in full. Granicus' website terms, read in full. The Legistar Web API's examples page.
- Robots files asked for on 50 hosts, one request each, with the radar's user agent.

**Not verified**

- Whether CivicPlus' terms bind a visitor to a government's site, and whether they reach a person's hand reading. Both are questions for counsel.
- Robots files on one host per platform, except the Agenda Center. Another customer's host may differ.
- The terms of each Legistar government, each county and each own-site government. None is read.
- The Legistar Web API was not called.

**For the owner**

- **The plan's largest source of Texas agendas cannot be automated as things stand.** The choices for the 100 CivicPlus governments are to ask CivicPlus for written consent, ask the governments, read by hand after counsel answers, or leave them out.
- **Legistar is the next candidate.** It needs your word and a reading of each government's terms first.

## November 21, 2026 — M8: a second read of the agenda inventory, and a system to keep it accurate

The owner asked for a wider accuracy check and a system that finds errors.

**Built**

- **`config/tx_agenda_checks.csv`: 410 independent checks.** Each is one read of one page. It records what was on the page and never names a platform.
- **`pipeline/agenda_checks.py`** gives every row of the inventory a verdict and a reason. Confirmed means a second read agreed on the platform, saw the body listed and saw an agenda under 400 days old.
- **A gate.** `collectable()` is true only for a confirmed row. No agenda collector takes any other row.
- **Checks go stale after 180 days.**
- **A list for a person:** `uv run python -m pipeline.agenda_checks --csv`. A person's check outranks every other.
- 26 new tests. 739 pass.

**The wider check**

- Ten research passes read all 320 agenda pages a second time, without being told what the inventory says. They searched again for the 22 towns with no website and looked again for the 60 governments not determined.
- **On 316 rows that could be compared, 311 agreed on the platform and 5 did not.** One was a plain error and is corrected. Two cities run two systems. One was a gap in the second read. One address has gone dead.
- All 22 "no website" rows held.
- The second read found agendas for 21 of the 60 governments not determined. Those rows are filled in and count as unchecked, since one read is one read.

**Where it stands**

- **290 of 607 bodies are settled. 204 of 334 governments are settled.** 17 of the 30 commissioners courts are confirmed.
- **130 governments need one hand read.** 33 of them have a page that fills itself in by script, which the page-reading tool cannot run.
- I opened 14 of those in a real browser. 4 are confirmed, 4 showed a real problem and 6 my reading script could not judge.

**Not verified**

- A confirmed row rests on two research passes agreeing, not on a person.
- Planning bodies are still incomplete, and 126 development corporations have no agenda page known.
- No platform's terms or robots rules are read.

**For the owner**

- **The hand-read list is `drafts/tx_agenda_hand_read_2026-11-21.csv`** on this machine, 317 rows, commissioners courts first. `drafts/` is not in the repository.
- A reviewer with a browser settles a script-filled page in about a minute. The 130 governments are a few hours of work.
- The proposal to batch collectors by platform still needs your answer.

## November 20, 2026 — M8, first step: the Texas agenda inventory

The plan's first step for M8 is an inventory of every commissioners court, city council, planning body and development corporation in the 30 counties, with the platform each uses. No collector is written.

**Built**

- **`config/tx_agenda_inventory.csv`: 607 bodies of 334 governments.** 30 commissioners courts, 304 city councils, 86 planning bodies and 187 development corporations, each with its agenda page and platform, or an honest "not determined".
- **The list of bodies comes from records, not from search.** Cities are every incorporated place in the 30 counties in the Census place file, kept in `config/tx_places.csv`. Development corporations are from the Comptroller's open dataset of Type A and Type B reports.
- **`pipeline/agenda_inventory.py`** loads the file and refuses a row that names a platform its own addresses do not show. `uv run python -m pipeline.agenda_inventory` prints the counts.
- Tests: every county has its court, every incorporated place has its council, no row names a person. 36 new tests. 713 pass.
- The note is `docs/sources/tx_local_agendas.md`.

**How the research was done**

- Eleven research passes, one per group of counties, read each government's own website. Their brief barred guessing an address, working around a block and recording a person's name.
- The merge kept one rule: a row may claim only what its addresses show. It weakened 6 rows and marked 55 as inferred.

**What it found**

- **Four platforms hold 113 of the 334 governments:** CivicPlus Agenda Center 51, CivicClerk 35, Legistar 14, Municode Meetings 13.
- 99 governments post files on their own sites. 22 have no website. 60 are not determined.
- Of the 30 commissioners courts, 10 are on CivicPlus Agenda Center and 5 on the county association's sites.

**Verified by hand**

- I opened 13 rows drawn at random by platform. 11 showed a current agenda on the platform the row names. One page could not be read and its row says so. **One row was wrong, by a fault in my merge rule,** and is corrected.

**Not verified**

- **594 of the 607 rows were not opened by me.**
- **Planning bodies are incomplete.** 86 cities have a row. For 88 cities the research did not look or did not say.
- 129 of the 187 development corporations have no agenda location.
- **No platform's terms or robots rules have been read.** Nothing in the inventory says a page may be collected.

**For the owner**

- **I propose batches by platform, not by ten counties.** One collector per platform reaches every county that uses it. Three batches would reach 135 governments and 22 of the 30 commissioners courts. The note has the detail. This changes the plan and needs your approval.
- **Each government's own site terms apply too.** An Agenda Center page sits on the city's domain. Before a collector touches a site I read that site's terms and robots rules, and mark it manual if they restrict automated access.
- A second research pass could fill the planning bodies, the 60 governments not determined and the development corporations. It is not run.

## November 20, 2026 — Michigan refused permission for the docket site

The owner shared the Public Service Commission's reply to the request sent on November 19.

- **The State refused a written agreement.** The reply says the State of Michigan has not historically granted permission for automated access and that its terms prohibit it. It also says no agreement is needed to use information from the website.
- **`mi_mpsc_dockets` is manual for good.** No collector will be written. The radar does not work around a refusal.
- The two EGLE feeds were already restricted. Their requests are drafted and not sent. The reply states the State's practice as a whole, so the same answer is likely.
- **No Michigan statewide feed on a State site can be automated.** That is three of the five in the plan. The other two, Strategic Fund board packets and newspaper zoning notices, are not checked yet.
- Recorded in `docs/sources/mi_mpsc_dockets.md` and `docs/sources/mi_state_of_michigan_terms.md`. The reply itself is not in the repository.

**For the owner**

- **Michigan now depends on people reading by hand, or on sources not yet checked.** The radar has no form for entering a hand-read record. Building one is the way a Michigan docket could ever become a signal.
- Whether to send the two EGLE requests anyway.
- Whether to ask the agencies for a periodic list of new cases and pending permits. Not asked.

## November 20, 2026 — M7: public site and alerts

**Built**

- **Nine public pages** in `web/`: the map and list of confirmed alerts, a page for each state, a page for each of the 30 Texas and 83 Michigan counties, the alert page, methodology, corrections, signup, the subscriber's own page and unsubscribe. 127 pages build.
- **The alert page** carries the word confirmed, the date, and for each record its own number, a link to the agency, the time the radar read it and the fingerprint of its copy. It has a corrections link.
- **The map** is MapLibre with OpenFreeMap tiles. Its terms are in `docs/services/openfreemap.md`. An alert with no point on record is in the list and not on the map.
- **Signup with double opt in.** The person picks states, optional counties and each alert or a weekly digest, and gives an address. The emailed link is the second opt in. `confirm_subscription()` checks for itself that the sign-in service proved the address.
- **Unsubscribe** by the link in every email, with no sign-in. The page asks for one press of a button, so a mail scanner that opens the link removes no one.
- **Corrections.** Anyone may send one through `submit_correction()`. Only administrators read them, on the administrator desk, and mark them handled. The database records who handled each one.
- **The alert email job,** `pipeline/alert_email.py`, by state, as one email per alert or one weekly digest per state. **It only does dry runs.** A dry run reports counts and one sample per state. It prints no address and no unsubscribe token, and it records nothing as sent. Every email carries the word confirmed, a link to the alert page, an unsubscribe link and the organization's postal address.
- **Database rules, tests written first,** in two migrations: the confirm and unsubscribe functions, county lists that must be codes in a selected state, corrections, a send ledger so an alert reaches a person once, and an email run log that holds no address.
- **Each signal now carries its record's own number,** such as a well report's tracking number, and the public view passes it on. `RULES_VERSION` is 2026-11-20.3.
- The methodology page lists the sources the radar reads and the ones it does not, taken from `config/` at build time. A test fails if that copy is out of date.
- `scripts/dev_seed.py --publish-sample` publishes two alerts marked as samples on a local database.
- 64 new Python tests and 8 new front-end tests. 677 Python tests and 12 front-end tests pass locally.

**Verified in a browser, on the local stack**

- The home, Texas, county, alert and methodology pages, with two sample alerts. **This time screenshots worked, so the layout was seen,** at desktop width and at phone width. The four pages checked at 375 pixels did not scroll sideways.
- Signup: states, a county, each alert. The link in the local test inbox landed on the account page, which saved the choices and confirmed. One insert, one confirm, no repeated requests.
- Changing to a weekly digest and saving. Stopping all alerts. Signing up again while signed in, which showed the one step left, and confirming.
- Unsubscribe by token: a malformed token, a good one, and the same one again.
- **With only the anonymous key, asked directly of the database:** 401 for subscribers, corrections, the send ledger and the email run log. A refusal to confirm a subscription. `false` for a made-up unsubscribe token. A refusal for a correction that pointed at an alert that is not public.
- A correction sent from an alert page, then read and marked handled by an administrator. The database recorded the administrator and logged it.
- A dry run of the weekly digest against that subscriber: 1 message about 2 alerts and nothing recorded as sent. A later dry run showed on the administrator desk.
- The local data was reset afterward.

**Faults found and fixed**

- **Two records from one archived file looked like one record listed twice** on the alert page: same source, same link, same fingerprint. Each record now shows its own number.
- A date shown from a moment was the day in UTC. An alert published at 8 in the evening in Texas showed the next day. Pages now show the reader's own day, and emails the day in the alert's state.

**Not verified**

- **The map in a browser that is in view.** The test pane was hidden and ran no animation frames, so the map painted only when a frame was forced. It was seen drawn correctly twice, on the home page and the Texas page, with both points in place. It was not seen on a county page or an alert page.
- Keyboard-only use and a screen reader.
- **Real email of any kind.** No sender for a real provider is written. Deliverability, the provider's batch interface and one-click unsubscribe headers are all untested. Mail providers have their own rules for bulk senders. Check them before sending.
- Whether the corrections brake holds against a real flood. It stops at 30 an hour for everyone together. It cannot tell one anonymous sender from another.
- Anything hosted.

**For the owner**

- **The owner gave the postal address the same day and it is in `config/email.yaml`.** Every email closes with it. The site's address is still not set, so the job still cannot send.
- **The methodology page is my wording.** It states what the system does today, including that the scoring numbers are placeholders and that no Michigan source is read. Read it before launch.
- **Michigan is offered on the signup form, and no Michigan source is read yet.** The form says so next to the tick box.
- **Double opt in rests on the sign-in service's emailed link.** One email both signs a person in and confirms them. On a hosted project its wording must fit both.
- **A subscriber who stops their alerts still has an account.** Their address stays with the sign-in service until someone deletes the account. No page does that yet.
- **A reversed alert comes down at once. Email already sent cannot be recalled,** and nothing sends a correction notice.
- **"Open the record at its source" for a well report still opens the 145 MB download.** The alert now gives the report's tracking number to find it by.
- The daily limit of 100 messages is the provider's free tier, checked on its pricing page today. The 20 dollar tier has no daily limit. The limit is per run of the job.
- Every page still asks search engines to stay away. Lifting that is part of making the site public.

## November 20, 2026 — M6: reviewer app

The owner chose Astro for the front end and sign-in by emailed link.

**Built**

- **`web/`, an Astro site.** Five pages under `/review/`: sign in and apply, the reviewer terms, the queue, one site, and the administrator desk. See `web/README.md`.
- **The site page** shows why a site scores what it does, every signal with its reason, the record's own row, the address and hash of the source, the decisions so far and the review form. Confirm and reject stay disabled until the reviewer ticks that they opened each source.
- **The administrator desk** lists applications with the applicant's email and note, approves and suspends reviewers, and shows sites flagged as the same place, records held back by number, recent runs and the audit log.
- **Administrators draft, publish and take down an alert, and fold one site into another,** from the site page.
- **Database rules, tests written first.** Three migrations' worth in two files:
  - A site is rejected when a rejection stands and no confirmation does. Reversing it, or suspending the reviewer who made it, returns the site to review. Before this a rejection blocked publication and nothing recorded it on the site.
  - `reviewer_directory()`: applicants and reviewers with their email, for administrators only.
  - `merge_sites()`: an administrator folds one site into another in the same county. A site that was reviewed is never folded away.
  - `document_refs`: the address, retrieval time and hash of any document, for approved reviewers. No text. A reviewer could not otherwise get from a signal on a restricted list to the public record.
  - An applicant can say who they are, once.
- `scripts/dev_seed.py` fills a local database from the test fixtures. It refuses any other database.
- CI now type-checks, tests and builds the front end.
- 31 new tests. 613 pass locally, database tests included, plus 4 front-end tests.

**Verified in a browser, on the local stack**

- Sign-in by emailed link, with the email caught by the local test inbox.
- An application, and the applicant's pending screen. **A pending applicant, signed in, got zero rows from every table and a refusal for a review, a merge and the reviewer directory,** asked directly of the database with their own session.
- The owner's by-hand step that makes the first administrator.
- The queue and a site page.
- A confirm. The button is disabled without the tick, and when the form was forced past it the database refused.
- Publishing an alert. It then appeared in the public view with its two sources, read with the anonymous key. The anonymous key got 401 for every table.
- Reversing the confirmation, which took the alert down and returned the site to review.
- Approving the applicant from the administrator desk. The approval was logged with the administrator's account.
- Folding an invented second site into the first. Its signal moved and the merge was logged.
- The local data was reset afterward.

**A fault found and fixed**

- The page hung after an application was sent. The account hook re-subscribed to sign-in events on every event and reloaded in a loop. It now subscribes once.

**Not verified**

- **How the pages look.** The browser pane was hidden for the whole session, so no screenshot was taken. Structure, text and behavior were read from the page. Layout, spacing and the phone-width view were not seen by anyone.
- Keyboard-only use and a screen reader.
- Anything hosted. No hosted database, no real email, no deployed site. Each is a section 11 decision.

**For the owner**

- **The reviewer terms are a placeholder I wrote.** The page says so in red. They must be adopted or replaced before any reviewer is approved.
- **The first administrator is made by hand in SQL.** `web/README.md` has the statement.
- **"Open the source record" for a well report opens the board's 145 MB download,** because that is the address the record came from. Whether each report has its own public page is still unverified. A reviewer needs a better link.
- **After a merge the kept site's score is stale** until the next processing run.
- Settings such as the number of confirmations are shown on the administrator desk and not changed there.
- A reviewer sees other reviewers' decisions and notes, and not their names.

## November 20, 2026 — TCEQ air permits get a county

The owner approved fetching the application file of each air permit row that is a signal.

**Built**

- **`pipeline/tceq_applications.py`.** For an air permit signal with no county, processing fetches the application file its row links, once, and reads the county from the form's address block, the head of a TCEQ letter or a review sheet. Every line found must name the same county. Running text is never used.
- **The text reader opens files embedded in a PDF.** TCEQ sends New Source Review applications as a portfolio: a cover page with the application inside. It also now releases each page after reading it. A 528-page file went from 2.7 GB of memory to under 500 MB.
- The file is stored restricted. Only the address lines, the NAICS code and the stated line of business are copied to the signal.
- Off unless processing is run with `--fetch-applications`. At most 25 files a run.
- 27 new tests. 582 pass locally, database tests included.

**Verified live, on the local database**

- Two files fetched by hand first, one of each kind, to read their layout.
- Then one full run. **Of 12 rows, 9 files gave a county.** Six are in the test counties: Bexar, Bosque, Carson, Ellis, Hill and Travis. Three are outside: Armstrong, Childress and Collin. One file states its county only in a sentence and gave none, as designed. Two files are over the 50 MB limit and were refused.
- Ten files, 208 MB in all, 2 MB to 50 MB each.
- **Six air permit signals now sit on sites. There are 11 sites, up from 6.**
- **Still no site reaches the review threshold.** The highest is 35.7 against 40: one company's air permit and its well reports in Travis County, with the bonus. Both signals rest only on the company being on the Comptroller's list, and its own application calls the site an automobile manufacturing facility. The placeholder threshold kept it out of the queue.
- A fault found and fixed: one file's text held a NUL character, which the database refuses. The first run failed on it.
- The data and the files were deleted afterward.

**What the run showed that is not fixed**

- **Two sites that look like one.** An air permit names "CyrusOne LLC" in Bosque County and a well report names "CyrusOne Bosque LLC" in Bosque County. They are two company names, and the permit's file gave no coordinates, so they are two sites. Nothing flags them as related yet.
- **Two files are over the size limit.** The limit for this source can be raised in `config/sources.yaml`. Their size is not known.
- **This was the fifth download of the 145 MB TWDB file in one day,** all for local checks. A scheduled job would fetch it once a week.

**Still unverified**

- An application that is a scan, or one for a site with no street address.
- A run from GitHub's servers. There is no workflow file for processing.

## November 20, 2026 — M5: scoring and site clustering

**Built**

- **Scoring**, `pipeline/score.py`, with its tests written first. Each signal type counts once, by its strongest signal. A signal is worth its type's points, times how sure it is, times its decay. The bonus is paid once, when enough types from different sources are dated within the window of each other. The breakdown says where every point came from, and is stored with the site.
- **Clustering**, `pipeline/cluster.py`. Signals join a site only inside one county, for a reason stored with the signal: the same company, coordinates within 1,000 m, or the same project name or number. The same company more than 5,000 m apart is two sites.
- **Sites in the database**, `pipeline/sites.py`. It runs at the end of every processing run. A new signal joins the site it fits or starts one. Every site is scored again. A candidate at or above the review threshold enters the queue.
- **A database guard on site status.** A job can score a site and move a candidate into the queue. It cannot confirm or reject a site, or take either back. Before this, nothing stopped a job that held the service key. Tests written first.
- ERCOT planning signals now carry ERCOT's own project number, such as 25RPG020, so next month's update of a project joins this month's.
- One migration: `sites.score_detail`, `sites.scored_at` and the guard.
- 69 new tests. 555 pass locally, database tests included.

**Rules that keep a reviewer's work stable**

- A signal already on a site never moves. A site is never merged, split or deleted by a job.
- A signal that fits two sites joins the older one, and both are flagged in the run log for a person to look at.
- A rejected or confirmed site keeps receiving its signals and its score. Its status does not change.
- A site is never taken out of the queue when its score decays.

**Verified live, on the local database**

- Three collectors ran for real, and the well extract collected an hour earlier was reused. The laptop restarted mid-run and cleared the scratch folder, so the extract was rebuilt from the stored text and the other three feeds were collected again.
- Processing made 62 signals. **50 of them became 6 sites**: 13, 16, 13, 6, 1 and 1 signals each. The two NTT companies in Travis County became one site, joined by coordinates.
- **The 12 air permit signals are on no site.** The TCEQ lists give no county.
- **No site reaches the review threshold.** The highest score is 11.4 against a threshold of 40. A site needs two signal types to get there, and the only feed that could supply a second type has no county. With today's feeds the reviewers' queue would be empty.
- The data was deleted afterward.

**Choices for the owner to accept or reverse**

- **Confidence scales the points.** The plan gives points and a half life. It does not say what a signal's confidence does. Here a weak reason is worth less than a strong one.
- **One contribution per signal type.** Sixteen soil borings on one day are one fact.
- **Two types read from one source are not independent** and earn no bonus.
- **The bonus does not decay.** It is paid when the signals are within the window of each other, however old they are. It is 20 against a threshold of 40, so an old pair alone does not enter the queue.
- **A signal with no company, coordinates or project name makes no site.** It names a county and nothing to hold it to a place.
- The two distances, 1,000 m and 5,000 m, are placeholders in `config/scoring.yaml`, like every number there.

**Still unverified or not built**

- **Every threshold is a placeholder.** The backtest in M9 sets the real ones.
- **TCEQ air permits cannot join a site.** The fix is a county for each row. The 12 rows that are signals each link an application file, which should state the county. Fetching those 12 files, and not all 623, would be a small change to the collector. Not done: it changes what the TCEQ collector fetches, so the owner decides.
- **Two sites that are the same place are only flagged.** Merging them is a person's job and there is no screen for it yet. That is M6.
- A site's place is the middle of its signals' coordinates, and those come from drillers and are not verified by the state.
- A site is labeled once, from its first signal. A site that starts from a planning file is labeled with a project number.
- Nothing ran on a hosted database or from GitHub's servers. There is no workflow file for processing or scoring.
- Michigan: no signal to score.

## November 20, 2026 — M4: processing

M3 has no feed cleared to build, so M4 went first with the owner's go-ahead.

**Built**

- **Keyword rules**, `pipeline/classify.py`. Direct terms, code words and "Project" code names from `config/keywords.yaml`. Each hit keeps the words as written and their place.
- **Acres, megawatts and dollars**, `pipeline/quantities.py`. A number counts only with its unit next to it. Acre-feet and megawatt-hours are not read as acres and megawatts.
- **Company names**, `pipeline/entities.py`. One spelling per name. "Example LLC" and "Example Inc" stay two companies.
- **The hold-back for names of people.** A record's named party is used only when the name shows a company or a public body. Anything else makes no signal and is counted by its record number, never by its name.
- **County assignment**, `pipeline/counties.py`. From a county column, from "Hood County" in a text, or from a list such as "Bexar and Medina counties". All 254 Texas counties are recognized, from the Census county file, so a file about a county outside the 30 is set aside. The 30 are unchanged.
- **Census geocoder client**, `pipeline/geocode.py`, with a source note. The county comes from the point, never from the city in the address. Every answer is archived and reused.
- **Signals**, `pipeline/signals.py` and `pipeline/process.py`. A stored document becomes dated signals for three feeds: TCEQ pending air lists, TWDB well reports and ERCOT planning group files. A record becomes a signal only when it gives a reason: it says "data center", uses a code word, or names a company on the Comptroller's registered data center list. The reason and the matched words are stored with the signal.
- **Optional model triage**, `pipeline/triage.py`. Off by default. Every call is logged with its cost, and no call is made that could pass the monthly cap.
- **Two migrations.** Lists that name people are stored restricted. The same fact is stored once. An entity is a company or a public body and nothing else. A log of processing runs. A log of model spend.
- 196 new tests. 486 pass locally, database tests included.

**Database rules, tests written first**

- A reviewer cannot read a restricted document. An administrator can. Nobody can open one through the app.
- A reviewer reads the signal made from one row of a restricted list, which holds only that row.
- The TCEQ lists and the TWDB extract are marked `personal_rows: true` and are stored restricted from the moment they are collected.

**Verified live**

- The Census geocoder: three requests, saved as fixtures. No key, no robots file, no stated limit on single requests.
- The price of the triage model, read from the published price page on November 20, 2026: $0.10 per million tokens in and $0.50 out, for prompts up to 100,000 tokens.
- One real ERCOT planning file, fetched once. It showed two flaws, both fixed: it writes "Bexar and Medina counties", and its table headings were read as county names.
- **The whole chain once, into the local database.** Four collectors ran for real and stored 17 documents. Processing read 16 of them and made 62 signals: 12 air permit rows of 624, 49 well reports of 8,340 and 1 planning file of 10. Four well reports were held back. A second run added nothing. The data was deleted afterward.
- That run also showed a noisy rule. A city's well addresses that say "Project Between" two streets were read as code names, 19 false signals of 81. The stoplist in `config/keywords.yaml` now covers them.

**Departures from the plan, each for the owner to accept or reverse**

- **Additions to the data model**: `documents.restricted`, `signals.fingerprint` and `county_fips`, `entities.kind` and `match_key`, and the tables `processing_runs` and `model_usage`.
- **ERCOT planning group files are stored as `transmission_filing`.** The plan's list of signal types has none for them. It is the closest.
- **Most records make no signal.** The plan does not say which rows of a statewide list count. The rule here is a stated reason, so a well drilled by a company with a new name and no telling word is not caught from that feed alone.
- **One new dependency**, the `anthropic` package, installed even while triage is off.

**Still unverified or not built**

- **The model has never been called.** That needs an API key, which is a secret for the owner to add. One test sends a request through the real SDK to a fake server.
- **Parent companies are not resolved.** `entities.parent_entity_id` stays empty. That needs the Comptroller's API key or its bulk file, neither of which is in hand.
- **No feed uses the geocoder yet.** The well reports carry a county and the TCEQ lists carry no address.
- **TCEQ signals have no county.** The lists give none. They can join a site only through the company's name.
- **A planning file that names a city or a utility and no county is not placed.**
- **Index and meeting pages are not read for signals**, only the files. Text inside pictures in a slide deck is still not read.
- **A match on the Comptroller's list is weak.** The list holds every company with a registered data center, so a carmaker's soil borings at its factory make signals too. The reason is stored and the confidence is 0.5.
- **One site can make many signals.** Sixteen soil borings on one day are sixteen signals. Grouping them is M5 work.
- **Reading documents again only adds signals.** A signal made by a rule that was later tightened stays until a person removes it.
- **Nothing ran on a hosted database or from GitHub's servers.** There is no workflow file for processing.
- Michigan: no document to process.

**Triage cost, for the owner's decision**

- One question costs at most $0.0018. A cap of $5 a month allows at least 2,700 questions.
- To switch it on: add `ANTHROPIC_API_KEY` as a secret, and set `RADAR_TRIAGE=on` and `RADAR_TRIAGE_MONTHLY_CAP_USD`.

## November 20, 2026 — M2: Comptroller local agreements read and held. M2 status

No code changed.

**Verified live**

- The overview, search form and results page were fetched once each, and one search was read in a browser.
- The results page holds no data. A script fills it from `api.comptroller.texas.gov`, and its download buttons point to seven CSV files on `assets.comptroller.texas.gov`.
- **Both of those hosts answer 403 for their robots file.** Our fetcher stops there, as built. No CSV was downloaded.
- The database holds 4,397 Chapter 380 and 381 agreements, 1,490 abatements, 1,255 zones and 991 post-abatement valuations.
- **Chapter 380 and 381 agreements are due within 14 days.** The earlier note called the whole feed lagging. Only the Chapter 312 part is.

**Held**

- The feed stays manual, now marked restricted. The source note gives three options. The recommended one is to ask the Comptroller first. A sixth request is drafted in `drafts/permission-requests.md` and not sent.

**Where M2 stands, in the plan's table order**

| Feed | State |
|---|---|
| Newspaper public notices | Closed by its terms. Request drafted, not sent. |
| TCEQ pending air, older lists | Collector built. |
| TCEQ pending air, portal | Open. Waits on the owner's choice of method. |
| TCEQ stormwater | Closed by robots rules. Manual. |
| ERCOT planning group | Collector built. |
| ERCOT large load | Collector built. |
| PUC Interchange | Held. Request drafted, not sent. |
| TWDB well reports | Collector built. Keeps an extract. |
| Comptroller registered data centers | Collector built in M1. |
| Comptroller local agreements | Held. Request drafted, not sent. |
| Entity lookup | M4. Needs an API key. |
| Agendas | M8. |

Five collectors exist. Every feed in the table has a source note. Each collector has fixtures, tests and a workflow file. No workflow has run, and none has a schedule.

## November 20, 2026 — M2: slide decks are read, and the TWDB collector

**Built**

- **Text from slide decks, Word files and zip files**, in `pipeline/extract.py`. A deck gives each slide's text in presentation order, then its speaker notes. A zip gives the text of each readable file inside and lists every file with whether it was read.
- **`collectors/tx/twdb_well_reports.py`.** The owner chose the weekly extract. The collector downloads the board's file, keeps rows in the 30 counties that are not domestic or stock wells and were submitted in the last two years, and stores that extract. It leaves out the owner's mailing address and every driller column. The board's file is never written to disk.
- **Two changes to the shared collector code.** Config can raise the size limit for one source. A collector can store an extract in place of the file, with the file's address, time, size and hash recorded.
- A workflow file for the TWDB feed, started by hand only, dry run, no schedule.
- `tx_twdb_well_reports` is now `method: http`, weekly, with a 300 MB limit.
- One new dependency, `defusedxml`, for reading the XML inside Office files safely.
- 34 new tests. 290 pass locally, database tests included.

**Verified live**

- The slide deck reader on two real ERCOT files: a deck of 8 slides, and the committee's zip file, which holds one deck of 15 slides. Text came out of every slide.
- One full run of the TWDB collector against the real file: 715,155 rows read, 8,325 kept, 1.5 MB stored, 9 seconds. Only the extract was on disk afterward.

**Still unverified**

- Text inside pictures and embedded charts in a slide deck is not read. Both real decks hold their charts that way.
- Spreadsheets and the older binary Office formats are not read.
- TWDB rows that are kept can still name a person. The M4 check has to cover them.
- Neither new workflow file has run.

**Next in M2**

- Comptroller local agreements. Then M2 is done except for the feeds that are held or closed.

## November 20, 2026 — M2: TWDB well reports read and held

No code changed. No collector is written for this feed.

**Verified live**

- The download page was fetched once. The bulk file was downloaded once by hand, read and deleted. Its hash is in the source note.
- The file is 145 MB zipped and 823 MB unpacked. The fetcher refuses anything over 50 MB.
- The main table holds 715,155 reports. About 41 percent are household wells with a person's name and address.
- The 30 test counties hold 194,368 reports, 804 of them submitted in the last 30 days.
- Data center operators appear as well owners in 2026 reports, under several kinds of use.
- Reports arrive a median of 36 days after drilling ends.

**Why it is held**

- Built like the other collectors, this feed would download 145 MB a day and archive every copy of a file that names about 293,000 households.
- The source note lists four options. The recommended one is weekly, keeping an extract of non-household rows in the 30 counties and not the file. That departs from the rule that the original is archived, so the owner decides.

**Still unverified**

- The other 21 tables and the 45 MB shapefile.
- Whether a report has a public address a reviewer can open from its tracking number.

**Next in M2**

- Comptroller local agreements. Then M2 is done except for the feeds that are held or closed.

## November 20, 2026 — M2: ERCOT large load reports

**Built**

- `collectors/tx/ercot_large_load.py`: reads the Large Load Working Group and Technical Advisory Committee indexes, the meetings near today and their files. For the committee it fetches only files with "large load" in the title.
- `collectors/tx/ercot_meetings.py`: the ERCOT index and meeting parsers, moved out of the planning group collector so both collectors share them. The planning group collector behaves as before.
- A workflow file, started by hand only, dry run, no schedule.
- `tx_ercot_large_load` is now `method: http`, monthly. Its address is now the working group index.
- 12 new tests. 256 pass locally, database tests included.

**Verified live**

- Six ERCOT pages fetched once each. Four are saved as fixtures.
- One dry run of the collector: 18 documents, no errors.
- **Where the reports are.** The plan had example files and no index. The working group and the committee each have an index page in the planning group's layout.
- **Older planning group meetings.** `/committees/other/rpg/2025` exists, links 14 meetings and links year pages back to 2003. This answers where the backtest finds them.

**Still unverified**

- The committee's November update is a 4.4 MB zip file. It is stored as it comes. Nothing reads inside a zip yet.
- Slide decks and spreadsheets are stored with no text extracted.
- A committee file about large loads whose title lacks those words would be missed.
- The workflow file has never run.

**Next in M2, in the plan's table order**

- TWDB well reports, then Comptroller local agreements.

## November 20, 2026 — M2: TCEQ pending air permit lists

**Built**

- `collectors/tx/tceq_air_pending_legacy.py`: reads TCEQ's two lists of pending air permit applications on its older site. One parser for both.
- It asks for each page with the ETag of the copy it holds and compares rows, so the daily rebuild of one page is not stored again.
- It does not fetch the application files the rows link, 624 of them. It keeps their addresses.
- A workflow file, started by hand only, dry run, no schedule.
- `tx_tceq_air_pending_legacy` is now `method: http`, weekly. It was monthly.
- 19 new tests. 244 pass locally, database tests included.

**Verified live**

- Both lists and the start page fetched once each. The two lists are saved as fixtures.
- One dry run of the collector: 2 documents, no errors.
- **The Title V list is still updated.** Its newest application was received November 16, 2026. The earlier note said both lists stop at August 2026. The start page says that only of New Source Review.
- The New Source Review list shows "Data Updated: 8/28/2026" and 296 rows. The Title V list shows 328.
- Eight rows name a data center, four on each list.
- **Two rows name a person as the applicant.** The fixture replaces those names. Its `.meta.json` says so.

**Still unverified**

- The lists give no county. Matching a row to a place needs the application file or another record.
- No application file was fetched. Their size and form are unknown.
- Why two New Source Review rows carry September 2026 dates, after the "Data Updated" date.
- How long TCEQ keeps the New Source Review page online.
- The workflow file has never run.

**Open for M4**

- A row whose applicant is a person must be held back before a reviewer or the public sees it. Nothing checks for that yet.

**Next in M2, in the plan's table order**

- ERCOT large load reports, then TWDB well reports and Comptroller local agreements.

## November 19, 2026 — M2 started: ERCOT planning group collector

**Built**

- `collectors/tx/ercot_rpg.py`: reads the planning group index, the meetings near today and the files those meetings list. Parsers for the index and for a meeting page.
- The collector base class can now follow links from a page, ask for a file it already holds with its ETag, and skip a page whose content did not change. It stops after 500 URLs.
- `collectors/run.py`: one command to run a collector. A dry run keeps nothing. A real run needs a database and an archive folder.
- Workflow files for the two collectors that exist, ERCOT and the Comptroller list. Both start by hand only and run dry. No schedule.
- `tx_ercot_rpg` is now `method: http`.
- 30 new tests. 225 pass locally, database tests included.

**Verified live**

- Three ERCOT pages saved as fixtures: the index and two meeting pages.
- One ERCOT file fetched by hand to check its headers and text. It is 1.6 MB, so it is not committed. Its hash is in the source note.
- One dry run of the whole collector against ERCOT: 13 documents, no errors.
- ERCOT's pages change a few bytes on every request. The collector compares content, not bytes.

**Still unverified**

- The workflow files have never run. The repository variable `RADAR_CONTACT` is not set, so a run started now would refuse to fetch.
- A run from GitHub's servers. ERCOT's site sits behind a screening service.
- Where ERCOT lists meetings before 2026. The backtest needs them.
- Extraction of company, megawatts and county from the files. That is M4.

**Next in M2, in the plan's table order**

- TCEQ legacy pending air lists, then ERCOT large load reports, TWDB well reports and Comptroller local agreements.
- Held or closed: newspaper public notices, PUC Interchange, TCEQ stormwater. The TCEQ portal waits on the owner's choice of method.

## November 19, 2026 — TCEQ portal read, EGLE contacts found

No code changed. This entry covers source checks and letters.

**Verified live**

- **TCEQ Permit Search Portal, read in a browser.** No login, no terms of its own and no robots rules. Its footer links to the TCEQ web policies, which call site content public domain. Nothing read restricts automated access. `tx_tceq_air_pending` now has its own note and is marked verified. It stays manual.
- **How the portal search works.** A circle around a point, 1 to 60 miles, with filters for status and permit type and no date filter. One search was run, for Hood County. The data comes from three POST calls on the same host.
- **EGLE contacts.** The MiEnviro Portal contact page gives one address for air, one for water and a general help desk. They are in the two EGLE notes.
- **MiEnviro Portal.** Its public notice search needs no account. Alerts on new notices need one. Read from search results only. Nothing was requested from the portal.
- The pending air permit lists moved to `egle.state.mi.us`. The config has the new address.

**Still unverified**

- The bodies of the portal's data calls, its page size and whether any record carries a received date.
- Whether the Michigan.gov terms cover `egle.state.mi.us`, and which office can grant a written agreement.

**Needs the owner**

- A method for the TCEQ portal: the page's own search calls or a browser. The collector base class makes GET requests only, so either choice needs new code.
- Four requests are drafted and not sent: Texas Press Association, Texas PUC and two to EGLE. They are in `drafts/permission-requests.md`, which is not committed.

## November 19, 2026 — M1 closed: first real collector

The owner chose the public contact address for the user agent. That unblocked the last M1 step.

**Built**

- `tests/fixtures/tx_comptroller_data_centers/`: a saved copy of the Comptroller's registered data center page with its URL, retrieval time and hash.
- `collectors/tx/comptroller_data_centers.py`: the collector for that page and a parser for its two tables. 70 qualifying data centers and 113 qualifying large data center projects.
- 11 tests. The collector fetches through the real robots pattern, archives the page under its hash, logs the run and finds nothing new on a second run. A changed layout stops the parser.
- `tx_comptroller_data_centers` is now `method: http` in `config/sources.yaml`. It is the first feed cleared for automatic fetching. Nothing is scheduled yet.

**Verified live**

- One request to the Comptroller's page through `collectors.capture`, with the contact address in the user agent. The robots check passed and the page answered 200.
- The page has no county or address column, as the build plan said.
- Every party named on the page is a company.

**Still unverified**

- How often the state updates the page.
- How to place these 183 registrations in a county. The page gives no location, so the baseline layer needs FracTracker or another source for that.
- The run against the hosted database and a hosted archive. Both wait on the Supabase project, which needs the owner's go-ahead.

**Also today**

- The owner sent the request for a written agreement to the Michigan commission. The requests to the Texas Press Association and the Texas PUC are drafted and not sent.
- Counts: 195 tests pass locally.

## November 19, 2026 — Michigan docket site check

The owner asked for a check of the Public Service Commission's E-Dockets site, which is on a separate host from Michigan.gov.

- **Result: restricted. `mi_mpsc_dockets` stays manual.** The robots file allows everything. The site has no terms of its own. Its footer links to the State of Michigan policies page, which bars automated access without a written agreement.
- The feed's address in `config/sources.yaml` now points at the docket site. The note is `docs/sources/mi_mpsc_dockets.md`.
- A person can read the case list by hand. New cases appear sorted by open date, with no account needed.
- The case list shows complaint cases under the names of private households. Those names stay out of fixtures and out of anything we publish.

**Verified live:** the robots file, the home page and the help page of the docket site, and the policies page its footer links to. One request each.

**Still unverified:** whether the State grants written agreements for this use, the sign-up step for filing notices and the archived orders search on a third host.

## November 19, 2026 — Texas source checks ahead of M2

Done while M1 waits on the contact address. Terms of use and robots rules were read for every Texas statewide feed in BUILD_PLAN.md section 6. Each has a note in `docs/sources`. No collector was written and no record page was fetched.

| Feed | Result |
|---|---|
| Newspaper public notices | **Restricted.** Terms forbid automated collection and any database or archive of the content, with liquidated damages. |
| TCEQ pending air permits, portal | Not verified. A JavaScript application with no robots file. Needs a person in a browser. |
| TCEQ pending air permits, static lists to August 2026 | Allowed. Useful for the backtest. |
| TCEQ stormwater notices of intent | **Blocked.** robots.txt closes the whole host. |
| ERCOT planning group files | Allowed. Index page found. |
| ERCOT large load reports | Allowed. No index page found yet. |
| PUC Interchange filings | **Held.** Access is open, but the link policy asks for a permission request before copying content. |
| TWDB well reports | Allowed. One nightly bulk file. The start page moved. |
| Comptroller registered data centers | Allowed. |
| Comptroller local development agreements | Allowed. |
| Comptroller entity lookup | Allowed through the bulk file and the official API. The API needs a key the owner registers for. |

**What this changes**

- The plan's strongest Texas signal, the 30 day abatement notice from the statewide notice site, cannot be collected as planned. The same event appears on commissioners court and city agendas (M8) with a shorter lead time.
- Of the plan's four high-weight Texas signal types, one is open today (ERCOT transmission planning), one is held on a permission question (PUC), one needs a browser check (TCEQ portal) and one is closed (notices).
- The well reports feed is simpler than planned: one file a day, no crawling.

**Also built**

- `collectors/capture.py`, a by-hand tool that saves one real page as a test fixture through the same fetcher and rules as the collectors. 12 tests.

**How the checks were done**

- Two research passes read robots files and policy pages with a user agent that named this project, at most five requests per host. They submitted no forms and stopped at any refusal.
- Every restrictive finding was read a second time, directly: the public notice terms, the TCEQ robots file and the PUC link policy.
- Counts: 184 tests pass locally.

**Still unverified**

- Every item listed under "not verified" in each source note. The main ones: no record page, search result or file has been fetched from any of these sources, and the TCEQ portal's terms are unread.
- Texas parcels and local agendas have not been checked. Agendas are M8.

**Waiting on the owner**

- The contact address for `RADAR_CONTACT`.
- Public notices: ask the Texas Press Association for permission, use its email alerts by hand, or rely on agendas.
- PUC Interchange: ask the commission, or decide docket filings fall outside its link policy.
- The three Michigan feeds closed by the state's site terms.
- An API key for the Comptroller, when entity lookup is built in M4.

## November 19, 2026 — Owner decision on the Texas county list

The owner decided to keep the plan's five added counties: Dallas, Taylor, Bexar, Travis and Harris. The FracTracker recount stays on file in `docs/sources/us_fractracker.md` as a second measure. `config/counties_tx.yaml` is unchanged.

## November 19, 2026 — Published, first CI run

- The repository is public at https://github.com/th4449/radar with the owner's approval.
- Commits use the account's GitHub no-reply address. The first two local commits carried a personal address and were rewritten before anything was pushed.
- CI passed on the first run: secret scan clean over the full history, lint clean, all five migrations applied from scratch and 172 tests passed with none skipped.
- The workflow's actions were then moved to their current major versions, because GitHub warned that the older ones target a retired Node.js.

**This closes M0.** M1 still lacks the fixture from a real page, which waits on `RADAR_CONTACT`.

**Reminder.** GitHub disables scheduled workflows in a public repository after 60 days without activity. No scheduled workflow exists yet. M10 monitoring has to watch for this.

## November 19, 2026 — M1 Core library

**Built**

- `collectors/base.py`: the fetcher, the archive and the collector run loop.
  - The fetcher refuses a source with no source note, a restricted source and, unless a person runs it by hand, a manual source.
  - robots.txt is read before every request and again on every host a redirect leads to. An unreadable robots file counts as no. There is no switch to skip the check.
  - One request per host every 5 seconds, longer if robots.txt sets a crawl delay. Retry with backoff on server errors. A 401, 403, 451 or repeated 429 stops the run and is never retried.
  - Conditional requests with ETag and Last-Modified, a 50 MB size cap and a user agent that names the collector and the contact address in `RADAR_CONTACT`.
  - The archive stores each original under its SHA-256 hash with URL and retrieval time. Local disk only for now.
- `pipeline/extract.py`: text from HTML and PDF. The kind is read from the bytes, not the header. A PDF with no text layer is flagged for character recognition, which is M8 work.
- `pipeline/store.py` and the `collector_runs` table: every run is logged with its status, counts and error. Documents are stored once per source and hash.
- A sample collector runs end to end on synthetic fixtures: fetch, archive, extract, store, log.
- 67 new tests. 172 in all. None touches the network.

**Changed from the first draft**

- Python's built-in robots parser ignores wildcards and rule length. It would have allowed paths that the Texas Comptroller's `Disallow: /*/` rule forbids. Replaced with Protego, which follows RFC 9309. Tests cover the Comptroller's pattern.

**Verified live**

- State of Michigan website terms bar automated access without a written agreement. Three Michigan feeds are now marked restricted. See `docs/sources/mi_state_of_michigan_terms.md`. **This needs the owner's decision before M3.**
- Texas Comptroller robots rules allow `/taxes/` and `/economy/`, and the site says its information is public domain. See `docs/sources/tx_comptroller_data_centers.md`.

**Not done: waiting on the owner**

- The sample collector has not run against a saved copy of a real page. That takes one live request to the Comptroller's data center list, and the fetcher will not make it until `RADAR_CONTACT` holds the project's public contact address.

**Still unverified**

- The fetcher against a real server. Every test uses a fake transport.
- The hosted archive backend. It comes with the Supabase project.
- A real PDF from a source. The PDF tests use small files written by the test helper.

## November 19, 2026 — M0 Scaffold

**Built**

- Repository layout from BUILD_PLAN.md section 4, `CLAUDE.md`, MIT license, a `.gitignore` that keeps secrets, dumps and raw archives out.
- Config files with strict validation: 22 feeds in `sources.yaml`, the 30 Texas counties, all 83 Michigan counties, keywords and placeholder scoring. Every feed starts as `method: manual`. The loader refuses to mark a source automated unless it has a verification date and allowed robots status.
- Four migrations for the section 5 tables with PostGIS and row level security on every table.
- 96 policy tests, written before the policies, plus 9 config tests. They cover every rule in section 7.
- CI workflow: secret scan, lint, a fresh migration run and the tests. A skipped database test fails CI.

**Additions to the plan's data model**

- `app_settings` holds `confirmations_required` (default 1) and `admin_gate_enabled` (default on). Policies cannot read YAML.
- `alerts.approved_by` and `approved_at`, `reviews.reversed_at`, `reversed_by` and `reversal_note`, `audit_log.actor_role` and `detail`, `sources.slug`.

**Rules the database enforces beyond the plan's wording**

- The service role cannot approve, suspend or remove a reviewer, cannot write a review and cannot change settings. Approval is never automated.
- Nobody changes their own reviewer status, administrators included. The admin role is granted only by the owner by hand in SQL.
- A standing rejection blocks publication until an administrator reverses it.
- Reversing a confirmation takes a published alert down if it no longer has enough confirmations.
- A subscriber's address is copied from their account, so nobody can subscribe someone else's email. Administrators cannot read subscriber rows.
- The audit log cannot be updated, deleted or truncated.

**Verified live**

- Migrations apply from scratch to the local Supabase Postgres 17 and all 105 tests pass.
- The policy tests fail when a guard is switched off. Checked by disabling the reviewers, alerts and reviews guards and RLS on subscribers, one at a time.
- County FIPS codes come from the Census file `national_county2020.txt`.
- GitHub documents that scheduled workflows can be delayed or dropped under load, and that in a public repository they are disabled after 60 days without repository activity.
- Supabase lists the free plan at 500 MB with a pause after one week idle, and Pro at $25 with extra projects from $10.
- FracTracker's terms and robots rules. See `docs/sources/us_fractracker.md`.

**Texas county recount: differs from the plan. Decided later the same day: keep the plan's five.**

FracTracker's top five counties outside the organization's 25 are Dallas (27), Bexar (26), Williamson (13), Collin (11) and Tarrant (9). The plan's five are Dallas, Taylor, Bexar, Travis and Harris. In FracTracker, Travis has 6, Harris 3 and Taylor 1. `config/counties_tx.yaml` was not changed. Details and caveats are in the source note.

**Still unverified**

- The terms of every source in section 6 except FracTracker.
- Esri's terms for the ArcGIS host that serves the FracTracker layer.
- Whether the hosted Supabase project behaves like the local one for default privileges. The migrations revoke and grant explicitly so it should not matter.

**Open decisions for later milestones**

- M9 names control counties, and the 30-county set has none.
- The subscriber confirmation step (who sets `confirmed_at`) and the unsubscribe-by-token call are M7 work. Today no user can set `confirmed_at`.
- The local database uses ports 55320 to 55329 so it can run beside another Supabase project.
