-- Administrators are told by email when a person applies to review.
--
-- Asked for by the owner on November 30, 2026: a person signed in to apply and no administrator
-- heard of it. A job, pipeline/admin_notice.py, finds pending applications not yet told, emails
-- each approved administrator, and records here that it did, so each is told once.
--
-- The record holds who was told about and when. It names no administrator and no address.
-- Only the database's owner reads or writes it: the job connects as the owner. Nobody signed in
-- or anonymous can see it, though the private schema is open to signed-in users for its guards.

create table private.reviewer_notices (
  user_id     uuid primary key references public.reviewers (user_id) on delete cascade,
  notified_at timestamptz not null default now()
);

alter table private.reviewer_notices enable row level security;
revoke all on private.reviewer_notices from public, anon, authenticated;
