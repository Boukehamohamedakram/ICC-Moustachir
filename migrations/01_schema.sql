-- Enable UUID and Cryptography extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- =========================================================================
-- 0. AUTHENTICATION TABLES
-- =========================================================================
CREATE TABLE USER_ACCOUNT (
    user_id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    full_name VARCHAR(100),
    role VARCHAR(50) NOT NULL, -- 'admin', 'manager', 'salesman', 'analyst'
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    deleted_at TIMESTAMPTZ DEFAULT NULL
);

-- =========================================================================
-- 1. DIMENSION TABLES
-- =========================================================================

-- DIM_PROSPECT: Master prospect table
CREATE TABLE DIM_PROSPECT (
    prospect_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) UNIQUE NOT NULL,
    email_valid BOOLEAN DEFAULT TRUE,
    full_name VARCHAR(255),
    phone_normalized VARCHAR(20),
    phone_raw VARCHAR(50),
    first_seen_at TIMESTAMPTZ DEFAULT NOW(),
    first_source VARCHAR(50),  -- e.g., 'marketing_campaign', 'event', 'outbound', 'website'
    multi_channel BOOLEAN DEFAULT FALSE,
    is_duplicate BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    deleted_at TIMESTAMPTZ DEFAULT NULL
);

-- DIM_SERVICE: Canonical service catalog
CREATE TABLE DIM_SERVICE (
    service_id SERIAL PRIMARY KEY,
    service_code VARCHAR(50) UNIQUE NOT NULL,
    service_name_fr VARCHAR(100) NOT NULL,
    service_category VARCHAR(50) NOT NULL DEFAULT 'Mixed', -- B2B, B2C, Mixed
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    deleted_at TIMESTAMPTZ DEFAULT NULL
);

-- DIM_CHANNEL: Acquisition channels
CREATE TABLE DIM_CHANNEL (
    channel_id SERIAL PRIMARY KEY,
    channel_code VARCHAR(50) UNIQUE NOT NULL,
    channel_name_fr VARCHAR(100) NOT NULL,
    channel_type VARCHAR(50) NOT NULL, -- paid, organic, outbound
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    deleted_at TIMESTAMPTZ DEFAULT NULL
);

-- DIM_SALESMAN: Sales representatives
CREATE TABLE DIM_SALESMAN (
    salesman_id SERIAL PRIMARY KEY,
    salesman_name VARCHAR(100) UNIQUE NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    deleted_at TIMESTAMPTZ DEFAULT NULL
);

-- DIM_SECTOR: Activity sectors
CREATE TABLE DIM_SECTOR (
    sector_id SERIAL PRIMARY KEY,
    sector_code VARCHAR(100) UNIQUE NOT NULL,
    sector_name_fr VARCHAR(100) NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    deleted_at TIMESTAMPTZ DEFAULT NULL
);

-- DIM_PROJECT_STAGE: Prospect project stages (from events)
CREATE TABLE DIM_PROJECT_STAGE (
    stage_id SERIAL PRIMARY KEY,
    stage_code VARCHAR(50) UNIQUE NOT NULL,
    stage_name_fr VARCHAR(100) NOT NULL,
    priority_score INTEGER NOT NULL DEFAULT 1, -- 1 to 4
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    deleted_at TIMESTAMPTZ DEFAULT NULL
);

-- DIM_WORKSHOP: Workshops for website registrants
CREATE TABLE DIM_WORKSHOP (
    workshop_id SERIAL PRIMARY KEY,
    workshop_code VARCHAR(50) UNIQUE NOT NULL,
    workshop_name_fr VARCHAR(200) NOT NULL,
    theme VARCHAR(100),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    deleted_at TIMESTAMPTZ DEFAULT NULL
);

-- DIM_DATE: Time dimension table
CREATE TABLE DIM_DATE (
    date_id DATE PRIMARY KEY,
    year INTEGER NOT NULL,
    quarter INTEGER NOT NULL,
    month INTEGER NOT NULL,
    week INTEGER NOT NULL,
    day_of_week INTEGER NOT NULL,
    day_name_fr VARCHAR(20) NOT NULL,
    month_name_fr VARCHAR(20) NOT NULL,
    is_weekend BOOLEAN NOT NULL
);

-- =========================================================================
-- 2. OPERATIONAL & MAPPING TABLES
-- =========================================================================

-- INGESTION_LOG: Metadata about uploaded files and runs
CREATE TABLE INGESTION_LOG (
    batch_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    filename VARCHAR(255) NOT NULL,
    source_type VARCHAR(50) NOT NULL,
    uploaded_by VARCHAR(100),
    ingested_at TIMESTAMPTZ DEFAULT NOW(),
    row_count_raw INTEGER NOT NULL DEFAULT 0,
    row_count_cleaned INTEGER NOT NULL DEFAULT 0,
    row_count_rejected INTEGER NOT NULL DEFAULT 0,
    status VARCHAR(20) NOT NULL, -- 'success', 'partial', 'failed'
    error_details JSONB DEFAULT '[]'::jsonb
);

-- SALESMAN_MAPPING: Mapping rules for raw inputs to normalized names
CREATE TABLE SALESMAN_MAPPING (
    mapping_id SERIAL PRIMARY KEY,
    raw_name VARCHAR(100) UNIQUE NOT NULL,
    normalized_name VARCHAR(100) NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- =========================================================================
-- 3. FACT TABLES
-- =========================================================================

-- FACT_LEAD: Partitioned central fact table
CREATE TABLE FACT_LEAD (
    lead_id UUID NOT NULL DEFAULT gen_random_uuid(),
    prospect_id UUID REFERENCES DIM_PROSPECT(prospect_id),
    channel_id INTEGER REFERENCES DIM_CHANNEL(channel_id),
    service_id INTEGER REFERENCES DIM_SERVICE(service_id),
    salesman_id INTEGER REFERENCES DIM_SALESMAN(salesman_id),
    sector_id INTEGER REFERENCES DIM_SECTOR(sector_id),
    stage_id INTEGER REFERENCES DIM_PROJECT_STAGE(stage_id),
    workshop_id INTEGER REFERENCES DIM_WORKSHOP(workshop_id),
    date_id DATE REFERENCES DIM_DATE(date_id),
    lead_date TIMESTAMPTZ NOT NULL,
    project_name TEXT,
    company_name VARCHAR(255),
    email_valid BOOLEAN DEFAULT TRUE,
    is_cross_source_dup BOOLEAN DEFAULT FALSE,
    ingestion_batch_id UUID REFERENCES INGESTION_LOG(batch_id),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    deleted_at TIMESTAMPTZ DEFAULT NULL,
    PRIMARY KEY (lead_id, lead_date)
) PARTITION BY RANGE (lead_date);

-- Create partitions for years 2024 to 2027 and a default fallback
CREATE TABLE FACT_LEAD_2024 PARTITION OF FACT_LEAD
    FOR VALUES FROM ('2024-01-01 00:00:00+00') TO ('2025-01-01 00:00:00+00');

CREATE TABLE FACT_LEAD_2025 PARTITION OF FACT_LEAD
    FOR VALUES FROM ('2025-01-01 00:00:00+00') TO ('2026-01-01 00:00:00+00');

CREATE TABLE FACT_LEAD_2026 PARTITION OF FACT_LEAD
    FOR VALUES FROM ('2026-01-01 00:00:00+00') TO ('2027-01-01 00:00:00+00');

CREATE TABLE FACT_LEAD_2027 PARTITION OF FACT_LEAD
    FOR VALUES FROM ('2027-01-01 00:00:00+00') TO ('2028-01-01 00:00:00+00');

CREATE TABLE FACT_LEAD_DEFAULT PARTITION OF FACT_LEAD DEFAULT;


-- FACT_FINANCIAL: Future pre-built financial facts
CREATE TABLE FACT_FINANCIAL (
    transaction_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    service_id INTEGER REFERENCES DIM_SERVICE(service_id),
    salesman_id INTEGER REFERENCES DIM_SALESMAN(salesman_id),
    transaction_date DATE NOT NULL REFERENCES DIM_DATE(date_id),
    revenue_dzd NUMERIC(15,2) NOT NULL,
    cost_dzd NUMERIC(15,2) NOT NULL,
    margin_dzd NUMERIC(15,2) GENERATED ALWAYS AS (revenue_dzd - cost_dzd) STORED,
    transaction_type VARCHAR(50) NOT NULL, -- marketing_spend, salary, sale, operations
    is_placeholder BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    deleted_at TIMESTAMPTZ DEFAULT NULL
);

-- FACT_PIPELINE: Future pre-built CRM pipeline facts
CREATE TABLE FACT_PIPELINE (
    pipeline_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    prospect_id UUID REFERENCES DIM_PROSPECT(prospect_id),
    salesman_id INTEGER REFERENCES DIM_SALESMAN(salesman_id),
    service_id INTEGER REFERENCES DIM_SERVICE(service_id),
    lead_date DATE NOT NULL REFERENCES DIM_DATE(date_id),
    status VARCHAR(50) NOT NULL, -- new, contacted, qualified, proposal, won, lost
    conversion_date DATE REFERENCES DIM_DATE(date_id),
    deal_value_dzd NUMERIC(15,2),
    cycle_days INTEGER GENERATED ALWAYS AS (conversion_date - lead_date) STORED,
    is_placeholder BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    deleted_at TIMESTAMPTZ DEFAULT NULL
);

-- =========================================================================
-- 4. INDEXES
-- =========================================================================

CREATE INDEX idx_fact_lead_prospect ON FACT_LEAD(prospect_id);
CREATE INDEX idx_fact_lead_date ON FACT_LEAD(date_id);
CREATE INDEX idx_fact_lead_channel ON FACT_LEAD(channel_id);
CREATE INDEX idx_fact_lead_salesman ON FACT_LEAD(salesman_id);
CREATE INDEX idx_fact_lead_service ON FACT_LEAD(service_id);
CREATE INDEX idx_dim_prospect_email ON DIM_PROSPECT(email);

-- =========================================================================
-- 5. MATERIALIZED VIEWS (KPI LAYER)
-- =========================================================================

-- KPI 1: Total leads by channel
CREATE MATERIALIZED VIEW kpi_leads_by_channel AS
SELECT
  c.channel_name_fr,
  c.channel_code,
  COUNT(fl.lead_id) AS total_leads,
  COUNT(DISTINCT fl.prospect_id) AS unique_prospects,
  ROUND(COUNT(fl.lead_id) * 100.0 / NULLIF(SUM(COUNT(fl.lead_id)) OVER (), 0), 2) AS pct_share
FROM FACT_LEAD fl
JOIN DIM_CHANNEL c USING (channel_id)
WHERE fl.deleted_at IS NULL
GROUP BY c.channel_name_fr, c.channel_code;

-- KPI 2: Leads by service per channel
CREATE MATERIALIZED VIEW kpi_leads_by_service_channel AS
SELECT
  c.channel_name_fr,
  c.channel_code,
  s.service_name_fr,
  s.service_code,
  COUNT(*) AS lead_count
FROM FACT_LEAD fl
JOIN DIM_CHANNEL c USING (channel_id)
JOIN DIM_SERVICE s USING (service_id)
WHERE fl.deleted_at IS NULL
GROUP BY c.channel_name_fr, c.channel_code, s.service_name_fr, s.service_code;

-- KPI 3: Commercial performance (outbound only)
CREATE MATERIALIZED VIEW kpi_salesman_performance AS
SELECT
  sm.salesman_name,
  s.service_name_fr,
  sec.sector_name_fr,
  COUNT(*) AS leads_handled,
  ROUND(COUNT(*) FILTER (WHERE sm.salesman_name = 'Unassigned') * 100.0
        / NULLIF(COUNT(*), 0), 2) AS pct_unassigned
FROM FACT_LEAD fl
JOIN DIM_SALESMAN sm USING (salesman_id)
JOIN DIM_SERVICE s USING (service_id)
JOIN DIM_SECTOR sec USING (sector_id)
WHERE fl.deleted_at IS NULL
  AND fl.channel_id = (SELECT channel_id FROM DIM_CHANNEL WHERE channel_code='outbound')
GROUP BY sm.salesman_name, s.service_name_fr, sec.sector_name_fr;

-- KPI 4: Multi-channel prospects (high-value signal)
CREATE MATERIALIZED VIEW kpi_multichannel_prospects AS
SELECT
  COUNT(*) FILTER (WHERE multi_channel = TRUE) AS multichannel_count,
  COUNT(*) AS total_prospects,
  ROUND(COUNT(*) FILTER (WHERE multi_channel=TRUE) * 100.0
        / NULLIF(COUNT(*), 0), 2) AS multichannel_pct
FROM DIM_PROSPECT
WHERE deleted_at IS NULL;

-- KPI 5: Lead qualification by project stage (events)
CREATE MATERIALIZED VIEW kpi_event_qualification AS
SELECT
  ps.stage_name_fr,
  ps.stage_code,
  ps.priority_score,
  COUNT(*) AS prospect_count,
  ROUND(COUNT(*) * 100.0 / NULLIF(SUM(COUNT(*)) OVER (), 0), 2) AS pct
FROM FACT_LEAD fl
JOIN DIM_PROJECT_STAGE ps USING (stage_id)
WHERE fl.deleted_at IS NULL
  AND fl.channel_id = (SELECT channel_id FROM DIM_CHANNEL WHERE channel_code='event')
GROUP BY ps.stage_name_fr, ps.stage_code, ps.priority_score
ORDER BY ps.priority_score DESC;

-- KPI 6: Leads over time (marketing campaigns only)
CREATE MATERIALIZED VIEW kpi_campaign_daily_volume AS
SELECT
  d.date_id,
  d.day_name_fr,
  d.week,
  d.month,
  d.year,
  s.service_name_fr,
  s.service_code,
  COUNT(*) AS daily_leads
FROM FACT_LEAD fl
JOIN DIM_DATE d USING (date_id)
JOIN DIM_SERVICE s USING (service_id)
WHERE fl.deleted_at IS NULL
  AND fl.channel_id = (SELECT channel_id FROM DIM_CHANNEL WHERE channel_code='marketing_campaign')
GROUP BY d.date_id, d.day_name_fr, d.week, d.month, d.year, s.service_name_fr, s.service_code;

-- KPI 7: Workshop registration volume
CREATE MATERIALIZED VIEW kpi_workshop_registrations AS
SELECT
  w.workshop_name_fr,
  w.workshop_code,
  COUNT(*) AS registrations,
  COUNT(DISTINCT fl.prospect_id) AS unique_registrants,
  COUNT(*) - COUNT(DISTINCT fl.prospect_id) AS internal_duplicates
FROM FACT_LEAD fl
JOIN DIM_WORKSHOP w USING (workshop_id)
WHERE fl.deleted_at IS NULL
  AND fl.channel_id = (SELECT channel_id FROM DIM_CHANNEL WHERE channel_code='website')
GROUP BY w.workshop_name_fr, w.workshop_code;

-- KPI 8: Data quality score per ingestion batch
CREATE MATERIALIZED VIEW kpi_data_quality AS
SELECT
  source_type,
  AVG(row_count_rejected::float / NULLIF(row_count_raw,0)) AS avg_rejection_rate,
  COUNT(*) AS ingestion_count,
  MAX(ingested_at) AS last_ingestion
FROM INGESTION_LOG
GROUP BY source_type;
