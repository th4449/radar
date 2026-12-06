-- Two more context sets, from the other layers of the IM3 Open Source Data Center Atlas:
-- transmission lines and the service areas of public water suppliers. Built December 5, 2026
-- on the owner's request to bring as much of the atlas onto the radar as is allowed.
-- Tests: tests/db/test_context_sets.py, written first. Who may read a set is unchanged.
--
-- Transmission lines are OpenStreetMap's, by way of the atlas, under the Open Database License.
-- Water service areas are a U.S. Geological Survey data release with no limit on use. Each set
-- carries its credit, and the site shows it wherever the rows are drawn.

alter table public.context_sets drop constraint context_sets_name_check;
alter table public.context_sets add constraint context_sets_name_check check (
  name in (
    'power_plants', 'drought', 'tax_breaks', 'new_companies', 'lobby_clients', 'water_releases',
    'existing_data_centers', 'transmission_lines', 'water_service_areas'
  )
);

-- These two sets hold every line and area in three states. A page about one state asks for
-- that state's part: the same set, with the other states' rows left out. Nothing is returned
-- for a set that is not built or does not hold the state.
create function public.context_part(want text, part text)
  returns jsonb
  language sql stable security definer set search_path = ''
as $$
  select (c.payload - 'states')
         || jsonb_build_object(
              'states', jsonb_build_object(part, c.payload -> 'states' -> part),
              'built_at', c.built_at)
    from public.context_sets c
   where c.name = want
     and c.payload -> 'states' ? part;
$$;
revoke all on function public.context_part(text, text) from public;
grant execute on function public.context_part(text, text) to anon, authenticated;
