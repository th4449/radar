# Launch checklist

BUILD_PLAN.md milestone M10. Written November 23, 2026. **The radar runs on a schedule since November 27, 2026.** No email is sent. The site's pages are public since November 27, 2026, with no alert on them and no working sign-in. A hosted database exists since November 25, 2026. It holds 222 documents. Since November 26, 2026, the switch `RADAR_LIVE` is true and both secrets are set: the archive's key and the database's address. **Nothing now stands between a started workflow and a real run.** A collect workflow started on GitHub asks its source for records and keeps them. None has a schedule. **All seven have been started,** all on November 26, 2026, on the owner's word: the payers collector, which stored one page, ERCOT's large load reports, which stored 18 files, the ERCOT planning group, which stored 5, TCEQ's pending air permit lists, which stored 2, the state well reports, which stored one extract, Legistar agendas, which stored 70 records for nine governments, and agendas on 57 governments' own sites, which stored 61 lists and 63 files. **Processing ran twice** the same day, the second time after the Comptroller's list was stored: 81 signals and 8 sites, 7 of them in the reviewers' queue, nothing public. **The monitor ran twice** the same day. The second time, after the Comptroller's list was stored, every source was `ok`.

Each line says who does it. **Owner** means a decision or an action that section 11 of the build plan keeps for the owner. **Session** means work a build session can do once the owner has said yes to what it rests on.

## 1. Decisions that wait for the owner

Nothing below starts without a yes to its line.

- [x] **Owner.** Create the hosted Supabase project. The owner said yes on November 25, 2026, to the price Supabase quoted that day: 10 dollars a month in the owner's organization, which is on the Pro plan. A session created it, named `radar`, in the us-east-1 region.
- [ ] **Owner.** Add the secrets as GitHub and Supabase secrets. None goes in the repository. See part 3. `RADAR_ARCHIVE_KEY` was added on November 26, 2026. `RADAR_DATABASE_URL` was added the same day by the owner: a reset of the database password in the dashboard, then `drafts/set_database_url.py`, which checked that the address connects before it set the secret. A session had tried first and Supabase refused: its guard lets no one change the owner role's password with SQL. Still to add: `RESEND_API_KEY`, when email is wanted.
- [ ] **Owner.** Turn on real email, and choose the provider's tier. The email job only does dry runs today.
- [x] **Owner.** Make the site public: host it and point a name at it. Done on the owner's word, November 27, 2026 (UTC): the pages are public at `standuptocorruption.org/radar`. No domain was bought and no DNS was changed. Every page carries `noindex` and nothing links to it yet. **Signing in does not work yet:** the hosted project's sign-in settings need the public address, and sign-in emails reach only the project's team until real email is set up.
- [x] **Owner.** Create the first administrator by hand, outside the repository. There is no self-service path to that role. Done November 27, 2026: the owner signed in on the public site and applied, and the one pending row was made an approved administrator by the owner's hand, on the owner's word. The audit log holds it.
- [ ] **Owner.** Approve each reviewer. Never automated.
- [x] **Owner.** Put the collectors, processing and the monitor on a schedule. The owner gave the go-ahead on November 27, 2026.
- [ ] **Owner.** Adopt the reviewer terms at `/review/terms/`. They are a draft.
- [ ] **Owner.** Keep or change the review threshold of 3 and one confirmation for an alert. Both are working numbers. See [findings_tx.md](../backtest/findings_tx.md).

## 2. Built, and waiting for the hosted project

The owner said on November 23, 2026 to build everything before putting anything online. These were built that day. **None has run against a hosted service.** The hosted database of November 25, 2026 held the schema and no row until the first real run of November 26, 2026. Each is switched on by a setting only the owner can make.

- [x] **A place for the archive in the hosted project.** One private bucket in the project's storage, made by a migration. Tried against the storage service's local copy. `collectors/hosted_archive.py`.
- [x] **Real runs in the workflows.** Every collector workflow is a dry run unless the repository variable `RADAR_LIVE` is the word true. No commit can switch it.
- [x] **A workflow for processing,** started by hand, and only when `RADAR_LIVE` is true.
- [x] **A sender for real email,** behind three locks: the variable `RADAR_EMAIL_LIVE`, the secret `RESEND_API_KEY`, and the site's address and the from address in `config/email.yaml`. `pipeline/email_sender.py`. Not run against the provider.
- [x] **A backup command and a restore trial.** `scripts/backup.py`. Tried on the history database on November 23, 2026: 5,919 documents were dumped, restored into a scratch database and counted back whole. Not tried on a hosted database.

- [x] **A way to enter a record a person read by hand.** `python -m pipeline.hand_entry` takes the record's saved file and its facts, keeps the file with its hash and makes one signal. **No source is marked for it.** See part 2b.

## 2a. Not built yet

- [x] **Hosting for the site.** Live since November 27, 2026 (UTC) at `standuptocorruption.org/radar`, served from inside the organization's own site. That site's build takes this repository at the commit pinned in its `radar.json`, builds it for `/radar` and serves the pages as its own. **A push here changes nothing public. The pin does.**
- [x] **A build that works under `/radar`.** Built November 26, 2026. `RADAR_BASE_PATH=/radar npm run build` builds the site for that path. Every link, redirect and sign-in return address goes through one helper, a test fails on an address written by hand, and CI builds the site both ways and reads the `/radar` build for any address that points outside it. **Still to do when the site is hosted:** the hosted project's sign-in settings need the public address and its two return addresses, `/radar/account/` and `/radar/review/`, before a sign-in link works. That is a setting in the hosted project and the owner's.

## 2b. Sources a person may enter by hand

- [ ] **Owner.** Mark each source a person may read and enter, with `hand_entered: true` in `config/sources.yaml`. None is marked.
- A records release is a different thing and has its own mark, `released`. See "Loading a records release" in `docs/runbook.md`.
- Entering by hand is not a way around a site's terms. **A source whose terms bar storing its content stays unmarked.** The Texas public notice site's terms bar putting its content in any database or archive.
- The State of Michigan's reply of November 20, 2026 said no agreement is needed to use its pages when a person reads them. Its three feeds are the likeliest to mark: the commission's dockets and the two EGLE feeds. The owner decides.

## 3. Secrets and settings

| Name | Where | For | Exists |
|---|---|---|---|
| `RADAR_CONTACT` | GitHub variable, not a secret | The public contact address in every request | **Yes.** Set November 25, 2026, on the owner's word |
| `RADAR_LIVE` | GitHub variable | The word true switches the workflows from dry runs to real runs. **The owner's switch** | **Yes, and it is true.** Set November 26, 2026, on the owner's word. A workflow started now is a real run |
| `RADAR_DATABASE_URL` | GitHub secret | Collectors, processing, the email job and the monitor write and read the database | **Yes.** Set November 26, 2026, by the owner. The session pooler's address, which answers on IPv4. A new database password means setting it again |
| `RADAR_ARCHIVE_URL` | GitHub variable | The hosted project's address, for the archive | **Yes.** Set November 25, 2026, on the owner's word |
| `RADAR_ARCHIVE_KEY` | GitHub secret | The project's service key, which alone reads and writes the archive's bucket | **Yes.** Added November 26, 2026, on the owner's word. It is the project's older `service_role` key. It went from Supabase's tool straight into GitHub and was never shown or written to a file. Supabase says it is retiring this kind of key in early 2027: replace it before then with a secret key from the project's API key settings |
| `PUBLIC_SUPABASE_URL`, `PUBLIC_SUPABASE_ANON_KEY` | Site build | Sent to every browser. The anonymous key reads one view | No |
| `RADAR_EMAIL_LIVE` | GitHub variable | The word true lets the email job send. **The owner's switch** | No |
| `RADAR_ADMIN_NOTICE_LIVE` | GitHub variable | The word true lets the hourly job email administrators when a person applies to review. **The owner's switch,** apart from `RADAR_EMAIL_LIVE` | No |
| `RESEND_API_KEY` | GitHub secret | Sending alerts | **Yes.** Set November 30, 2026 (UTC), by the owner at a hidden prompt. Never shown to a session or written to a file |
| `site_url`, `from_address` | `config/email.yaml` | The links in every email, and the address they are from. The provider sends only from a domain the owner has proved | **Yes.** Set November 29, 2026, after the owner proved `standuptocorruption.org` to the provider. The file alone sends nothing |
| `ANTHROPIC_API_KEY`, with `RADAR_TRIAGE` and `RADAR_TRIAGE_MONTHLY_CAP_USD` | GitHub secret and variables | Optional model triage. Off by default. The radar works without it | No |

## 4. Before the first real run

- [x] **Session.** Apply every migration in `db/migrations/` to the hosted database, in order. Done November 25, 2026 with `supabase db push`: all 14, the ledger under the files' own numbers. A dump of the hosted schema is the same as the local one's, line for line.
- [x] **Session.** Run the policy tests against the hosted database or a copy of it. They are the proof that a pending reviewer cannot confirm, a user cannot approve themselves and the anonymous key reads only `public_alerts`. **Not run on the hosted database:** they need its address, which is a secret, and they write test rows. They pass on the local database, whose schema is the same. Asked with the public key on November 25, 2026, the hosted API gave `public_alerts` and refused every table tried. **Compared read-only on November 26, 2026:** every policy, grant, trigger, function, view, role power and constraint in the radar's schemas is the same on the hosted database as on the local one, 14 kinds, by count and digest. That shows the same rules are installed. It is not the tests run there. **Run the same day,** by the workflow `policy-tests.yml`, which runs the four policy files on the hosted database in transactions that roll back and counts every table before and after: 143 of 159 cases passed, among them all of `test_policies.py`, and nothing was left. 16 cases about the study's payers did not reach their check, because the tests' own data collided with real payers. **Run again after the fix: all 159 cases passed on the hosted database, and nothing was left.** The workflow is for the owner's word each time and has no schedule.
- [ ] **Owner.** Check the settings table: one confirmation required, and **the approval gate on**. Read on November 25, 2026: one confirmation, the gate on. While it is on, only an administrator can publish an alert.
- [x] **Session.** Run each collector once by hand as a real run, one at a time, and read its log. A refusal ends that source: record it and do not run it again. **Seven of seven are done,** all on November 26, 2026 and all `ok`: `us_qpq_data_center_payers`, one page stored, `tx_ercot_large_load`, 18 files stored, `tx_ercot_rpg`, 5 stored, `tx_tceq_air_pending_legacy`, 2 stored, `tx_twdb_well_reports`, one extract of 8,358 rows stored, `tx_agendas_legistar`, 70 records stored, and `tx_agendas_own_sites`, 124 stored with no site refusing.
- [x] **Owner.** Save the Comptroller's list by hand and store it. See [runbook.md](runbook.md). Done November 26, 2026 with `scripts/store_by_hand_hosted.py`, which asks for the database password at a hidden prompt and reads the archive's key from Supabase's tool: 195 registrations stored. Due again in a month. Processing read it the same day.
- [x] **Session.** Run processing once and read what it made. Done November 26, 2026: `ok`, 202 documents, 46 signals, 5 sites, 4 in the queue, no errors. A second run the same day, after the Comptroller's list was stored: `ok`, 35 more signals, 8 sites, 7 in the queue. No signal was checked by hand against its record. Expect sites in the reviewers' queue: at the bar of 3, a record that says "data center" reaches a reviewer by itself.
- [x] **Session.** Run the monitor. Every watched source should be `ok`. Done November 26, 2026: the seven collectors and processing are `ok`. The Comptroller's list was `due_by_hand`, so the job ended as failed, as designed. Run again the same day after the list was stored: 0 of 8 sources need a person, and the job ended green.

## 5. Sources on the day

Read from `config/sources.yaml` and the notes in `docs/sources/` on November 23, 2026.

- **Read by a job:** Legistar agendas for 9 governments, agenda files on 57 governments' own sites, the ERCOT planning group, ERCOT large load totals, TCEQ pending air permits and state well reports. Since November 25, 2026 also the QPQ Tracker's study page, once a month, for its list of payers.
- **Saved by a person:** the Comptroller's list of registered data centers, once a month.
- **Answered:** the PUC, on November 30, 2026: public filings are for public use, and downloads must be throttled. A collector was written on November 30, 2026, at one request every five seconds. It is scheduled only once the owner says to push it.
- **Waiting on an answer to a letter:** Texas public notices, the Comptroller's local agreements, TDLR registrations, CivicPlus agenda platforms, two Michigan feeds and, since November 25, 2026, five Michigan governments whose terms are held and Revize, for 24 Michigan sites. No collector reads them. FracTracker has been asked whether its data may be used as it is.
- **Refused:** the Michigan Public Service Commission.
- **Michigan's local agendas are read since November 30, 2026,** in six counties of 83, on the owner's word. The site says which six and that the other 77 are not read. No statewide Michigan source is read.

## 6. Launch day

- [ ] **Owner.** Give the go-ahead for each of: the schedules, real email, the public site.
- [x] **Session.** Add the schedule lines to the workflows, at each source's cadence in `config/sources.yaml`. The account that adds them is the one GitHub emails when a scheduled run fails. Done November 27, 2026: two daily, three weekly, two monthly. The times are in [runbook.md](runbook.md).
- [x] **Session.** Schedule the monitor once a day, after the collectors. Done November 27, 2026: processing at 13:20 UTC and the monitor at 14:30, both after every collector has had its full time.
- [ ] **Owner.** Send one real alert email to yourself first. Check the unsubscribe link and the postal address.
- [ ] **Owner.** Open the public site signed out. It should show confirmed alerts and nothing else.

## 7. The first 30 days

- [ ] **Owner.** Approve each alert before it goes public. The gate does this in the database.
- [ ] **Owner.** Read the monitor's result each weekday. See the runbook for what each state asks of you.
- [ ] **Owner.** After 30 days, decide whether to lift the gate. It is one setting, which the owner changes in the database. The administrator's desk shows it and the change is logged.

## Not verified for this list

- **Prices.** The Supabase, email and hosting prices were not checked on the day this was written.
- **That the sign-in emails will arrive for everyone.** The owner reported on November 30, 2026 that a sign-in link arrived through the hosted project's own mail settings, which now send through the organization's verified domain. One sign-in, by the owner. A stranger's has not been seen.
- **That GitHub's free minutes cover the schedules.** The own-site agenda run took three and a half hours for four years of history. An everyday run is far shorter and was not timed.
- Whether any source that answered a job in November 2026 still does on launch day. The Comptroller's site stopped in four days.
