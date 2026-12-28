"""Environment-backed runtime settings and safe listener defaults."""

from __future__ import annotations

import ipaddress
import os
from dataclasses import dataclass
from pathlib import Path

@dataclass(frozen=True)
class Settings:
    database_path: str = "patch.sqlite3"
    host: str = "127.0.0.1"
    port: int = 8765
    api_token: str | None = None
    max_body_bytes: int = 1_048_576

    @classmethod
    def from_env(cls) -> "Settings":
        token = os.environ.get("PATCH_API_TOKEN") or None
        try:
            port = int(os.environ.get("PATCH_PORT", "8765"))
            max_body = int(os.environ.get("PATCH_MAX_BODY_BYTES", "1048576"))
        except ValueError as exc:
            raise ValueError("PATCH_PORT and PATCH_MAX_BODY_BYTES must be integers") from exc
        settings = cls(
            database_path=os.environ.get("PATCH_DATABASE_PATH", "patch.sqlite3"),
            host=os.environ.get("PATCH_HOST", "127.0.0.1"),
            port=port,
            api_token=token,
            max_body_bytes=max_body,
        )
        settings.validate()
        return settings

    def validate(self) -> None:
        if not self.database_path:
            raise ValueError("database path must not be empty")
        if not 1 <= self.port <= 65535:
            raise ValueError("port must be between 1 and 65535")
        if not 1024 <= self.max_body_bytes <= 10_485_760:
            raise ValueError("max request body must be between 1024 bytes and 10 MiB")
        try:
            address = ipaddress.ip_address(self.host)
            loopback = address.is_loopback
        except ValueError:
            loopback = self.host.casefold() == "localhost"
        if not loopback and not self.api_token:
            raise ValueError("non-loopback binding requires PATCH_API_TOKEN")
        if self.api_token is not None and len(self.api_token) < 32:
            raise ValueError("PATCH_API_TOKEN must contain at least 32 characters")

    def resolved_database_path(self) -> Path:
        return Path(self.database_path).expanduser().resolve()
