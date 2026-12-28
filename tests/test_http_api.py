"""HTTP API integration and security tests."""

import http.client
import json
import threading

from patch_personal_textile_and_clothing_healthkeeper.config import Settings
from patch_personal_textile_and_clothing_healthkeeper.http_api import create_server
from patch_personal_textile_and_clothing_healthkeeper.service import ClothingCareService

def request(server, method, path, payload=None, token=None):
    connection = http.client.HTTPConnection("127.0.0.1", server.server_address[1], timeout=3)
    headers = {}
    body = None
    if payload is not None:
        body = json.dumps(payload)
        headers["Content-Type"] = "application/json"
    if token is not None:
        headers["Authorization"] = f"Bearer {token}"
    connection.request(method, path, body=body, headers=headers)
    response = connection.getresponse()
    data = response.read()
    result = json.loads(data) if data else None
    status = response.status
    connection.close()
    return status, result

def run_server(tmp_path, *, token=None, max_body=1_048_576):
    settings = Settings(
        database_path=str(tmp_path / "api.sqlite3"),
        host="127.0.0.1", port=0, api_token=token, max_body_bytes=max_body,
    )
    server = create_server(settings, ClothingCareService(settings.database_path))
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, thread

def stop_server(server, thread):
    server.shutdown()
    server.server_close()
    thread.join(timeout=2)

def test_api_creates_garment_and_records_care_event(tmp_path):
    server, thread = run_server(tmp_path)
    try:
        status, garment = request(server, "POST", "/api/v1/garments", {
            "name": "Cotton shirt", "fabric": "cotton"
        })
        assert status == 201
        status, event = request(server, "POST", f"/api/v1/garments/{garment['id']}/events", {
            "event_type": "wash", "description": "Cool wash"
        })
        assert status == 201
        assert event["event_type"] == "wash"
        assert request(server, "GET", "/api/v1/garments")[0] == 200
    finally:
        stop_server(server, thread)

def test_api_requires_bearer_token_when_configured(tmp_path):
    token = "x" * 40
    server, thread = run_server(tmp_path, token=token)
    try:
        assert request(server, "GET", "/api/v1/dashboard")[0] == 401
        assert request(server, "GET", "/api/v1/dashboard", token="wrong")[0] == 401
        assert request(server, "GET", "/api/v1/dashboard", token=token)[0] == 200
        assert request(server, "GET", "/healthz")[0] == 200
    finally:
        stop_server(server, thread)

def test_api_validates_body_and_returns_not_found(tmp_path):
    server, thread = run_server(tmp_path)
    try:
        assert request(server, "POST", "/api/v1/garments", {"name": ""})[0] == 400
        assert request(server, "GET", "/api/v1/garments/missing")[0] == 404
    finally:
        stop_server(server, thread)

def test_api_updates_deletes_and_recommends_repairs(tmp_path):
    server, thread = run_server(tmp_path)
    try:
        status, garment = request(server, "POST", "/api/v1/garments", {
            "name": "Cotton shirt", "fabric": "cotton"
        })
        assert status == 201
        status, updated = request(server, "PATCH", f"/api/v1/garments/{garment['id']}", {
            "condition": "fair"
        })
        assert status == 200
        assert updated["condition"] == "fair"
        status, advice = request(server, "GET", "/api/v1/repairs/button")
        assert status == 200
        assert advice["known_issue"] is True
        assert request(server, "DELETE", f"/api/v1/garments/{garment['id']}")[0] == 204
        assert request(server, "GET", f"/api/v1/garments/{garment['id']}")[0] == 404
    finally:
        stop_server(server, thread)
