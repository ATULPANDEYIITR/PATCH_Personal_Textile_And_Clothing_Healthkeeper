"""Stable Python API facade over the application service.

The HTTP transport is implemented in http_api.py. This module remains a
small import boundary for Python callers and scripts.
"""

from pathlib import Path
from typing import Any, Mapping

from .service import ClothingCareService

def create_service(database_path: str | Path = "patch.sqlite3") -> ClothingCareService:
    return ClothingCareService(database_path)

def create_garment(payload: Mapping[str, Any], *, service: ClothingCareService | None = None) -> dict[str, Any]:
    return (service or create_service()).create_garment(payload)

def get_garment(garment_id: str, *, service: ClothingCareService | None = None) -> dict[str, Any]:
    return (service or create_service()).get_garment(garment_id)
