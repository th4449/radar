-- Context for the maps and pages: power plants, drought by county and Texas JETI applications.
-- On the owner's word, December 1, 2026. Tests: tests/db/test_context_sets.py, written first.
-- Rebuilt by pipeline/context.py from the newest stored copies of each set's sources. Each
-- payload lists those copies with their address, retrieval time and hash.

create table public.context_sets (
  name     text primary key check (name in ('power_plants', 'drought', 'tax_breaks')),
  payload  jsonb not null check (coalesce(jsonb_typeof(payload -> 'sources'), '') = 'array'),
  built_at timestamptz not null default now()
);

alter table public.context_sets enable row level security;
revoke all on public.context_sets from anon, authenticated, public;
grant all on public.context_sets to service_role;

-- Everything in a set is already public at its source. One value, so the API's row limit
-- never cuts a set short.
create function public.context_set(want text)
  returns jsonb
  language sql stable security definer set search_path = ''
as $$
  select c.payload || jsonb_build_object('built_at', c.built_at)
    from public.context_sets c
   where c.name = want;
$$;
revoke all on function public.context_set(text) from public;
grant execute on function public.context_set(text) to anon, authenticated;
