-- Development migration: prepare professional groupage offers for verified company accounts.
-- Existing offers remain intact and unclaimed until the company completes email sign-in.
alter table public.envoyersomething_professional_groupage
  add column if not exists owner_user_id uuid references auth.users(id) on delete set null;

create index if not exists envoyersomething_professional_groupage_owner_user_id_idx
  on public.envoyersomething_professional_groupage(owner_user_id);

comment on column public.envoyersomething_professional_groupage.owner_user_id is
  'Authenticated Supabase user who owns this company offer. Nullable for legacy offers until ownership is claimed through verified email sign-in.';
