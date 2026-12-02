-- Virginia as a third state, for the pilot in Loudoun and Prince William counties. On the
-- owner's word, December 2, 2026. Tests: tests/db/test_virginia.py, written first.
--
-- Nothing about who may read or write changes. Three lists of states grow by one, and the
-- four functions that worked out a state from a county code now ask one function for it.

-- A county code's state: the code's first two digits. Null for any other state.
create function private.state_of(fips text) returns text
  language sql immutable set search_path = ''
as $$
  select case left(fips, 2) when '48' then 'TX' when '26' then 'MI' when '51' then 'VA' end;
$$;
-- A check constraint runs its function as the person writing the row.
grant execute on function private.state_of(text) to authenticated, service_role;

alter table public.sources drop constraint sources_state_check;
alter table public.sources
  add constraint sources_state_check check (state in ('TX', 'MI', 'VA', 'US'));

alter table public.sites drop constraint sites_state_check;
alter table public.sites
  add constraint sites_state_check check (state in ('TX', 'MI', 'VA'));

alter table public.subscribers drop constraint subscribers_states_check;
alter table public.subscribers
  add constraint subscribers_states_check
  check (cardinality(states) >= 1 and states <@ array['TX', 'MI', 'VA']::text[]);

-- A subscriber's counties must each lie in one of the states they chose.
create or replace function private.counties_fit_states(p_states text[], p_counties text[])
  returns boolean
  language sql immutable set search_path = ''
as $$
  select p_counties is null or (
    cardinality(p_counties) between 1 and 120
    and not exists (
      select 1 from unnest(p_counties) as c (fips)
      where c.fips is null
         or c.fips !~ '^\d{5}$'
         or private.state_of(c.fips) is null
         or not (private.state_of(c.fips) = any (p_states))
    )
  );
$$;

create or replace function public.county_record_counts()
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
  select fips, private.state_of(fips), count(*)::integer
    from placed
   where private.state_of(fips) is not null
   group by fips
   order by fips;
$$;

create or replace function public.county_record_counts_by_month()
  returns table (county_fips text, state text, month date, records integer)
  language sql stable security definer set search_path = ''
as $$
  with placed as (
    select coalesce(sg.county_fips, s.county_fips) as fips,
           date_trunc('month', sg.event_date)::date as month
      from public.signals sg
      left join public.sites s on s.id = sg.site_id
     where sg.event_date >= current_date - 365
       and (s.id is null or s.status <> 'rejected')
  )
  select fips, private.state_of(fips), month, count(*)::integer
    from placed
   where private.state_of(fips) is not null
   group by fips, month
   order by month, fips;
$$;

create or replace function public.upcoming_meetings()
  returns table (meeting_date date, county_fips text, state text, reference text, page text,
                 terms text[], rule_making boolean)
  language sql stable security definer set search_path = ''
as $$
  with found as (
    select sg.event_date,
           coalesce(sg.county_fips, s.county_fips) as fips,
           sg.extracted ->> 'meeting' as meeting,
           coalesce(nullif(sg.extracted ->> 'page', ''), d.url) as page,
           sg.extracted
      from public.signals sg
      join public.documents d on d.id = sg.document_id
      left join public.sites s on s.id = sg.site_id
     where sg.signal_type = 'agenda_keyword'
       and sg.event_date >= current_date
       and sg.event_date <= current_date + 180
       and sg.extracted ->> 'meeting' is not null
       and not (sg.extracted ? 'set_aside')
       and (s.id is null or s.status <> 'rejected')
  )
  select f.event_date, f.fips, private.state_of(f.fips), f.meeting, f.page,
         array(select distinct r ->> 'term'
                 from found g, jsonb_array_elements(g.extracted -> 'reasons') r
                where g.event_date = f.event_date and g.fips = f.fips
                  and g.meeting = f.meeting and g.page = f.page and r ->> 'term' is not null
                order by 1),
         bool_or(f.extracted ? 'rule_making')
    from found f
   where private.state_of(f.fips) is not null
   group by f.event_date, f.fips, f.meeting, f.page
   order by f.event_date, f.meeting;
$$;
