# IM3 Open Source Data Center Atlas, transmission lines

- Source id: `us_im3_transmission_lines`
- Site: https://immm-sfa.github.io/datacenter-atlas/
- Checked: December 5, 2026
- Result: **allowed. Switched on December 6, 2026,** on the owner's word to go live. The lines are OpenStreetMap's under the Open Database License and the atlas's site publishes no robots file. It runs once a month, on the 20th at 08:40 UTC.
- Layer: context

## What it is

One of the layers the atlas draws over its own map: high-voltage power lines across the United States. The atlas's About text says the lines come from OpenStreetMap. Each line carries one field, its voltage in volts, where a volunteer has mapped one.

The owner asked on December 5, 2026 to put as much of the atlas's information and functions on the radar as is allowed. See `us_im3_data_center_atlas.md` for the atlas itself.

## What was verified

- **Where the lines come from.** The atlas's About text names OpenStreetMap. The tiles agree: the field is `voltage`, in volts, the way OpenStreetMap tags it. The atlas's own notes show a second way to build this layer, from a federal file whose field is `VOLT_CLASS`. The collector reads the tile set's description first and stops if the field is not `voltage`, so a set made the other way is never read under OpenStreetMap's terms.
- **The license.** OpenStreetMap's data is under the Open Database License 1.0. Credit the contributors, say the data is under the license, and keep an adapted database that is given out under the same license.
- **Robots rules.** `https://immm-sfa.github.io/robots.txt` answered 404. The host publishes none.
- **How the atlas serves the lines.** As map tiles: `tiles/transmission/{z}/{x}/{y}.pbf`, zoom 0 to 11, with a description at `tiles/transmission/metadata.json` (2,319 bytes, SHA-256 `7e4757d3ca2c85334bc22eb42eda30c60ca2d92d793bb839efe4546a66e3b836`). The description counts 267,773 lines nationwide. The site gave November 14, 2026 as the last change.
- **Zoom 8 holds each line as it is.** The description says how each zoom was made. At zooms 0 to 5 the tile maker merged crowded lines, and a merged line carries one line's voltage for all of them. At zoom 8 it merged none. The atlas's own map draws lines from tiles no deeper than zoom 8. The collector stops if the description ever says lines were merged or left out at zoom 8.
- **The tiles for the radar's maps.** 91 tile positions at zoom 8 touch a county on the radar's maps: 58 for Texas, 29 for Michigan and 4 for Loudoun and Prince William in Virginia. The atlas serves a tile at 85 of them. The six without one are 64/88 and 65/88 over Lake Superior and 53/106, 54/106, 55/106 and 56/107 along the Rio Grande. All 85 were read once, five seconds apart: 1,218,866 bytes in all, the largest 93,207.
- **What they hold.** Cut to each tile's own square, so nothing is counted twice:

| Around | Stretches of line | Under 200 kV | 200 to 339 kV | 340 kV and up | No voltage |
|---|---|---|---|---|---|
| Texas | 29,567 | 22,145 | 844 | 4,425 | 2,153 |
| Michigan | 20,073 | 16,566 | 189 | 1,689 | 1,629 |
| Loudoun and Prince William | 4,112 | 1,769 | 1,392 | 312 | 639 |

A line is cut where it crosses a tile's edge, so these are stretches and not whole lines.

- **One place checked by hand.** For a marker at Ashburn the site said the nearest line is a 230 kV line about 150 meters away. A second calculation from the raw tile gave 165 meters to a 230 kV line.

## What the radar does with them

- **A layer on the map.** A reader turns it on. Lines of 200 kV and more are drawn wider. Inside a county, a click near a line gives its voltage.
- **One sentence under an alert's map.** The nearest line within 5 km of the marker and its voltage, or that the map draws none that near. The sentence ends by saying a line near a place is not a sign of a data center.
- **Never a signal.** OpenStreetMap is not a public record. A line makes no signal, joins no site and counts toward no county's shade. Nothing from this layer is written into a radar record.

## How the collector works

See `collectors/us/im3_atlas_tiles.py`, `collectors/mvt.py`, `transmission_lines` in `pipeline/context.py` and the map in `web/src/components/HeatMap.tsx`.

1. Once a month, read the tile set's description. Stop if it has changed in a way that matters: the layer, the field, the format, the address, zoom 8 missing, or lines merged at zoom 8.
2. Ask for the 91 tile positions, at the radar's usual pace. A position with no tile answers 404 and is noted, not an error.
3. Store each tile as served, with its address, size, hash and the date the site says it last changed. A tile that cannot be read stops the run.
4. Processing reads the newest copy of every tile, cuts each line to its tile, and writes one set to `public.context_sets` as `transmission_lines`: a part for each state, each line as its voltage and its path in whole steps of the zoom 8 grid. A place read back from it is good to about 40 meters.
5. The site asks for one state's part at a time, through `context_part`, and only when a reader turns the layer on or opens an alert that has a place.

## What was not verified

- The lines against any utility's or agency's map. A line nobody has drawn is missing. A drawn line may have been taken down or rebuilt.
- The voltages. They are volunteers' tags. About 7 in 100 stretches in Texas carry none.
- Whether a line can serve a new customer. The map shows where a line runs and nothing about capacity or a connection.
- The layer on a real phone. It was checked at a phone's width in a desktop browser.
- How the map behaves on a slow connection. Texas's part is about 1.4 MB before compression.

## Known gaps

- **Coverage follows tiles, not borders.** The layer runs a little past a state's edge and stops. In Virginia it covers the four tiles around the two counties the radar watches, which takes in much of the Washington area.
- **The nearest-line sentence looks only inside those tiles.** A marker close to the edge of coverage can have a nearer line just outside it.
- **A tile the atlas stops serving stays in the set** until a person clears its stored copy. The newest copy of each tile is used, and a missing answer is a note.
- **An alert's page loads its state's part** to write the sentence. That is the same 1.4 MB for a Texas alert. A small database function that answers for one place would be lighter. It is not built.

## For the owner

- **Switched on December 6, 2026:** `method: http` in `config/sources.yaml`, the collector's line in `collectors/run.py` and `.github/workflows/collect-us-im3-transmission-lines.yml`. To switch it off, undo those three.
- **The license reaches what the radar gives out.** The set the map fetches is an adapted database under the Open Database License. The set says so, and so do the map's key and the method page.

## Requests made, December 5 and 6, 2026

- immm-sfa.github.io: 85 transmission tiles and the description, once each, five seconds apart, with the radar's user agent. Robots had answered 404 earlier the same day.
- GitHub, through its API: the atlas's source, to read how its map loads this layer.
- December 6, 2026, the first hosted run: the description and the 91 tile positions once, at the radar's usual pace. 85 tiles and the description were stored. The six positions without a tile answered as before.
