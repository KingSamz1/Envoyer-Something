# EnvoyerSomething

Bilingual (French default / English) parcel-to-traveller matching marketplace connecting Gabon and South Africa.

## Features
- Streamlit home page with banner, animated promotional carousel and six advertising placeholders.
- Parcel sender listings: sender and recipient contacts, parcel weight, destination, up to three dates, optional photo, description and optional ZAR/XAF offer per kilogram.
- Traveller listings: name, WhatsApp, destination, date/time, luggage capacity and price per kilogram.
- Two-way matching by route, date and weight/capacity; direct WhatsApp contact.
- Supabase PostgreSQL and Storage integration; expired listings are excluded and cleaned on app startup. Optional daily cleanup via pg_cron is included in schema.sql.

## Setup
1. Create a Supabase project and run schema.sql in SQL Editor. If pg_cron is unavailable, remove its extension and cron.schedule statements; app-level expiry filtering remains active.
2. Copy .streamlit/secrets.toml.example to .streamlit/secrets.toml and fill in the Supabase URL and service-role key.
3. Install and run:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

On Windows use .venv\\Scripts\\activate.

## Streamlit Cloud
Deploy with app.py as the entry point and add SUPABASE_URL, SUPABASE_KEY and SUPABASE_BUCKET in app Secrets.

## Security and production readiness
The MVP uses the Supabase service-role key server-side for writes, uploads and expiry cleanup. Keep it only in Streamlit secrets; never commit secrets.toml or expose the key in browser code. Before a public launch, implement registration/login, user ownership checks, RLS/least privilege, phone verification, spam protection, listing moderation, reporting, privacy/retention policy and secure update/delete flows. Advertiser self-service, campaign scheduling and online payments are not included yet. Users remain responsible for airline rules, lawful contents, customs declarations and delivery/payment arrangements. EnvoyerSomething facilitates introductions and does not guarantee transport, delivery, customs clearance or payment.

Developed by BILIWAKA MarketSpace.
