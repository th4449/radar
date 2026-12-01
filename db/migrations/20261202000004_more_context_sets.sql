-- Three more context lists, from the method experiments of December 1, 2026, on the owner's
-- word: new companies with data center names, lobby clients and water service petitions.
-- Tests: tests/db/test_context_sets.py, written first. Who may read them is unchanged.

alter table public.context_sets drop constraint context_sets_name_check;
alter table public.context_sets add constraint context_sets_name_check check (
  name in (
    'power_plants', 'drought', 'tax_breaks', 'new_companies', 'lobby_clients', 'water_releases'
  )
);
