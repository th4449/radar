-- Counts by month for the radar loop, and upcoming meetings. On the owner's word, December 1,
-- 2026. Tests: tests/db/test_loop_and_meetings.py, written first.

-- The same records as public.county_record_counts(), split by the month of each record's date.
create function public.county_record_counts_by_month()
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
  select fips, case left(fips, 2) when '48' then 'TX' when '26' then 'MI' end, month,
         count(*)::integer
    from placed
   where fips is not null and left(fips, 2) in ('48', '26')
   group by fips, month
   order by month, fips;
$$;
revoke all on function public.county_record_counts_by_month() from public;
grant execute on function public.county_record_counts_by_month() to anon, authenticated;

-- Meetings from today on whose agenda uses the words "data center" itself. Only what the
-- government's own agenda already says in public: the date, the meeting, its page and the words.
create function public.upcoming_meetings()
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
  select f.event_date, f.fips,
         case left(f.fips, 2) when '48' then 'TX' when '26' then 'MI' end,
         f.meeting, f.page,
         array(select distinct r ->> 'term'
                 from found g, jsonb_array_elements(g.extracted -> 'reasons') r
                where g.event_date = f.event_date and g.fips = f.fips
                  and g.meeting = f.meeting and g.page = f.page and r ->> 'term' is not null
                order by 1),
         bool_or(f.extracted ? 'rule_making')
    from found f
   where f.fips is not null and left(f.fips, 2) in ('48', '26')
   group by f.event_date, f.fips, f.meeting, f.page
   order by f.event_date, f.meeting;
$$;
revoke all on function public.upcoming_meetings() from public;
grant execute on function public.upcoming_meetings() to anon, authenticated;
