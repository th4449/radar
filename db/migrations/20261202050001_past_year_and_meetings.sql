-- Three fixes to what the public map and the meetings list say. December 2, 2026.
--
-- 1. "The past year" ends today. An agenda for a meeting still to come is dated ahead, and the
--    yearly and monthly counts took it in, so a county showed records that had not happened and
--    the month chart had a bar for a month still to come.
-- 2. An upcoming meeting counts from its state's own date, not UTC's. In the evening, Central
--    or Eastern time, UTC is already tomorrow, and that evening's meetings left the list early.
-- 3. A meeting's link is its government's page, and only when that is a web address. With no
--    page the function gave the address the radar fetched, which for Legistar is a data service
--    that answers in a form made for programs. The alert view stopped doing that on
--    November 30, 2026 (20261130000001); this does the same for meetings.
--
-- Same names, columns and rights as before.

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
       and sg.event_date <= current_date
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
       and sg.event_date <= current_date
       and (s.id is null or s.status <> 'rejected')
  )
  select fips, case left(fips, 2) when '48' then 'TX' when '26' then 'MI' end, month,
         count(*)::integer
    from placed
   where fips is not null and left(fips, 2) in ('48', '26')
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
           case when sg.extracted ->> 'page' ~ '^https?://[^[:space:]]+$'
                then sg.extracted ->> 'page' end as page,
           sg.extracted
      from public.signals sg
      left join public.sites s on s.id = sg.site_id
     where sg.signal_type = 'agenda_keyword'
       and sg.extracted ->> 'meeting' is not null
       and not (sg.extracted ? 'set_aside')
       and (s.id is null or s.status <> 'rejected')
  ),
  dated as (
    -- Today where the meeting is: Michigan keeps Eastern time, Texas' watched counties Central.
    select f.*,
           (now() at time zone case left(f.fips, 2) when '26' then 'America/Detroit'
                                                    else 'America/Chicago' end)::date as today
      from found f
     where f.fips is not null and left(f.fips, 2) in ('48', '26')
  )
  select f.event_date, f.fips,
         case left(f.fips, 2) when '48' then 'TX' when '26' then 'MI' end,
         f.meeting, f.page,
         array(select distinct r ->> 'term'
                 from dated g, jsonb_array_elements(g.extracted -> 'reasons') r
                where g.event_date = f.event_date and g.fips = f.fips
                  and g.meeting = f.meeting and g.page is not distinct from f.page
                  and r ->> 'term' is not null
                order by 1),
         bool_or(f.extracted ? 'rule_making')
    from dated f
   where f.event_date >= f.today
     and f.event_date <= f.today + 180
   group by f.event_date, f.fips, f.meeting, f.page
   order by f.event_date, f.meeting;
$$;

revoke all on function public.county_record_counts() from public;
grant execute on function public.county_record_counts() to anon, authenticated;
revoke all on function public.county_record_counts_by_month() from public;
grant execute on function public.county_record_counts_by_month() to anon, authenticated;
revoke all on function public.upcoming_meetings() from public;
grant execute on function public.upcoming_meetings() to anon, authenticated;
