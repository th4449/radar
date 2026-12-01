-- The QPQ Tracker's money figures for each state, from its data center study feed. On the
-- owner's word, December 1, 2026. Tests: tests/db/test_study_money.py, written first.
-- Rebuilt by pipeline/study_money.py from the newest stored copy of each state's feed.

create table public.study_state_money (
  state       text primary key check (state ~ '^[A-Z]{2}$'),
  document_id bigint not null references public.documents (id),
  payload     jsonb not null
);
create index study_state_money_document_id_idx on public.study_state_money (document_id);

alter table public.study_state_money enable row level security;
revoke all on public.study_state_money from anon, authenticated, public;
grant all on public.study_state_money to service_role;

-- Everything in the payload is already public on the study's own pages.
create function public.study_money(want text)
  returns table (state text, payload jsonb, url text, retrieved_at timestamptz)
  language sql stable security definer set search_path = ''
as $$
  select m.state, m.payload, d.url, d.retrieved_at
    from public.study_state_money m
    join public.documents d on d.id = m.document_id
   where m.state = want;
$$;
revoke all on function public.study_money(text) from public;
grant execute on function public.study_money(text) to anon, authenticated;
