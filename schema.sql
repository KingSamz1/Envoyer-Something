-- EnvoyerSomething: run this script in Supabase SQL Editor.
create extension if not exists pgcrypto;

create table if not exists public.parcel_listings (
    id uuid primary key default gen_random_uuid(),
    name text not null,
    phone text not null,
    weight_kg numeric(10,2) not null check (weight_kg > 0),
    recipient_name text not null,
    recipient_phone text not null,
    destination text not null check (destination in ('LBV','SA')),
    preferred_dates date[] not null,
    photo_url text,
    description text not null,
    offer_per_kg numeric(12,2),
    currency text not null check (currency in ('ZAR','XAF')),
    status text not null default 'active' check (status in ('active','inactive')),
    expires_on date not null,
    created_at timestamptz not null default now()
);

create table if not exists public.traveller_listings (
    id uuid primary key default gen_random_uuid(),
    name text not null,
    phone text not null,
    capacity_kg numeric(10,2) not null check (capacity_kg > 0),
    destination text not null check (destination in ('LBV','SA')),
    travel_date date not null,
    travel_time time,
    rate_per_kg numeric(12,2) not null check (rate_per_kg > 0),
    currency text not null check (currency in ('ZAR','XAF')),
    status text not null default 'active' check (status in ('active','inactive')),
    expires_on date not null,
    created_at timestamptz not null default now()
);

create index if not exists parcel_search_idx
on public.parcel_listings (destination, status, expires_on);
create index if not exists traveller_search_idx
on public.traveller_listings (destination, travel_date, status, expires_on);

-- Create a public bucket for optional parcel photos.
insert into storage.buckets (id, name, public)
values ('parcel-photos', 'parcel-photos', true)
on conflict (id) do nothing;

-- Scheduled cleanup: requires pg_cron to be available and enabled.
create extension if not exists pg_cron;
select cron.schedule(
  'envoyersomething-expired-listings-cleanup',
  '15 3 * * *',
  $$
  delete from public.parcel_listings where expires_on < current_date;
  delete from public.traveller_listings where expires_on < current_date;
  $$
);

-- IMPORTANT SECURITY NOTES:
-- Configure credentials only in Streamlit secrets (not Git).
-- The MVP uses a server-side Supabase service_role key. Never expose it in client code.
-- Before public launch, add authentication, ownership controls, moderation and rate limits.
