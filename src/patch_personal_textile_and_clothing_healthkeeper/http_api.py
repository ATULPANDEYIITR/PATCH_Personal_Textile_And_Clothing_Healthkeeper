"""Small, dependency-free JSON HTTP API for a locally managed PATCH instance."""

from __future__ import annotations

import hmac
import json
import logging
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any
from urllib.parse import parse_qs, unquote, urlsplit

from .config import Settings
from .models import NotFoundError, ValidationError
from .service import ClothingCareService

logger = logging.getLogger("patch.http")

class PATCHRequestHandler(BaseHTTPRequestHandler):
    """HTTP transport; business validation and persistence stay in the service."""

    server_version = "PATCH"
    sys_version = ""

    def __init__(self, *args, service: ClothingCareService, settings: Settings, **kwargs):
        self.service = service
        self.settings = settings
        super().__init__(*args, **kwargs)

    def log_message(self, format_string: str, *args: Any) -> None:
        logger.info("%s - %s", self.client_address[0], format_string % args)

    def _send_json(self, status: int, payload: Any) -> None:
        body = b"" if status == 204 else json.dumps(
            payload, ensure_ascii=False, separators=(",", ":")
        ).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        if body:
            self.wfile.write(body)

    def _send_csv(self, content: str) -> None:
        body = content.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/csv; charset=utf-8")
        self.send_header("Content-Disposition", 'attachment; filename="patch-garments.csv"')
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(body)

    def _authenticate(self, path: str) -> bool:
        if path in {"/healthz", "/readyz"}:
            return True
        expected = self.settings.api_token
        if expected is None:
            return True
        supplied = self.headers.get("Authorization", "")
        prefix = "Bearer "
        if not supplied.startswith(prefix):
            self._send_json(401, {"error": "unauthorized", "message": "A bearer token is required"})
            return False
        if not hmac.compare_digest(supplied[len(prefix):], expected):
            self._send_json(401, {"error": "unauthorized", "message": "The supplied bearer token is invalid"})
            return False
        return True

    def _read_json(self) -> dict[str, Any]:
        raw_length = self.headers.get("Content-Length")
        if raw_length is None:
            raise ValidationError("Content-Length is required")
        try:
            length = int(raw_length)
        except ValueError as exc:
            raise ValidationError("Content-Length must be an integer") from exc
        if length < 0 or length > self.settings.max_body_bytes:
            raise ValueError("request body exceeds the configured size limit")
        if self.headers.get_content_type() != "application/json":
            raise ValidationError("Content-Type must be application/json")
        raw = self.rfile.read(length)
        if len(raw) != length:
            raise ValidationError("request body was incomplete")
        try:
            payload = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise ValidationError("request body must be valid UTF-8 JSON") from exc
        if not isinstance(payload, dict):
            raise ValidationError("request body must be a JSON object")
        return payload

    def _dispatch(self, method: str) -> None:
        parsed = urlsplit(self.path)
        path = parsed.path.rstrip("/") or "/"
        if not self._authenticate(path):
            return
        try:
            if method == "GET" and path == "/healthz":
                self._send_json(200, {"status": "ok"})
                return
            if method == "GET" and path == "/readyz":
                result = self.service.health()
                status = 200 if result.get("database") == "ok" else 503
                self._send_json(status, result)
                return
            if method == "GET" and path == "/api/v1/garments":
                query = parse_qs(parsed.query)
                limit = int(query.get("limit", ["50"])[0])
                offset = int(query.get("offset", ["0"])[0])
                search = query.get("search", [None])[0]
                include_archived = query.get("include_archived", ["true"])[0].casefold() != "false"
                self._send_json(200, self.service.list_garments(
                    limit=limit, offset=offset, search=search, include_archived=include_archived
                ))
                return
            if method == "POST" and path == "/api/v1/garments":
                self._send_json(201, self.service.create_garment(self._read_json()))
                return
            if method == "GET" and path == "/api/v1/dashboard":
                self._send_json(200, self.service.dashboard())
                return
            if method == "GET" and path == "/api/v1/lifecycle":
                self._send_json(200, self.service.lifecycle_report())
                return
            if method == "GET" and path == "/api/v1/care-due":
                self._send_json(200, {"items": self.service.care_due()})
                return
            if method == "GET" and path == "/api/v1/audit":
                limit = int(parse_qs(parsed.query).get("limit", ["100"])[0])
                self._send_json(200, {"items": self.service.audit_events(limit=limit)})
                return
            if method == "GET" and path == "/api/v1/export.csv":
                self._send_csv(self.service.export_csv())
                return
            if method == "GET" and path.startswith("/api/v1/stains/"):
                self._send_json(200, self.service.stain_recommendations(unquote(path.rsplit("/", 1)[1])))
                return
            if method == "GET" and path.startswith("/api/v1/repairs/"):
                self._send_json(200, self.service.repair_recommendations(unquote(path.rsplit("/", 1)[1])))
                return
            if path.startswith("/api/v1/garments/"):
                parts = [unquote(part) for part in path.split("/") if part]
                if len(parts) == 5 and parts[4] == "events":
                    garment_id = parts[3]
                    if method == "GET":
                        limit = int(parse_qs(parsed.query).get("limit", ["100"])[0])
                        self._send_json(200, {"items": self.service.list_events(garment_id, limit=limit)})
                        return
                    if method == "POST":
                        self._send_json(201, self.service.record_event(garment_id, self._read_json()))
                        return
                if len(parts) == 5 and parts[4] == "care" and method == "GET":
                    self._send_json(200, self.service.care_recommendations(parts[3]))
                    return
                if len(parts) == 4:
                    garment_id = parts[3]
                    if method == "GET":
                        self._send_json(200, self.service.get_garment(garment_id))
                        return
                    if method == "PATCH":
                        self._send_json(200, self.service.update_garment(garment_id, self._read_json()))
                        return
                    if method == "DELETE":
                        self.service.delete_garment(garment_id)
                        self._send_json(204, {})
                        return
            self._send_json(404, {"error": "not_found", "message": "The requested endpoint does not exist"})
        except NotFoundError as exc:
            self._send_json(404, {"error": "not_found", "message": str(exc)})
        except (ValidationError, ValueError, TypeError) as exc:
            self._send_json(400, {"error": "invalid_request", "message": str(exc)})
        except Exception:
            logger.exception("Unhandled request failure")
            self._send_json(500, {"error": "internal_error", "message": "An unexpected server error occurred"})

    def do_GET(self) -> None:
        self._dispatch("GET")

    def do_POST(self) -> None:
        self._dispatch("POST")

    def do_PATCH(self) -> None:
        self._dispatch("PATCH")

    def do_DELETE(self) -> None:
        self._dispatch("DELETE")

def create_server(
    settings: Settings | None = None,
    service: ClothingCareService | None = None,
) -> ThreadingHTTPServer:
    """Build a threaded server; non-loopback listeners require a strong token."""
    config = settings or Settings.from_env()
    config.validate()
    application = service or ClothingCareService(config.database_path)

    def handler(*args, **kwargs):
        return PATCHRequestHandler(*args, service=application, settings=config, **kwargs)

    server = ThreadingHTTPServer((config.host, config.port), handler)
    server.daemon_threads = True
    return server
