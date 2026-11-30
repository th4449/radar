-- County record counts for the public heat map, and ZIP sign-ups.
-- On the owner's word, November 30, 2026. Tests: tests/db/test_county_counts_and_zip.py.

-- The counts ------------------------------------------------------------------------------------
-- Each county's number of records in the past 365 days, reviewed or not, leaving out records on
-- a site reviewers rejected. A record without a county of its own counts in its site's county.
-- Counts only: no record, no place inside the county, no site.

create function public.county_record_counts()
  returns table (county_fips text, state text, records integer)
  language sql stable security definer set search_path = ''
as $$
  with placed as (
    -- A record's own county, else the county of the site it is on.
    select coalesce(sg.county_fips, s.county_fips) as fips
      from public.signals sg
      left join public.sites s on s.id = sg.site_id
     where sg.event_date >= current_date - 365
       and (s.id is null or s.status <> 'rejected')
  )
  select fips,
         case left(fips, 2) when '48' then 'TX' when '26' then 'MI' end,
         count(*)::integer
    from placed
   where fips is not null and left(fips, 2) in ('48', '26')
   group by fips
   order by fips;
$$;

revoke all on function public.county_record_counts() from public;
grant execute on function public.county_record_counts() to anon, authenticated;

-- ZIP sign-ups ----------------------------------------------------------------------------------
-- The subscriber gives a ZIP and how many miles beyond it. The page works out the counties from
-- Census Bureau outlines and stores them with the row, so the email job is unchanged.

alter table public.subscribers
  add column zip text check (zip ~ '^[0-9]{5}$'),
  add column radius_miles integer check (radius_miles in (0, 10, 25, 50, 100)),
  add constraint subscribers_zip_is_whole check (
    zip is null
    or (radius_miles is not null and county_fips is not null and cardinality(county_fips) >= 1)
  );

grant insert (zip, radius_miles) on public.subscribers to authenticated;
grant update (zip, radius_miles) on public.subscribers to authenticated;
