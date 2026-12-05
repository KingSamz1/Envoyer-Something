-- EnvoyerSomething: secure admin support, traveller verification and contact acknowledgement.
-- Dedicated TEST project only. Do not apply to production until separately reviewed.
create table if not exists public.envoyersomething_traveller_verifications (
 id uuid primary key default gen_random_uuid(),
 traveller_listing_id uuid not null unique references public.envoyersomething_travellers(id) on delete cascade,
 document_type text not null check (document_type in ('passport','national_id','embassy_travel_document')),
 document_object_path text not null,
 document_mime_type text not null,
 document_size_bytes bigint not null check (document_size_bytes > 0 and document_size_bytes <= 8388608),
 profile_photo_object_path text not null,
 profile_photo_mime_type text not null,
 profile_photo_size_bytes bigint not null check (profile_photo_size_bytes > 0 and profile_photo_size_bytes <= 8388608),
 next_of_kin_name text not null,
 next_of_kin_phone text not null,
 status text not null default 'submitted' check (status in ('submitted','reviewed','rejected')),
 automatic_checks jsonb not null default '{}'::jsonb,
 consent_at timestamptz not null,
 submitted_at timestamptz not null default now(),
 retention_until date not null,
 dispute_hold boolean not null default false,
 reviewed_at timestamptz,
 reviewed_by uuid references auth.users(id) on delete set null,
 review_note text,
 created_at timestamptz not null default now()
);
create index if not exists idx_es_traveller_verifications_status on public.envoyersomething_traveller_verifications(status, submitted_at desc);
create index if not exists idx_es_traveller_verifications_retention on public.envoyersomething_traveller_verifications(retention_until) where dispute_hold = false;

create table if not exists public.envoyersomething_contact_acknowledgements (
 id uuid primary key default gen_random_uuid(),
 traveller_listing_id uuid not null references public.envoyersomething_travellers(id) on delete cascade,
 session_reference uuid not null,
 acknowledgement_version text not null default '2026-12-05-v1',
 acknowledged_at timestamptz not null default now(),
 unique(traveller_listing_id, session_reference)
);
create index if not exists idx_es_contact_ack_listing on public.envoyersomething_contact_acknowledgements(traveller_listing_id, acknowledged_at desc);

alter table public.envoyersomething_traveller_verifications enable row level security;
alter table public.envoyersomething_contact_acknowledgements enable row level security;

revoke all on public.envoyersomething_traveller_verifications from anon, authenticated;
revoke all on public.envoyersomething_contact_acknowledgements from anon, authenticated;
grant select, insert, update, delete on public.envoyersomething_traveller_verifications to service_role;
grant select, insert on public.envoyersomething_contact_acknowledgements to service_role;
grant usage on schema public to service_role;

insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
values (
 'traveller-verification-private',
 'traveller-verification-private',
 false,
 8388608,
 array['image/jpeg','image/png','image/webp','application/pdf']
)
on conflict (id) do update
set public = false,
    file_size_limit = 8388608,
    allowed_mime_types = array['image/jpeg','image/png','image/webp','application/pdf'];

