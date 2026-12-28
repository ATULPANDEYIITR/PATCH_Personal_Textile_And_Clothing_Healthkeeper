"""Command-line entry points for database setup, server, backup and exports."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .backup import create_backup
from .config import Settings
from .http_api import create_server
from .service import ClothingCareService

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="patch", description="Personal textile and clothing care manager")
    subparsers = parser.add_subparsers(dest="command")
    subparsers.add_parser("init-db", help="create or migrate the local SQLite database")
    subparsers.add_parser("serve", help="start the local HTTP API")
    backup_parser = subparsers.add_parser("backup", help="create and verify a SQLite backup")
    backup_parser.add_argument("--destination", required=True, help="destination database file")
    csv_parser = subparsers.add_parser("export-csv", help="export the garment inventory as CSV")
    csv_parser.add_argument("--output", help="output file; defaults to standard output")
    json_parser = subparsers.add_parser("export-json", help="export garments and care history as JSON")
    json_parser.add_argument("--output", help="output file; defaults to standard output")
    return parser

def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command in (None, "serve"):
        settings = Settings.from_env()
        server = create_server(settings)
        print(f"PATCH API listening on http://{settings.host}:{server.server_address[1]}")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("\nStopping PATCH API.")
        finally:
            server.server_close()
        return 0

    settings = Settings.from_env()
    service = ClothingCareService(settings.database_path)
    if args.command == "init-db":
        print(f"Database ready: {settings.database_path}")
        return 0
    if args.command == "backup":
        result = create_backup(settings.database_path, args.destination)
        print(f"Backup verified: {result['path']} ({result['size_bytes']} bytes)")
        return 0
    if args.command in {"export-csv", "export-json"}:
        content = service.export_csv() if args.command == "export-csv" else service.export_json()
        output = getattr(args, "output", None)
        if output:
            Path(output).expanduser().write_text(content, encoding="utf-8", newline="")
        else:
            sys.stdout.write(content)
        return 0
    build_parser().print_help()
    return 2
