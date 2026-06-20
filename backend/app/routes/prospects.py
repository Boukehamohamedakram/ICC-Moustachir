from fastapi import APIRouter, Depends, Query, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import text
from typing import Optional, Dict, Any, List
from datetime import datetime

from ..database import get_db
from ..models import UserAccount, DimProspect
from ..schemas import ProspectResponse, ProspectDetailResponse, ProspectSourceResponse
from ..auth import require_analyst_or_higher

router = APIRouter(prefix="/prospects", tags=["Prospect Management"])

@router.get("", response_model=Dict[str, Any])
def list_prospects(
    source: Optional[str] = Query(None),
    service: Optional[str] = Query(None),
    salesman: Optional[str] = Query(None), # raw or normalized name
    stage: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    current_user: UserAccount = Depends(require_analyst_or_higher),
    db: Session = Depends(get_db)
):
    """
    Search and filter prospects dynamically.
    RESTRICTED TO ANALYSTS AND MANAGERS/ADMINS.
    """
    offset = (page - 1) * limit
    
    # Base query
    query_str = """
        SELECT DISTINCT p.prospect_id, p.email, p.email_valid, p.full_name, 
                        p.phone_normalized, p.phone_raw, p.first_seen_at, 
                        p.first_source, p.multi_channel, p.is_duplicate
        FROM DIM_PROSPECT p
        LEFT JOIN FACT_LEAD fl ON p.prospect_id = fl.prospect_id
        LEFT JOIN DIM_CHANNEL c ON fl.channel_id = c.channel_id
        LEFT JOIN DIM_SERVICE s ON fl.service_id = s.service_id
        LEFT JOIN DIM_SALESMAN sm ON fl.salesman_id = sm.salesman_id
        LEFT JOIN DIM_PROJECT_STAGE ps ON fl.stage_id = ps.stage_id
        WHERE p.deleted_at IS NULL AND (fl.lead_id IS NULL OR fl.deleted_at IS NULL)
    """
    
    count_query_str = """
        SELECT COUNT(DISTINCT p.prospect_id)
        FROM DIM_PROSPECT p
        LEFT JOIN FACT_LEAD fl ON p.prospect_id = fl.prospect_id
        LEFT JOIN DIM_CHANNEL c ON fl.channel_id = c.channel_id
        LEFT JOIN DIM_SERVICE s ON fl.service_id = s.service_id
        LEFT JOIN DIM_SALESMAN sm ON fl.salesman_id = sm.salesman_id
        LEFT JOIN DIM_PROJECT_STAGE ps ON fl.stage_id = ps.stage_id
        WHERE p.deleted_at IS NULL AND (fl.lead_id IS NULL OR fl.deleted_at IS NULL)
    """
    
    filters = []
    params = {}
    
    if source:
        filters.append("c.channel_code = :source")
        params["source"] = source
    if service:
        filters.append("s.service_code = :service")
        params["service"] = service
    if salesman:
        filters.append("sm.salesman_name = :salesman")
        params["salesman"] = salesman
    if stage:
        filters.append("ps.stage_code = :stage")
        params["stage"] = stage
        
    if filters:
        filter_clause = " AND " + " AND ".join(filters)
        query_str += filter_clause
        count_query_str += filter_clause
        
    query_str += " ORDER BY p.first_seen_at DESC LIMIT :limit OFFSET :offset"
    params["limit"] = limit
    params["offset"] = offset
    
    # Run queries
    total = db.execute(text(count_query_str), {k: v for k, v in params.items() if k not in ("limit", "offset")}).scalar() or 0
    results = db.execute(text(query_str), params).fetchall()
    
    prospects = [
        {
            "prospect_id": r[0],
            "email": r[1],
            "email_valid": r[2],
            "full_name": r[3],
            "phone_normalized": r[4],
            "phone_raw": r[5],
            "first_seen_at": r[6],
            "first_source": r[7],
            "multi_channel": r[8],
            "is_duplicate": r[9]
        }
        for r in results
    ]
    
    return {
        "status": "success",
        "data": prospects,
        "meta": {
            "total": total,
            "page": page,
            "limit": limit
        },
        "generated_at": datetime.utcnow().isoformat()
    }

@router.get("/{prospect_id}", response_model=Dict[str, Any])
def get_prospect(
    prospect_id: str,
    current_user: UserAccount = Depends(require_analyst_or_higher),
    db: Session = Depends(get_db)
):
    """
    Get detailed profile of a specific prospect.
    """
    prospect = db.query(DimProspect).filter(DimProspect.prospect_id == prospect_id, DimProspect.deleted_at == None).first()
    if not prospect:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Prospect not found")
        
    return {
        "status": "success",
        "data": prospect,
        "generated_at": datetime.utcnow().isoformat()
    }

@router.get("/{prospect_id}/sources", response_model=Dict[str, Any])
def get_prospect_sources(
    prospect_id: str,
    current_user: UserAccount = Depends(require_analyst_or_higher),
    db: Session = Depends(get_db)
):
    """
    Get all touchpoints / campaign registrations for a prospect.
    """
    # Verify prospect exists
    prospect = db.query(DimProspect).filter(DimProspect.prospect_id == prospect_id, DimProspect.deleted_at == None).first()
    if not prospect:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Prospect not found")
        
    q = """
        SELECT 
          c.channel_code,
          c.channel_name_fr,
          fl.lead_date,
          s.service_name_fr,
          sm.salesman_name,
          fl.project_name,
          fl.company_name
        FROM FACT_LEAD fl
        JOIN DIM_CHANNEL c USING (channel_id)
        LEFT JOIN DIM_SERVICE s USING (service_id)
        LEFT JOIN DIM_SALESMAN sm USING (salesman_id)
        WHERE fl.prospect_id = :prospect_id AND fl.deleted_at IS NULL
        ORDER BY fl.lead_date DESC
    """
    res = db.execute(text(q), {"prospect_id": prospect_id}).fetchall()
    
    sources = [
        {
            "channel_code": r[0],
            "channel_name_fr": r[1],
            "lead_date": r[2].isoformat() if r[2] else None,
            "service_name_fr": r[3],
            "salesman_name": r[4],
            "project_name": r[5],
            "company_name": r[6]
        }
        for r in res
    ]
    return {
        "status": "success",
        "data": sources,
        "generated_at": datetime.utcnow().isoformat()
    }
