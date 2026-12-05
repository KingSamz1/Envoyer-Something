-- Traveller retention migration, TEST project only.
create extension if not exists pg_cron with schema pg_catalog;
create extension if not exists pg_net;
grant usage on schema cron to postgres;
grant all privileges on all tables in schema cron to postgres;

alter table public.envoyersomething_traveller_verifications add column if not exists dispute_opened_at timestamptz, add column if not exists dispute_closed_at timestamptz, add column if not exists dispute_note text;

create table if not exists public.envoyersomething_retention_audit (
 id bigint generated always as identity primary key,
 event_type text not null check (event_type in ('traveller_personal_data_deleted')),
 verification_record_id uuid not null,
 deleted_at timestamptz not null default now(),
 retention_until date not null,
 document_objects_deleted integer not null default 0,
 acknowledgement_rows_deleted integer not null default 0
);
alter table public.envoyersomething_retention_audit enable row level security;
revoke all on public.envoyersomething_retention_audit from anon, authenticated;
grant select, insert on public.envoyersomething_retention_audit to service_role;
grant usage, select on sequence public.envoyersomething_retention_audit_id_seq to service_role;
create index if not exists idx_es_verification_retention_due on public.envoyersomething_traveller_verifications(retention_until) where dispute_hold = false;

do $$ declare existing_job bigint; begin select jobid into existing_job from cron.job where jobname='envoyersomething-traveller-retention-daily'; if existing_job is not null then perform cron.unschedule(existing_job); end if; end $$;
select cron.schedule('envoyersomething-traveller-retention-daily','15 2 * * *',$job$ select net.http_post(url:='https://dihxkonlsvcxratuwzet.supabase.co/functions/v1/expire-traveller-personal-data',headers:=jsonb_build_object('Content-Type','application/json','apikey',(select decrypted_secret from vault.decrypted_secrets where name='envoyersomething_retention_service_role_key'),'Authorization','Bearer '||(select decrypted_secret from vault.decrypted_secrets where name='envoyersomething_retention_service_role_key')),body:='{}'::jsonb,timeout_milliseconds:=10000); $job$);