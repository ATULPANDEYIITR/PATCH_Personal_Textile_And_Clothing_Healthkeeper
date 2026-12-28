"""Stable Python API facade over the application service.

The HTTP transport is implemented in http_api.py. This module remains a
small import boundary for Python callers and scripts. The original
create_record/get_record functions are retained with lazy persistent storage.
"""

from pathlib import Path
from typing import Any, Mapping

from .service import ClothingCareService

_default_service: ClothingCareService | None = None

def create_service(database_path: str | Path = "patch.sqlite3") -> ClothingCareService:
    return ClothingCareService(database_path)

def _service() -> ClothingCareService:
    global _default_service
    if _default_service is None:
        _default_service = create_service()
    return _default_service

def create_garment(payload: Mapping[str, Any], *, service: ClothingCareService | None = None) -> dict[str, Any]:
    return (service or _service()).create_garment(payload)

def get_garment(garment_id: str, *, service: ClothingCareService | None = None) -> dict[str, Any]:
    return (service or _service()).get_garment(garment_id)

def create_record(payload: Mapping[str, Any]) -> dict[str, Any]:
    """Compatibility wrapper retained from the initial API facade."""
    return _service().create(payload)

def get_record(record_id: str) -> dict[str, Any]:
    """Compatibility wrapper retained from the initial API facade."""
    return _service().get(record_id)
