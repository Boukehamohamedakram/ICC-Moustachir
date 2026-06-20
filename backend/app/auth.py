from datetime import datetime, timedelta
from typing import List, Optional
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy.orm import Session
import os

from .config import settings
from .database import get_db
from .models import UserAccount
from .schemas import TokenData

# Initialize password hashing context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# OAuth2 scheme
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="api/v1/auth/login")

def verify_password(plain_password: str, hashed_password: str) -> bool:
    # Handle pgcrypto $2a$ prefix by converting to $2b$ which passlib understands
    if hashed_password.startswith("$2a$"):
        hashed_password = "$2b$" + hashed_password[4:]
    try:
        return pwd_context.verify(plain_password, hashed_password)
    except Exception:
        return False

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> UserAccount:
    # Development bypass: if DISABLE_AUTH is True, return or create a default admin user
    if settings.DISABLE_AUTH:
        dev_email = os.getenv("DEV_ADMIN_EMAIL", "admin@moustachir.dz")
        user = db.query(UserAccount).filter(UserAccount.email == dev_email).first()
        if not user:
            # create a dev admin user with a known password
            pw = get_password_hash(os.getenv("DEV_ADMIN_PASSWORD", "admin_password_2026"))
            user = UserAccount(email=dev_email, hashed_password=pw, full_name="Dev Admin", role="admin", is_active=True)
            db.add(user)
            db.commit()
            db.refresh(user)
        return user

    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        email: str = payload.get("sub")
        role: str = payload.get("role")
        if email is None or role is None:
            raise credentials_exception
        token_data = TokenData(email=email, role=role)
    except JWTError:
        raise credentials_exception
        
    user = db.query(UserAccount).filter(UserAccount.email == token_data.email, UserAccount.is_active == True).first()
    if user is None:
        raise credentials_exception
    return user

class RoleChecker:
    def __init__(self, allowed_roles: List[str]):
        self.allowed_roles = allowed_roles

    def __call__(self, current_user: UserAccount = Depends(get_current_user)) -> UserAccount:
        if current_user.role not in self.allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"User role '{current_user.role}' does not have access to this resource.",
            )
        return current_user

# Predefined role dependencies
require_admin = RoleChecker(["admin"])
require_manager_or_higher = RoleChecker(["admin", "manager"])
require_analyst_or_higher = RoleChecker(["admin", "manager", "analyst"])
require_any_user = RoleChecker(["admin", "manager", "analyst", "salesman"])
