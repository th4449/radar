-- Virginia is public. On the owner's word of December 4, 2026.
-- Tests: tests/db/test_held_states.py, written first.
--
-- From December 2 the state was read for reviewers only: see 20261203000002_held_states.sql.
-- This adds it to the one function that says which states are public. Nothing else changes.
-- The public count functions and the public meetings list ask that function, so they now hold
-- Virginia's counties. The trigger that refuses an alert in a held state asks it too, so an
-- accepted Virginia site's alert can be published, by an administrator, as in any state.
--
-- No alert is published by this migration. Each one is written and published by a person.
-- The released tax agreements stay as they were: approved reviewers only.
--
-- scripts/export_web_data.py holds the same line for the site's pages, in HELD, and a test
-- keeps the two together.

create or replace function private.state_is_public(p_state text) returns boolean
  language sql immutable set search_path = ''
as $$
  select coalesce(p_state in ('TX', 'MI', 'VA'), false);
$$;
