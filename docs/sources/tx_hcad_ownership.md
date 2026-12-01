# Harris Central Appraisal District ownership history

- Source id: `tx_hcad_ownership`
- File: https://download.hcad.org/data/CAMA/2026/Real_acct_ownership_history.zip
- Checked: December 1, 2026. Robots rules and terms are recorded in [tx_appraisal_districts.md](tx_appraisal_districts.md): `hcad.org` asks for a 3 second crawl delay and closes nothing, and `download.hcad.org` has no robots file.
- Result: **allowed, collected weekly from December 2026,** on the owner's word.
- Layer: signal (entity land purchase)

## What the file holds

One table, `ownership_history.txt`, tab-delimited, 125 MB unpacked, 1,628,415 rows on November 29, 2026: account, purchase date, owner name and site address. Most owners are people who own homes.

## How the collector works

See `collectors/tx/hcad_ownership.py`.

1. Once a week, ask for the zip with the last ETag. An unchanged file answers 304 and costs nothing.
2. Read the table. Keep rows bought in the last 180 days whose owner's name shows a company under the radar's rule in `pipeline/entities.py`: a legal form such as LLC, or a business word. A person, a trust, an estate or an unclear name is dropped before anything is stored.
3. Store that extract in place of the file, with the file's address, size and hash. The file is not kept. The source is marked `personal_rows`, because a company can be named for a person, so the extract is stored restricted.
4. Processing makes an `entity_land_purchase` signal for a purchase only when the owner gives the radar's usual reason: a data center term or code word in the name, or the owner on the Comptroller's registered data center list. The scoring file already gives that signal its points. Nothing about scoring changed.

## What was verified

- The file was read by hand on December 1, 2026, twice: once in the land and water experiment and once to build the test fixture. ETag `"8e5f80df5080dd1:0"`, 30,830,561 bytes, last modified November 29, 2026.
- The reader kept 8,908 company purchases from the last 180 days, about 1.2 MB as JSON. The newest purchase date was November 23, 2026. EdgeConnex Operations 5D LLC's purchase of July 16, 2026 is among them.
- The test fixture holds real company rows and invented names in place of every person.

## Limits

- No acreage. Acreage sits in a 139 MB file the fetcher does not read under its 50 MB limit.
- The purchase date is the appraisal district's, not the deed's. How long a deed takes to reach the weekly file was not measured.
- The folder is named for the tax year. In January the 2027 folder may not exist yet, and the run will fail until it does. That was not tested.
