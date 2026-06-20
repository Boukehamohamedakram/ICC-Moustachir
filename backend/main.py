import os
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from datetime import datetime
import traceback

from app.config import settings
from app.routes import auth, ingest, kpis, prospects, admin

# Initialize FastAPI application
app = FastAPI(
    title="Moustachir Analytics API",
    description="Unified Data Warehouse and Ingestion API for Moustachir Consulting Platform",
    version="1.0.0"
)

# Configure CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:3000",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global exception handler to ensure CORS headers are always present
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    traceback.print_exc()
    return JSONResponse(
        status_code=500,
        content={"detail": str(exc)},
    )

# Include API Routers under the unified prefix /api/v1
app.include_router(auth.router, prefix="/api/v1")
app.include_router(ingest.router, prefix="/api/v1")
app.include_router(kpis.router, prefix="/api/v1")
app.include_router(prospects.router, prefix="/api/v1")
app.include_router(admin.router, prefix="/api/v1")

@app.on_event("startup")
def startup_event():
    # Ensure local raw storage directory exists
    os.makedirs(settings.RAW_STORAGE_DIR, exist_ok=True)
    
    # Auto-create all database tables
    from app.database import engine, Base
    from app.models import UserAccount  # Import all models so Base knows about them
    import app.models  # Ensure all models are registered
    
    print("[STARTUP] Creating database tables if they don't exist...")
    Base.metadata.create_all(bind=engine)
    print("[STARTUP] Database tables ready.")
    
    # Seed default users if none exist
    from app.database import SessionLocal
    from app.auth import get_password_hash
    
    db = SessionLocal()
    try:
        existing_users = db.query(UserAccount).count()
        if existing_users == 0:
            print("[STARTUP] No users found. Seeding default accounts...")
            default_users = [
                {"email": "admin@moustachir.dz", "full_name": "Admin Moustachir", "role": "admin"},
                {"email": "manager@moustachir.dz", "full_name": "Manager Moustachir", "role": "manager"},
                {"email": "salesman@moustachir.dz", "full_name": "Farid", "role": "salesman"},
                {"email": "analyst@moustachir.dz", "full_name": "Analyst Moustachir", "role": "analyst"},
            ]
            hashed_pw = get_password_hash("admin_password_2026")
            for u in default_users:
                user = UserAccount(
                    email=u["email"],
                    hashed_password=hashed_pw,
                    full_name=u["full_name"],
                    role=u["role"],
                    is_active=True,
                )
                db.add(user)
            db.commit()
            print(f"[STARTUP] Seeded {len(default_users)} default user accounts.")
        else:
            print(f"[STARTUP] Found {existing_users} existing users, skipping seed.")
    except Exception as e:
        print(f"[STARTUP] Error seeding users: {e}")
        db.rollback()
    finally:
        db.close()

@app.get("/health", tags=["System"])
def health_check():
    """
    Simple system health and status check.
    """
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "service": "Moustachir Analytics Engine"
    }
