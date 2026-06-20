from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import text
from typing import List, Dict, Any
from datetime import datetime

from ..database import get_db
from ..models import SalesmanMapping, DimService, DimSector, UserAccount
from ..schemas import SalesmanMappingResponse, SalesmanMappingCreate, ServiceResponse, SectorResponse
from ..auth import require_admin
from ..etl.pipeline import run_kpi_refresh

router = APIRouter(prefix="/admin", tags=["Admin Configurations"])

@router.get("/salesman/mappings", response_model=Dict[str, Any])
def get_salesman_mappings(
    current_user: UserAccount = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    List all salesman normalization mappings.
    RESTRICTED TO ADMINS.
    """
    mappings = db.query(SalesmanMapping).order_by(SalesmanMapping.raw_name).all()
    return {
        "status": "success",
        "data": mappings,
        "generated_at": datetime.utcnow().isoformat()
    }

@router.put("/salesman/mappings", response_model=Dict[str, Any])
def update_salesman_mappings(
    mappings: List[SalesmanMappingCreate],
    current_user: UserAccount = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    Upsert salesman normalization mappings.
    RESTRICTED TO ADMINS.
    """
    try:
        for m in mappings:
            existing = db.query(SalesmanMapping).filter(SalesmanMapping.raw_name == m.raw_name).first()
            if existing:
                existing.normalized_name = m.normalized_name
                existing.updated_at = datetime.utcnow()
            else:
                new_map = SalesmanMapping(
                    raw_name=m.raw_name,
                    normalized_name=m.normalized_name
                )
                db.add(new_map)
        db.commit()
        
        # Return updated list
        all_maps = db.query(SalesmanMapping).order_by(SalesmanMapping.raw_name).all()
        return {
            "status": "success",
            "data": all_maps,
            "generated_at": datetime.utcnow().isoformat()
        }
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to update mappings: {str(e)}"
        )

@router.get("/services", response_model=Dict[str, Any])
def get_services(
    current_user: UserAccount = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    List Moustachir services catalog.
    RESTRICTED TO ADMINS.
    """
    services = db.query(DimService).filter(DimService.is_active == True).all()
    return {
        "status": "success",
        "data": services,
        "generated_at": datetime.utcnow().isoformat()
    }

@router.get("/sectors", response_model=Dict[str, Any])
def get_sectors(
    current_user: UserAccount = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    List active activity sectors with labels.
    RESTRICTED TO ADMINS.
    """
    sectors = db.query(DimSector).filter(DimSector.is_active == True).all()
    return {
        "status": "success",
        "data": sectors,
        "generated_at": datetime.utcnow().isoformat()
    }

@router.post("/refresh-kpis", response_model=Dict[str, Any])
def refresh_kpis(
    current_user: UserAccount = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    Manually trigger database materialized views refresh.
    RESTRICTED TO ADMINS.
    """
    try:
        run_kpi_refresh(db)
        return {
            "status": "success",
            "message": "All materialized views for the KPI layer refreshed successfully.",
            "generated_at": datetime.utcnow().isoformat()
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to refresh KPIs: {str(e)}"
        )
