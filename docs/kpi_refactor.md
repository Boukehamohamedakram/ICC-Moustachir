**Summary of applied refactor (minimal notes)**

- Enforced dashboard segmentation to exactly 4 segments: `Agent Commercial`, `Service`, `Canal`, `Campagne`.
- Added `backend/src/modules/kpi/kpi.catalog.ts` exporting the `SEGMENTS` list and a `KPI_CATALOG` mapping listing required KPIs per segment.
- Exposed `/api/kpi/catalog` (TS backend) to provide the catalog to clients.
- Frontend helper added: `api.getKpiCatalog()` in `frontend/src/utils/api.js`.
- Added a minimal `target_schema.json` under `backend/src/modules/data_model/` describing the target design layer (facts & dims).
- Added `reality_scan.ts` utility to extract materialized view names from `migrations/01_schema.sql` (Reality Layer scan).
- Kept backend Python FastAPI `kpis.summary` endpoint mapping to the same 4 segments (no behavior change) to maintain single source-of-truth for the dashboard.

Next recommended steps (optional):
- Run the TS backend tests / build to ensure the new module compiles.
- Use `reality_scan.ts` to generate a concise inventory of the current DWH reality layer and compare to `target_schema.json` to create migration plans.
- Replace duplicated KPI implementations across Python and TS backends by migrating clients to `/api/kpi/catalog` and `/api/kpi/summary` where appropriate.
