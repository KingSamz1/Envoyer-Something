-- Test-only isolation marker for traveller retention simulation (Database project).
alter table public.envoyersomething_traveller_verifications
  add column if not exists retention_test_record boolean not null default false;

alter table public.envoyersomething_retention_audit
  add column if not exists is_test_run boolean not null default false;
