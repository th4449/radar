-- State tax agreements become public, on the owner's word of December 6, 2026: "These are all
-- public files. The actual files can go online."
--
-- Until now only an approved reviewer read an agreement or opened its released file
-- (20261203000003_tax_agreements.sql). The files are public records a state agency released
-- under a records request. A public page for one data center lists the agreements of the
-- company that runs it and links each file.
--
-- What changes:
--   Anyone reads the list of a state's agreements, each with the place of its file.
--   Anyone may open the stored file of an agreement.
-- What does not:
--   The table itself is still read by approved reviewers and written by a job. The public
--   reads through one function, so it gains no right to the table or to documents.
--   Every other file in the archive stays with the service key.
--   A file marked restricted is the administrators' alone, and the list withholds its place.
--   An agreement makes no signal and adds nothing to any count.
--
-- Tests, written first: tests/db/test_tax_agreements.py.

create function public.tax_agreement_list(want text)
  returns table (
    id bigint, state text, county_fips text, program text, kind text, company text,
    dated text, capital_investment text, new_jobs integer, performance_date text, note text,
    storage_path text
  )
  language sql stable security definer set search_path = ''
as $$
  select a.id, a.state, a.county_fips, a.program, a.kind, a.company, a.dated,
         a.capital_investment, a.new_jobs, a.performance_date, a.note,
         case when d.restricted then null else d.storage_path end
    from public.tax_agreements a
    join public.documents d on d.id = a.document_id
   where a.state = want
   order by a.dated, a.company, a.id;
$$;
revoke all on function public.tax_agreement_list(text) from public;
grant execute on function public.tax_agreement_list(text) to anon, authenticated;

-- Is this archive file the released file of an agreement, and not restricted?
--
-- The file policy below runs as the visitor, who has no right to the table. The check sits in
-- the public schema and not with the other policy helpers in private, because a visitor has
-- no right to name the private schema and gets none here: several functions there keep the
-- default right to run. It answers nothing the list above does not already give.
create function public.tax_agreement_file_released(p_name text) returns boolean
  language sql stable security definer set search_path = ''
as $$
  select exists (
    select 1
      from public.tax_agreements a
      join public.documents d on d.id = a.document_id
     where d.storage_path = p_name
       and not d.restricted
  );
$$;
revoke all on function public.tax_agreement_file_released(text) from public;
grant execute on function public.tax_agreement_file_released(text)
  to anon, authenticated, service_role;

do $$
begin
  if to_regclass('storage.objects') is null then
    raise notice 'no storage tables here: the public agreement file policy is not made';
    return;
  end if;
  drop policy if exists "anyone opens released agreement files" on storage.objects;
  create policy "anyone opens released agreement files"
    on storage.objects for select to anon, authenticated
    using (bucket_id = 'archive' and public.tax_agreement_file_released(name));
end
$$;
