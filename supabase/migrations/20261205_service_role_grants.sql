-- Grant the Streamlit server-side service role the table privileges required by EnvoyerSomething.
-- RLS remains enabled. The service_role key must remain server-side in Streamlit secrets.
grant usage on schema public to service_role;
grant select, insert, update, delete on table public.envoyersomething_professional_groupage to service_role;
grant select, insert, update, delete on table public.envoyersomething_parcels to service_role;
grant select, insert, update, delete on table public.envoyersomething_travellers to service_role;
grant select, insert on table public.envoyersomething_admin_audit to service_role;
grant usage, select on all sequences in schema public to service_role;
