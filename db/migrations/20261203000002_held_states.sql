-- A state read for reviewers only. See tests/db/test_held_states.py.
--
-- On the owner's word of December 2, 2026, Virginia is read so that reviewers can see it at the
-- reviewer desk, and it is not public yet. One function says which states are public. The
-- public count functions leave the others out, a separate function gives every state's counts
-- to approved reviewers, and no alert in a held state can be published.
--
-- To make Virginia public, on the owner's word: one migration that adds 'VA' to
-- private.state_is_public.

create function private.state_is_public(p_state text) returns boolean
  language sql immutable set search_path = ''
as $$
  select coalesce(p_state in ('TX', 'MI'), false);
$$;

grant execute on function private.state_is_public(text) to authenticated, service_role;

-- The counts, for any state. Not callable from outside: the two functions below decide who
-- gets which states.
create function private.county_record_counts_all()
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

revoke all on function private.county_record_counts_all() from public, anon, authenticated;

create or replace function public.county_record_counts()
  returns table (county_fips text, state text, records integer)
  language sql stable security definer set search_path = ''
as $$
  select c.county_fips, c.state, c.records
    from private.county_record_counts_all() c
   where private.state_is_public(c.state);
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
   where private.state_is_public(private.state_of(fips))
   group by fips, month
   order by month, fips;
$$;

-- The public meetings list, the same way.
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
   where private.state_is_public(private.state_of(f.fips))
   group by f.event_date, f.fips, f.meeting, f.page
   order by f.event_date, f.meeting;
$$;

-- Every state's counts, for an approved reviewer or an administrator. Anyone else who is
-- signed in gets no rows. The public cannot call it.
create function public.review_county_record_counts()
  returns table (county_fips text, state text, records integer)
  language sql stable security definer set search_path = ''
as $$
  select c.county_fips, c.state, c.records
    from private.county_record_counts_all() c
   where (select private.is_approved_reviewer());
$$;

revoke all on function public.review_county_record_counts() from public, anon;
grant execute on function public.review_county_record_counts() to authenticated;

-- Publishing. The name puts this trigger ahead of alerts_a_guard, so a refusal here comes
-- before that one changes anything.
create function private.hold_alerts_in_held_states() returns trigger
  language plpgsql security definer set search_path = ''
as $$
declare
  site_state text;
begin
  if new.published_at is not null and (tg_op = 'INSERT' or old.published_at is null) then
    select state into site_state from public.sites where id = new.site_id;
    if not private.state_is_public(site_state) then
      raise exception 'Records in % are read for reviewers only. An alert there cannot be published yet.',
        site_state using errcode = '23514';
    end if;
  end if;
  return new;
end;
$$;

create trigger alerts_0_held_state
  before insert or update on public.alerts
  for each row execute function private.hold_alerts_in_held_states();
