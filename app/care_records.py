"""Compatibility facade for the original scaffold care-record module."""

from patch_personal_textile_and_clothing_healthkeeper.service import ClothingCareService

def create_service(database_path="patch.sqlite3"):
    return ClothingCareService(database_path)
