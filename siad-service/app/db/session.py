"""Accès au Data Warehouse — strictement en lecture.

En mode démo (DW_URL vide), aucune connexion n'est ouverte et les services
renvoient des données synthétiques. C'est ce qui rend la fondation runnable
sans infrastructure.
"""

from typing import Iterator, Optional

from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import get_settings

_engine: Optional[Engine] = None
_SessionLocal: Optional[sessionmaker] = None

_settings = get_settings()
if _settings.dw_url:
    _engine = create_engine(_settings.dw_url, pool_pre_ping=True)
    _SessionLocal = sessionmaker(bind=_engine, autoflush=False, autocommit=False)


def get_db() -> Iterator[Optional[Session]]:
    if _SessionLocal is None:
        yield None
        return
    db = _SessionLocal()
    try:
        yield db
    finally:
        db.close()
