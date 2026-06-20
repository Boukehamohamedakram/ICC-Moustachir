-- Minimal migration to align reality -> target schema
-- Non-destructive: uses IF NOT EXISTS and CREATE VIEW for aliases

-- 1) Create fact_opportunity if missing (minimal skeleton)
DO $$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM information_schema.tables WHERE table_name = 'fact_opportunity') THEN
    CREATE TABLE fact_opportunity (
      opportunity_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
      prospect_id UUID,
      employee_id INTEGER,
      service_id INTEGER,
      from_status VARCHAR(50),
      to_status VARCHAR(50),
      total_cycle_days INTEGER,
      deal_value_dzd NUMERIC(15,2),
      is_won BOOLEAN DEFAULT FALSE,
      is_placeholder BOOLEAN DEFAULT TRUE,
      created_at TIMESTAMPTZ DEFAULT NOW()
    );
  END IF;
END$$;

-- 2) Create fact_project_activity if missing (minimal skeleton)
DO $$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM information_schema.tables WHERE table_name = 'fact_project_activity') THEN
    CREATE TABLE fact_project_activity (
      activity_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
      project_id UUID,
      employee_id INTEGER,
      date_id DATE,
      activity_type VARCHAR(50),
      is_delivered BOOLEAN DEFAULT FALSE,
      is_on_time BOOLEAN DEFAULT TRUE,
      satisfaction_score NUMERIC(3,2),
      delay_days INTEGER,
      is_placeholder BOOLEAN DEFAULT TRUE,
      created_at TIMESTAMPTZ DEFAULT NOW()
    );
  END IF;
END$$;

-- 3) Create view alias dim_customer -> DIM_PROSPECT (map to target naming)
CREATE OR REPLACE VIEW dim_customer AS
SELECT
  prospect_id as id,
  prospect_id as external_id,
  email,
  email_valid as emailValid,
  full_name as fullName,
  phone_normalized as phoneNormalized,
  phone_raw as phoneRaw,
  first_source as firstSource,
  first_seen_at as firstSeenAt,
  multi_channel as multiChannel,
  created_at as createdAt,
  updated_at as updatedAt
FROM dim_prospect;

-- 4) Create view alias dim_employee -> DIM_SALESMAN
CREATE OR REPLACE VIEW dim_employee AS
SELECT
  salesman_id as id,
  NULL::text as external_id,
  salesman_name as canonicalName,
  ARRAY[]::text[] as rawNameVariants,
  NULL::text as email,
  'salesman' as role,
  TRUE as isActive,
  created_at as createdAt
FROM dim_salesman;

-- 5) Create view fact_invoice mapping to FACT_FINANCIAL for compatibility
CREATE OR REPLACE VIEW fact_invoice AS
SELECT
  transaction_id as id,
  NULL::text as customer_id,
  service_id,
  salesman_id as employee_id,
  transaction_date as date_id,
  transaction_id as invoice_number,
  revenue_dzd as amount_dzd,
  cost_dzd as cost_dzd,
  (revenue_dzd - cost_dzd) as margin_dzd,
  transaction_type,
  is_placeholder,
  created_at
FROM fact_financial;

-- Note: This migration creates minimal skeletons and view aliases to avoid immediate application code changes.
