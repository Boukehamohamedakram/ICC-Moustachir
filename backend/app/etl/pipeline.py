import os
import re
import pandas as pd
import io
import uuid
from datetime import datetime, timezone
from typing import Dict, Any, List, Tuple, Optional
from sqlalchemy.orm import Session
from sqlalchemy import text

from ..config import settings
from ..database import SessionLocal
from ..models import (
    IngestionLog, DimProspect, DimService, DimChannel, DimSalesman,
    DimSector, DimProjectStage, DimWorkshop, FactLead, SalesmanMapping
)
from .transformers import (
    clean_email, normalize_phone, generate_prospect_id,
    normalize_salesman, normalize_service, normalize_sector
)

def detect_source_type(filename: str) -> str:
    """
    Auto-detect source type from filename patterns
    """
    fn = filename.lower()
    if fn.startswith("campagnes"):
        return "marketing_campaign"
    elif fn.startswith("prospection_evenementielle"):
        return "event"
    elif fn.startswith("prospection_classique"):
        return "outbound"
    elif fn.startswith("website"):
        return "website"
    else:
        raise ValueError(f"Unknown source file pattern: {filename}")

def run_kpi_refresh(db: Session):
    """
    Refreshes all 8 Materialized Views
    """
    mvs = [
        "kpi_leads_by_channel",
        "kpi_leads_by_service_channel",
        "kpi_salesman_performance",
        "kpi_multichannel_prospects",
        "kpi_event_qualification",
        "kpi_campaign_daily_volume",
        "kpi_workshop_registrations",
        "kpi_data_quality"
    ]
    for mv in mvs:
        try:
            db.execute(text(f"REFRESH MATERIALIZED VIEW {mv};"))
            db.commit()
        except Exception as e:
            db.rollback()
            print(f"Error refreshing MV {mv}: {e}")

def process_file_ingestion(
    db: Session,
    file_bytes: bytes,
    filename: str,
    uploaded_by: str,
    source_type: Optional[str] = None
) -> Dict[str, Any]:
    """
    Main ETL execution pipeline.
    1. Detects and parses file content.
    2. Runs row-by-row cleansing and validation.
    3. Handles internal & cross-source deduplication.
    4. Writes results to DIM_PROSPECT and FACT_LEAD.
    5. Refreshes Materialized Views.
    """
    # Create batch record
    if not source_type:
        try:
            source_type = detect_source_type(filename)
        except Exception as e:
            # Create a failed log
            log = IngestionLog(
                filename=filename,
                source_type="unknown",
                uploaded_by=uploaded_by,
                row_count_raw=0,
                row_count_cleaned=0,
                row_count_rejected=0,
                status="failed",
                error_details=[{"row": 0, "field": "filename", "issue": "unknown_source_type", "raw_value": filename}]
            )
            db.add(log)
            db.commit()
            return {"batch_id": log.batch_id, "status": "failed", "errors": log.error_details}
            
    # Set up folders and store raw file
    batch_id = str(uuid.uuid4())
    date_path = datetime.utcnow().strftime("%Y-%m")
    raw_dir = os.path.join(settings.RAW_STORAGE_DIR, source_type, date_path, batch_id)
    os.makedirs(raw_dir, exist_ok=True)
    raw_file_path = os.path.join(raw_dir, filename)
    with open(raw_file_path, "wb") as f:
        f.write(file_bytes)

    # Initialize counters
    row_count_raw = 0
    row_count_cleaned = 0
    row_count_rejected = 0
    error_details = []
    
    # Load salesman mappings
    mappings = db.query(SalesmanMapping).all()
    salesman_mapping_dict = {m.raw_name: m.normalized_name for m in mappings}
    
    # Load dimension lookups
    channels = {c.channel_code: c.channel_id for c in db.query(DimChannel).all()}
    services = {s.service_code: s.service_id for s in db.query(DimService).all()}
    salesmen = {sm.salesman_name: sm.salesman_id for sm in db.query(DimSalesman).all()}
    sectors = {sec.sector_code: sec.sector_id for sec in db.query(DimSector).all()}
    stages = {st.stage_code: st.stage_id for st in db.query(DimProjectStage).all()}
    workshops = {w.workshop_code: w.workshop_id for w in db.query(DimWorkshop).all()}

    channel_id = channels.get(source_type)
    if not channel_id:
        error_details.append({"row": 0, "field": "channel", "issue": "missing_channel_dimension", "raw_value": source_type})
        log = IngestionLog(
            batch_id=batch_id,
            filename=filename,
            source_type=source_type,
            uploaded_by=uploaded_by,
            row_count_raw=0,
            row_count_cleaned=0,
            row_count_rejected=0,
            status="failed",
            error_details=error_details
        )
        db.add(log)
        db.commit()
        return {"batch_id": batch_id, "status": "failed", "errors": error_details}

    # DataFrames container
    dfs_to_process = [] # List of tuples: (DataFrame, workshop_code_or_None)
    
    try:
        # Step 2: Parse raw files depending on source type
        if source_type == "marketing_campaign":
            # CSV with columns: created_time, full_name, phone_number, email, service-Moustachir Com, date_lead, canal_marketing, statut_lead, budget_campagne_dzd
            try:
                # Try UTF-8 first, then UTF-16 with BOM
                try:
                    df = pd.read_csv(io.BytesIO(file_bytes), encoding="utf-8")
                except:
                    df = pd.read_csv(io.BytesIO(file_bytes), encoding="utf-16")
                
                # Ensure required columns exist
                required_cols = ["full_name", "phone_number", "email"]
                missing = [c for c in required_cols if c not in df.columns]
                if missing:
                    raise ValueError(f"Missing columns: {missing}")
                
                row_count_raw = len(df)
                dfs_to_process.append((df, None))
            except Exception as e:
                raise ValueError(f"Schema mismatch or parsing error in Marketing Campaign: {e}")
                
        elif source_type == "event":
            # Excel with only phone numbers in column C (531 rows, no headers)
            try:
                df = pd.read_excel(io.BytesIO(file_bytes), header=None)
                # Column C is index 2 in 0-based indexing
                df.columns = [f"col_{i}" for i in range(len(df.columns))]
                # Extract phone from column C (index 2)
                df['phone_number'] = df['col_2'] if 'col_2' in df.columns else None
                # Filter rows where phone is not null
                df = df[df['phone_number'].notna()].reset_index(drop=True)
                row_count_raw = len(df)
                dfs_to_process.append((df, None))
            except Exception as e:
                raise ValueError(f"Schema mismatch or parsing error in Event leads: {e}")
                
        elif source_type == "outbound":
            # Excel with column C=phone, column J=contacted_flag, columns N/O/P=quantity/deal_value/cost
            try:
                df = pd.read_excel(io.BytesIO(file_bytes), header=None)
                df.columns = [f"col_{i}" for i in range(len(df.columns))]
                # Map columns: C=col_2, J=col_9, N=col_13, O=col_14, P=col_15
                df['phone_number'] = df['col_2'] if 'col_2' in df.columns else None
                df['contacted_flag'] = df['col_9'] if 'col_9' in df.columns else None
                df['deal_quantity'] = df['col_13'] if 'col_13' in df.columns else None
                df['deal_value_dzd'] = df['col_14'] if 'col_14' in df.columns else None
                df['cost_dzd'] = df['col_15'] if 'col_15' in df.columns else None
                # Filter rows where phone is not null
                df = df[df['phone_number'].notna()].reset_index(drop=True)
                row_count_raw = len(df)
                dfs_to_process.append((df, None))
            except Exception as e:
                raise ValueError(f"Schema mismatch or parsing error in Outbound leads: {e}")
                
        elif source_type == "website":
            # Excel with columns: full_name, email_address, phone_number
            try:
                df = pd.read_excel(io.BytesIO(file_bytes))
                required_cols = ["full_name", "email_address", "phone_number"]
                missing = [c for c in required_cols if c not in df.columns]
                if missing:
                    raise ValueError(f"Missing columns: {missing}")
                
                # Standardize column names
                df = df.rename(columns={"email_address": "email", "phone_number": "phone"})
                row_count_raw = len(df)
                dfs_to_process.append((df, None))
            except Exception as e:
                raise ValueError(f"Schema mismatch or parsing error in Website leads: {e}")

    except Exception as e:
        error_details.append({"row": 0, "field": "schema", "issue": "parsing_failed", "raw_value": str(e)})
        log = IngestionLog(
            batch_id=batch_id,
            filename=filename,
            source_type=source_type,
            uploaded_by=uploaded_by,
            row_count_raw=0,
            row_count_cleaned=0,
            row_count_rejected=1,
            status="failed",
            error_details=error_details
        )
        db.add(log)
        db.commit()
        return {"batch_id": batch_id, "status": "failed", "errors": error_details}

    # Step 3 & 4: Process and Transform Rows
    valid_records = []
    seen_emails_in_batch = set()
    seen_phones_in_batch = set()
    
    for df, w_code in dfs_to_process:
        for idx, row in df.iterrows():
            row_num = idx + 2  # 1-based index + header offset
            try:
                # 1. Extract Email (if available)
                email_col = "email" if "email" in df.columns else None
                raw_email = row.get(email_col) if email_col else None
                email, is_valid_email = clean_email(raw_email)
                
                # 2. Extract Phone
                phone_col = "phone_number" if "phone_number" in df.columns else "phone" if "phone" in df.columns else None
                raw_phone = row.get(phone_col) if phone_col else None
                phone_raw, phone_norm = normalize_phone(raw_phone)
                
                # For phone-only sources (event, outbound), generate synthetic email if missing
                if not email and phone_norm and source_type in ["event", "outbound"]:
                    # Generate synthetic email from phone: phone@source.local
                    email = phone_norm.replace("+", "").replace("-", "").lower() + f"@{source_type}.local"
                    is_valid_email = False  # Mark as invalid since it's synthetic
                
                # For phone-only sources, allow missing email
                # For others, require email
                if not email and source_type not in ["event", "outbound"]:
                    error_details.append({
                        "row": row_num,
                        "field": "email",
                        "issue": "missing_email",
                        "raw_value": str(raw_email)
                    })
                    row_count_rejected += 1
                    continue
                
                # For phone-only sources, require phone
                if not phone_norm and source_type in ["event", "outbound"]:
                    error_details.append({
                        "row": row_num,
                        "field": "phone",
                        "issue": "missing_phone",
                        "raw_value": str(raw_phone)
                    })
                    row_count_rejected += 1
                    continue
                
                # Check for duplicates in this batch
                if email:
                    if email in seen_emails_in_batch:
                        error_details.append({
                            "row": row_num,
                            "field": "email",
                            "issue": "internal_batch_duplicate",
                            "raw_value": email
                        })
                        row_count_rejected += 1
                        continue
                    seen_emails_in_batch.add(email)
                
                if phone_norm:
                    if phone_norm in seen_phones_in_batch:
                        error_details.append({
                            "row": row_num,
                            "field": "phone",
                            "issue": "internal_batch_duplicate",
                            "raw_value": phone_norm
                        })
                        row_count_rejected += 1
                        continue
                    seen_phones_in_batch.add(phone_norm)
                
                # 3. Extract Full Name
                raw_name = row.get("full_name") if "full_name" in df.columns else None
                full_name = str(raw_name).strip() if raw_name is not None and str(raw_name).lower() != "nan" else None
                
                # 4. Parse Lead Date
                lead_date = datetime.utcnow()
                if "created_time" in df.columns:
                    try:
                        lead_date = pd.to_datetime(row.get("created_time")).to_pydatetime()
                        if lead_date.tzinfo is None:
                            lead_date = lead_date.replace(tzinfo=timezone.utc)
                    except:
                        pass
                elif "date_lead" in df.columns:
                    try:
                        lead_date = pd.to_datetime(row.get("date_lead")).to_pydatetime()
                        if lead_date.tzinfo is None:
                            lead_date = lead_date.replace(tzinfo=timezone.utc)
                    except:
                        pass
                
                # 5. Service mapping
                service_code = None
                if "service-Moustachir Com" in df.columns:
                    service_raw = row.get("service-Moustachir Com")
                    service_code = normalize_service(service_raw)
                
                service_id = services.get(service_code) if service_code else None
                
                # 6. Salesman mapping
                salesman_id = None
                if "salesman" in df.columns:
                    salesman_raw = row.get("salesman")
                    salesman_name = normalize_salesman(salesman_raw, salesman_mapping_dict)
                    salesman_id = salesmen.get(salesman_name)
                    if not salesman_id and salesman_name != "Unassigned":
                        new_salesman = DimSalesman(salesman_name=salesman_name)
                        db.add(new_salesman)
                        db.commit()
                        db.refresh(new_salesman)
                        salesmen[salesman_name] = new_salesman.salesman_id
                        salesman_id = new_salesman.salesman_id
                    elif not salesman_id:
                        salesman_id = salesmen.get("Unassigned")
                
                # 7. Sector mapping
                sector_id = None
                if "activity_sector" in df.columns:
                    sector_raw = row.get("activity_sector")
                    if sector_raw and str(sector_raw).lower() != "nan":
                        sector_code = normalize_sector(sector_raw)
                        sector_id = sectors.get(sector_code)
                
                # 8. Project stage
                stage_id = None
                if "project_stage" in df.columns:
                    stage_raw = row.get("project_stage")
                    if stage_raw is not None and str(stage_raw).lower() != "nan":
                        stage_code = str(stage_raw).strip()
                        stage_id = stages.get(stage_code)
                
                # 9. Project and company names
                project_name = None
                if "project_name" in df.columns:
                    project_name = row.get("project_name")
                    project_name = str(project_name).strip() if project_name is not None and str(project_name).lower() != "nan" else None
                
                company_name = None
                if "company_name" in df.columns:
                    company_name = row.get("company_name")
                    company_name = str(company_name).strip() if company_name is not None and str(company_name).lower() != "nan" else None
                
                # 10. Workshop mapping
                workshop_id = workshops.get(w_code) if w_code else None
                
                # 11. Additional fields for deal tracking (outbound)
                deal_quantity = None
                deal_value_dzd = None
                cost_dzd = None
                if "deal_quantity" in df.columns:
                    try:
                        deal_quantity = int(row.get("deal_quantity")) if row.get("deal_quantity") else None
                    except:
                        pass
                if "deal_value_dzd" in df.columns:
                    try:
                        deal_value_dzd = float(row.get("deal_value_dzd")) if row.get("deal_value_dzd") else None
                    except:
                        pass
                if "cost_dzd" in df.columns:
                    try:
                        cost_dzd = float(row.get("cost_dzd")) if row.get("cost_dzd") else None
                    except:
                        pass
                
                # Generate Prospect ID from email or phone
                prospect_id = generate_prospect_id(email or phone_norm)
                
                # Append record
                valid_records.append({
                    "prospect_id": prospect_id,
                    "email": email,
                    "email_valid": is_valid_email if email else False,
                    "full_name": full_name,
                    "phone_raw": phone_raw,
                    "phone_normalized": phone_norm,
                    "lead_date": lead_date,
                    "service_id": service_id,
                    "salesman_id": salesman_id,
                    "sector_id": sector_id,
                    "stage_id": stage_id,
                    "workshop_id": workshop_id,
                    "project_name": project_name,
                    "company_name": company_name,
                    "deal_quantity": deal_quantity,
                    "deal_value_dzd": deal_value_dzd,
                    "cost_dzd": cost_dzd
                })
                
                row_count_cleaned += 1
                
            except Exception as row_error:
                error_details.append({
                    "row": row_num,
                    "field": "row_data",
                    "issue": "unexpected_error",
                    "raw_value": str(row_error)
                })
                row_count_rejected += 1

    # Write ingestion log FIRST (before inserting facts)
    status_str = "success"
    if row_count_rejected > 0:
        status_str = "partial" if row_count_cleaned > 0 else "failed"
        
    log = IngestionLog(
        batch_id=batch_id,
        filename=filename,
        source_type=source_type,
        uploaded_by=uploaded_by,
        row_count_raw=row_count_raw,
        row_count_cleaned=row_count_cleaned,
        row_count_rejected=row_count_rejected,
        status=status_str,
        error_details=error_details
    )
    db.add(log)
    db.commit()  # Commit the log first
    
    # Now load to tables (prospects and facts)
    for record in valid_records:
        email = record["email"]
        phone_norm = record["phone_normalized"]
        prospect_id = record["prospect_id"]
        
        # Check if prospect already exists: by email OR by phone
        prospect = None
        if email:
            prospect = db.query(DimProspect).filter(DimProspect.email == email).first()
        
        if not prospect and phone_norm:
            # Try to find by phone
            prospect = db.query(DimProspect).filter(DimProspect.phone_normalized == phone_norm).first()
        
        if not prospect:
            # Create new Prospect
            prospect = DimProspect(
                prospect_id=prospect_id,
                email=email,
                email_valid=record["email_valid"],
                full_name=record["full_name"],
                phone_normalized=phone_norm,
                phone_raw=record["phone_raw"],
                first_seen_at=record["lead_date"],
                first_source=source_type,
                multi_channel=False,
                is_duplicate=False
            )
            db.add(prospect)
            db.flush()
        else:
            # Update existing prospect
            if record["full_name"] and not prospect.full_name:
                prospect.full_name = record["full_name"]
            if phone_norm and not prospect.phone_normalized:
                prospect.phone_normalized = phone_norm
                prospect.phone_raw = record["phone_raw"]
            if email and not prospect.email:
                prospect.email = email
            prospect.email_valid = record["email_valid"]
            prospect.updated_at = datetime.utcnow()
            db.flush()

        # Check cross-source duplicates in FACT_LEAD
        cross_source_lead = db.query(FactLead).filter(
            FactLead.prospect_id == prospect.prospect_id,
            FactLead.channel_id != channel_id
        ).first()
        
        is_cross_source_dup = False
        if cross_source_lead:
            is_cross_source_dup = True
            prospect.multi_channel = True
            db.flush()
            
        # Get date id (YYYY-MM-DD)
        date_id = record["lead_date"].date()
        
        # Check if identical lead (same prospect, channel, lead_date) already exists
        existing_lead = db.query(FactLead).filter(
            FactLead.prospect_id == prospect.prospect_id,
            FactLead.channel_id == channel_id,
            FactLead.lead_date == record["lead_date"]
        ).first()
        
        if not existing_lead:
            new_lead = FactLead(
                lead_id=str(uuid.uuid4()),  # Explicitly generate lead_id
                prospect_id=prospect.prospect_id,
                channel_id=channel_id,
                service_id=record["service_id"],
                salesman_id=record["salesman_id"],
                sector_id=record["sector_id"],
                stage_id=record["stage_id"],
                workshop_id=record["workshop_id"],
                date_id=date_id,
                lead_date=record["lead_date"],
                project_name=record["project_name"],
                company_name=record["company_name"],
                email_valid=record["email_valid"],
                is_cross_source_dup=is_cross_source_dup,
                ingestion_batch_id=batch_id
            )
            db.add(new_lead)
        else:
            # Update existing lead
            existing_lead.service_id = record["service_id"]
            existing_lead.salesman_id = record["salesman_id"]
            existing_lead.sector_id = record["sector_id"]
            existing_lead.stage_id = record["stage_id"]
            existing_lead.workshop_id = record["workshop_id"]
            existing_lead.project_name = record["project_name"]
            existing_lead.company_name = record["company_name"]
            existing_lead.email_valid = record["email_valid"]
            existing_lead.is_cross_source_dup = is_cross_source_dup
            existing_lead.ingestion_batch_id = batch_id
            
        db.flush()
        
    # Commit all prospect and fact data
    db.commit()
    
    # Refresh KPIs Materialized Views
    run_kpi_refresh(db)
    
    return {
        "batch_id": batch_id,
        "status": status_str,
        "row_count_raw": row_count_raw,
        "row_count_cleaned": row_count_cleaned,
        "row_count_rejected": row_count_rejected,
        "errors": error_details
    }
