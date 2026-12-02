-- Route-aware schema extension for existing EnvoyerSomething tables.
ALTER TABLE public.envoyersomething_parcels
  ADD COLUMN IF NOT EXISTS origin_country text,
  ADD COLUMN IF NOT EXISTS origin_city text,
  ADD COLUMN IF NOT EXISTS destination_country text,
  ADD COLUMN IF NOT EXISTS destination_city text;

ALTER TABLE public.envoyersomething_travellers
  ADD COLUMN IF NOT EXISTS origin_country text,
  ADD COLUMN IF NOT EXISTS origin_city text,
  ADD COLUMN IF NOT EXISTS destination_country text,
  ADD COLUMN IF NOT EXISTS destination_city text;

UPDATE public.envoyersomething_parcels
SET origin_country = CASE destination WHEN 'LBV' THEN 'ZA' WHEN 'SA' THEN 'GA' ELSE origin_country END,
    origin_city = CASE destination WHEN 'LBV' THEN 'South Africa (city not specified)' WHEN 'SA' THEN 'Libreville' ELSE origin_city END,
    destination_country = CASE destination WHEN 'LBV' THEN 'GA' WHEN 'SA' THEN 'ZA' ELSE destination_country END,
    destination_city = CASE destination WHEN 'LBV' THEN 'Libreville' WHEN 'SA' THEN 'South Africa (city not specified)' ELSE destination_city END
WHERE origin_country IS NULL OR destination_country IS NULL;

UPDATE public.envoyersomething_travellers
SET origin_country = CASE destination WHEN 'LBV' THEN 'ZA' WHEN 'SA' THEN 'GA' ELSE origin_country END,
    origin_city = CASE destination WHEN 'LBV' THEN 'South Africa (city not specified)' WHEN 'SA' THEN 'Libreville' ELSE origin_city END,
    destination_country = CASE destination WHEN 'LBV' THEN 'GA' WHEN 'SA' THEN 'ZA' ELSE destination_country END,
    destination_city = CASE destination WHEN 'LBV' THEN 'Libreville' WHEN 'SA' THEN 'South Africa (city not specified)' ELSE destination_city END
WHERE origin_country IS NULL OR destination_country IS NULL;

DO $$
DECLARE c record;
BEGIN
  FOR c IN
    SELECT conname, conrelid::regclass AS tbl
    FROM pg_constraint
    WHERE conrelid IN ('public.envoyersomething_parcels'::regclass,
                       'public.envoyersomething_travellers'::regclass)
      AND contype = 'c'
      AND pg_get_constraintdef(oid) ILIKE '%destination%'
  LOOP
    EXECUTE format('ALTER TABLE %s DROP CONSTRAINT %I', c.tbl, c.conname);
  END LOOP;
END $$;

ALTER TABLE public.envoyersomething_parcels
  ADD CONSTRAINT envoyersomething_parcels_origin_country_chk CHECK (origin_country IN ('GA','ZA','FR')),
  ADD CONSTRAINT envoyersomething_parcels_destination_country_chk CHECK (destination_country IN ('GA','ZA','FR')),
  ADD CONSTRAINT envoyersomething_parcels_currency_chk CHECK (currency IN ('XAF','ZAR','EUR'));

ALTER TABLE public.envoyersomething_travellers
  ADD CONSTRAINT envoyersomething_travellers_origin_country_chk CHECK (origin_country IN ('GA','ZA','FR')),
  ADD CONSTRAINT envoyersomething_travellers_destination_country_chk CHECK (destination_country IN ('GA','ZA','FR')),
  ADD CONSTRAINT envoyersomething_travellers_currency_chk CHECK (currency IN ('XAF','ZAR','EUR'));

CREATE INDEX IF NOT EXISTS envoyersomething_parcels_route_search_idx
  ON public.envoyersomething_parcels (origin_country, destination_country, status, expires_on);
CREATE INDEX IF NOT EXISTS envoyersomething_travellers_route_search_idx
  ON public.envoyersomething_travellers (origin_country, destination_country, travel_date, status, expires_on);
