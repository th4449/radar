-- One more context set: data centers that stand today, from the IM3 Open Source Data Center
-- Atlas. Built December 5, 2026 on the owner's request to bring in the atlas where allowed and
-- useful. Tests: tests/db/test_context_sets.py, written first. Who may read a set is unchanged.
--
-- The rows are OpenStreetMap's, by way of the atlas, under the Open Database License. The set
-- carries that license and its credit, and the site shows both wherever the rows are drawn.

alter table public.context_sets drop constraint context_sets_name_check;
alter table public.context_sets add constraint context_sets_name_check check (
  name in (
    'power_plants', 'drought', 'tax_breaks', 'new_companies', 'lobby_clients', 'water_releases',
    'existing_data_centers'
  )
);
