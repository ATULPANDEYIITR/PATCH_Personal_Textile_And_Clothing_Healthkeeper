"""Runtime security configuration tests."""

import pytest

from patch_personal_textile_and_clothing_healthkeeper.config import Settings

def test_non_loopback_listener_requires_strong_token():
    with pytest.raises(ValueError):
        Settings(host="0.0.0.0").validate()

def test_non_loopback_listener_accepts_strong_token():
    Settings(host="0.0.0.0", api_token="s" * 40).validate()

def test_weak_token_is_rejected():
    with pytest.raises(ValueError):
        Settings(api_token="short").validate()
