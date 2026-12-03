-- State tax agreements, kept for reviewers. See docs/sources/va_vedp_exemption_agreements.md
-- and tests/db/test_tax_agreements.py.
--
-- On the owner's word of December 3, 2026. A state agency released its data center tax
-- agreements under a records request. Each agreement is one row here, under the county the
-- agreement itself names, beside the released file in the archive. The rows are reference
-- records: nothing here makes a signal, joins a site or changes a score, and no public
-- function reads this table.
--
-- Two rules, both held by the database:
--   1. Only an approved reviewer or an administrator reads an agreement. Nobody writes one
--      through the site. The owner loads them with pipeline/agreements.py.
--   2. A reviewer may open the stored file of an agreement and no other file in the archive.
--      Until now nobody but the service key read any stored file, because every other record
--      can be read at its agency's own address. A released file has no such address.

create table public.tax_agreements (
  id bigint generated always as identity primary key,
  -- The released file. One file is one agreement or one letter about one.
  document_id bigint not null unique references public.documents (id),
  state text not null check (state in ('TX', 'MI', 'VA')),
  -- The county the agreement names as its locality. Null when it names none.
  county_fips text check (county_fips ~ '^\d{5}$'),
  program text not null check (program in ('sales_tax_exemption', 'single_sales_factor')),
  -- The form's own heading, such as "Colocation", or "Closeout letter".
  kind text not null check (length(kind) between 3 and 80),
  -- The company as the agreement names it.
  company text not null check (length(company) between 1 and 200),
  -- The date the agreement gives for itself. The day is left off when the file does not show it.
  dated text not null check (dated ~ '^\d{4}-\d{2}(-\d{2})?$'),
  -- The floor the agreement states, in its own words: "$150,000,000".
  capital_investment text not null default '',
  new_jobs integer check (new_jobs >= 0),
  -- As the agreement defines it. Often a date, sometimes a rule.
  performance_date text not null default '',
  -- What a reader should know about the row: what was unclear, what the file name adds.
  note text not null default '',
  created_at timestamptz not null default now(),
  constraint tax_agreements_county_in_state
    check (county_fips is null or private.state_of(county_fips) = state)
);

create index tax_agreements_county_idx on public.tax_agreements (state, county_fips);

alter table public.tax_agreements enable row level security;

revoke all on public.tax_agreements from anon, authenticated;
grant select on public.tax_agreements to authenticated;
grant all on public.tax_agreements to service_role;

create policy "approved reviewers read agreements"
  on public.tax_agreements for select to authenticated
  using ((select private.is_admin()) or (select private.is_approved_reviewer()));

-- True when the caller may open that file of the archive: the file belongs to an agreement,
-- and the caller is an administrator, or an approved reviewer and the document is not
-- restricted. SECURITY DEFINER so the check does not depend on what the caller may read.
create function private.may_open_archive_file(p_name text) returns boolean
  language sql stable security definer set search_path = ''
as $$
  select exists (
    select 1
      from public.tax_agreements a
      join public.documents d on d.id = a.document_id
     where d.storage_path = p_name
       and ((select private.is_admin())
            or ((select private.is_approved_reviewer()) and not d.restricted))
  );
$$;

revoke all on function private.may_open_archive_file(text) from public;
grant execute on function private.may_open_archive_file(text) to authenticated, service_role;

-- The archive bucket had no policy. This is its only one. A database started without the
-- storage service has no storage tables, and the policy is then not made.
do $$
begin
  if to_regclass('storage.objects') is null then
    raise notice 'no storage tables here: the agreement file policy is not made';
    return;
  end if;
  drop policy if exists "reviewers open agreement files" on storage.objects;
  create policy "reviewers open agreement files"
    on storage.objects for select to authenticated
    using (bucket_id = 'archive' and private.may_open_archive_file(name));
end
$$;
