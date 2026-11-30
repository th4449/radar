-- A public alert gives the page a person can read.
--
-- An agenda read from a data service is stored under that service's address. Opened in a
-- browser, that address shows a reader the service's raw answer. The owner opened one from a
-- public alert on November 30, 2026.
--
-- The pipeline already keeps the meeting's own page with each agenda signal, as "page": the
-- address the government gives for the meeting on its own site. The public view now passes it
-- on, beside the address the radar fetched. It is a government's public page. It is passed on
-- only when it is a web address, and is null otherwise and on every older signal.
--
-- Nothing else about the view changes: same columns, same rows, same owner rights.

create or replace view public.public_alerts
  with (security_invoker = false, security_barrier = true)
as
select
  a.id                 as alert_id,
  s.id                 as site_id,
  a.headline,
  a.body,
  a.published_at,
  a.confirmed_by_count,
  'confirmed'::text    as status,
  s.state,
  s.county_fips,
  s.label,
  extensions.st_asgeojson(s.geom)::jsonb as geometry,
  coalesce((
    select jsonb_agg(
             jsonb_build_object(
               'url',          d.url,
               'source',       src.name,
               'retrieved_at', d.retrieved_at,
               'sha256',       d.sha256,
               'signal_type',  sg.signal_type,
               'event_date',   sg.event_date,
               'reference',    sg.extracted ->> 'reference',
               'page',         case
                                 when sg.extracted ->> 'page' ~ '^https?://[^[:space:]]+$'
                                 then sg.extracted ->> 'page'
                               end)
             order by sg.event_date, sg.id)
    from public.signals sg
    join public.documents d on d.id = sg.document_id
    join public.sources src on src.id = d.source_id
    where sg.site_id = s.id
  ), '[]'::jsonb)      as sources,
  coalesce((
    select jsonb_agg(jsonb_build_object('name', p.name, 'url', p.url) order by p.name)
    from (
      select distinct sp.name, sp.url
      from public.signals sg
      join public.entity_study_payers m on m.entity_id = sg.entity_id
      join public.study_payers sp on sp.id = m.payer_id
      where sg.site_id = s.id
    ) p
  ), '[]'::jsonb)      as study_payers
from public.alerts a
join public.sites s on s.id = a.site_id
where a.published_at is not null
  and s.status = 'confirmed';

revoke all on public.public_alerts from anon, authenticated, public;
grant select on public.public_alerts to anon, authenticated, service_role;
