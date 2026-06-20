import os

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from datetime import timedelta

from ..config import settings
from ..database import get_db
from ..models import UserAccount
from ..schemas import Token, LoginCredentials, UserResponse
from ..auth import verify_password, create_access_token, get_current_user, get_password_hash

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/login", response_model=Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    """
    Standard OAuth2 Login endpoint.
    Accepts client_id/username (email) and password.
    """
    if settings.DISABLE_AUTH:
        # In dev override mode, accept the admin login regardless of the password
        email = form_data.username
        user = db.query(UserAccount).filter(UserAccount.email == email).first()
        if not user:
            pw = get_password_hash(form_data.password or os.getenv("DEV_ADMIN_PASSWORD", "admin_password_2026"))
            user = UserAccount(email=email, hashed_password=pw, full_name="Dev Admin", role="admin", is_active=True)
            db.add(user)
            db.commit()
            db.refresh(user)
        access_token = create_access_token(data={"sub": user.email, "role": user.role})
        return {
            "access_token": access_token,
            "token_type": "bearer",
            "role": user.role,
            "email": user.email,
            "full_name": user.full_name
        }

    user = db.query(UserAccount).filter(UserAccount.email == form_data.username, UserAccount.is_active == True).first()
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
        
    access_token = create_access_token(
        data={"sub": user.email, "role": user.role}
    )
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "role": user.role,
        "email": user.email,
        "full_name": user.full_name
    }

@router.post("/login-json", response_model=Token)
def login_json(credentials: LoginCredentials, db: Session = Depends(get_db)):
    """
    JSON credentials Login endpoint.
    """
    user = db.query(UserAccount).filter(UserAccount.email == credentials.email, UserAccount.is_active == True).first()
    if not user or not verify_password(credentials.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
        )
        
    access_token = create_access_token(
        data={"sub": user.email, "role": user.role}
    )
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "role": user.role,
        "email": user.email,
        "full_name": user.full_name
    }

@router.get("/me", response_model=UserResponse)
def get_me(current_user: UserAccount = Depends(get_current_user)):
    """
    Returns current authenticated user details.
    """
    return current_user
