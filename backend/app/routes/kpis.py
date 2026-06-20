from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import text
from typing import Optional, Dict, Any, List, Tuple
from datetime import datetime, date

from ..database import get_db
from ..models import UserAccount
from ..auth import require_any_user

router = APIRouter(prefix="/kpis", tags=["KPI Analytics"])

def parse_date_params(from_str: Optional[str], to_str: Optional[str]) -> Tuple[Optional[datetime], Optional[datetime]]:
    from_date = None
    to_date = None
    if from_str:
        try:
            from_date = datetime.strptime(from_str, "%Y-%m-%d")
        except ValueError:
            pass
    if to_str:
        try:
            to_date = datetime.strptime(to_str, "%Y-%m-%d").replace(hour=23, minute=59, second=59)
        except ValueError:
            pass
    return from_date, to_date

@router.get("/summary", response_model=Dict[str, Any])
def get_kpi_summary(
    from_date: Optional[str] = Query(None, alias="from"),
    to_date: Optional[str] = Query(None, alias="to"),
    current_user: UserAccount = Depends(require_any_user),
    db: Session = Depends(get_db)
):
    """
    Get aggregated numbers for the main dashboard cards.
    Calculates dynamically if dates are specified, or falls back to fast SQL aggregates.
    """
    f_date, t_date = parse_date_params(from_date, to_date)
    
    # Base query for fact leads
    lead_query = "SELECT COUNT(*) FROM FACT_LEAD WHERE FACT_LEAD.deleted_at IS NULL"
    unassigned_query = "SELECT COUNT(*) FROM FACT_LEAD JOIN DIM_SALESMAN USING (salesman_id) WHERE FACT_LEAD.deleted_at IS NULL AND salesman_name = 'Unassigned'"
    
    params = {}
    if f_date:
        lead_query += " AND lead_date >= :from_date"
        unassigned_query += " AND lead_date >= :from_date"
        params["from_date"] = f_date
    if t_date:
        lead_query += " AND lead_date <= :to_date"
        unassigned_query += " AND lead_date <= :to_date"
        params["to_date"] = t_date

    # Leads this month query
    this_month_start = datetime.utcnow().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    month_query = "SELECT COUNT(*) FROM FACT_LEAD WHERE FACT_LEAD.deleted_at IS NULL AND lead_date >= :month_start"
    
    # 1. Total Leads
    total_leads = db.execute(text(lead_query), params).scalar() or 0
    
    # 2. Leads this month
    leads_this_month = db.execute(text(month_query), {"month_start": this_month_start}).scalar() or 0
    
    # 3. Unassigned Leads
    unassigned_count = db.execute(text(unassigned_query), params).scalar() or 0
    
    # 4. Multichannel prospects
    multi_q = "SELECT COUNT(*) FILTER (WHERE multi_channel = TRUE) AS mc, COUNT(*) AS tc FROM DIM_PROSPECT WHERE DIM_PROSPECT.deleted_at IS NULL"
    if f_date and t_date:
        multi_q += " AND first_seen_at >= :from_date AND first_seen_at <= :to_date"
    
    multi_res = db.execute(text(multi_q), params).first()
    mc_count = multi_res[0] if multi_res and multi_res[0] is not None else 0
    tc_count = multi_res[1] if multi_res and multi_res[1] is not None else 0
    mc_pct = round((mc_count * 100.0 / tc_count), 2) if tc_count > 0 else 0.0
    
    # 5. Top Channel
    chan_q = """
        SELECT c.channel_name_fr 
        FROM FACT_LEAD fl 
        JOIN DIM_CHANNEL c USING (channel_id)
        WHERE fl.deleted_at IS NULL
    """
    if f_date: chan_q += " AND lead_date >= :from_date"
    if t_date: chan_q += " AND lead_date <= :to_date"
    chan_q += " GROUP BY c.channel_name_fr ORDER BY COUNT(*) DESC LIMIT 1"
    
    top_channel = db.execute(text(chan_q), params).scalar()
    
    # 6. Data Quality Score
    dq_q = "SELECT AVG(row_count_cleaned::float / NULLIF(row_count_raw, 0)) FROM INGESTION_LOG"
    if f_date and t_date:
        dq_q += " WHERE ingested_at >= :from_date AND ingested_at <= :to_date"
    
    dq_score = db.execute(text(dq_q), params).scalar()
    dq_score_pct = round(dq_score * 100.0, 2) if dq_score is not None else 100.0

    # Financial and pipeline KPIs rely on dedicated fact tables
    finance_q = """
        SELECT
          COALESCE(SUM(revenue_dzd), 0) AS total_revenue,
          COALESCE(SUM(cost_dzd), 0) AS total_cost,
          COALESCE(SUM(revenue_dzd) FILTER (WHERE transaction_type = 'sale'), 0) AS total_sales_revenue,
          COALESCE(SUM(cost_dzd) FILTER (WHERE transaction_type = 'marketing_spend'), 0) AS marketing_spend,
                    COUNT(*) FILTER (WHERE transaction_type = 'sale') AS paying_customers
        FROM FACT_FINANCIAL
        WHERE deleted_at IS NULL
    """
    pipeline_q = """
        SELECT
          COUNT(*) AS total_pipeline,
          COUNT(*) FILTER (WHERE status = 'won') AS pipeline_won,
          COUNT(*) FILTER (WHERE status IN ('new','contacted','qualified','proposal')) AS pipeline_in_progress,
          ROUND(AVG(cycle_days) FILTER (WHERE status = 'won'), 2) AS avg_cycle_days
        FROM FACT_PIPELINE
        WHERE deleted_at IS NULL
    """
    if f_date:
        finance_q += " AND transaction_date >= :from_date"
        pipeline_q += " AND lead_date >= :from_date"
    if t_date:
        finance_q += " AND transaction_date <= :to_date"
        pipeline_q += " AND lead_date <= :to_date"

    finance_res = db.execute(text(finance_q), params).first()
    pipeline_res = db.execute(text(pipeline_q), params).first()

    total_revenue = float(finance_res[0]) if finance_res and finance_res[0] is not None else 0.0
    total_cost = float(finance_res[1]) if finance_res and finance_res[1] is not None else 0.0
    total_sales_revenue = float(finance_res[2]) if finance_res and finance_res[2] is not None else 0.0
    marketing_spend = float(finance_res[3]) if finance_res and finance_res[3] is not None else 0.0
    paying_customers = int(finance_res[4]) if finance_res and finance_res[4] is not None else 0

    pipeline_total = int(pipeline_res[0]) if pipeline_res and pipeline_res[0] is not None else 0
    pipeline_won = int(pipeline_res[1]) if pipeline_res and pipeline_res[1] is not None else 0
    pipeline_in_progress = int(pipeline_res[2]) if pipeline_res and pipeline_res[2] is not None else 0
    avg_cycle_days = float(pipeline_res[3]) if pipeline_res and pipeline_res[3] is not None else 0.0

    cac = round(marketing_spend / paying_customers, 2) if paying_customers > 0 else 0.0
    ltv = round(total_revenue / paying_customers, 2) if paying_customers > 0 else 0.0
    conversion_rate_pct = round(pipeline_won * 100.0 / pipeline_total, 2) if pipeline_total > 0 else 0.0
    # Additional KPIs
    # revenue growth: compare last 30 days vs previous 30 days
    rev_recent_q = "SELECT COALESCE(SUM(revenue_dzd),0) FROM FACT_FINANCIAL WHERE deleted_at IS NULL AND transaction_date >= (CURRENT_DATE - INTERVAL '30 day')"
    rev_prev_q = "SELECT COALESCE(SUM(revenue_dzd),0) FROM FACT_FINANCIAL WHERE deleted_at IS NULL AND transaction_date >= (CURRENT_DATE - INTERVAL '60 day') AND transaction_date < (CURRENT_DATE - INTERVAL '30 day')"
    rev_recent = float(db.execute(text(rev_recent_q)).scalar() or 0.0)
    rev_prev = float(db.execute(text(rev_prev_q)).scalar() or 0.0)
    revenue_growth_pct = round((rev_recent - rev_prev) * 100.0 / rev_prev, 2) if rev_prev > 0 else 0.0

    # Margin by service
    margin_q = "SELECT s.service_name_fr, COALESCE(SUM(f.revenue_dzd - f.cost_dzd),0) as margin FROM FACT_FINANCIAL f JOIN DIM_SERVICE s USING (service_id) WHERE f.deleted_at IS NULL GROUP BY s.service_name_fr ORDER BY margin DESC LIMIT 10"
    margin_rows = db.execute(text(margin_q)).fetchall()
    margin_by_service = [{"service_name_fr": r[0], "margin_dzd": float(r[1])} for r in margin_rows]

    # Qualified meetings (approx): leads with stage 'qualified' in FACT_LEAD
    qual_q = "SELECT COUNT(*) FROM FACT_LEAD fl JOIN DIM_PROJECT_STAGE ps USING (stage_id) WHERE fl.deleted_at IS NULL AND ps.stage_code = 'qualified'"
    qualified_meetings = int(db.execute(text(qual_q)).scalar() or 0)

    # Churn Rate: % of customers who had transactions before but none recently (>90 days)
    churn_q = """
        WITH prev_customers AS (
            SELECT DISTINCT service_id
            FROM FACT_FINANCIAL
            WHERE deleted_at IS NULL AND transaction_type = 'sale'
            AND transaction_date < (CURRENT_DATE - INTERVAL '90 days')
        ),
        active_customers AS (
            SELECT DISTINCT service_id
            FROM FACT_FINANCIAL
            WHERE deleted_at IS NULL AND transaction_type = 'sale'
            AND transaction_date >= (CURRENT_DATE - INTERVAL '90 days')
        ),
        churned AS (
            SELECT COUNT(DISTINCT pc.service_id) AS churn_count
            FROM prev_customers pc
            LEFT JOIN active_customers ac ON pc.service_id = ac.service_id
            WHERE ac.service_id IS NULL
        )
        SELECT 
          ROUND(100.0 * (SELECT churn_count FROM churned) 
                 / NULLIF((SELECT COUNT(*) FROM prev_customers), 0), 2)
    """
    churn_rate_pct = float(db.execute(text(churn_q)).scalar() or 0.0)

    # RFM Score: Weighted score combining Recency, Frequency, Monetary (scale 0-100)
    rfm_q = """
        WITH rfm_data AS (
            SELECT
              COUNT(DISTINCT DATE(transaction_date)) AS freq,
              MAX(transaction_date) AS last_txn,
              (CURRENT_DATE - MAX(transaction_date::DATE))::INT AS recency_days,
              COALESCE(SUM(revenue_dzd), 0) AS monetary
            FROM FACT_FINANCIAL
            WHERE deleted_at IS NULL AND transaction_type = 'sale'
        )
        SELECT 
          ROUND(
            (
              (CASE WHEN recency_days < 30 THEN 5.0 WHEN recency_days < 60 THEN 4.0 WHEN recency_days < 90 THEN 3.0 ELSE 1.0 END) * 30.0 +
              (CASE WHEN freq >= 10 THEN 5.0 WHEN freq >= 5 THEN 4.0 WHEN freq >= 2 THEN 3.0 ELSE 1.0 END) * 30.0 +
              (CASE WHEN monetary > 1000000 THEN 5.0 WHEN monetary > 500000 THEN 4.0 WHEN monetary > 100000 THEN 3.0 ELSE 1.0 END) * 40.0
            )::numeric
          , 1)
        FROM rfm_data
    """
    rfm_score = float(db.execute(text(rfm_q)).scalar() or None)

    # Customer Health Score: Composite from multiple factors (0-100)
    health_q = """
        SELECT 
          ROUND(
            (
            COALESCE(
              (SUM(CASE WHEN ff.transaction_type = 'sale' THEN 1.0 ELSE 0.0 END) / NULLIF(COUNT(*), 0)) * 25.0,
              0
            ) +
            COALESCE(
              (COUNT(*) FILTER (WHERE fp.status = 'won')::FLOAT / NULLIF(COUNT(*) FILTER (WHERE fp.status IS NOT NULL), 0)) * 35.0,
              0
            ) +
            COALESCE(
              LEAST(SUM(ff.revenue_dzd) FILTER (WHERE ff.transaction_type = 'sale') / 1000000.0, 100.0) * 0.2,
              0
            ) +
            20.0
            )::numeric
          , 1)
        FROM FACT_FINANCIAL ff
        FULL OUTER JOIN FACT_PIPELINE fp ON 1=1
        WHERE ff.deleted_at IS NULL OR fp.deleted_at IS NULL
    """
    customer_health_score = float(db.execute(text(health_q)).scalar() or None)

    # Map KPIs into the requested 4 segments
    segments = {
        "agent_commercial": {
            "leads_handled_total": total_leads,
            "leads_this_month": leads_this_month,
            "unassigned_count": unassigned_count,
            "sales_conversion_pct": conversion_rate_pct,
            "avg_sales_cycle_days": avg_cycle_days,
            "qualified_meetings": qualified_meetings,
        },
        "service": {
            "total_revenue_dzd": total_revenue,
            "total_cost_dzd": total_cost,
            "total_sales_revenue_dzd": total_sales_revenue,
            "margin_by_service": margin_by_service,
            "ltv_dzd": ltv,
            "ttm": None,
        },
        "canal": {
            "multichannel_count": mc_count,
            "multichannel_pct": mc_pct,
            "top_channel_name": top_channel or "N/A",
            "leads_by_channel": [dict(zip(["channel_name_fr","channel_code","total_leads","unique_prospects","pct_share"], r)) for r in db.execute(text("SELECT * FROM kpi_leads_by_channel")).fetchall()]
        },
        "campagne": {
            "marketing_spend_dzd": marketing_spend,
            "cac_dzd": cac,
            "conversion_rate_pct": conversion_rate_pct,
            "campaign_daily_volume": [dict(zip(["date_id","day_name_fr","week","month","year","service_name_fr","service_code","daily_leads"], r)) for r in db.execute(text("SELECT * FROM kpi_campaign_daily_volume LIMIT 30")).fetchall()]
        }
    }

    # Executive overview: only include composite, non-duplicated metrics
    exec_overview = {
        "data_quality_score": dq_score_pct,
        "revenue_growth_pct": revenue_growth_pct,
        "churn_rate_pct": churn_rate_pct,
        "rfm_score": rfm_score,
        "customer_health_score": customer_health_score
    }

    return {
        "status": "success",
        "data": {
            "segments": segments,
            "executive": exec_overview
        },
        "generated_at": datetime.utcnow().isoformat()
    }

@router.get("/leads/by-channel", response_model=Dict[str, Any])
def get_leads_by_channel(
    from_date: Optional[str] = Query(None, alias="from"),
    to_date: Optional[str] = Query(None, alias="to"),
    current_user: UserAccount = Depends(require_any_user),
    db: Session = Depends(get_db)
):
    """
    Leads volume and percentage shares by acquisition channel.
    """
    f_date, t_date = parse_date_params(from_date, to_date)
    
    if not f_date and not t_date:
        # Fetch from Materialized View
        res = db.execute(text("SELECT * FROM kpi_leads_by_channel")).fetchall()
    else:
        # Dynamic query
        q = """
            SELECT 
              c.channel_name_fr,
              c.channel_code,
              COUNT(fl.lead_id) AS total_leads,
              COUNT(DISTINCT fl.prospect_id) AS unique_prospects,
              ROUND(COUNT(fl.lead_id) * 100.0 / NULLIF(SUM(COUNT(fl.lead_id)) OVER (), 0), 2) AS pct_share
            FROM FACT_LEAD fl
            JOIN DIM_CHANNEL c USING (channel_id)
            WHERE fl.deleted_at IS NULL
        """
        params = {}
        if f_date:
            q += " AND fl.lead_date >= :from_date"
            params["from_date"] = f_date
        if t_date:
            q += " AND fl.lead_date <= :to_date"
            params["to_date"] = t_date
        q += " GROUP BY c.channel_name_fr, c.channel_code"
        res = db.execute(text(q), params).fetchall()

    data = [
        {
            "channel_name_fr": r[0],
            "channel_code": r[1],
            "total_leads": r[2],
            "unique_prospects": r[3],
            "pct_share": float(r[4]) if r[4] is not None else 0.0
        }
        for r in res
    ]
    
    return {
        "status": "success",
        "data": data,
        "generated_at": datetime.utcnow().isoformat()
    }

@router.get("/leads/by-service", response_model=Dict[str, Any])
def get_leads_by_service(
    from_date: Optional[str] = Query(None, alias="from"),
    to_date: Optional[str] = Query(None, alias="to"),
    current_user: UserAccount = Depends(require_any_user),
    db: Session = Depends(get_db)
):
    """
    Leads count by service per channel.
    """
    f_date, t_date = parse_date_params(from_date, to_date)
    
    if not f_date and not t_date:
        res = db.execute(text("SELECT * FROM kpi_leads_by_service_channel")).fetchall()
    else:
        q = """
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
        """
        params = {}
        if f_date:
            q += " AND fl.lead_date >= :from_date"
            params["from_date"] = f_date
        if t_date:
            q += " AND fl.lead_date <= :to_date"
            params["to_date"] = t_date
        q += " GROUP BY c.channel_name_fr, c.channel_code, s.service_name_fr, s.service_code"
        res = db.execute(text(q), params).fetchall()
        
    data = [
        {
            "channel_name_fr": r[0],
            "channel_code": r[1],
            "service_name_fr": r[2],
            "service_code": r[3],
            "lead_count": r[4]
        }
        for r in res
    ]
    return {
        "status": "success",
        "data": data,
        "generated_at": datetime.utcnow().isoformat()
    }

@router.get("/leads/by-salesman", response_model=Dict[str, Any])
def get_leads_by_salesman(
    from_date: Optional[str] = Query(None, alias="from"),
    to_date: Optional[str] = Query(None, alias="to"),
    current_user: UserAccount = Depends(require_any_user),
    db: Session = Depends(get_db)
):
    """
    Commercial performance showing handled leads per salesman.
    Enforces filtering for salesman role.
    """
    f_date, t_date = parse_date_params(from_date, to_date)
    
    is_salesman_role = current_user.role == "salesman"
    salesman_filter_name = current_user.full_name # e.g. "Farid"
    
    q = """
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
    """
    
    params = {}
    if f_date:
        q += " AND fl.lead_date >= :from_date"
        params["from_date"] = f_date
    if t_date:
        q += " AND fl.lead_date <= :to_date"
        params["to_date"] = t_date
        
    if is_salesman_role:
        q += " AND sm.salesman_name = :salesman_filter"
        params["salesman_filter"] = salesman_filter_name
        
    q += " GROUP BY sm.salesman_name, s.service_name_fr, sec.sector_name_fr"
    res = db.execute(text(q), params).fetchall()
    
    data = [
        {
            "salesman_name": r[0],
            "service_name_fr": r[1],
            "sector_name_fr": r[2],
            "leads_handled": r[3],
            "pct_unassigned": float(r[4]) if r[4] is not None else 0.0
        }
        for r in res
    ]
    return {
        "status": "success",
        "data": data,
        "generated_at": datetime.utcnow().isoformat()
    }

@router.get("/leads/timeline", response_model=Dict[str, Any])
def get_leads_timeline(
    granularity: str = Query("week", regex="^(day|week|month)$"),
    from_date: Optional[str] = Query(None, alias="from"),
    to_date: Optional[str] = Query(None, alias="to"),
    current_user: UserAccount = Depends(require_any_user),
    db: Session = Depends(get_db)
):
    """
    Leads volume timeline. Granularities: day, week, month.
    """
    f_date, t_date = parse_date_params(from_date, to_date)
    
    # We can perform date grouping dynamically
    date_trunc_expr = "day"
    if granularity == "week":
        date_trunc_expr = "week"
    elif granularity == "month":
        date_trunc_expr = "month"
        
    q = f"""
        SELECT 
          DATE_TRUNC('{date_trunc_expr}', fl.lead_date)::date AS period,
          c.channel_name_fr,
          COUNT(*) AS count
        FROM FACT_LEAD fl
        JOIN DIM_CHANNEL c USING (channel_id)
        WHERE fl.deleted_at IS NULL
    """
    
    params = {}
    if f_date:
        q += " AND fl.lead_date >= :from_date"
        params["from_date"] = f_date
    if t_date:
        q += " AND fl.lead_date <= :to_date"
        params["to_date"] = t_date
        
    q += f" GROUP BY period, c.channel_name_fr ORDER BY period ASC, c.channel_name_fr"
    res = db.execute(text(q), params).fetchall()
    
    data = [
        {
            "period": r[0].isoformat() if isinstance(r[0], (date, datetime)) else str(r[0]),
            "channel_name_fr": r[1],
            "count": r[2]
        }
        for r in res
    ]
    return {
        "status": "success",
        "data": data,
        "generated_at": datetime.utcnow().isoformat()
    }

@router.get("/leads/qualification", response_model=Dict[str, Any])
def get_leads_qualification(
    from_date: Optional[str] = Query(None, alias="from"),
    to_date: Optional[str] = Query(None, alias="to"),
    current_user: UserAccount = Depends(require_any_user),
    db: Session = Depends(get_db)
):
    """
    Lead qualification project stage distribution (event leads only).
    """
    f_date, t_date = parse_date_params(from_date, to_date)
    
    if not f_date and not t_date:
        res = db.execute(text("SELECT * FROM kpi_event_qualification")).fetchall()
    else:
        q = """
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
        """
        params = {}
        if f_date:
            q += " AND fl.lead_date >= :from_date"
            params["from_date"] = f_date
        if t_date:
            q += " AND fl.lead_date <= :to_date"
            params["to_date"] = t_date
        q += " GROUP BY ps.stage_name_fr, ps.stage_code, ps.priority_score ORDER BY ps.priority_score DESC"
        res = db.execute(text(q), params).fetchall()
        
    data = [
        {
            "stage_name_fr": r[0],
            "stage_code": r[1],
            "priority_score": r[2],
            "prospect_count": r[3],
            "pct": float(r[4]) if r[4] is not None else 0.0
        }
        for r in res
    ]
    return {
        "status": "success",
        "data": data,
        "generated_at": datetime.utcnow().isoformat()
    }

@router.get("/leads/multichannel", response_model=Dict[str, Any])
def get_leads_multichannel(
    from_date: Optional[str] = Query(None, alias="from"),
    to_date: Optional[str] = Query(None, alias="to"),
    current_user: UserAccount = Depends(require_any_user),
    db: Session = Depends(get_db)
):
    """
    Count and percent of high-value prospects appearing across multiple channels.
    """
    f_date, t_date = parse_date_params(from_date, to_date)
    
    if not f_date and not t_date:
        res = db.execute(text("SELECT * FROM kpi_multichannel_prospects")).fetchone()
    else:
        q = """
            SELECT
              COUNT(*) FILTER (WHERE multi_channel = TRUE) AS multichannel_count,
              COUNT(*) AS total_prospects,
              ROUND(COUNT(*) FILTER (WHERE multi_channel=TRUE) * 100.0
                    / NULLIF(COUNT(*), 0), 2) AS multichannel_pct
            FROM DIM_PROSPECT
            WHERE DIM_PROSPECT.deleted_at IS NULL
        """
        params = {}
        if f_date:
            q += " AND first_seen_at >= :from_date"
            params["from_date"] = f_date
        if t_date:
            q += " AND first_seen_at <= :to_date"
            params["to_date"] = t_date
        res = db.execute(text(q), params).fetchone()
        
    data = {
        "multichannel_count": res[0] if res and res[0] is not None else 0,
        "total_prospects": res[1] if res and res[1] is not None else 0,
        "multichannel_pct": float(res[2]) if res and res[2] is not None else 0.0
    }
    return {
        "status": "success",
        "data": data,
        "generated_at": datetime.utcnow().isoformat()
    }

@router.get("/workshops/registrations", response_model=Dict[str, Any])
def get_workshop_registrations(
    from_date: Optional[str] = Query(None, alias="from"),
    to_date: Optional[str] = Query(None, alias="to"),
    current_user: UserAccount = Depends(require_any_user),
    db: Session = Depends(get_db)
):
    """
    Registrations by workshop and dedup impacts.
    """
    f_date, t_date = parse_date_params(from_date, to_date)
    
    if not f_date and not t_date:
        res = db.execute(text("SELECT * FROM kpi_workshop_registrations")).fetchall()
    else:
        q = """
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
        """
        params = {}
        if f_date:
            q += " AND fl.lead_date >= :from_date"
            params["from_date"] = f_date
        if t_date:
            q += " AND fl.lead_date <= :to_date"
            params["to_date"] = t_date
        q += " GROUP BY w.workshop_name_fr, w.workshop_code"
        res = db.execute(text(q), params).fetchall()
        
    data = [
        {
            "workshop_name_fr": r[0],
            "workshop_code": r[1],
            "registrations": r[2],
            "unique_registrants": r[3],
            "internal_duplicates": r[4]
        }
        for r in res
    ]
    return {
        "status": "success",
        "data": data,
        "generated_at": datetime.utcnow().isoformat()
    }

@router.get("/quality/data-health", response_model=Dict[str, Any])
def get_data_health(
    from_date: Optional[str] = Query(None, alias="from"),
    to_date: Optional[str] = Query(None, alias="to"),
    current_user: UserAccount = Depends(require_any_user),
    db: Session = Depends(get_db)
):
    """
    Data quality ingestion rates per source type.
    """
    f_date, t_date = parse_date_params(from_date, to_date)
    
    if not f_date and not t_date:
        res = db.execute(text("SELECT * FROM kpi_data_quality")).fetchall()
    else:
        q = """
            SELECT
              source_type,
              AVG(row_count_rejected::float / NULLIF(row_count_raw,0)) AS avg_rejection_rate,
              COUNT(*) AS ingestion_count,
              MAX(ingested_at) AS last_ingestion
            FROM INGESTION_LOG
        """
        params = {}
        if f_date:
            q += " WHERE ingested_at >= :from_date"
            params["from_date"] = f_date
        if t_date:
            q += " AND ingested_at <= :to_date"
            params["to_date"] = t_date
        q += " GROUP BY source_type"
        res = db.execute(text(q), params).fetchall()
        
    data = [
        {
            "source_type": r[0],
            "avg_rejection_rate": float(r[1]) if r[1] is not None else 0.0,
            "ingestion_count": r[2],
            "last_ingestion": r[3].isoformat() if isinstance(r[3], (date, datetime)) else str(r[3])
        }
        for r in res
    ]
    return {
        "status": "success",
        "data": data,
        "generated_at": datetime.utcnow().isoformat()
    }
