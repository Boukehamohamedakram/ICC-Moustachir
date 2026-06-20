"""Authentification et contrôle d'accès (RBAC).

Le SIAD ne gère ni login ni utilisateurs : il fait confiance au JWT émis par la
plateforme (Auth.js). Ici on se contente de le valider et d'en lire le rôle.
"""

from dataclasses import dataclass
from enum import Enum

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt

from app.core.config import get_settings


class Role(str, Enum):
    CA = "ca"                    # Conseil d'Administration — vision macro
    RESPONSABLE = "responsable"  # accès complet (stratégique + opérationnel)


@dataclass
class CurrentUser:
    id: str
    role: Role


_bearer = HTTPBearer(auto_error=True)


def get_current_user(
    creds: HTTPAuthorizationCredentials = Depends(_bearer),
) -> CurrentUser:
    settings = get_settings()
    try:
        payload = jwt.decode(
            creds.credentials,
            settings.jwt_secret,
            algorithms=[settings.jwt_algorithm],
        )
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token invalide ou expiré",
        )

    sub = payload.get("sub")
    raw_role = payload.get("role")
    if not sub or raw_role is None:
        raise HTTPException(status_code=401, detail="Token incomplet (sub/role manquant)")

    try:
        role = Role(raw_role)
    except ValueError:
        raise HTTPException(status_code=403, detail=f"Rôle inconnu : {raw_role}")

    return CurrentUser(id=str(sub), role=role)


def require_roles(*allowed: Role):
    """Dépendance de garde : n'autorise l'endpoint qu'aux rôles listés."""

    def _guard(user: CurrentUser = Depends(get_current_user)) -> CurrentUser:
        if user.role not in allowed:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Accès refusé pour ce rôle",
            )
        return user

    return _guard
