from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, status
from sqlalchemy.orm import Session
from typing import Optional, List, Dict, Any
from datetime import datetime

from ..database import get_db
from ..models import IngestionLog, UserAccount
from ..schemas import IngestionLogResponse, IngestUploadResponse
from ..auth import require_admin, require_analyst_or_higher
from ..etl.pipeline import process_file_ingestion

router = APIRouter(prefix="/ingest", tags=["Data Ingestion"])

@router.post("/upload", response_model=IngestUploadResponse)
async def upload_file(
    file: UploadFile = File(...),
    source_type: Optional[str] = Form(None),
    current_user: UserAccount = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    Ingest a new lead spreadsheet (CSV/XLSX).
    Automatically detects the source based on the filename if not specified.
    RESTRICTED TO ADMINS.
    """
    file_bytes = await file.read()
    
    # Process ETL
    res = process_file_ingestion(
        db=db,
        file_bytes=file_bytes,
        filename=file.filename,
        uploaded_by=current_user.email,
        source_type=source_type
    )
    
    if res["status"] == "failed":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "msg": "File ingestion failed completely due to formatting or mapping errors.",
                "errors": res["errors"]
            }
        )
        
    return res

@router.get("/batches", response_model=Dict[str, Any])
def list_batches(
    page: int = 1,
    limit: int = 20,
    current_user: UserAccount = Depends(require_analyst_or_higher),
    db: Session = Depends(get_db)
):
    """
    Get a paginated history of all file ingestions.
    RESTRICTED TO ANALYSTS AND HIGHER.
    """
    offset = (page - 1) * limit
    
    total = db.query(IngestionLog).count()
    batches = db.query(IngestionLog)\
        .order_by(IngestionLog.ingested_at.desc())\
        .offset(offset)\
        .limit(limit)\
        .all()
        
    return {
        "status": "success",
        "data": batches,
        "meta": {
            "total": total,
            "page": page,
            "limit": limit
        },
        "generated_at": datetime.utcnow().isoformat()
    }

@router.get("/batches/{batch_id}", response_model=Dict[str, Any])
def get_batch_detail(
    batch_id: str,
    current_user: UserAccount = Depends(require_analyst_or_higher),
    db: Session = Depends(get_db)
):
    """
    Get full details of a specific ingestion batch, including detailed row-by-row error logs.
    RESTRICTED TO ANALYSTS AND HIGHER.
    """
    batch = db.query(IngestionLog).filter(IngestionLog.batch_id == batch_id).first()
    if not batch:
        raise HTTPException(status_code=404, detail="Batch log not found.")
        
    return {
        "status": "success",
        "data": batch,
        "generated_at": datetime.utcnow().isoformat()
    }
