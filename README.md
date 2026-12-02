# EnvoyerSomething

Bilingual French-default / English parcel-to-traveller matching marketplace by BILIWAKA MarketSpace.

## Supported launch routes
- France → Gabon (EUR)
- Gabon → France (XAF)
- Gabon → South Africa (XAF)
- South Africa → Gabon (ZAR)

Each direction is an independent route; selecting one direction does not imply the reverse route.

## Features
- Origin and destination country and city selection
- Currency automatically selected from departure country (EUR / XAF / ZAR)
- Sender parcel listings and traveller luggage-capacity listings
- Matching by exact route, city, preferred date and weight/capacity
- WhatsApp direct contact and parcel image upload
- French and English interface, six ad spaces and rotating promotional slides
- Expired listings filtered from searches and removed on app startup; database also has optional scheduled cleanup if configured.

## Existing Supabase project
This application uses the existing tables:
- public.envoyersomething_parcels
- public.envoyersomething_travellers

A migration named `add_france_and_route_fields_to_envoyersomething` adds origin/destination country and city fields and expands currency values. It preserves existing data. Existing legacy entries have their missing origin/destination inferred from the previous two-country destination code; city values are marked as unspecified where the former app did not capture a city.

## Configure Streamlit
Set `SUPABASE_URL`, `SUPABASE_SECRET_KEY` (server-side secret/service_role key only), and optionally `SUPABASE_BUCKET` in Streamlit secrets. Never commit secrets to GitHub.

## Local run
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Important operational notes
- Four routes are enabled at launch: France → Gabon, Gabon → France, Gabon → South Africa, and South Africa → Gabon. Each direction is listed and matched independently.
- Currency follows the departure country; no currency conversion is applied.
- Matches are introductions only. Users must agree on handover, delivery and payment and comply with airline, customs and destination-country rules.
- Before commercial public launch, add identity verification, account ownership, moderation, reporting, privacy retention controls and secure listing management.
