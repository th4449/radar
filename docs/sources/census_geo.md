# Census Bureau county outlines and ZIP code area points

Reference data for the public site, not a signal source. Read November 30, 2026.

- **County outlines:** `cb_2024_us_county_5m.zip`, the 2024 cartographic boundary file at 1:5,000,000, from https://www2.census.gov/geo/tiger/GENZ2024/shp/cb_2024_us_county_5m.zip. 2,982,952 bytes. SHA-256 `a867f8734059b45d1d54a0ba56189dd7e73c42eb451418fa56de44c35232614b`.
- **ZIP code area points:** `2024_Gaz_zcta_national.zip`, the 2024 Gazetteer file of ZIP Code Tabulation Areas, from https://www2.census.gov/geo/docs/maps-data/data/gazetteer/2024_Gazetteer/2024_Gaz_zcta_national.zip. 1,013,803 bytes. SHA-256 `7b85c04a131672f58b38a950eb82855d5fd4054f0bd9bc3f69aa28897a714e3d`.

## Terms and robots

Census Bureau data products are public domain. `www2.census.gov/robots.txt` names a handful of crawlers and bars them. It says nothing to other agents. The two files were fetched once each with the radar's agent, a few seconds apart.

## What the site makes of them

`scripts/build_geo.py` writes `web/public/geo/counties.json`, the 337 Texas and Michigan county outlines simplified to about 300 meters, and `web/public/geo/zips.json`, the center point of 10,863 ZIP code areas within 150 miles of either state. The heat map shades the outlines. The sign-up form measures from a ZIP's point to each county's edge to find the counties within the miles a subscriber chose.

## Limits

- A ZIP Code Tabulation Area follows a ZIP code closely but not exactly. A ZIP used only for post office boxes has no area and is not found.
- Distance is measured from one point in the ZIP, not from its whole area. A large rural ZIP can reach a county a few miles sooner or later than a person in it expects.
- The files are for 2024. Rebuild them when the Census Bureau publishes new ones.
