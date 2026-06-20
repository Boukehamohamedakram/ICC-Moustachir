from sqlalchemy import Column, Integer, String, Boolean, DateTime, Date, ForeignKey, Numeric, Text, JSON, PrimaryKeyConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from .database import Base

class UserAccount(Base):
    __tablename__ = "user_account"
    
    user_id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(100))
    role = Column(String(50), nullable=False)  # admin, manager, salesman, analyst
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    deleted_at = Column(DateTime(timezone=True), nullable=True)

class DimProspect(Base):
    __tablename__ = "dim_prospect"
    
    prospect_id = Column(String, primary_key=True, index=True) # UUID stored as string
    email = Column(String(255), unique=True, nullable=False, index=True)
    email_valid = Column(Boolean, default=True)
    full_name = Column(String(255))
    phone_normalized = Column(String(20))
    phone_raw = Column(String(50))
    first_seen_at = Column(DateTime(timezone=True), server_default=func.now())
    first_source = Column(String(50))
    multi_channel = Column(Boolean, default=False)
    is_duplicate = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    deleted_at = Column(DateTime(timezone=True), nullable=True)

class DimService(Base):
    __tablename__ = "dim_service"
    
    service_id = Column(Integer, primary_key=True, index=True)
    service_code = Column(String(50), unique=True, nullable=False)
    service_name_fr = Column(String(100), nullable=False)
    service_category = Column(String(50), default="Mixed")
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    deleted_at = Column(DateTime(timezone=True), nullable=True)

class DimChannel(Base):
    __tablename__ = "dim_channel"
    
    channel_id = Column(Integer, primary_key=True, index=True)
    channel_code = Column(String(50), unique=True, nullable=False)
    channel_name_fr = Column(String(100), nullable=False)
    channel_type = Column(String(50), nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    deleted_at = Column(DateTime(timezone=True), nullable=True)

class DimSalesman(Base):
    __tablename__ = "dim_salesman"
    
    salesman_id = Column(Integer, primary_key=True, index=True)
    salesman_name = Column(String(100), unique=True, nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    deleted_at = Column(DateTime(timezone=True), nullable=True)

class DimSector(Base):
    __tablename__ = "dim_sector"
    
    sector_id = Column(Integer, primary_key=True, index=True)
    sector_code = Column(String(100), unique=True, nullable=False)
    sector_name_fr = Column(String(100), nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    deleted_at = Column(DateTime(timezone=True), nullable=True)

class DimProjectStage(Base):
    __tablename__ = "dim_project_stage"
    
    stage_id = Column(Integer, primary_key=True, index=True)
    stage_code = Column(String(50), unique=True, nullable=False)
    stage_name_fr = Column(String(100), nullable=False)
    priority_score = Column(Integer, default=1)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    deleted_at = Column(DateTime(timezone=True), nullable=True)

class DimWorkshop(Base):
    __tablename__ = "dim_workshop"
    
    workshop_id = Column(Integer, primary_key=True, index=True)
    workshop_code = Column(String(50), unique=True, nullable=False)
    workshop_name_fr = Column(String(200), nullable=False)
    theme = Column(String(100))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    deleted_at = Column(DateTime(timezone=True), nullable=True)

class DimDate(Base):
    __tablename__ = "dim_date"
    
    date_id = Column(Date, primary_key=True)
    year = Column(Integer, nullable=False)
    quarter = Column(Integer, nullable=False)
    month = Column(Integer, nullable=False)
    week = Column(Integer, nullable=False)
    day_of_week = Column(Integer, nullable=False)
    day_name_fr = Column(String(20), nullable=False)
    month_name_fr = Column(String(20), nullable=False)
    is_weekend = Column(Boolean, nullable=False)

class IngestionLog(Base):
    __tablename__ = "ingestion_log"
    
    batch_id = Column(String, primary_key=True, default=lambda: str(func.gen_random_uuid()))
    filename = Column(String(255), nullable=False)
    source_type = Column(String(50), nullable=False)
    uploaded_by = Column(String(100))
    ingested_at = Column(DateTime(timezone=True), server_default=func.now())
    row_count_raw = Column(Integer, default=0)
    row_count_cleaned = Column(Integer, default=0)
    row_count_rejected = Column(Integer, default=0)
    status = Column(String(20), nullable=False)  # success, partial, failed
    error_details = Column(JSON, default=list)

class SalesmanMapping(Base):
    __tablename__ = "salesman_mapping"
    
    mapping_id = Column(Integer, primary_key=True, index=True)
    raw_name = Column(String(100), unique=True, nullable=False)
    normalized_name = Column(String(100), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

class FactLead(Base):
    __tablename__ = "fact_lead"
    
    lead_id = Column(String, primary_key=True, default=lambda: str(func.gen_random_uuid()))
    prospect_id = Column(String, ForeignKey("dim_prospect.prospect_id"))
    channel_id = Column(Integer, ForeignKey("dim_channel.channel_id"))
    service_id = Column(Integer, ForeignKey("dim_service.service_id"))
    salesman_id = Column(Integer, ForeignKey("dim_salesman.salesman_id"))
    sector_id = Column(Integer, ForeignKey("dim_sector.sector_id"))
    stage_id = Column(Integer, ForeignKey("dim_project_stage.stage_id"))
    workshop_id = Column(Integer, ForeignKey("dim_workshop.workshop_id"))
    date_id = Column(Date, ForeignKey("dim_date.date_id"))
    lead_date = Column(DateTime(timezone=True), primary_key=True, nullable=False)
    project_name = Column(Text)
    company_name = Column(String(255))
    email_valid = Column(Boolean, default=True)
    is_cross_source_dup = Column(Boolean, default=False)
    ingestion_batch_id = Column(String, ForeignKey("ingestion_log.batch_id"))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    deleted_at = Column(DateTime(timezone=True), nullable=True)

    # Relationships
    prospect = relationship("DimProspect")
    channel = relationship("DimChannel")
    service = relationship("DimService")
    salesman = relationship("DimSalesman")
    sector = relationship("DimSector")
    stage = relationship("DimProjectStage")
    workshop = relationship("DimWorkshop")
    date_dim = relationship("DimDate")
    ingestion = relationship("IngestionLog")

    __table_args__ = (
        PrimaryKeyConstraint('lead_id', 'lead_date'),
    )

class FactFinancial(Base):
    __tablename__ = "fact_financial"
    
    transaction_id = Column(String, primary_key=True, default=lambda: str(func.gen_random_uuid()))
    service_id = Column(Integer, ForeignKey("dim_service.service_id"))
    salesman_id = Column(Integer, ForeignKey("dim_salesman.salesman_id"))
    transaction_date = Column(Date, ForeignKey("dim_date.date_id"))
    revenue_dzd = Column(Numeric(15, 2), nullable=False)
    cost_dzd = Column(Numeric(15, 2), nullable=False)
    margin_dzd = Column(Numeric(15, 2))  # Generated column in DB
    transaction_type = Column(String(50), nullable=False)  # marketing_spend, salary, sale, operations
    is_placeholder = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    deleted_at = Column(DateTime(timezone=True), nullable=True)

    service = relationship("DimService")
    salesman = relationship("DimSalesman")
    date_dim = relationship("DimDate")

class FactPipeline(Base):
    __tablename__ = "fact_pipeline"
    
    pipeline_id = Column(String, primary_key=True, default=lambda: str(func.gen_random_uuid()))
    prospect_id = Column(String, ForeignKey("dim_prospect.prospect_id"))
    salesman_id = Column(Integer, ForeignKey("dim_salesman.salesman_id"))
    service_id = Column(Integer, ForeignKey("dim_service.service_id"))
    lead_date = Column(Date, ForeignKey("dim_date.date_id"))
    status = Column(String(50), nullable=False)  # new, contacted, qualified, proposal, won, lost
    conversion_date = Column(Date, ForeignKey("dim_date.date_id"))
    deal_value_dzd = Column(Numeric(15, 2))
    cycle_days = Column(Integer)  # Generated in DB
    is_placeholder = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    deleted_at = Column(DateTime(timezone=True), nullable=True)

    prospect = relationship("DimProspect")
    salesman = relationship("DimSalesman")
    service = relationship("DimService")
    lead_date_dim = relationship("DimDate", foreign_keys=[lead_date])
    conversion_date_dim = relationship("DimDate", foreign_keys=[conversion_date])
