# U.S. Drought Monitor county statistics

- Source id: `us_drought_monitor`
- Page: https://droughtmonitor.unl.edu/DmData/DataDownload/WebServiceInfo.aspx
- Checked: December 1, 2026
- Result: **allowed, collected weekly from December 2026.** County statistics come from a public web service with no robots limits, and the terms allow reuse with credit. The map's shape files are closed to scripts.
- Layer: context

## What was verified

- **Terms.** The Permission page at https://droughtmonitor.unl.edu/About/Permission.aspx says the map and data "are available and authorized for use by third parties, including by commercial and non-commercial entities."
- **Attribution required,** in the page's words: "The U.S. Drought Monitor is jointly produced by the National Drought Mitigation Center at the University of Nebraska-Lincoln, the U.S. Department of Agriculture, the National Oceanic and Atmospheric Administration and NASA. [Map / Data] courtesy of NDMC, via https://droughtmonitor.unl.edu." For this layer, use "Data courtesy of NDMC".
- **Robots, main site.** `https://droughtmonitor.unl.edu/robots.txt` closes `/data/`, `/nadmdata/`, `/webfiles/` and `/DmData/DataArchive.aspx` to all agents. The weekly shape files, pictures and PDFs sit under `/data/`. **A script may not fetch the drought polygons.**
- **Robots, statistics service.** `https://usdmdataservices.unl.edu/robots.txt` answered 404. That host publishes no robots file.
- **The service.** The web service page documents REST calls of the form `https://usdmdataservices.unl.edu/api/CountyStatistics/GetDroughtSeverityStatisticsByAreaPercent?aoi=TX&startdate=M/D/YYYY&enddate=M/D/YYYY&statisticsType=1`. A two-letter state code returns every county in the state. Area, percent of area, population, percent of population and the Drought Severity and Coverage Index are offered.
- **Two test calls,** 5 seconds apart, for the week of November 24, 2026, asking for CSV:
  - Texas: 254 rows, 23,188 bytes.
  - Michigan: 83 rows, 7,669 bytes.
  - 337 counties in all, the same count as the site's county outlines.
- **Fields.** `MapDate, FIPS, County, State, None, D0, D1, D2, D3, D4, ValidStart, ValidEnd, StatisticFormatID`. With `statisticsType=1` the classes are cumulative: D1 includes D2 through D4. Example row: Angelina County, Texas, 100% in D0, 100% in D1, 100% in D2, 52.44% in D3.
- **Updates.** Weekly. The map is dated Tuesday. The test rows were valid November 24 to 30, 2026. The home page linked maps for November 17 and 24.
- **History.** The service takes any date range, so a year of weeks is one call per state.

## What it would show on the map

Counties shaded by the worst drought class covering at least half their area, D0 to D4, for the latest week. A tooltip gives the share of the county in each class. A second view could count weeks in D2 or worse over the past year. Drought is context for water stress. It is not a signal.

## How the radar builds it

On the owner's word, December 1, 2026. See `collectors/us/drought_monitor.py` and `pipeline/context.py`.

1. Once a week, on Friday after the Thursday release, make two calls to the statistics service, one for `TX` and one for `MI`, for the past two weeks. At least five seconds apart.
2. Store each answer as it came. Keep the newest week in it.
3. Processing writes both states to `public.context_sets` as `drought`, each county with its six shares and the worst class covering at least half of it.
4. The map shades counties by that class when a reader picks drought, and shows the map date and "Data courtesy of NDMC" beside the key.

No shape files are used, so the closed `/data/` folder is never touched.

## Requests on December 1, 2026, after the first check

- usdmdataservices.unl.edu: two calls, Texas and Michigan, November 17 to December 1, saved as test fixtures.

## What was not verified

- Whether the service has rate limits. None are stated on the page.
- When in the week a new map date first appears in the service.
- The Permission page names NASA as a partner. Older credits seen elsewhere name only the center, USDA and NOAA. The page's current wording is the one to use.

## Requests made

- droughtmonitor.unl.edu: robots, the home page, the Permission page, the web service page and the GIS data page.
- usdmdataservices.unl.edu: robots and two statistics calls.
