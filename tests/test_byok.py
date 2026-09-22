import os
import pytest
from utils.byok import mask_key, get_active_byok, validate_gemini_key, save_key_to_env
from fastapi.testclient import TestClient
from api.service import app


def test_mask_key():
    assert mask_key(None) == "Not Configured"
    assert mask_key("") == "Not Configured"
    assert mask_key("12345") == "******"
    
    test_key = "AIzaSyMockKeyForTestingPurposes123456789X"
    masked = mask_key(test_key)
    assert masked.startswith("AIzaSyMo...")
    assert masked.endswith("6789X")
    assert test_key not in masked  # Secret middle is hidden


def test_get_active_byok_precedence(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "env_key_123456789")
    
    # Session key takes precedence over env key
    key, src = get_active_byok("user_session_key_987654321")
    assert key == "user_session_key_987654321"
    assert "BYOK" in src

    # Env key fallback when session is empty
    key_env, src_env = get_active_byok("")
    assert key_env == "env_key_123456789"
    assert "Environment" in src_env

    # Neither exists
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    key_none, src_none = get_active_byok(None)
    assert key_none is None
    assert "Offline" in src_none


def test_validate_gemini_key_invalid():
    is_valid, msg, models = validate_gemini_key("")
    assert is_valid is False
    assert "empty" in msg

    is_valid_short, msg_short, _ = validate_gemini_key("bad_key")
    assert is_valid_short is False
    assert "format" in msg_short.lower() or "invalid" in msg_short.lower()


def test_save_key_to_env(tmp_path):
    env_file = tmp_path / ".env"
    env_file.write_text("SOME_VAR=123\n", encoding="utf-8")

    success = save_key_to_env("AIzaSyTestKey1234567890", env_file_path=env_file)
    assert success is True
    
    content = env_file.read_text(encoding="utf-8")
    assert "GEMINI_API_KEY=AIzaSyTestKey1234567890" in content
    assert "SOME_VAR=123" in content


def test_api_service_byok_endpoint():
    client = TestClient(app)
    
    # Request with custom BYOK API key in JSON body
    resp = client.post("/investigate", json={
        "query": "The Earth is flat",
        "api_key": "AIzaSyMockKeyForTesting123",
        "stage_timeout": 5.0
    })
    assert resp.status_code == 200
    data = resp.json()
    assert "verdict" in data
    assert "truth_score" in data["verdict"]

    # Request with BYOK key via X-API-Key header
    resp_header = client.post(
        "/investigate",
        json={"query": "Water boils at 100C", "stage_timeout": 5.0},
        headers={"X-API-Key": "AIzaSyMockKeyHeader123"}
    )
    assert resp_header.status_code == 200
