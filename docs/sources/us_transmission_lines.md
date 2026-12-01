# High-voltage transmission lines and substations

- Source id: `us_transmission_lines`
- Page: https://www.dhs.gov/gmo/hifld (the federal source, now closed to the public). Fallback: https://www.openstreetmap.org/copyright
- Checked: December 1, 2026
- Result: **manual.** The federal file now sits behind a login, and every open copy found blocks scripts or needs a hand download.
- Layer: context

## What was verified

**HIFLD Open is gone.**

- DHS shut the public HIFLD Open portal on August 26, 2025. The Data Rescue Project portal gives that date for its archive. DHS's own HIFLD page, last updated September 4, 2025, now describes only HIFLD Secure.
- HIFLD Secure "contains commercially licensed and FOUO (for official use only) data". Access needs an account on the DHS Geospatial Information Infrastructure (GII), a profile and a signed Data Use Agreement. It is meant for homeland security missions. The radar does not qualify and will not apply.
- **Where the transmission layer went.** DHS published a crosswalk of all 306 HIFLD Open layers when it closed the portal. The DHS copy now answers "Item does not exist or is inaccessible". A copy saved by the blog At These Coordinates was read instead (61,689 bytes). Its row for "Transmission Lines" reads: status Migrated, new home "GII Portal", DUA required No, GII access required Yes, agency Department of Energy. "Power Plants", "Electric Retail Service Territories", "Control Areas" and "Electric Planning Areas" have the same status.
- **Substations.** There is no substations row in the crosswalk. An OpenStreetMap forum thread says the HIFLD substation file was withdrawn from public view before the shutdown. That was not confirmed at a federal source.
- **The old open service is dead.** One request to the former HIFLD Open feature service for transmission lines (`services1.arcgis.com/Hp6G80Pky0om7QvQ/.../Transmission_Lines_gdb/FeatureServer`) returned "Invalid URL".

**The archived copy named in the build plan.**

- The build plan points to a DataLumos archive, project 240591, "HIFLD OPEN Transmission Lines", taken August 26, 2025. The Data Rescue Project lists its size as 0.0768 GB, about 77 MB.
- DataLumos answered our plain request with a Cloudflare "Just a moment..." challenge (HTTP 403). We did not retry. Its robots file sets `Content-Signal: search=yes,ai-train=no,use=reference` for all agents and bars named AI crawlers, ClaudeBot among them.
- The archive is frozen at August 2025. It will not be updated.
- The license on the HIFLD file itself was not read. It was not reachable.

**EIA's U.S. Energy Atlas.**

- EIA's old map layer page, `eia.gov/maps/layer_info-m.php`, now redirects to https://atlas.eia.gov/search.
- A Kentucky state map service cites the atlas's transmission layer as `atlas.eia.gov/datasets/geoplatform::electric-power-transmission-lines`. The `geoplatform::` part names the HIFLD organization as owner, not EIA. So the atlas showed the HIFLD layer. With that layer moved behind the GII login, the atlas copy is likely gone too. Not confirmed.
- `atlas.eia.gov/robots.txt` sets `Crawl-delay: 60` and closes `/sites/`, `/admin/`, `/sessions/`, `/groups/`, `/people/` and `/workspace/`. Five searches of the atlas's catalog were made at least 60 seconds apart. Neither catalog search returned a transmission dataset from EIA. The atlas pages are built in the browser, so the plain HTML says nothing.

**OpenStreetMap, the fallback.**

- **License.** OpenStreetMap data is under the Open Data Commons Open Database License (ODbL) 1.0. The copyright page says anyone may "copy, distribute, transmit and adapt our data, as long as you credit OpenStreetMap and its contributors". A derived database may be shared "only under the same license".
- **Attribution required.** Credit OpenStreetMap with its attribution notice, and make clear the data is under the ODbL. The standard notice is "© OpenStreetMap contributors".
- **What share-alike means here.** A GeoJSON file of lines cut from OpenStreetMap is a derived database. If the site serves it, that file must be offered under the ODbL with the credit. The rest of the site is not affected.
- **Geofabrik extracts.** `download.geofabrik.de/robots.txt` closes `*.osm.pbf`, `*.shp.zip`, `*.osm.bz2` and update files to all agents. A script may not fetch them. On December 1, 2026 the Texas extract was 696 MB and the Michigan extract 304 MB. Both are over our 50 MB limit and neither was downloaded. The pages say "License: ODbL 1.0" and the files update daily.
- **Overpass API.** `overpass-api.de/robots.txt` closes `/api/` to all agents. A script may not query it.

## What it would show on the map

Lines of 69 kV and up, colored by voltage class, with substations as small squares. It shows where heavy power already runs. Data centers cluster near 345 kV lines and large substations. The layer is context. It never marks a site.

## How the site would build it

No build is possible without a person.

1. A person downloads the Texas and Michigan extracts from Geofabrik by hand in a browser. Robots rules bind scripts, not people.
2. A script reads the local files and keeps ways tagged `power=line` with a voltage of 69,000 or more, plus `power=substation`.
3. It clips them to the two states, simplifies the lines to about 300 meters and writes `web/public/geo/power_lines.json`, as `scripts/build_geo.py` does for counties.
4. The file is published under the ODbL, with "© OpenStreetMap contributors" and an ODbL link on the map and in the file.

Size after filtering was not measured. It should be a small fraction of the extracts, since most of an extract is roads and buildings.

## What was not verified

- Whether the DataLumos archive needs a login once past the challenge, and what license it carries.
- Whether atlas.eia.gov still lists any transmission layer.
- Whether DOE, which the crosswalk names as the agency, publishes the transmission file anywhere public.
- How complete OpenStreetMap's power lines and voltage tags are in Texas and Michigan. Coverage is known to vary by area.
- Whether HIFLD substations were ever public in 2025.

## Requests made

- dhs.gov: robots and the HIFLD page, 2 requests.
- geoplatform.maps.arcgis.com: robots and the crosswalk item, 2 requests.
- atcoordinates.info: robots and the crosswalk copy, 2 requests.
- atlas.eia.gov: robots and 5 catalog searches, each at least 60 seconds apart.
- services1.arcgis.com: 2 requests, the old HIFLD service and a services list that turned out to belong to Massachusetts, not EIA. No more are made, given Esri's terms. See [us_fractracker.md](us_fractracker.md).
- datalumos.org and portal.datarescueproject.org: 2 requests each.
- download.geofabrik.de: robots and 4 page requests. overpass-api.de: 2. openstreetmap.org: 1.
