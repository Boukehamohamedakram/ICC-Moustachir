"""Genere un JWT de test pour essayer le RBAC en local.

Usage (depuis le dossier siad-service) :
    python scripts/make_token.py ca
    python scripts/make_token.py responsable
"""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from jose import jwt

from app.core.config import get_settings

role = sys.argv[1] if len(sys.argv) > 1 else "responsable"
s = get_settings()
token = jwt.encode({"sub": "test-user", "role": role}, s.jwt_secret, algorithm=s.jwt_algorithm)
print(token)
