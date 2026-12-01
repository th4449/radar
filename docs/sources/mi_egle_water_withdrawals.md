# EGLE large quantity water withdrawals

- Source id: `mi_egle_water_withdrawals`
- Pages: the Water Withdrawal Assessment Tool at https://www.egle.state.mi.us/wwat/home and EGLE's water use pages on michigan.gov
- Checked: December 1, 2026
- Result: **restricted.** Michigan.gov's terms bar automated access, and the State has refused written agreements. No public list of registrations was found.
- Layer: signal, if a list existed (a new withdrawal of more than 100,000 gallons a day)

## What was verified

- **Terms.** Not read again. Michigan.gov's policies bar access "through any automated means" without a written agreement. The Public Service Commission refused such an agreement on November 20, 2026 and said the State has not historically granted one. See [mi_state_of_michigan_terms.md](mi_state_of_michigan_terms.md) and [mi_egle_notices.md](mi_egle_notices.md). The EGLE hosts are treated the same way.
- **Robots.** `www.egle.state.mi.us/robots.txt` answers 404 (curl, one request). No rules are published there. That does not lift the State's terms.
- **The program**, from search results for EGLE's own pages, not from requests to michigan.gov:
  - A large quantity withdrawal is capacity of more than 100,000 gallons a day over 30 days, counting every pump on the property.
  - An owner must register a new or increased large quantity withdrawal before pumping, by running the Water Withdrawal Assessment Tool. Registration covers up to 2,000,000 gallons a day. Larger ones need a permit.
  - Every user able to withdraw over 100,000 gallons a day reports annual use by April 1. EGLE compiles that data and shares it publicly.
- **The tool is for applicants.** It runs an assessment for a proposed well or intake. Nothing read shows a public list of registrations in it.

## What it could tell the radar

- A new registration in one of the six counties would be a strong early sign: a data center with on-site wells must register before pumping.
- The annual water use data is late. It reports last year's use.
- Ties to a county and a point, if the registration's location were public.

## What a person can do

- Ask EGLE's water use program for a list of new registrations in the six counties, as a public records request under Michigan's Freedom of Information Act. A list sent by email is not automated access.
- Read the annual water use data by hand once a year.

## What was not verified

- Whether EGLE publishes registrations in any form: a list, a map layer or a file.
- Whether the tool needs an account.
- The annual water use data's format and detail.
- Whether the State's open data portal holds a withdrawal layer.
- Whether registrations name private individuals. Farms and households can register.
