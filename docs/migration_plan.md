# Migration Plan: Reality 126 Target Schema

Generated scan of `migrations/01_schema.sql` vs the minimal `target_schema.json`.

## Detected (Reality Layer)

- Tables (selected):
  - USER_ACCOUNT
  - DIM_PROSPECT
  - DIM_SERVICE
  - DIM_CHANNEL
  - DIM_SALESMAN
  - DIM_SECTOR
  - DIM_PROJECT_STAGE
  - DIM_WORKSHOP
  - DIM_DATE
  - INGESTION_LOG
  - SALESMAN_MAPPING
  - FACT_LEAD (+ partitions FACT_LEAD_2024..2027, FACT_LEAD_DEFAULT)
  - FACT_FINANCIAL
  - FACT_PIPELINE

- Materialized views (KPI layer):
  - kpi_leads_by_channel
  - kpi_leads_by_service_channel
  - kpi_salesman_performance
  - kpi_multichannel_prospects
  - kpi_event_qualification
  - kpi_campaign_daily_volume
  - kpi_workshop_registrations
  - kpi_data_quality

## Target (desired minimal model)

- Facts required by `target_schema.json`:
  - `fact_lead` (exists as `FACT_LEAD`)
  - `fact_opportunity` (MISSING)
  - `fact_invoice` (MISSING — close match: `FACT_FINANCIAL` exists; consider rename/alias)
  - `fact_project_activity` (MISSING)

- Dimensions required:
  - `dim_customer` (MISSING — reality uses `DIM_PROSPECT`, mapable)
  - `dim_employee` (MISSING — reality uses `DIM_SALESMAN`, mapable)
  - `dim_service` (exists)
  - `dim_channel` (exists)
  - `dim_time` (exists as `DIM_DATE`)

## Observations / mismatches

- Naming differences: `dim_customer` vs `DIM_PROSPECT`, `dim_employee` vs `DIM_SALESMAN`, `dim_time` vs `DIM_DATE` — these are semantic matches and can be reconciled via aliases or migration DDL.
- `FACT_FINANCIAL` fulfills many finance/invoice needs but field names may differ from `fact_invoice` expectations (verify `amount_dzd`, `margin_dzd`, `transaction_type`, `days_to_payment`).
- `fact_opportunity` and `fact_project_activity` are not present; these are required to compute accurate pipeline, conversion, sales-cycle, TTM and project throughput KPIs without ad-hoc joins.
- KPI materialized views exist and can be reused as the KPI layer — good for immediate dashboard needs.

## Recommended Minimal Migration Steps (actionable)

1. Create `fact_opportunity` skeleton using fields:
   - `opportunity_id UUID PK, prospect_id, employee_id, service_id, stage, is_won BOOLEAN, deal_value_dzd NUMERIC, created_at, updated_at, is_placeholder BOOLEAN`

2. Standardize finance fact naming:
   - Option A (preferred): rename or create view `fact_invoice` as SELECT from `FACT_FINANCIAL` with canonical column names: `invoice_id`, `amount_dzd`, `cost_dzd`, `margin_dzd`, `transaction_type`, `days_to_payment`.
   - Option B: update KPI/ETL code to use `FACT_FINANCIAL` fields (less DB change).

3. Create `fact_project_activity` (or populate existing project tables) with: `activity_id, project_id, service_id, is_delivered, is_on_time, satisfaction_score, delay_days, created_at`.

4. Add or alias canonical dimension names (optional):
   - Create views `dim_customer` AS SELECT ... FROM `DIM_PROSPECT` (mapping fields) to avoid application refactor.
   - Create `dim_employee` view mapping from `DIM_SALESMAN` including `canonical_name`, `role`, `team` fields (may need ETL enrichment).

5. Validate existing materialized views and ensure they reference canonical table names or the new views created in step 4.

6. Incrementally backfill `fact_opportunity` and `fact_project_activity` from historical CRM or pipeline sources where available.

7. Add unit tests and sample queries for key KPIs (CAC, LTV, Churn, RFM, TTM, TRE, Health Score) to verify correctness against expected outputs.

## Quick commands (developer)

Run the provided Node script to regenerate a scan (requires node + ts-node or transpile):
```bash
# If you have ts-node installed
npx ts-node backend/src/modules/data_model/generate_migration_plan.ts

# Or transpile to JS and run with node
tsc backend/src/modules/data_model/generate_migration_plan.ts --outDir dist && node dist/backend/src/modules/data_model/generate_migration_plan.js
```

## Final note

This is a minimal, actionable plan to reach the target schema while preserving the existing KPI layer. If you want, I can:
- Generate the actual SQL DDL for the missing tables/views (prisma migration or plain SQL), or
- Implement `dim_*` view aliases and a `fact_invoice` view to avoid refactoring application code.
