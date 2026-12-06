# IM3 Open Source Data Center Atlas, public water service areas

- Source id: `us_im3_water_service_areas`
- Site: https://immm-sfa.github.io/datacenter-atlas/
- Checked: December 5, 2026
- Result: **allowed. Switched on December 6, 2026,** on the owner's word to go live. The areas are a U.S. Geological Survey data release the Survey marks CC0 1.0, and the atlas's site publishes no robots file. It runs once a month, on the 20th at 09:15 UTC, after the transmission tiles so the two never ask the host at once.
- Layer: context

## What it is

One of the layers the atlas draws over its own map: the land each public water supplier served, as the U.S. Geological Survey mapped it for 2017. Each area carries one field, the name the Survey gives it.

The owner asked on December 5, 2026 to put as much of the atlas's information and functions on the radar as is allowed. See `us_im3_data_center_atlas.md` for the atlas itself.

## What was verified

- **The publisher and the citation.** Buchwald, C.A., Houston, N.A., Stewart, J.S., York, B.C., and Valseth, K.J., 2022, Public-supply water service areas within the conterminous United States, 2017: U.S. Geological Survey data release, https://doi.org/10.5066/P9I22Z24. The atlas's About text cites it.
- **The terms.** The Survey's catalog page for the release marks it CC0 1.0 Universal. The release's metadata file gives access constraints as none and use constraints as none. Both were read with a web reading tool, not by a program of the radar's.
- **What the Survey says the areas are.** Areas for community water systems, standing for service between 2010 and 2020. A community water system has at least 15 connections used by year-round residents or serves at least 25 of them. The release is version 1 and the metadata plans no update.
- **Robots rules.** `https://immm-sfa.github.io/robots.txt` answered 404. The host publishes none.
- **How the atlas serves the areas.** As map tiles: `tiles/usgs_water_supply/{z}/{x}/{y}.pbf`, zoom 0 to 11, with a description at `tiles/usgs_water_supply/metadata.json` (3,824 bytes, SHA-256 `33cc512001f60685738124b8b71f0043dabfeea40886855fd082d64b710aaa28`). The description counts 18,806 areas nationwide and one field, `WSA_NAME`. The site gave November 14, 2026 as the last change.
- **The tiles for the radar's maps.** The same 91 positions at zoom 8 as the transmission lines. The atlas serves a tile at 87 of them. The four without one are 64/88 and 65/88 over Lake Superior and 55/106 and 56/107 along the Rio Grande. All 87 were read once, five seconds apart: 614,598 bytes in all, the largest 48,721.
- **What they hold.** Cut to each tile's own square:

| Around | Pieces of area | Names |
|---|---|---|
| Texas | 4,657 | 2,507 |
| Michigan | 801 | 528 |
| Loudoun and Prince William | 366 | 236 |

An area is cut where it crosses a tile's edge, so one area can be several pieces. Every piece carries a name in the tiles.

## The name is the Survey's, and it can be a wholesaler's

This was found on the first look at a real place and it changed the wording on the site.

- For Ashburn, Sterling, Manassas and Gainesville the tiles give one name: Fairfax County Water Authority. None of the 236 names around the two Virginia counties holds the word Loudoun.
- Loudoun Water's own site says it provides drinking water to households in Loudoun County and calls Fairfax Water its wholesaler.
- So the name on the Survey's map there is the seller of the water and not the utility that bills the place. Why the Survey's map reads that way was not established. Its catalog page says the areas are built from joined map units.

What the site does about it: every sentence says whose name it is. "The U.S. Geological Survey's 2017 map puts the marker in the water service area it names …". The note under it says the name can be a wholesaler's and not the utility that bills a place. The method page gives the Ashburn case.

## What the radar does with them

- **A layer on the map.** A reader turns it on. Inside a county, a click on an area gives the name on the Survey's map.
- **One sentence under an alert's map.** The area the marker falls in by the Survey's name, or that the map shows none there at the detail the radar keeps.
- **Never a signal.** An area makes no signal, joins no site and counts toward no county's shade. Nothing from this layer is written into a radar record.

## How the collector works

See `collectors/us/im3_atlas_tiles.py`, `collectors/mvt.py`, `water_service_areas` in `pipeline/context.py` and the map in `web/src/components/HeatMap.tsx`. The steps are those in `us_im3_transmission_lines.md`. The set is `water_service_areas`: a part for each state, with the state's names once and each piece as the number of its name and its rings.

## Names

The names are those of regulated public water systems, as a federal agency publishes them. The radar shows them as given.

- 3,266 different names across the three states' tiles.
- 389 of them carry no word that marks a town, a company or a system. All 389 were read on December 6, 2026. Nearly all are towns.
- One reads as a person's name alone. It is held back: `HELD_NAMES` in the collector, kept as a hash so the public file does not print it. Its area is still drawn and the site says its name is not shown. Nobody has looked up what the system is.
- The other 2,877 carry such a word, as in a mobile home park or a supply corporation under a family name. They were not read one by one. Those are names of businesses and systems, and they show.

## What was not verified

- The areas against any utility's or state's own map.
- Any boundary's date. The Survey says 2017, from service between 2010 and 2020. Boundaries have moved since.
- Why some areas carry a wholesaler's name, and how many do.
- The layer on a real phone. It was checked at a phone's width in a desktop browser.

## Known gaps

- **The smallest areas are lost at this detail.** The tile set's description counts 731 shapes nationwide too small to draw at zoom 8. The tile maker's manual says it joins such shapes into small squares. A place inside a very small system can read as inside none, which is why the sentence says "at the detail the radar keeps".
- **Coverage follows tiles, not borders,** as with the transmission lines.
- **An area says who piped water there in 2017.** It says nothing about how much water there is, who holds the rights, or whether a system can take a large new customer.
- **A tile the atlas stops serving stays in the set** until a person clears its stored copy.

## For the owner

- **Switched on December 6, 2026,** with the transmission lines. Its workflow is `.github/workflows/collect-us-im3-water-service-areas.yml`.
- **The names.** One is held back. Say if more should be, or if all should wait until a person has read them, as operators did on the built data centers.

## Requests made, December 5 and 6, 2026

- immm-sfa.github.io: 87 water tiles and the description, once each, five seconds apart, with the radar's user agent.
- usgs.gov: the release's catalog page, read once with a web reading tool.
- loudounwater.org and fairfaxwater.org: a web search limited to the two sites, for who supplies Ashburn.
- December 6, 2026, the first hosted run: the description and the 91 tile positions once, at the radar's usual pace. 87 tiles and the description were stored. The four positions without a tile answered as before.
